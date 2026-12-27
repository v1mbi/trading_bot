#!/usr/bin/env python3
"""BLIND audit for commodity weekend-gap continuation study.

Coverage/history/spreads only. Computes NO outcomes, labels, returns,
event counts, or P&L. Writes commodity_audit.json; pass=true only if
>=5 of 9 commodities pass all criteria. commodity_gap.py refuses to
run without a passing audit whose preregistration hash matches the
current COMMODITY_GAP_PREREGISTRATION.md.

Spread calibration: sampled BA candles 2019-2024 (Jan/Apr/Jul/Oct,
first 14 days each), restricted to Sunday 17:00-23:59 New York -
the actual entry window, when spreads are widest. Median spread in
price units, raise-only vs assumed. --no-network uses assumed
spreads and flags calibration as assumed.
  python audit_commodities.py [--no-network]
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import commodity_common as cc  # noqa: E402

MIN_YEARS = 10
MIN_WEEKEND_COVERAGE = 0.70
MAX_SPREAD_ATR = 0.25
MIN_COMMODITIES_PASS = 5


def weekend_coverage(bars):
    """Fraction of weekends in span with both a fresh Friday close bar
    and a reopen bar in the frozen window. Counts data presence only;
    gap size/outcomes are not inspected."""
    import bisect
    if not bars:
        return 0.0, 0
    times = [b.ts for b in bars]
    friday = max(cc.PERIOD[0], bars[0].ts.date())
    friday += timedelta(days=(4 - friday.weekday()) % 7)
    end = min(cc.PERIOD[1], bars[-1].ts.date())
    total = covered = 0
    while friday < end:
        total += 1
        fri_ref, reopen_lo, reopen_hi, _flat = cc.weekend_anchors(friday)
        i = bisect.bisect_right(times, fri_ref) - 1
        fri_ok = i >= 0 and bars[i].ts >= cc._ny(
            friday, cc.time(12, 0))
        j = bisect.bisect_left(times, reopen_lo)
        reopen_ok = j < len(bars) and bars[j].ts <= reopen_hi
        covered += bool(fri_ok and reopen_ok)
        friday += timedelta(days=7)
    return (covered / total if total else 0.0), total


def median_atr(bars):
    keys, rows = cc.hourly_bars(bars)
    vals = [a for a in cc.atr_series(keys, rows) if a]
    return statistics.median(vals) if vals else None


def calibrate_spread_ba(inst, assumed):
    """Median Sunday-evening (NY) BA spread, sampled 2019-2024.

    Paginates each 14-day window: a single count=5000 M1 request only
    spans ~3.5 trading days, so the unpaginated version sampled at
    most the first Sunday evening of each window (and none in 3 of
    24 windows) instead of the stated first 14 days.
    Returns (spread, n, source, verified). verified=False means the
    spread is an unverified placeholder and the commodity must not
    pass the audit on it.
    """
    import oandapyV20
    import oandapyV20.endpoints.instruments as instruments
    from download_commodities import load_credentials, parse_ts
    key, _ = load_credentials()
    client = oandapyV20.API(access_token=key, environment="practice")
    spreads = []
    for year in range(2019, 2025):
        for month in (1, 4, 7, 10):
            start = datetime(year, month, 1, tzinfo=timezone.utc)
            end = start + timedelta(days=14)
            cursor = start
            while cursor < end:
                params = {"granularity": "M1", "price": "BA",
                          "count": 5000,
                          "from": cursor.strftime("%Y-%m-%dT%H:%M:%SZ")}
                req = instruments.InstrumentsCandles(
                    instrument=inst, params=params)
                client.request(req)
                time.sleep(0.1)  # ~120 BA requests/instrument now
                candles = req.response.get("candles", [])
                if not candles:
                    break
                last = None
                for c in candles:
                    ts = parse_ts(c["time"])
                    if ts >= end:
                        continue
                    last = ts
                    if not c.get("complete", True):
                        continue
                    ny = ts.astimezone(cc.NY)
                    if ny.weekday() == 6 and ny.hour >= 17:
                        spreads.append(float(c["ask"]["c"])
                                       - float(c["bid"]["c"]))
                if last is None:
                    break
                nxt = last + timedelta(minutes=1)
                if nxt <= cursor:
                    break
                cursor = nxt
    if len(spreads) < 500:
        return assumed, len(spreads), "assumed_insufficient_ba", False
    median = statistics.median(spreads)
    return (max(assumed, median), len(spreads),
            "ba_sunday_median_raise_only", True)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", default=".")
    p.add_argument("--out", default="commodity_audit.json")
    p.add_argument("--prereg", default="COMMODITY_GAP_PREREGISTRATION.md")
    p.add_argument("--no-network", action="store_true")
    args = p.parse_args(argv)
    report = {
        "study": "commodity weekend-gap continuation, blind audit",
        "outcome_blind": True,
        "preregistration_sha256": cc.prereg_hash(args.prereg),
        "criteria": {"min_years": MIN_YEARS,
                     "min_weekend_coverage": MIN_WEEKEND_COVERAGE,
                     "max_spread_atr": MAX_SPREAD_ATR,
                     "min_commodities_pass": MIN_COMMODITIES_PASS},
        "commodities": {},
    }
    n_pass = 0
    for inst, assumed in cc.COMMODITIES.items():
        path = Path(args.data_dir) / f"{inst}_M1_2010_to_2024.csv"
        entry = {"assumed_spread": assumed}
        if not path.exists():
            entry.update({"pass": False, "reason": "missing_csv"})
            report["commodities"][inst] = entry
            print(f"{inst}: MISSING")
            continue
        bars = cc.load_m1(path)  # raises on duplicate/out-of-order
        years = ((bars[-1].ts - bars[0].ts).days / 365.25) if bars else 0
        coverage, weekends = weekend_coverage(bars)
        atr = median_atr(bars)
        if args.no_network:
            spread, n_ba, src, verified = assumed, 0, "assumed_no_network", True
        else:
            try:
                spread, n_ba, src, verified = calibrate_spread_ba(
                    inst, assumed)
            except Exception as exc:
                spread, n_ba, verified = assumed, 0, False
                src = f"assumed_ba_failed:{exc!r}"
        spread_atr = spread / atr if atr else None
        reasons = []
        if not verified:
            # Preregistration: spread is the Sunday-evening BA median,
            # raise-only vs assumed. An unverified placeholder (e.g.
            # ags quoted in cents, where the assumed dollar spread
            # would understate costs ~100x) cannot pass this gate.
            reasons.append(f"spread unverified ({src}, n_ba={n_ba})")
        if years < MIN_YEARS:
            reasons.append(f"history {years:.1f}y < {MIN_YEARS}y")
        if coverage < MIN_WEEKEND_COVERAGE:
            reasons.append(f"weekend coverage {coverage:.2f} < "
                           f"{MIN_WEEKEND_COVERAGE}")
        if spread_atr is None or spread_atr > MAX_SPREAD_ATR:
            reasons.append(f"spread/ATR {spread_atr} > {MAX_SPREAD_ATR}")
        entry.update({
            "bars": len(bars),
            "first": bars[0].ts.isoformat() if bars else None,
            "last": bars[-1].ts.isoformat() if bars else None,
            "years": round(years, 2),
            "weekend_coverage": round(coverage, 4),
            "weekends_in_span": weekends,
            "median_atr1h": atr,
            "spread": spread,
            "spread_source": src,
            "ba_sample_count": n_ba,
            "spread_atr_ratio": spread_atr,
            "pass": not reasons,
            "reasons": reasons,
        })
        n_pass += entry["pass"]
        report["commodities"][inst] = entry
        print(f"{inst}: {'PASS' if entry['pass'] else 'FAIL ' + '; '.join(reasons)} "
              f"years={years:.1f} weekend_cov={coverage:.2f} "
              f"spread={spread} ({src})")
    report["commodities_passing"] = n_pass
    report["pass"] = n_pass >= MIN_COMMODITIES_PASS
    Path(args.out).write_text(json.dumps(report, indent=1))
    print(f"audit {'PASS' if report['pass'] else 'FAIL'}: "
          f"{n_pass}/{len(cc.COMMODITIES)} commodities -> {args.out}")
    if not report["pass"]:
        print("ABORT per preregistration: do not run commodity_gap.py, "
              "do not inspect outcomes.")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
