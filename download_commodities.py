#!/usr/bin/env python3
"""Download commodities: OANDA practice M1 mid, 2010-2024, resumable.

Blind step: no outcomes computed. Missing/unavailable instruments are
recorded in the checkpoint as unavailable and skipped (naming/availability
on the practice account is unverified). CSVs stay local/gitignored.
Credentials: env OANDA_API_KEY/OANDA_ACCOUNT_ID or local config.py.
  python download_commodities.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commodity_common import COMMODITIES, PERIOD  # noqa: E402

START, END = PERIOD


def load_credentials():
    key, acct = os.environ.get("OANDA_API_KEY"), os.environ.get(
        "OANDA_ACCOUNT_ID")
    if key and acct:
        return key, acct
    try:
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


def fetch_month(client, instruments, inst, start, end, sleep_s):
    cursor = datetime(start.year, start.month, 1, tzinfo=timezone.utc)
    end_dt = datetime(end.year, end.month, 1, tzinfo=timezone.utc)
    rows = []
    while cursor < end_dt:
        params = {"granularity": "M1", "price": "M", "count": 5000,
                  "from": cursor.strftime("%Y-%m-%dT%H:%M:%SZ")}
        for attempt in range(4):
            try:
                req = instruments.InstrumentsCandles(
                    instrument=inst, params=params)
                client.request(req)
                candles = req.response.get("candles", [])
                break
            except Exception as exc:
                msg = str(exc).lower()
                if any(k in msg for k in ("instrument", "invalid",
                                          "not found", "404")):
                    raise InstrumentUnavailable(str(exc)) from exc
                if attempt == 3:
                    raise
                wait = min(60.0, (2 ** attempt) * 2.0)
                print(f"  retry in {wait:.0f}s ({exc!r})", file=sys.stderr)
                time.sleep(wait)
        if not candles:
            break
        last = None
        for c in candles:
            ts = parse_ts(c["time"])
            if ts >= end_dt or not c.get("complete", True):
                continue
            mid = c["mid"]
            rows.append((c["time"], mid["o"], mid["h"], mid["l"],
                         mid["c"], c["volume"]))
            last = ts
        if last is None:
            break
        nxt = last + timedelta(minutes=1)
        if nxt <= cursor:
            break
        cursor = nxt
        if sleep_s:
            time.sleep(sleep_s)
    return rows


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--instruments", default=",".join(COMMODITIES))
    p.add_argument("--out-dir", default=".")
    p.add_argument("--checkpoint", default="commodity_download_checkpoint.json")
    p.add_argument("--sleep", type=float, default=0.25)
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args(argv)
    insts = [s.strip() for s in args.instruments.split(",") if s.strip()]
    chunks = list(month_chunks())
    print(f"{len(insts)} commodities x {len(chunks)} months, M1 mid "
          f"{START}..{END} exclusive, practice only")
    if args.dry_run:
        print("dry run: no network, no credentials read")
        return 0
    try:
        import oandapyV20
        import oandapyV20.endpoints.instruments as instruments
    except ImportError as exc:
        raise SystemExit("pip install oandapyV20") from exc
    key, _acct = load_credentials()
    client = oandapyV20.API(access_token=key, environment="practice")
    ckpt_path = Path(args.checkpoint)
    state = json.loads(ckpt_path.read_text()) if ckpt_path.exists() else {}
    done = set(state.get("done", []))
    unavailable = set(state.get("unavailable", []))

    def save():
        # Atomic: a crash mid-write must not corrupt the checkpoint
        # and strand a multi-hour download.
        tmp = ckpt_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(
            {"done": sorted(done), "unavailable": sorted(unavailable)},
            indent=1))
        os.replace(tmp, ckpt_path)

    out_dir = Path(args.out_dir)
    for inst in insts:
        if inst in unavailable:
            print(f"{inst}: recorded unavailable, skipping")
            continue
        csv_path = out_dir / f"{inst}_M1_2010_to_2024.csv"
        # Resume guard: rows are flushed before the checkpoint saves,
        # so a crash in between leaves a partial/duplicated month in
        # the CSV that load_m1 would (correctly) reject, stranding
        # the download. Blind repair: drop rows at/after the first
        # not-yet-checkpointed month; that month is re-fetched whole.
        first_open = next((s for s, _e in chunks
                           if f"{inst}:{s.isoformat()}" not in done), None)
        if first_open is not None and csv_path.exists():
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
                print(f"{inst}: dropping {dropped} uncheckpointed "
                      f"rows from {first_open} (crash/resume guard)")
                os.replace(tmp, csv_path)
            else:
                tmp.unlink()
        new_file = not csv_path.exists()
        try:
            with csv_path.open("a") as fh:
                if new_file:
                    fh.write("time,open,high,low,close,volume\n")
                for start, end in chunks:
                    tag = f"{inst}:{start.isoformat()}"
                    if tag in done:
                        continue
                    rows = fetch_month(client, instruments, inst,
                                       start, end, args.sleep)
                    for r in rows:
                        fh.write(",".join(map(str, r)) + "\n")
                    fh.flush()
                    os.fsync(fh.fileno())
                    done.add(tag)
                    save()
                    print(f"[{inst} {start:%Y-%m}] {len(rows)} bars")
        except InstrumentUnavailable as exc:
            unavailable.add(inst)
            save()
            print(f"{inst}: UNAVAILABLE ({exc}); recorded, continuing")
            continue
        print(f"{inst} done -> {csv_path}")
    print("CSVs stay local/gitignored; next: python audit_commodities.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
