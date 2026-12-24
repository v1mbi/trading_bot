#!/usr/bin/env python3
"""Download Stage A pairs: OANDA practice M1 mid, 2010-2024, resumable.
Writes <PAIR>_M1_2010_to_2024.csv in iyeni's existing format
(time,open,high,low,close,volume; RFC3339 UTC; volume=tick count).
Monthly chunks, checkpoint JSON, append-only, dedup by timestamp cursor.
Credentials: env OANDA_API_KEY/OANDA_ACCOUNT_ID or local config.py.
Practice environment only; read-only candle endpoints, no orders.
  python download_pairs.py [--pairs USD_JPY,...] [--dry-run]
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
from shadow_common import NEW_PAIRS  # noqa: E402

START, END = date(2010, 1, 1), date(2025, 1, 1)  # end exclusive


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


def fetch_month(client, instruments, pair, start: date, end: date,
                sleep_s: float) -> list[dict]:
    cursor = datetime(start.year, start.month, 1, tzinfo=timezone.utc)
    end_dt = datetime(end.year, end.month, 1, tzinfo=timezone.utc)
    rows = []
    while cursor < end_dt:
        params = {"granularity": "M1", "price": "M", "count": 5000,
                  "from": cursor.strftime("%Y-%m-%dT%H:%M:%SZ")}
        for attempt in range(4):
            try:
                req = instruments.InstrumentsCandles(
                    instrument=pair, params=params)
                client.request(req)
                candles = req.response.get("candles", [])
                break
            except Exception as exc:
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
            rows.append({"time": c["time"], "open": mid["o"],
                         "high": mid["h"], "low": mid["l"],
                         "close": mid["c"], "volume": c["volume"]})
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
    p.add_argument("--pairs", default=",".join(NEW_PAIRS))
    p.add_argument("--out-dir", default=".")
    p.add_argument("--checkpoint", default="download_checkpoint.json")
    p.add_argument("--sleep", type=float, default=0.25)
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args(argv)
    pairs = [s.strip() for s in args.pairs.split(",") if s.strip()]
    chunks = list(month_chunks())
    print(f"{len(pairs)} pairs x {len(chunks)} months, M1 mid "
          f"{START}..{END} (exclusive), practice only")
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
    done = set(json.loads(ckpt_path.read_text())) if ckpt_path.exists() \
        else set()
    out_dir = Path(args.out_dir)
    for pair in pairs:
        csv_path = out_dir / f"{pair}_M1_2010_to_2024.csv"
        new_file = not csv_path.exists()
        with csv_path.open("a") as fh:
            if new_file:
                fh.write("time,open,high,low,close,volume\n")
            for start, end in chunks:
                tag = f"{pair}:{start.isoformat()}"
                if tag in done:
                    continue
                rows = fetch_month(client, instruments, pair, start, end,
                                   args.sleep)
                for r in rows:
                    fh.write(f"{r['time']},{r['open']},{r['high']},"
                             f"{r['low']},{r['close']},{r['volume']}\n")
                fh.flush()
                done.add(tag)
                ckpt_path.write_text(json.dumps(sorted(done)))
                print(f"[{pair} {start:%Y-%m}] {len(rows)} bars")
        print(f"{pair} done -> {csv_path}")
    print("CSVs stay local/gitignored; commit only checkpoint + reports.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
