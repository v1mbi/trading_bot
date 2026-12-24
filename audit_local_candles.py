#!/usr/bin/env python3
"""Audit iyeni's local M1 candle CSVs WITHOUT uploading them.

Tailored to the confirmed format:
    time,open,high,low,close,volume
    2010-01-03T17:53:00.000000000Z,1.4312,1.4312,1.4312,1.4312,2
(single OHLC series, UTC, volume = tick count, quiet minutes missing)

Stdlib only, streaming, bounded memory. Prints progress every 1M rows.
Writes one small JSON (audit_manifest.json, a few KB) containing per-file
SHA256, row counts, date range, per-year density, gaps, duplicates,
invalid OHLC, flat bars and tick_count stats. Send ONLY that JSON back;
the ~1.1 GB of CSVs never leave your Mac and stay gitignored.

Usage (from the folder holding the CSVs):
    python3 audit_local_candles.py AUD_USD_M1_2010_to_present.csv \
        EUR_USD_M1_2010_to_present.csv GBP_USD_M1_2010_to_present.csv
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

EXPECTED_HEADER = "time,open,high,low,close,volume"


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def epoch_minutes(ts: str, cache: dict) -> int | None:
    """Minutes since epoch for 'YYYY-MM-DDTHH:MM...' (UTC assumed).

    Date part is cached, so the per-row cost is a few int() calls.
    Returns None if the timestamp is not minute-aligned / unparseable.
    """
    try:
        day = ts[:10]
        base = cache.get(day)
        if base is None:
            y, m, d = int(day[0:4]), int(day[5:7]), int(day[8:10])
            base = date(y, m, d).toordinal() * 1440
            cache[day] = base
        if ts[17:19] != "00":  # seconds must be :00 for M1 bars
            return None
        return base + int(ts[11:13]) * 60 + int(ts[14:16])
    except (ValueError, IndexError):
        return None


def audit(path: Path) -> dict:
    print(f"\n{path.name} ({path.stat().st_size/1e6:.0f} MB) — hashing...", flush=True)
    result = {
        "file": path.name,
        "bytes": path.stat().st_size,
        "sha256": sha256_of(path),
        "format": "single-series M1 OHLC, UTC, volume=tick_count (assumed)",
    }
    rows = bad = dup = ooo = invalid = flat = 0
    vol_zero = vol_one = vol_sum = 0
    vol_max = 0
    close_min = float("inf")
    close_max = float("-inf")
    gaps = Counter()          # bucket -> count, bucket = gap minutes capped
    max_gap = 0
    max_gap_at = None
    per_year = Counter()
    first_ts = last_ts = None
    prev_min = None
    cache: dict = {}

    with path.open("r", encoding="utf-8", errors="replace") as f:
        header = f.readline().strip()
        result["header"] = header
        result["header_matches_expected"] = header == EXPECTED_HEADER
        for line in f:
            parts = line.rstrip("\n").split(",")
            if len(parts) != 6:
                bad += 1
                continue
            ts = parts[0]
            minute = epoch_minutes(ts, cache)
            if minute is None:
                bad += 1
                continue
            try:
                o, h, lo, c = (float(parts[1]), float(parts[2]),
                               float(parts[3]), float(parts[4]))
                vol = int(float(parts[5]))
            except ValueError:
                bad += 1
                continue

            rows += 1
            if rows % 1_000_000 == 0:
                print(f"  {rows/1e6:.0f}M rows... ({ts[:10]})", flush=True)
            if first_ts is None:
                first_ts = ts
            last_ts = ts
            per_year[ts[:4]] += 1

            if prev_min is not None:
                gap = minute - prev_min
                if gap == 0:
                    dup += 1
                elif gap < 0:
                    ooo += 1
                elif gap > 1:
                    gaps[min(gap, 10080)] += 1  # cap bucket at 1 week
                    if gap > max_gap:
                        max_gap, max_gap_at = gap, ts
            prev_min = minute

            if not (lo <= o <= h and lo <= c <= h and lo <= h) or lo <= 0:
                invalid += 1
            if o == h == lo == c:
                flat += 1
            if vol == 0:
                vol_zero += 1
            elif vol == 1:
                vol_one += 1
            vol_sum += vol
            vol_max = max(vol_max, vol)
            close_min = min(close_min, c)
            close_max = max(close_max, c)

    def gap_count(over: int) -> int:
        return sum(n for g, n in gaps.items() if g > over)

    result.update({
        "rows": rows,
        "bad_rows": bad,
        "first_ts": first_ts,
        "last_ts": last_ts,
        "rows_per_year": dict(sorted(per_year.items())),
        "duplicates": dup,
        "out_of_order": ooo,
        "invalid_ohlc": invalid,
        "flat_bars": flat,
        "flat_share": round(flat / rows, 4) if rows else None,
        "tick_count": {
            "mean": round(vol_sum / rows, 2) if rows else None,
            "max": vol_max,
            "zero_share": round(vol_zero / rows, 4) if rows else None,
            "one_share": round(vol_one / rows, 4) if rows else None,
        },
        "close_range": [close_min if rows else None, close_max if rows else None],
        "gaps": {
            "over_1m": gap_count(1),
            "over_60m": gap_count(60),
            "over_48h": gap_count(2880),
            "max_gap_minutes": max_gap,
            "max_gap_ends_at": max_gap_at,
        },
    })
    print(f"  done: {rows:,} rows, {first_ts} -> {last_ts}, "
          f"dup {dup}, invalid {invalid}, max gap {max_gap} min", flush=True)
    return result


def main(argv: list[str]) -> int:
    paths = [Path(a) for a in argv[1:]]
    if not paths:
        print(__doc__)
        return 2
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        print(f"Not found: {', '.join(missing)}")
        print("Run this from the folder that holds the CSVs.")
        return 2
    report = [audit(p) for p in paths]
    out = Path("audit_manifest.json")
    out.write_text(json.dumps(report, indent=2))
    print(f"\nWrote {out} ({out.stat().st_size/1024:.1f} KB). "
          "Send that one file back — the CSVs stay local.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
