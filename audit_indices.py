#!/usr/bin/env python3
"""BLIND audit for index gap-fade study. Coverage/history/spreads only.

Computes NO outcomes, labels, returns, or event P&L. Writes
index_audit.json; pass=true only if >=5 indices pass all criteria.
gapfade.py refuses to run without a passing audit whose preregistration
hash matches the current INDEX_GAPFADE_PREREGISTRATION.md.

Spread calibration: sampled BA candles 2019-2024 (Jan/Apr/Jul/Oct, first
week each) median spread in points, raise-only vs assumed. --no-network
uses assumed spreads and flags calibration as assumed (audit still valid
per preregistration; assumed spreads are conservative placeholders).
Financing: frozen 8% annual debit both sides (gapfade_common).
  python audit_indices.py [--no-network]
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gapfade_common as gc  # noqa: E402

MIN_YEARS = 10
MIN_SESSION_COVERAGE = 0.70
MAX_SPREAD_ATR = 0.25
MIN_INDICES_PASS = 5


def session_coverage(inst, bars):
    """Fraction of weekdays in span with fresh bars at decision time."""
    if not bars:
        return 0.0, 0
    times = [b.ts for b in bars]
    day = max(gc.PERIOD[0], bars[0].ts.date())
    end = min(gc.PERIOD[1], bars[-1].ts.date())
    total = covered = 0
    while day < end:
        if day.weekday() < 5:
            total += 1
            decision, _ = gc.session_times(inst, day)
            if gc.last_close_before(bars, decision, times=times):
                covered += 1
        day += timedelta(days=1)
    return (covered / total if total else 0.0), total


def median_atr(bars):
    keys, rows = gc.hourly_bars(bars)
    vals = [a for a in gc.atr_series(keys, rows) if a]
    return statistics.median(vals) if vals else None


def calibrate_spread_ba(inst, assumed):
    """Median BA spread (points) sampled 2019-2024; raise-only."""
    import oandapyV20
    import oandapyV20.endpoints.instruments as instruments
    from download_indices import load_credentials, parse_ts
    key, _ = load_credentials()
    client = oandapyV20.API(access_token=key, environment="practice")
    spreads = []
    for year in range(2019, 2025):
        for month in (1, 4, 7, 10):
            start = datetime(year, month, 1, tzinfo=timezone.utc)
            params = {"granularity": "M1", "price": "BA", "count": 5000,
                      "from": start.strftime("%Y-%m-%dT%H:%M:%SZ")}
            req = instruments.InstrumentsCandles(
                instrument=inst, params=params)
            client.request(req)
            for c in req.response.get("candles", []):
                if not c.get("complete", True):
                    continue
                if parse_ts(c["time"]) >= start + timedelta(days=7):
                    continue
                spreads.append(float(c["ask"]["c"]) - float(c["bid"]["c"]))
    if len(spreads) < 1000:
        return assumed, len(spreads), "assumed_insufficient_ba"
    median = statistics.median(spreads)
    return max(assumed, median), len(spreads), "ba_median_raise_only"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", default=".")
    p.add_argument("--out", default="index_audit.json")
    p.add_argument("--prereg", default="INDEX_GAPFADE_PREREGISTRATION.md")
    p.add_argument("--no-network", action="store_true")
    args = p.parse_args(argv)
    report = {
        "study": "index overnight-gap fade, blind audit",
        "outcome_blind": True,
        "preregistration_sha256": gc.prereg_hash(args.prereg),
        "financing_annual_assumed": gc.FINANCING_ANNUAL,
        "criteria": {"min_years": MIN_YEARS,
                     "min_session_coverage": MIN_SESSION_COVERAGE,
                     "max_spread_atr": MAX_SPREAD_ATR,
                     "min_indices_pass": MIN_INDICES_PASS},
        "indices": {},
    }
    n_pass = 0
    for inst, (_tz, _o, _c, assumed) in gc.INDICES.items():
        path = Path(args.data_dir) / f"{inst}_M1_2010_to_2024.csv"
        entry = {"assumed_spread_points": assumed}
        if not path.exists():
            entry.update({"pass": False, "reason": "missing_csv"})
            report["indices"][inst] = entry
            print(f"{inst}: MISSING")
            continue
        bars = gc.load_m1(path)
        years = ((bars[-1].ts - bars[0].ts).days / 365.25) if bars else 0
        coverage, sessions = session_coverage(inst, bars)
        atr = median_atr(bars)
        if args.no_network:
            spread, n_ba, src = assumed, 0, "assumed_no_network"
        else:
            try:
                spread, n_ba, src = calibrate_spread_ba(inst, assumed)
            except Exception as exc:
                spread, n_ba, src = assumed, 0, f"assumed_ba_failed:{exc!r}"
        spread_atr = spread / atr if atr else None
        reasons = []
        if years < MIN_YEARS:
            reasons.append(f"history {years:.1f}y < {MIN_YEARS}y")
        if coverage < MIN_SESSION_COVERAGE:
            reasons.append(f"coverage {coverage:.2f} < "
                           f"{MIN_SESSION_COVERAGE}")
        if spread_atr is None or spread_atr > MAX_SPREAD_ATR:
            reasons.append(f"spread/ATR {spread_atr} > {MAX_SPREAD_ATR}")
        entry.update({
            "bars": len(bars),
            "first": bars[0].ts.isoformat() if bars else None,
            "last": bars[-1].ts.isoformat() if bars else None,
            "years": round(years, 2),
            "session_coverage": round(coverage, 4),
            "sessions_in_span": sessions,
            "median_atr_points": atr,
            "spread_points": spread,
            "spread_source": src,
            "ba_sample_count": n_ba,
            "spread_atr_ratio": spread_atr,
            "pass": not reasons,
            "reasons": reasons,
        })
        n_pass += entry["pass"]
        report["indices"][inst] = entry
        print(f"{inst}: {'PASS' if entry['pass'] else 'FAIL ' + '; '.join(reasons)} "
              f"years={years:.1f} coverage={coverage:.2f} "
              f"spread={spread} ({src})")
    report["indices_passing"] = n_pass
    report["pass"] = n_pass >= MIN_INDICES_PASS
    Path(args.out).write_text(json.dumps(report, indent=1))
    print(f"audit {'PASS' if report['pass'] else 'FAIL'}: "
          f"{n_pass}/{len(gc.INDICES)} indices -> {args.out}")
    if not report["pass"]:
        print("ABORT per preregistration: do not run gapfade.py, "
              "do not inspect outcomes.")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
