#!/usr/bin/env python3
"""Download remaining untouched FX crosses: OANDA practice M1 mid 2010-2024.

Blind step: no outcomes computed. Instrument names/availability on the
practice account are unverified; missing instruments are recorded in the
checkpoint as unavailable and skipped, never substituted. CSVs stay
local/gitignored. Credentials: env OANDA_API_KEY/OANDA_ACCOUNT_ID or a
local config.py beside this script (gitignored, never committed).
Resumable: monthly chunks, atomic checkpoint, crash-safe resume that
drops uncheckpointed rows and re-fetches that month whole; duplicate
timestamps within a fetch raise instead of silently double-counting.

Multithreaded: instruments download in parallel (--workers, default 4),
each with its own API client and CSV; the shared checkpoint is guarded
by a lock and written atomically. A global rate limiter paces requests
across all workers, and a 429 / "insufficient authorization" response
puts every worker into a shared exponential-backoff cooldown instead of
each thread hammering the API independently.
  python download_crosses.py [--dry-run] [--workers 4]
                             [--instruments EUR_NZD,...]
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

CROSSES = [
    "EUR_NZD", "GBP_NZD", "AUD_NZD", "AUD_CAD", "AUD_CHF", "EUR_CAD",
    "GBP_CAD", "GBP_CHF", "NZD_CAD", "NZD_CHF", "CAD_CHF", "CAD_JPY",
    "CHF_JPY", "EUR_SEK", "EUR_NOK", "USD_SEK", "USD_NOK", "USD_DKK",
    "USD_SGD", "USD_HKD", "USD_ZAR", "USD_MXN",
]
START, END = date(2010, 1, 1), date(2025, 1, 1)  # END exclusive

_print_lock = threading.Lock()


def log(msg: str) -> None:
    with _print_lock:
        print(msg, flush=True)


def load_credentials():
    key, acct = os.environ.get("OANDA_API_KEY"), os.environ.get(
        "OANDA_ACCOUNT_ID")
    if key and acct:
        return key, acct
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import config
        return config.OANDA_API_KEY, config.OANDA_ACCOUNT_ID
    except Exception as exc:
        raise SystemExit(
            "No credentials: set OANDA_API_KEY/OANDA_ACCOUNT_ID or run "
            "beside config.py (gitignored).") from exc


def month_chunks():
    y, m = START.year, START.month
    while (y, m) < (END.year, END.month):
        nxt = date(y + (m == 12), m % 12 + 1, 1)
        yield date(y, m, 1), nxt
        y, m = nxt.year, nxt.month


def parse_ts(text: str) -> datetime:
    clean = text.replace("Z", "+00:00")
    if "." in clean:
        head, tail = clean.split(".", 1)
        frac, _, tz = tail.partition("+")
        clean = f"{head}.{frac[:6].ljust(6, '0')}+{tz}"
    return datetime.fromisoformat(clean)


class InstrumentUnavailable(Exception):
    pass


class RateLimiter:
    """Global request pacing + shared cooldown across all workers.

    wait() reserves the next request slot at least min_interval after
    the previous one (across every thread), and blocks while a
    rate-limit cooldown is active. penalize() starts/extends that
    cooldown so one worker's 429 pauses everyone, not just itself.
    """

    def __init__(self, min_interval: float = 0.05):
        self.min_interval = max(0.0, min_interval)
        self._lock = threading.Lock()
        self._next_slot = 0.0
        self._cooldown_until = 0.0

    def wait(self) -> None:
        with self._lock:
            start = max(time.monotonic(), self._next_slot,
                        self._cooldown_until)
            self._next_slot = start + self.min_interval
        while True:
            delay = start - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            with self._lock:
                if time.monotonic() >= self._cooldown_until:
                    return
                # Cooldown was extended while we slept: reserve a
                # fresh slot after it (once, not per wake-up).
                start = max(self._cooldown_until, self._next_slot)
                self._next_slot = start + self.min_interval

    def penalize(self, seconds: float) -> None:
        with self._lock:
            self._cooldown_until = max(
                self._cooldown_until, time.monotonic() + seconds)


def _is_rate_limited(msg: str) -> bool:
    return any(k in msg for k in (
        "429", "rate limit", "rate_limit", "too many requests",
        "insufficient authorization"))


def fetch_month(client, instruments, inst, start, end, sleep_s,
                limiter: RateLimiter | None = None):
    cursor = datetime(start.year, start.month, 1, tzinfo=timezone.utc)
    end_dt = datetime(end.year, end.month, 1, tzinfo=timezone.utc)
    rows, seen = [], set()
    while cursor < end_dt:
        params = {"granularity": "M1", "price": "M", "count": 5000,
                  "from": cursor.strftime("%Y-%m-%dT%H:%M:%SZ")}
        candles = None
        for attempt in range(8):
            if limiter is not None:
                limiter.wait()
            try:
                req = instruments.InstrumentsCandles(
                    instrument=inst, params=params)
                client.request(req)
                candles = req.response.get("candles", [])
                break
            except Exception as exc:
                msg = str(exc).lower()
                if _is_rate_limited(msg):
                    if attempt == 7:
                        raise
                    wait = min(300.0, 5.0 * (2 ** attempt)) \
                        + random.uniform(0, 2)
                    log(f"  [{inst}] rate limited; shared cooldown "
                        f"{wait:.0f}s ({exc!r})")
                    if limiter is not None:
                        limiter.penalize(wait)
                    else:
                        time.sleep(wait)
                    continue
                if any(k in msg for k in ("instrument", "invalid",
                                          "not found", "404")):
                    raise InstrumentUnavailable(str(exc)) from exc
                if attempt >= 3:
                    raise
                wait = min(60.0, (2 ** attempt) * 2.0) \
                    + random.uniform(0, 1)
                log(f"  [{inst}] retry in {wait:.0f}s ({exc!r})")
                time.sleep(wait)
        if not candles:
            break
        last = None
        for c in candles:
            ts = parse_ts(c["time"])
            # Cursor advances on raw page timestamps even when bars
            # are filtered, else a filtered page repeats forever.
            if last is None or ts > last:
                last = ts
            if ts >= end_dt or not c.get("complete", True):
                continue
            if ts in seen:
                raise ValueError(f"{inst}: duplicate bar {c['time']}")
            seen.add(ts)
            mid = c["mid"]
            rows.append((c["time"], mid["o"], mid["h"], mid["l"],
                         mid["c"], c["volume"]))
        if last is None:
            break
        nxt = last + timedelta(minutes=1)
        if nxt <= cursor:
            break
        cursor = nxt
        if sleep_s:
            time.sleep(sleep_s)
    return rows


def trim_uncheckpointed(csv_path: Path, first_open: date) -> int:
    """Drop rows at/after the first not-yet-checkpointed month.

    Rows flush before the checkpoint saves, so a crash in between
    leaves a partial/duplicated month; dropping it and re-fetching
    whole is the blind repair. Returns rows dropped. Safe in parallel:
    each instrument owns its CSV (and therefore its .tmp) outright.
    """
    if not csv_path.exists():
        return 0
    cutoff = f"{first_open.isoformat()}T00:00:00"
    tmp = csv_path.with_suffix(".csv.tmp")
    dropped = 0
    with csv_path.open() as src, tmp.open("w") as dst:
        for ln in src:
            if ln.startswith("time,") or ln[:19] < cutoff:
                dst.write(ln)
            else:
                dropped += 1
    if dropped:
        os.replace(tmp, csv_path)
    else:
        tmp.unlink()
    return dropped


class Checkpoint:
    """Thread-safe shared checkpoint, written atomically under a lock."""

    def __init__(self, path: Path):
        self.path = path
        self._lock = threading.Lock()
        state = json.loads(path.read_text()) if path.exists() else {}
        self.done = set(state.get("done", []))
        self.unavailable = set(state.get("unavailable", []))

    def _save_locked(self) -> None:
        tmp = self.path.with_name(
            f"{self.path.name}.{os.getpid()}."
            f"{threading.get_ident()}.tmp")
        tmp.write_text(json.dumps(
            {"done": sorted(self.done),
             "unavailable": sorted(self.unavailable)}, indent=1))
        os.replace(tmp, self.path)

    def is_done(self, tag: str) -> bool:
        with self._lock:
            return tag in self.done

    def is_unavailable(self, inst: str) -> bool:
        with self._lock:
            return inst in self.unavailable

    def mark_done(self, tag: str) -> None:
        with self._lock:
            self.done.add(tag)
            self._save_locked()

    def mark_unavailable(self, inst: str) -> None:
        with self._lock:
            self.unavailable.add(inst)
            self._save_locked()


def download_instrument(inst, client_factory, instruments, checkpoint,
                        out_dir: Path, chunks, sleep_s, limiter) -> str:
    """Download one instrument end-to-end. Returns a status string:
    'done', 'unavailable', or 'failed: ...'. Runs in a worker thread;
    owns its client and CSV, shares only checkpoint + limiter."""
    if checkpoint.is_unavailable(inst):
        log(f"{inst}: recorded unavailable, skipping")
        return "unavailable"
    csv_path = out_dir / f"{inst}_M1_2010_to_2024.csv"
    first_open = next((s for s, _e in chunks
                       if not checkpoint.is_done(
                           f"{inst}:{s.isoformat()}")), None)
    if first_open is not None:
        dropped = trim_uncheckpointed(csv_path, first_open)
        if dropped:
            log(f"{inst}: dropping {dropped} uncheckpointed rows "
                f"from {first_open} (crash/resume guard)")
    client = client_factory()
    new_file = not csv_path.exists()
    try:
        with csv_path.open("a") as fh:
            if new_file:
                fh.write("time,open,high,low,close,volume\n")
            for start, end in chunks:
                tag = f"{inst}:{start.isoformat()}"
                if checkpoint.is_done(tag):
                    continue
                rows = fetch_month(client, instruments, inst,
                                   start, end, sleep_s, limiter)
                for r in rows:
                    fh.write(",".join(map(str, r)) + "\n")
                fh.flush()
                os.fsync(fh.fileno())
                checkpoint.mark_done(tag)
                log(f"[{inst} {start:%Y-%m}] {len(rows)} bars")
    except InstrumentUnavailable as exc:
        checkpoint.mark_unavailable(inst)
        log(f"{inst}: UNAVAILABLE ({exc}); recorded, continuing")
        return "unavailable"
    except Exception as exc:  # keep other instruments going
        log(f"{inst}: FAILED ({exc!r}); re-run to resume this one")
        return f"failed: {exc!r}"
    log(f"{inst} done -> {csv_path}")
    return "done"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--instruments", default=",".join(CROSSES))
    p.add_argument("--out-dir", default=".")
    p.add_argument("--checkpoint", default="crosses_download_checkpoint.json")
    p.add_argument("--workers", type=int, default=4,
                   help="instruments downloaded in parallel (default 4; "
                        "1 = sequential)")
    p.add_argument("--sleep", type=float, default=0.25,
                   help="per-worker pause between pages, seconds")
    p.add_argument("--min-interval", type=float, default=0.05,
                   help="global minimum seconds between requests "
                        "across all workers (rate-limit pacing)")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args(argv)
    if args.workers < 1:
        p.error("--workers must be >= 1")
    insts = [s.strip() for s in args.instruments.split(",") if s.strip()]
    chunks = list(month_chunks())
    workers = min(args.workers, len(insts)) if insts else 1
    print(f"{len(insts)} FX crosses x {len(chunks)} months, M1 mid "
          f"{START}..{END} exclusive, practice only, "
          f"{workers} worker(s)")
    if args.dry_run:
        for inst in insts:
            print(f"  {inst} -> {inst}_M1_2010_to_2024.csv")
        print("dry run: no network, no credentials read")
        return 0
    try:
        import oandapyV20
        import oandapyV20.endpoints.instruments as instruments
    except ImportError as exc:
        raise SystemExit("pip install oandapyV20 (run with `python`, "
                         "the Anaconda interpreter)") from exc
    key, _acct = load_credentials()

    def client_factory():
        # One client per worker thread; never share across threads.
        return oandapyV20.API(access_token=key, environment="practice")

    checkpoint = Checkpoint(Path(args.checkpoint))
    limiter = RateLimiter(args.min_interval)
    out_dir = Path(args.out_dir)
    statuses: dict[str, str] = {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {
            pool.submit(download_instrument, inst, client_factory,
                        instruments, checkpoint, out_dir, chunks,
                        args.sleep, limiter): inst
            for inst in insts}
        for fut in as_completed(futures):
            statuses[futures[fut]] = fut.result()
    failed = [i for i, s in statuses.items() if s.startswith("failed")]
    done = sum(s == "done" for s in statuses.values())
    unavail = sum(s == "unavailable" for s in statuses.values())
    print(f"finished: {done} done, {unavail} unavailable, "
          f"{len(failed)} failed"
          + (f" ({', '.join(sorted(failed))}; re-run to resume)"
             if failed else ""))
    print("CSVs stay local/gitignored. Downloaded crosses remain "
          "untouched until a pre-registered study audits them blind.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
