#!/usr/bin/env python3
"""Stage A one-shot test on 12 untouched pairs.
Order enforced: verify frozen artefact hashes -> BA spread calibration
(raise-only, written first) -> L5 events -> frozen model scores ->
labels/endpoint -> 9999 within-pair score-permutation placebo -> verdict.
Pass: endpoint>0 at 2x AND taken>=200 AND above placebo p95. Else hard kill.
  python stagea.py [--artefacts artefacts/shadow_v1] [--data-dir .]
                   [--calibration stagea_spread_calibration.json]
                   [--reuse-calibration] [--out stagea_report.json]
"""
from __future__ import annotations

import argparse
import json
import pickle
import statistics
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen2  # noqa: E402
import shadow_common as sc  # noqa: E402
from download_pairs import load_credentials, parse_ts  # noqa: E402


def verify_artefacts(arte_dir: Path) -> dict:
    manifest = arte_dir / "manifest.sha256"
    if not manifest.exists():
        raise SystemExit(f"missing {manifest}; run freeze.py first")
    for line in manifest.read_text().splitlines():
        digest, _, name = line.partition("  ")
        name = name.strip()
        if name.endswith("(repo root)"):
            continue
        path = arte_dir / name
        if not path.exists() or sc.sha256_file(path) != digest.strip():
            raise SystemExit(f"artefact hash mismatch: {name} — study void")
    return json.loads((arte_dir / "config.json").read_text())


def load_model(arte_dir: Path, config: dict):
    path = arte_dir / config["model_file"]
    if config["model_kind"] == "lightgbm_text":
        import lightgbm as lgb
        booster = lgb.Booster(model_file=str(path))

        class _M:
            classes_ = config["classes"]

            def predict_proba(self, X):
                return booster.predict(X)
        return _M()
    return pickle.loads(path.read_bytes())


def calibrate(pairs, sleep_s: float = 0.25) -> dict:
    """BA sampled Jan/Apr/Jul/Oct 2019-2024; median per pair x session;
    recommended = max(assumed, median). Before any labelling."""
    import oandapyV20
    import oandapyV20.endpoints.instruments as instruments
    key, _ = load_credentials()
    client = oandapyV20.API(access_token=key, environment="practice")
    out = {}
    for pair in pairs:
        pip = sc.pip_size(pair)
        spreads: dict[str, list[float]] = {s: [] for s in sc.SESSIONS}
        for year in range(2019, 2025):
            for month in (1, 4, 7, 10):
                start = date(year, month, 1)
                end = date(year + (month == 12), month % 12 + 1, 1)
                cursor = datetime(year, month, 1, tzinfo=timezone.utc)
                end_dt = datetime(end.year, end.month, 1,
                                  tzinfo=timezone.utc)
                while cursor < end_dt:
                    params = {"granularity": "M1", "price": "BA",
                              "count": 5000,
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
                            time.sleep(min(60.0, (2 ** attempt) * 2.0))
                    if not candles:
                        break
                    last = None
                    for c in candles:
                        ts = parse_ts(c["time"])
                        if ts >= end_dt or not c.get("complete", True):
                            continue
                        spread = (float(c["ask"]["c"])
                                  - float(c["bid"]["c"])) / pip
                        if spread >= 0:
                            spreads[gen2.session_bucket(ts)].append(spread)
                        last = ts
                    if last is None:
                        break
                    nxt = last + timedelta(minutes=1)
                    if nxt <= cursor:
                        break
                    cursor = nxt
                    if sleep_s:
                        time.sleep(sleep_s)
        assumed = sc.assumed_schedule(pair)
        table, detail = {}, {}
        for s in sc.SESSIONS:
            vals = sorted(spreads[s])
            median = statistics.median(vals) if vals else None
            rec = max(assumed[s], median) if median is not None \
                else assumed[s]
            table[s] = round(rec, 4)
            detail[s] = {"count": len(vals),
                         "median_pips": round(median, 4)
                         if median is not None else None,
                         "assumed_pips": assumed[s],
                         "recommended_pips": table[s],
                         "raised": median is not None
                         and median > assumed[s]}
        out[pair] = {"schedule": table, "detail": detail}
        print(f"{pair} calibrated: {table}")
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--artefacts", default="artefacts/shadow_v1")
    p.add_argument("--data-dir", default=".")
    p.add_argument("--calibration",
                   default="stagea_spread_calibration.json")
    p.add_argument("--reuse-calibration", action="store_true",
                   help="use existing calibration json (already frozen)")
    p.add_argument("--out", default="stagea_report.json")
    p.add_argument("--placebo-reps", type=int, default=9999)
    args = p.parse_args(argv)

    arte = Path(args.artefacts)
    config = verify_artefacts(arte)
    threshold = config["threshold"]
    print(f"artefacts verified; threshold t*={threshold:.6f}")

    calib_path = Path(args.calibration)
    if args.reuse_calibration and calib_path.exists():
        calibration = json.loads(calib_path.read_text())
        print(f"reusing frozen calibration {calib_path}")
    else:
        calibration = calibrate(list(sc.NEW_PAIRS))
        sc.write_json(calib_path, calibration)
        print(f"calibration written to {calib_path} (before labelling)")

    model = load_model(arte, config)
    events, pair_meta = [], {}
    for pair in sc.NEW_PAIRS:
        csv_path = Path(args.data_dir) / f"{pair}_M1_2010_to_2024.csv"
        if not csv_path.exists():
            raise SystemExit(f"missing {csv_path}; run download_pairs.py")
        ev, meta = sc.load_events(
            csv_path, pair,
            spread_table=calibration[pair]["schedule"])
        pair_meta[pair] = meta
        events.extend(ev)
        print(f"{pair}: {len(ev)} labelled events")
    events.sort(key=lambda e: e.signal_time)
    scores = sc.score(model, events)
    result = sc.endpoint(events, scores, threshold)
    placebo = sc.placebo_pvalue(events, scores, threshold,
                                reps=args.placebo_reps)
    per_pair = {}
    for pair in sc.NEW_PAIRS:
        idx = [i for i, e in enumerate(events) if e.pair == pair]
        per_pair[pair] = sc.endpoint([events[i] for i in idx],
                                     [scores[i] for i in idx], threshold)
    passed = bool(result["endpoint_2x_per_eligible"] > 0
                  and result["taken"] >= 200 and placebo["above_p95"])
    report = {
        "study": "shadow Stage A one-shot, frozen 2026-12-24",
        "threshold": threshold,
        "pairs": pair_meta, "per_pair_endpoint": per_pair,
        "result": result, "placebo": placebo,
        "pass_rule": "endpoint>0 at 2x AND taken>=200 AND above p95",
        "verdict": "STAGE A PASS" if passed else "STAGE A FAIL — HARD KILL",
        "hard_kill_note": "Fail = permanent stop both generators, no "
                          "rescue variants/subsets/tweaks. Pass authorizes "
                          "only fresh replication; no capital.",
        "note": "Research labels on mid prices, calibrated spreads. "
                "Not investment advice.",
    }
    sc.write_json(args.out, report)
    print(f"eligible={result['eligible']} taken={result['taken']} "
          f"endpoint2x={result['endpoint_2x_per_eligible']} "
          f"placebo p95={placebo['placebo_p95']} p={placebo['p_value']}")
    print(report["verdict"])
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
