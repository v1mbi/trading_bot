#!/usr/bin/env python3
"""One-shot scorer: index overnight-gap fade. Run ONCE, after blind audit.

Refuses to run unless index_audit.json exists, pass=true, and its
preregistration hash matches current INDEX_GAPFADE_PREREGISTRATION.md. Refuses to
overwrite an existing gapfade_report.json (one-shot).
Gate: taken>=800 AND mean net R>0 at 2x costs incl financing AND
sign-flip placebo p<0.05. Fail = hard kill, no subsets/retuning.
  python gapfade.py
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gapfade_common as gc  # noqa: E402


def load_audit(path, prereg):
    if not Path(path).exists():
        raise SystemExit(f"REFUSING: {path} missing. Run audit_indices.py "
                         "first (blind audit before scorer).")
    audit = json.loads(Path(path).read_text())
    if not audit.get("pass"):
        raise SystemExit("REFUSING: blind audit did not pass. Study "
                         "aborted per preregistration; no outcomes.")
    if audit.get("preregistration_sha256") != gc.prereg_hash(prereg):
        raise SystemExit("REFUSING: preregistration hash mismatch - "
                         "protocol changed after audit. Study void.")
    return audit


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", default=".")
    p.add_argument("--audit", default="index_audit.json")
    p.add_argument("--prereg", default="INDEX_GAPFADE_PREREGISTRATION.md")
    p.add_argument("--out", default="gapfade_report.json")
    args = p.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"REFUSING: {args.out} exists - one-shot already "
                         "run. No re-runs.")
    audit = load_audit(args.audit, args.prereg)
    per_index, all_2x, all_1x, outcomes = {}, [], [], Counter()
    for inst, entry in audit["indices"].items():
        if not entry.get("pass"):
            per_index[inst] = {"skipped": entry.get("reasons",
                                                     entry.get("reason"))}
            continue
        bars = gc.load_m1(Path(args.data_dir) /
                          f"{inst}_M1_2010_to_2024.csv")
        events = gc.find_events(inst, bars)
        settled = [s for e in events
                   if (s := gc.settle(e, bars, entry["spread_points"]))]
        r1 = [s["net_r_1x"] for s in settled]
        r2 = [s["net_r_2x"] for s in settled]
        outcomes.update(s["outcome"] for s in settled)
        all_1x += r1
        all_2x += r2
        per_index[inst] = {
            "events": len(events), "taken": len(settled),
            "mean_net_r_1x": gc.mean(r1), "mean_net_r_2x": gc.mean(r2),
            "win_rate_target": (sum(s["outcome"] == "target"
                                    for s in settled) / len(settled)
                                if settled else None),
        }
        print(f"{inst}: taken={len(settled)} "
              f"mean1x={gc.mean(r1):+.4f} mean2x={gc.mean(r2):+.4f}")
    taken = len(all_2x)
    p_value = gc.sign_flip_placebo(all_2x)
    passed = (taken >= gc.MIN_TAKEN and gc.mean(all_2x) > 0
              and p_value < 0.05)
    report = {
        "study": "index overnight-gap fade, one-shot, frozen 2026-12-25",
        "preregistration_sha256": audit["preregistration_sha256"],
        "per_index": per_index,
        "taken": taken,
        "outcome_mix": dict(outcomes),
        "win_rate_target": (outcomes["target"] / taken if taken else None),
        "mean_net_r_1x": gc.mean(all_1x),
        "mean_net_r_2x": gc.mean(all_2x),
        "placebo_sign_flip_p": p_value,
        "gate": {"taken_at_least_800": taken >= gc.MIN_TAKEN,
                 "mean_2x_positive": gc.mean(all_2x) > 0,
                 "placebo_p_below_0.05": p_value < 0.05},
        "verdict": "PASS" if passed else "FAIL - HARD KILL",
        "note": "Mid-price research labels, calibrated/assumed spreads, "
                "8% financing debit. Pass authorizes only fresh "
                "replication; no capital. Not investment advice.",
    }
    Path(args.out).write_text(json.dumps(report, indent=1))
    print(f"taken={taken} mean1x={gc.mean(all_1x):+.4f} "
          f"mean2x={gc.mean(all_2x):+.4f} placebo_p={p_value:.4f}")
    print(report["verdict"], "->", args.out)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
