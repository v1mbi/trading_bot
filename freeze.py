#!/usr/bin/env python3
"""Stage 0 freeze: pair-blind LightGBM on original 3 pairs 2010-2024,
OOF threshold at 20.1% coverage, artefacts/shadow_v1/{model,config,manifest}.
Run BEFORE downloading Stage A pairs. Requires gen2.py in same dir.
  python freeze.py AUD_USD_M1_2010_to_present.csv EUR_USD_M1_2010_to_present.csv GBP_USD_M1_2010_to_present.csv
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shadow_common as sc  # noqa: E402


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csvs", nargs=3, help="original 3 pair CSVs (AUD EUR GBP)")
    p.add_argument("--out-dir", default="artefacts/shadow_v1")
    p.add_argument("--prereg", default="PREREGISTRATION.md")
    args = p.parse_args(argv)

    events = []
    for csv_path, pair in zip(args.csvs, sc.ORIGINAL_PAIRS):
        ev, meta = sc.load_events(csv_path, pair)
        print(f"{pair}: {meta['m1_bars']} M1 bars, {len(ev)} labelled events")
        events.extend(ev)
    events.sort(key=lambda e: e.signal_time)

    scored = sc.oof_scores(events)
    oof = [s for _e, s in scored]
    threshold, k = sc.coverage_threshold(oof)
    oof_ep = sc.endpoint([e for e, _s in scored], oof, threshold)
    print(f"OOF n={len(oof)} taken={k} threshold t*={threshold:.6f} "
          f"endpoint2x={oof_ep['endpoint_2x_per_eligible']}")

    model, model_name = sc.fit(events), None
    model, model_name = model, type(model).__name__
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    # Save model: LightGBM text if available, else pickle.
    booster = getattr(model, "booster_", None)
    if booster is not None:
        model_file = out / "model.txt"
        booster.save_model(str(model_file))
        model_kind = "lightgbm_text"
        classes = [int(c) for c in model.classes_]
    else:
        model_file = out / "model.pkl"
        model_file.write_bytes(pickle.dumps(model))
        model_kind = "pickle"
        classes = [int(c) for c in model.classes_]

    prereg = Path(args.prereg)
    config = {
        "study": "shadow stage0+stageA, frozen 2026-12-24",
        "generator": "gen2 L5 volatility-compression breakout",
        "gen_config": sc.l5_config().to_jsonable(),
        "features_pair_blind": list(sc.FEATURE_NAMES_PAIR_BLIND),
        "classes": classes,
        "model_kind": model_kind,
        "model_file": model_file.name,
        "threshold": threshold,
        "coverage_target": sc.COVERAGE,
        "oof_n": len(oof), "oof_taken": k,
        "oof_endpoint_2x_per_eligible":
            oof_ep["endpoint_2x_per_eligible"],
        "train_events": len(events),
        "train_pairs": list(sc.ORIGINAL_PAIRS),
        "new_pairs": list(sc.NEW_PAIRS),
        "seed": sc.SEED,
        "preregistration_sha256": (sc.sha256_file(prereg)
                                   if prereg.exists() else None),
    }
    sc.write_json(out / "config.json", config)
    manifest_lines = []
    for f in sorted(out.iterdir()):
        if f.name != "manifest.sha256":
            manifest_lines.append(f"{sc.sha256_file(f)}  {f.name}")
    if prereg.exists():
        manifest_lines.append(
            f"{sc.sha256_file(prereg)}  {prereg.name} (repo root)")
    (out / "manifest.sha256").write_text("\n".join(manifest_lines) + "\n")
    print(f"froze {model_file} + config.json + manifest.sha256 in {out}")
    print("Commit artefacts/ + PREREGISTRATION.md and tag BEFORE downloading "
          "Stage A pairs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
