#!/usr/bin/env python3
"""Gate Stage A on complete inputs. Exit 0 only if safe to run stagea.py.

Why: stagea.py only checks each CSV exists, so on 2026-12-24 it started
calibrating on a partial download after an OANDA rate limit. This verifier
checks the real completeness contract before the one-shot test:

  - download_checkpoint.json holds all 12 pairs x 180 months
    (2010-01 .. 2024-12) = 2160 tags
  - every <PAIR>_M1_2010_to_2024.csv exists, is non-trivial, starts in
    2010-01 and ends in 2024-12
  - no stagea_report.json already present (one-shot: a second run needs
    an explicit decision, not an accidental re-run)

Usage (in the repo root, beside the CSVs):
  python verify_stagea_inputs.py && python stagea.py

Stdlib only. Reads first/last lines, never loads a whole CSV.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

PAIRS = ("USD_JPY", "USD_CHF", "USD_CAD", "NZD_USD", "EUR_GBP", "EUR_JPY",
         "EUR_CHF", "GBP_JPY", "AUD_JPY", "NZD_JPY", "EUR_AUD", "GBP_AUD")
MONTHS = [f"{y}-{m:02d}-01" for y in range(2010, 2025) for m in range(1, 13)]
MIN_BYTES = 10_000_000  # 15y of M1 is far larger; catches stubs/truncation


def first_last_data_lines(path: Path):
    with path.open("rb") as fh:
        header = fh.readline().decode(errors="replace").strip()
        first = fh.readline().decode(errors="replace").strip()
        fh.seek(0, 2)
        size = fh.tell()
        fh.seek(max(0, size - 4096))
        tail = fh.read().decode(errors="replace").strip().splitlines()
    return header, first, (tail[-1] if tail else ""), size


def main(root: Path = Path(".")) -> int:
    problems = []

    ckpt = root / "download_checkpoint.json"
    if not ckpt.exists():
        problems.append("download_checkpoint.json missing — download never ran here")
        done = set()
    else:
        done = set(json.loads(ckpt.read_text()))
    expected = {f"{p}:{m}" for p in PAIRS for m in MONTHS}
    missing = expected - done
    if missing:
        by_pair = {p: sum(1 for t in missing if t.startswith(p + ":"))
                   for p in PAIRS}
        detail = ", ".join(f"{p} {n}mo" for p, n in by_pair.items() if n)
        problems.append(
            f"checkpoint {len(done & expected)}/{len(expected)} months; "
            f"missing: {detail}")
    else:
        print(f"checkpoint: {len(expected)}/{len(expected)} months OK")

    for pair in PAIRS:
        csv = root / f"{pair}_M1_2010_to_2024.csv"
        if not csv.exists():
            problems.append(f"{csv.name} missing")
            continue
        header, first, last, size = first_last_data_lines(csv)
        if header != "time,open,high,low,close,volume":
            problems.append(f"{csv.name}: unexpected header {header!r}")
        if size < MIN_BYTES:
            problems.append(f"{csv.name}: only {size/1e6:.1f}MB — truncated?")
        if not first.startswith("2010-01"):
            problems.append(f"{csv.name}: first bar {first[:25]!r}, want 2010-01")
        if not last.startswith("2024-12"):
            problems.append(f"{csv.name}: last bar {last[:25]!r}, want 2024-12")
        if not any(csv.name in p for p in problems):
            print(f"{csv.name}: {size/1e6:.0f}MB, {first[:10]} .. {last[:10]} OK")

    if (root / "stagea_report.json").exists():
        problems.append(
            "stagea_report.json already exists — Stage A is one-shot; "
            "do not re-run without an explicit decision")

    if problems:
        print("\nNOT SAFE TO RUN stagea.py:")
        for p in problems:
            print(f"  - {p}")
        print("\nResume the download first:  python download_pairs.py")
        return 1
    print("\nAll 12 pairs complete through 2024-12. Safe: python stagea.py")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")))
