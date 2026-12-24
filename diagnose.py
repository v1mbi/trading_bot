#!/usr/bin/env python3
"""Outcome-blind pullback diagnostic: which frozen-rule condition binds?

Context: the EUR/USD vertical slice (slice.py) produced 100,158 eligible
1H bars, 58,559 trend-pass bars, 2 pullback-pass bars and 1 event in
16 years. Gate 0B needs >=360 pooled clusters. Before redesigning the
rule, find which condition is the binding constraint.

This script is OUTCOME-BLIND by construction:
  * It computes NO labels, NO returns, NO barrier outcomes, NO P&L.
  * It only counts setups armed and trigger events per rule variant.
  * The report is checked against a key whitelist before writing; any
    outcome-flavoured key raises instead of being written.
Counts only, so loosening a condition here costs no research trial:
no outcome has been looked at.

Method: baseline = frozen section-7A rule exactly as in slice.py
(4H+daily EMA50 trend agreement; pullback low within 0.25xATR of 1H
EMA200, close >= EMA200-0.5xATR, RSI dip <45 within 6 bars [shorts
mirrored >55], depth from prior-24-bar swing within 0.5-2.0xATR;
trigger bullish/bearish close beyond prior bar extreme within 6 bars;
4-bar cooldown). Each variant loosens ONE condition; a few combined
v2 candidates follow. Also reports the baseline attrition funnel:
trend -> touch -> +RSI -> +depth -> armed -> triggered.

Standalone, stdlib only, single file (for iyeni's Mac). Loading,
resampling, indicators and trend logic are copied from slice.py so the
baseline reproduces it exactly.

Usage:
  python3 diagnose.py EUR_USD_M1_2010_to_present.csv
  python3 diagnose.py GBP_USD_M1_2010_to_present.csv --pair GBP_USD --out diag_gbp.json

Research tooling, not investment advice.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
MIN_COVERAGE = 0.8
FRESH_FINAL_MINUTES = 5
COOLDOWN_BARS = 4


# --------------------------------------------------------------------------
# Data structures / loading / resampling / indicators
# (copied from slice.py so the baseline reproduces it exactly)
# --------------------------------------------------------------------------

@dataclass
class Bar:
    start: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0
    minutes: int = 1
    expected_minutes: int = 1
    last_minute: datetime | None = None

    @property
    def end(self) -> datetime:
        return self.start + timedelta(minutes=self.expected_minutes)

    @property
    def coverage(self) -> float:
        return self.minutes / self.expected_minutes if self.expected_minutes else 0.0


def parse_time(text: str) -> datetime:
    cleaned = text.strip()
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    if "." in cleaned:
        head, tail = cleaned.split(".", 1)
        frac, rest = "", ""
        for i, ch in enumerate(tail):
            if ch.isdigit():
                frac += ch
            else:
                rest = tail[i:]
                break
        cleaned = head + "." + frac[:6].ljust(6, "0") + rest
    dt = datetime.fromisoformat(cleaned)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def load_m1_csv(path: str | Path) -> list[Bar]:
    bars: list[Bar] = []
    with open(path, newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"time", "open", "high", "low", "close"}
        if reader.fieldnames is None or not required.issubset(
                {name.strip().lower() for name in reader.fieldnames}):
            raise ValueError(
                f"expected header time,open,high,low,close,volume; "
                f"got {reader.fieldnames}")
        for row in reader:
            row = {k.strip().lower(): v for k, v in row.items()}
            ts = parse_time(row["time"])
            bars.append(Bar(
                start=ts,
                open=float(row["open"]), high=float(row["high"]),
                low=float(row["low"]), close=float(row["close"]),
                volume=float(row.get("volume") or 0),
                minutes=1, expected_minutes=1, last_minute=ts,
            ))
    bars.sort(key=lambda b: b.start)
    deduped: list[Bar] = []
    seen: set[datetime] = set()
    for bar in bars:
        if bar.start not in seen:
            seen.add(bar.start)
            deduped.append(bar)
    return deduped


def _anchor_start_utc(ts: datetime) -> datetime:
    ny = ts.astimezone(NY)
    anchor_date = ny.date() if ny.hour >= 17 else ny.date() - timedelta(days=1)
    anchor_ny = datetime(anchor_date.year, anchor_date.month, anchor_date.day,
                         17, 0, tzinfo=NY)
    return anchor_ny.astimezone(timezone.utc)


def bucket_start(ts: datetime, hours: int) -> datetime:
    if hours == 1:
        return ts.replace(minute=0, second=0, microsecond=0)
    anchor = _anchor_start_utc(ts)
    elapsed = (ts - anchor).total_seconds()
    steps = int(elapsed // (hours * 3600))
    return anchor + timedelta(hours=hours * steps)


def resample(m1: list[Bar], hours: int) -> list[Bar]:
    buckets: dict[datetime, Bar] = {}
    order: list[datetime] = []
    for bar in m1:
        start = bucket_start(bar.start, hours)
        agg = buckets.get(start)
        if agg is None:
            agg = Bar(start=start, open=bar.open, high=bar.high, low=bar.low,
                      close=bar.close, volume=bar.volume, minutes=1,
                      expected_minutes=hours * 60, last_minute=bar.start)
            buckets[start] = agg
            order.append(start)
        else:
            agg.high = max(agg.high, bar.high)
            agg.low = min(agg.low, bar.low)
            agg.close = bar.close
            agg.volume += bar.volume
            agg.minutes += 1
            agg.last_minute = bar.start
    return [buckets[start] for start in sorted(order)]


def is_eligible_1h(bar: Bar, min_coverage: float = MIN_COVERAGE) -> bool:
    if bar.coverage < min_coverage or bar.last_minute is None:
        return False
    fresh_from = bar.end - timedelta(minutes=FRESH_FINAL_MINUTES)
    return bar.last_minute >= fresh_from


def ema_series(values: list[float], period: int) -> list[float | None]:
    out: list[float | None] = [None] * len(values)
    if len(values) < period:
        return out
    k = 2.0 / (period + 1)
    current = statistics.fmean(values[:period])
    out[period - 1] = current
    for i in range(period, len(values)):
        current = values[i] * k + current * (1.0 - k)
        out[i] = current
    return out


def atr_series(bars: list[Bar], period: int = 14) -> list[float | None]:
    out: list[float | None] = [None] * len(bars)
    if len(bars) <= period:
        return out
    true_ranges = []
    for i in range(1, len(bars)):
        prev_close = bars[i - 1].close
        true_ranges.append(max(
            bars[i].high - bars[i].low,
            abs(bars[i].high - prev_close),
            abs(bars[i].low - prev_close),
        ))
    current = statistics.fmean(true_ranges[:period])
    out[period] = current
    for i in range(period, len(true_ranges)):
        current = (current * (period - 1) + true_ranges[i]) / period
        out[i + 1] = current
    return out


def rsi_series(bars: list[Bar], period: int = 14) -> list[float | None]:
    out: list[float | None] = [None] * len(bars)
    if len(bars) <= period:
        return out
    gains, losses = [], []
    for i in range(1, len(bars)):
        change = bars[i].close - bars[i - 1].close
        gains.append(max(change, 0.0))
        losses.append(max(-change, 0.0))
    avg_gain = statistics.fmean(gains[:period])
    avg_loss = statistics.fmean(losses[:period])

    def rsi_value(g: float, l: float) -> float:
        if l == 0:
            return 100.0 if g > 0 else 50.0
        return 100.0 - 100.0 / (1.0 + g / l)

    out[period] = rsi_value(avg_gain, avg_loss)
    for i in range(period, len(gains)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
        out[i + 1] = rsi_value(avg_gain, avg_loss)
    return out


@dataclass
class TrendSeries:
    bars: list[Bar]
    ema50: list[float | None]

    def direction_at(self, when: datetime) -> int:
        idx = None
        lo, hi = 0, len(self.bars)
        while lo < hi:
            mid = (lo + hi) // 2
            if self.bars[mid].end <= when:
                idx = mid
                lo = mid + 1
            else:
                hi = mid
        if idx is None or idx < 6:
            return 0
        ema_now, ema_then = self.ema50[idx], self.ema50[idx - 6]
        if ema_now is None or ema_then is None:
            return 0
        close = self.bars[idx].close
        if close > ema_now and ema_now > ema_then:
            return 1
        if close < ema_now and ema_now < ema_then:
            return -1
        return 0


def make_trend(bars: list[Bar], min_minutes: int) -> TrendSeries:
    usable = [b for b in bars if b.minutes >= min_minutes]
    return TrendSeries(bars=usable,
                       ema50=ema_series([b.close for b in usable], 50))


# --------------------------------------------------------------------------
# Parameterised rule (baseline = frozen section 7A, as in slice.py)
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class Params:
    band_atr: float = 0.25            # EMA200 touch band, xATR
    depth_floor_atr: float = 0.5      # min pullback depth, xATR
    depth_cap_atr: float | None = 2.0  # max pullback depth, xATR (None = no cap)
    rsi_thresh: float | None = 45.0   # long: RSI dip < this; short: > 100-this
    swing_window: int = 24            # bars for swing anchor
    use_4h_trend: bool = True
    use_daily_trend: bool = True
    trigger_window: int = 6           # bars to trigger after arming


BASELINE = Params()


@dataclass
class Prepared:
    """Per-bar features shared by every variant (computed once)."""
    bars: list[Bar]
    ema200: list[float | None]
    atr: list[float | None]
    rsi_min6: list[float | None]      # min RSI over last 6 bars incl. current
    rsi_max6: list[float | None]
    dir_4h: list[int]
    dir_daily: list[int]
    # depth[window][side][i]: pullback depth in price units
    depth: dict[int, dict[int, list[float]]]
    ready: list[bool]
    span_years: float


def prepare(bars_1h: list[Bar], trend_4h: TrendSeries,
            trend_daily: TrendSeries,
            swing_windows: tuple[int, ...] = (12, 24, 48)) -> Prepared:
    closes = [b.close for b in bars_1h]
    ema200 = ema_series(closes, 200)
    atr = atr_series(bars_1h, 14)
    rsi = rsi_series(bars_1h, 14)
    n = len(bars_1h)
    rsi_min6: list[float | None] = [None] * n
    rsi_max6: list[float | None] = [None] * n
    pullback_low6 = [0.0] * n
    pullback_high6 = [0.0] * n
    for i in range(n):
        window_rsi = [r for r in rsi[max(0, i - 5):i + 1] if r is not None]
        if window_rsi:
            rsi_min6[i] = min(window_rsi)
            rsi_max6[i] = max(window_rsi)
        recent = bars_1h[max(0, i - 5):i + 1]
        pullback_low6[i] = min(b.low for b in recent)
        pullback_high6[i] = max(b.high for b in recent)
    depth: dict[int, dict[int, list[float]]] = {}
    for w in swing_windows:
        long_depth = [0.0] * n
        short_depth = [0.0] * n
        for i in range(n):
            if i >= 1:
                prior = bars_1h[max(0, i - w):i]
                long_depth[i] = max(b.high for b in prior) - pullback_low6[i]
                short_depth[i] = pullback_high6[i] - min(b.low for b in prior)
        depth[w] = {1: long_depth, -1: short_depth}
    ready = [ema200[i] is not None and atr[i] is not None
             and rsi[i] is not None and i >= 24 for i in range(n)]
    span_years = 0.0
    if n >= 2:
        span_years = (bars_1h[-1].end - bars_1h[0].start).total_seconds() \
            / (365.25 * 24 * 3600)
    return Prepared(
        bars=bars_1h, ema200=ema200, atr=atr,
        rsi_min6=rsi_min6, rsi_max6=rsi_max6,
        dir_4h=[trend_4h.direction_at(b.end) for b in bars_1h],
        dir_daily=[trend_daily.direction_at(b.end) for b in bars_1h],
        depth=depth, ready=ready, span_years=span_years,
    )


@dataclass
class Counts:
    armed: int = 0
    expired_or_invalidated: int = 0
    events: int = 0
    events_long: int = 0
    events_short: int = 0
    events_by_year: dict = field(default_factory=dict)


def _trend_side(prep: Prepared, i: int, params: Params) -> int | None:
    """Trend side for bar i. None = no trend filter (both dropped, so
    either side may arm); 0 = filter present but not satisfied."""
    if params.use_4h_trend and params.use_daily_trend:
        return prep.dir_4h[i] if prep.dir_4h[i] == prep.dir_daily[i] else 0
    if params.use_4h_trend:
        return prep.dir_4h[i]
    if params.use_daily_trend:
        return prep.dir_daily[i]
    return None


def _touch_ok(prep: Prepared, i: int, side: int, params: Params) -> bool:
    bar, ema, atr = prep.bars[i], prep.ema200[i], prep.atr[i]
    if side == 1:
        return (bar.low <= ema + params.band_atr * atr
                and bar.close >= ema - 0.5 * atr)
    return (bar.high >= ema - params.band_atr * atr
            and bar.close <= ema + 0.5 * atr)


def _rsi_ok(prep: Prepared, i: int, side: int, params: Params) -> bool:
    if params.rsi_thresh is None:
        return True
    if side == 1:
        return prep.rsi_min6[i] is not None \
            and prep.rsi_min6[i] < params.rsi_thresh
    return prep.rsi_max6[i] is not None \
        and prep.rsi_max6[i] > 100.0 - params.rsi_thresh


def _depth_ok(prep: Prepared, i: int, side: int, params: Params) -> bool:
    atr = prep.atr[i]
    depth = prep.depth[params.swing_window][side][i]
    if depth < params.depth_floor_atr * atr:
        return False
    if params.depth_cap_atr is not None and depth > params.depth_cap_atr * atr:
        return False
    return True


def run_variant(prep: Prepared, params: Params) -> Counts:
    """Same state machine as slice.py generate_events, parameterised.
    With BASELINE params it reproduces slice.py exactly (tested)."""
    counts = Counts()
    armed: dict[int, dict] = {}
    cooldown_until = -1
    for i, bar in enumerate(prep.bars):
        if not prep.ready[i]:
            continue
        ema, atr = prep.ema200[i], prep.atr[i]
        trend_side = _trend_side(prep, i, params)

        for side in list(armed):
            setup = armed[side]
            invalid = (
                (trend_side is not None and trend_side != side)
                or (side == 1 and bar.close < ema - 0.5 * atr)
                or (side == -1 and bar.close > ema + 0.5 * atr)
                or i > setup["expires_index"]
            )
            if invalid:
                del armed[side]
                counts.expired_or_invalidated += 1

        triggered = False
        if i > cooldown_until:
            for side in list(armed):
                prior = prep.bars[i - 1]
                if side == 1:
                    hit = bar.close > bar.open and bar.close > prior.high
                else:
                    hit = bar.close < bar.open and bar.close < prior.low
                # slice.py also requires trend_side == side; with no trend
                # filter (None) that requirement is vacuous.
                if hit and (trend_side is None or trend_side == side):
                    counts.events += 1
                    if side == 1:
                        counts.events_long += 1
                    else:
                        counts.events_short += 1
                    year = str(bar.end.year)
                    counts.events_by_year[year] = \
                        counts.events_by_year.get(year, 0) + 1
                    del armed[side]
                    cooldown_until = i + COOLDOWN_BARS
                    triggered = True
                    break
        if triggered or trend_side == 0 or i <= cooldown_until:
            continue

        candidate_sides = [1, -1] if trend_side is None else [trend_side]
        for side in candidate_sides:
            if side in armed:
                continue
            if (_touch_ok(prep, i, side, params)
                    and _rsi_ok(prep, i, side, params)
                    and _depth_ok(prep, i, side, params)):
                counts.armed += 1
                armed[side] = {"setup_index": i,
                               "expires_index": i + params.trigger_window}
    return counts


def baseline_funnel(prep: Prepared) -> dict:
    """Cumulative-condition bar counts for the frozen rule (state-machine
    armed/triggered appended). Each stage is a subset of the previous."""
    funnel = {"indicator_ready_bars": 0, "trend_bars": 0, "touch_bars": 0,
              "touch_rsi_bars": 0, "touch_rsi_depth_bars": 0}
    for i in range(len(prep.bars)):
        if not prep.ready[i]:
            continue
        funnel["indicator_ready_bars"] += 1
        side = _trend_side(prep, i, BASELINE)
        if side in (0, None):
            continue
        funnel["trend_bars"] += 1
        if not _touch_ok(prep, i, side, BASELINE):
            continue
        funnel["touch_bars"] += 1
        if not _rsi_ok(prep, i, side, BASELINE):
            continue
        funnel["touch_rsi_bars"] += 1
        if not _depth_ok(prep, i, side, BASELINE):
            continue
        funnel["touch_rsi_depth_bars"] += 1
    counts = run_variant(prep, BASELINE)
    funnel["setups_armed"] = counts.armed
    funnel["setups_expired_or_invalidated"] = counts.expired_or_invalidated
    funnel["events_triggered"] = counts.events
    return funnel


# --------------------------------------------------------------------------
# Variants
# --------------------------------------------------------------------------

def variants() -> list[tuple[str, Params]]:
    b = BASELINE
    return [
        ("baseline_frozen", b),
        # EMA200 touch band
        ("band_0.5atr", replace(b, band_atr=0.5)),
        ("band_1.0atr", replace(b, band_atr=1.0)),
        ("band_1.5atr", replace(b, band_atr=1.5)),
        # Depth cap
        ("depth_cap_3atr", replace(b, depth_cap_atr=3.0)),
        ("depth_cap_4atr", replace(b, depth_cap_atr=4.0)),
        ("depth_cap_6atr", replace(b, depth_cap_atr=6.0)),
        ("depth_cap_none", replace(b, depth_cap_atr=None)),
        # Depth floor
        ("depth_floor_0", replace(b, depth_floor_atr=0.0)),
        # RSI threshold (shorts mirrored: >100-thresh)
        ("rsi_50", replace(b, rsi_thresh=50.0)),
        ("rsi_55", replace(b, rsi_thresh=55.0)),
        ("rsi_none", replace(b, rsi_thresh=None)),
        # Swing window
        ("swing_12", replace(b, swing_window=12)),
        ("swing_48", replace(b, swing_window=48)),
        # Trend agreement
        ("trend_drop_daily", replace(b, use_daily_trend=False)),
        ("trend_drop_4h", replace(b, use_4h_trend=False)),
        ("trend_drop_both", replace(b, use_4h_trend=False,
                                    use_daily_trend=False)),
        # Trigger window
        ("trigger_window_12", replace(b, trigger_window=12)),
        # Combined v2 candidates
        ("v2_band1.0_depthcap4", replace(b, band_atr=1.0,
                                         depth_cap_atr=4.0)),
        ("v2_band0.5_depthnone_rsi50", replace(b, band_atr=0.5,
                                               depth_cap_atr=None,
                                               rsi_thresh=50.0)),
        ("v2_band1.0_depthnone_rsi50", replace(b, band_atr=1.0,
                                               depth_cap_atr=None,
                                               rsi_thresh=50.0)),
        ("v2_band1.0_depthcap4_rsi50_swing48",
         replace(b, band_atr=1.0, depth_cap_atr=4.0, rsi_thresh=50.0,
                 swing_window=48)),
    ]


# --------------------------------------------------------------------------
# Report (counts only; whitelist-checked)
# --------------------------------------------------------------------------

ALLOWED_KEYS = {
    "pair", "data", "m1_bars", "first_bar_utc", "last_bar_utc",
    "eligible_1h_bars", "span_years", "outcome_blind", "note",
    "baseline_funnel", "indicator_ready_bars", "trend_bars", "touch_bars",
    "touch_rsi_bars", "touch_rsi_depth_bars", "setups_armed",
    "setups_expired_or_invalidated", "events_triggered",
    "variants", "name", "params", "band_atr", "depth_floor_atr",
    "depth_cap_atr", "rsi_thresh", "swing_window", "use_4h_trend",
    "use_daily_trend", "trigger_window", "armed", "events",
    "events_long", "events_short", "events_per_year", "events_by_year",
    "gate0b_reference",
}
FORBIDDEN_SUBSTRINGS = ("label", "return", "pnl", "profit", "net_r",
                        "target", "stop_outcome", "win_rate", "expectancy")


def assert_outcome_blind(obj, path: str = "report") -> None:
    """Raise if any dict key is outside the whitelist or smells like an
    outcome. Year keys in events_by_year (4-digit) are allowed."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            if not (key in ALLOWED_KEYS or (len(key) == 4 and key.isdigit())):
                raise AssertionError(f"non-whitelisted key {path}.{key}")
            lowered = key.lower()
            if any(s in lowered for s in FORBIDDEN_SUBSTRINGS):
                raise AssertionError(f"outcome-flavoured key {path}.{key}")
            assert_outcome_blind(value, f"{path}.{key}")
    elif isinstance(obj, list):
        for idx, value in enumerate(obj):
            assert_outcome_blind(value, f"{path}[{idx}]")


def build_report(m1: list[Bar], pair: str) -> dict:
    bars_1h = [b for b in resample(m1, 1) if is_eligible_1h(b)]
    trend_4h = make_trend(resample(m1, 4), min_minutes=120)
    trend_daily = make_trend(resample(m1, 24), min_minutes=300)
    prep = prepare(bars_1h, trend_4h, trend_daily)

    variant_rows = []
    for name, params in variants():
        counts = run_variant(prep, params)
        variant_rows.append({
            "name": name,
            "params": {
                "band_atr": params.band_atr,
                "depth_floor_atr": params.depth_floor_atr,
                "depth_cap_atr": params.depth_cap_atr,
                "rsi_thresh": params.rsi_thresh,
                "swing_window": params.swing_window,
                "use_4h_trend": params.use_4h_trend,
                "use_daily_trend": params.use_daily_trend,
                "trigger_window": params.trigger_window,
            },
            "armed": counts.armed,
            "events": counts.events,
            "events_long": counts.events_long,
            "events_short": counts.events_short,
            "events_per_year": round(
                counts.events / prep.span_years, 2) if prep.span_years else None,
            "events_by_year": dict(sorted(counts.events_by_year.items())),
        })

    report = {
        "pair": pair,
        "data": {
            "m1_bars": len(m1),
            "first_bar_utc": m1[0].start.isoformat() if m1 else None,
            "last_bar_utc": m1[-1].start.isoformat() if m1 else None,
            "eligible_1h_bars": len(bars_1h),
            "span_years": round(prep.span_years, 2),
        },
        "outcome_blind": True,
        "note": ("Counts only: no labels, returns or barrier outcomes were "
                 "computed. Baseline = frozen section-7A rule as in "
                 "slice.py. Each variant loosens one condition (combined "
                 "v2 candidates last). Gate 0B reference: >=360 pooled "
                 "clusters across pairs, 2010-2024."),
        "gate0b_reference": ">=360 pooled clusters (all pairs, 2010-2024)",
        "baseline_funnel": baseline_funnel(prep),
        "variants": variant_rows,
    }
    assert_outcome_blind(report)
    return report


def print_summary(report: dict) -> None:
    data = report["data"]
    print(f"{report['pair']}: {data['m1_bars']} M1 bars, "
          f"{data['eligible_1h_bars']} eligible 1H bars, "
          f"span {data['span_years']} years")
    funnel = report["baseline_funnel"]
    print("\nBaseline funnel (frozen rule):")
    for key in ("indicator_ready_bars", "trend_bars", "touch_bars",
                "touch_rsi_bars", "touch_rsi_depth_bars", "setups_armed",
                "events_triggered"):
        print(f"  {key:28s} {funnel[key]}")
    print(f"\n{'variant':38s} {'armed':>7s} {'events':>7s} "
          f"{'long':>6s} {'short':>6s} {'ev/yr':>7s}")
    for row in report["variants"]:
        print(f"{row['name']:38s} {row['armed']:7d} {row['events']:7d} "
              f"{row['events_long']:6d} {row['events_short']:6d} "
              f"{row['events_per_year']:7.2f}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv", help="M1 CSV path (time,open,high,low,close,volume)")
    parser.add_argument("--pair", default=None,
                        help="pair name for the report (default: from filename)")
    parser.add_argument("--out", default="diagnostic.json")
    args = parser.parse_args(argv)
    pair = args.pair or Path(args.csv).name.split("_M1_")[0]
    m1 = load_m1_csv(args.csv)
    if not m1:
        print("No bars loaded.", file=sys.stderr)
        return 1
    report = build_report(m1, pair)
    Path(args.out).write_text(json.dumps(report, indent=2))
    print_summary(report)
    print(f"\nWrote {args.out} (counts only, outcome-blind)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
