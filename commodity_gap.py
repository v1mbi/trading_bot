#!/usr/bin/env python3
"""One-shot scorer: commodity weekend-gap continuation.

Run ONCE, after the blind audit. Refuses to run unless
commodity_audit.json exists, pass=true, and its preregistration hash
matches the current COMMODITY_GAP_PREREGISTRATION.md. Refuses to
overwrite an existing commodity_gap_report.json (one-shot).
Gate: taken>=800 AND mean net R>0 at 2x spread costs AND weekend-
block sign-flip placebo p<0.05. Fail = hard kill, no subsets,
no retuning, no sign-flip rescue.
  python commodity_gap.py
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import commodity_common as cc  # noqa: E402


def load_audit(path, prereg):
    if not Path(path).exists():
        raise SystemExit(f"REFUSING: {path} missing. Run "
                         "audit_commodities.py first (blind audit "
                         "before scorer).")
    audit = json.loads(Path(path).read_text())
    if not audit.get("pass"):
        raise SystemExit("REFUSING: blind audit did not pass. Study "
                         "aborted per preregistration; no outcomes.")
    if audit.get("preregistration_sha256") != cc.prereg_hash(prereg):
        raise SystemExit("REFUSING: preregistration hash mismatch - "
                         "protocol changed after audit. Study void.")
    return audit


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", default=".")
    p.add_argument("--audit", default="commodity_audit.json")
    p.add_argument("--prereg", default="COMMODITY_GAP_PREREGISTRATION.md")
    p.add_argument("--out", default="commodity_gap_report.json")
    args = p.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"REFUSING: {args.out} exists - one-shot "
                         "already run. No re-runs.")
    audit = load_audit(args.audit, args.prereg)
    per_commodity = {}
    clustered_2x = []   # (weekend friday, net_r_2x) for block placebo
    all_1x, outcomes = [], Counter()
    for inst, entry in audit["commodities"].items():
        if not entry.get("pass"):
            per_commodity[inst] = {"skipped": entry.get(
                "reasons", entry.get("reason"))}
            continue
        bars = cc.load_m1(Path(args.data_dir) /
                          f"{inst}_M1_2010_to_2024.csv")
        events = cc.find_events(inst, bars)
        settled = []
        for e in events:
            s = cc.settle(e, bars, entry["spread"])
            if s:
                settled.append((e, s))
        r1 = [s["net_r_1x"] for _e, s in settled]
        r2 = [s["net_r_2x"] for _e, s in settled]
        outcomes.update(s["outcome"] for _e, s in settled)
        all_1x += r1
        clustered_2x += [(e.weekend, s["net_r_2x"]) for e, s in settled]
        per_commodity[inst] = {
            "events": len(events), "taken": len(settled),
            "mean_net_r_1x": cc.mean(r1), "mean_net_r_2x": cc.mean(r2),
            "win_rate_target": (
                sum(s["outcome"] == "target" for _e, s in settled)
                / len(settled) if settled else None),
        }
        print(f"{inst}: taken={len(settled)} "
              f"mean1x={cc.mean(r1):+.4f} mean2x={cc.mean(r2):+.4f}")
    taken = len(clustered_2x)
    all_2x = [v for _w, v in clustered_2x]
    p_value = cc.block_sign_flip_placebo(clustered_2x)
    passed = (taken >= cc.MIN_TAKEN and cc.mean(all_2x) > 0
              and p_value < 0.05)
    report = {
        "study": "commodity weekend-gap continuation, one-shot, "
                 "frozen 2026-12-27",
        "preregistration_sha256": audit["preregistration_sha256"],
        "per_commodity": per_commodity,
        "taken": taken,
        "weekend_clusters": len({w for w, _v in clustered_2x}),
        "outcome_mix": dict(outcomes),
        "win_rate_target": (outcomes["target"] / taken if taken else None),
        "mean_net_r_1x": cc.mean(all_1x),
        "mean_net_r_2x": cc.mean(all_2x),
        "placebo_block_sign_flip_p": p_value,
        "gate": {"taken_at_least_800": taken >= cc.MIN_TAKEN,
                 "mean_2x_positive": cc.mean(all_2x) > 0,
                 "placebo_p_below_0.05": p_value < 0.05},
        "verdict": "PASS" if passed else "FAIL - HARD KILL",
        "note": "Mid-price research labels, Sunday-evening calibrated/"
                "assumed spreads, flat before Monday rollover so no "
                "financing. Pass authorizes only fresh replication; "
                "no capital. Not investment advice.",
    }
    Path(args.out).write_text(json.dumps(report, indent=1))
    print(f"taken={taken} mean1x={cc.mean(all_1x):+.4f} "
          f"mean2x={cc.mean(all_2x):+.4f} placebo_p={p_value:.4f}")
    print(report["verdict"], "->", args.out)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
