"""Shared machinery for shadow Stage 0 (freeze) + Stage A (one-shot test).

Imports gen2.py from the same directory (iyeni's repo root / run package).
Gen2 L5 config frozen; pair-blind features (pair one-hots dropped).
Per-pair pip size handled by patching gen2.PIP during that pair's
event generation + labelling (sequential processing only).
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.cwd()))
import gen2  # noqa: E402

ORIGINAL_PAIRS = ("AUD_USD", "EUR_USD", "GBP_USD")
NEW_PAIRS = ("USD_JPY", "USD_CHF", "USD_CAD", "NZD_USD", "EUR_GBP",
             "EUR_JPY", "EUR_CHF", "GBP_JPY", "AUD_JPY", "NZD_JPY",
             "EUR_AUD", "GBP_AUD")
COVERAGE = 0.201
SEED = 42
SESSIONS = gen2.SESSIONS
SESSION_MULTIPLIERS = {"tokyo": 1.5, "london": 1.0, "new_york": 1.0,
                       "rollover": 4.0, "sunday_open_friday_close": 3.0}
ASSUMED_LIQUID_PIPS = {
    "USD_JPY": 1.4, "USD_CHF": 1.4, "USD_CAD": 1.4, "NZD_USD": 1.4,
    "EUR_GBP": 1.5, "EUR_CHF": 1.8, "EUR_AUD": 2.2, "GBP_AUD": 2.2,
    "EUR_JPY": 2.2, "GBP_JPY": 2.2, "AUD_JPY": 2.2, "NZD_JPY": 2.2,
}
FEATURE_NAMES_PAIR_BLIND = tuple(gen2.FEATURE_NAMES[3:])


def pip_size(pair: str) -> float:
    return 0.01 if pair.endswith("_JPY") else 0.0001


def l5_config():
    return dict(gen2.ladder_configs())["L5"]


def assumed_schedule(pair: str) -> dict:
    base = ASSUMED_LIQUID_PIPS[pair]
    return {s: round(base * SESSION_MULTIPLIERS[s], 4) for s in SESSIONS}


def pair_blind(features: list) -> list:
    """Drop the 3 pair one-hots (indices 0-2)."""
    return list(features[3:])


def load_events(csv_path, pair: str, spread_table: dict | None = None):
    """Generate L5 events + labels for one pair. spread_table injects a
    calibrated schedule for pairs gen2 doesn't know. Returns (events, meta).
    Events carry full 35 features; use pair_blind() before scoring."""
    if spread_table is not None:
        gen2.SPREAD_PIPS[pair] = spread_table
    old_pip = gen2.PIP
    gen2.PIP = pip_size(pair)
    try:
        m1 = gen2.load_m1_csv(csv_path)
        pd_ = gen2.prepare_pair(m1, pair, config=l5_config())
        events, meta = gen2.label_pair_events(pd_)
    finally:
        gen2.PIP = old_pip
    meta = dict(meta, pair=pair, m1_bars=len(m1),
                eligible_1h_bars=len(pd_.bars_1h))
    return events, meta


def make_model():
    model, name = gen2.make_model()
    if model is None:
        raise SystemExit("lightgbm/scikit-learn not installed. Run:\n"
                         "  pip install lightgbm scikit-learn")
    return model, name


def fit(events, model_factory=make_model):
    model, _ = model_factory()
    y = [gen2.CLASSES.index(e.outcome) for e in events]
    model.fit([pair_blind(e.features) for e in events], y)
    return model


def score(model, events) -> list[float]:
    if not events:
        return []
    raw = model.predict_proba([pair_blind(e.features) for e in events])
    classes = [gen2.CLASSES[int(c)] if not isinstance(c, str) else c
               for c in model.classes_]
    out = []
    for row, e in zip(raw, events):
        if isinstance(row, (int, float)) or getattr(row, "ndim", 1) == 0:
            # LightGBM Booster binary objective: scalar P(classes[1]).
            p1 = float(row)
            probs = {classes[0]: 1.0 - p1, classes[1]: p1}
        else:
            probs = {cls: float(row[j]) for j, cls in enumerate(classes)}
        out.append(gen2.expected_r(probs, e.cost_r_2x))
    return out


def oof_scores(events, model_factory=make_model):
    """9-fold purged expanding OOF: test 2016-2024, train deadline<start."""
    events = sorted(events, key=lambda e: e.signal_time)
    scored = []  # (event, score)
    for year in gen2.TEST_YEARS:
        start = datetime(year, 1, 1, tzinfo=timezone.utc)
        end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
        test = [e for e in events if start <= e.signal_time < end]
        train = [e for e in events
                 if e.signal_time < start and e.deadline < start]
        if not test or len(train) < 100:
            continue
        model = fit(train, model_factory)
        scored.extend(zip(test, score(model, test)))
    return scored


def coverage_threshold(scores: list[float], coverage: float = COVERAGE):
    """Lowest taken score when taking top ceil(coverage*N)."""
    if not scores:
        raise ValueError("no scores")
    ranked = sorted(scores, reverse=True)
    k = max(1, math.ceil(coverage * len(ranked)))
    return ranked[k - 1], k


def endpoint(events, scores, threshold) -> dict:
    taken = [e for e, s in zip(events, scores) if s >= threshold]
    total2 = sum(e.net_r_2x for e in taken)
    return {
        "eligible": len(events), "taken": len(taken),
        "coverage": round(len(taken) / len(events), 4) if events else 0.0,
        "mean_net_r_1x_taken": round(statistics.fmean(
            e.net_r_1x for e in taken), 4) if taken else None,
        "mean_net_r_2x_taken": round(statistics.fmean(
            e.net_r_2x for e in taken), 4) if taken else None,
        "endpoint_2x_per_eligible": round(total2 / len(events), 6)
        if events else 0.0,
        "rule_alone_endpoint_2x": round(
            sum(e.net_r_2x for e in events) / len(events), 6)
        if events else None,
    }


def placebo_pvalue(events, scores, threshold, reps: int = 9999,
                   seed: int = SEED) -> dict:
    """Permute scores within pair, preserving taken count per pair.
    Statistic: endpoint 2x per eligible. p=(1+#>=obs)/(reps+1)."""
    observed = endpoint(events, scores, threshold)[
        "endpoint_2x_per_eligible"]
    by_pair: dict[str, list[int]] = {}
    for i, e in enumerate(events):
        by_pair.setdefault(e.pair, []).append(i)
    taken_per_pair = {p: sum(1 for i in idx if scores[i] >= threshold)
                      for p, idx in by_pair.items()}
    rng = random.Random(seed)
    ge = 0
    placebo_endpoints = []
    n = len(events)
    for _ in range(reps):
        total = 0.0
        for pair, idx in by_pair.items():
            k = taken_per_pair[pair]
            if k:
                total += sum(events[i].net_r_2x
                             for i in rng.sample(idx, k))
        ep = total / n if n else 0.0
        placebo_endpoints.append(ep)
        if ep >= observed:
            ge += 1
    placebo_endpoints.sort()
    return {
        "reps": reps, "seed": seed,
        "observed_endpoint_2x": observed,
        "placebo_p95": round(placebo_endpoints[
            min(reps - 1, int(0.95 * reps))], 6),
        "placebo_median": round(placebo_endpoints[reps // 2], 6),
        "p_value": round((1 + ge) / (reps + 1), 6),
        "above_p95": observed > placebo_endpoints[
            min(reps - 1, int(0.95 * reps))],
    }


def sha256_file(path) -> str:
    h = hashlib.sha256()
    h.update(Path(path).read_bytes())
    return h.hexdigest()


def write_json(path, obj) -> None:
    Path(path).write_text(json.dumps(obj, indent=1) + "\n")
