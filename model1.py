#!/usr/bin/env python3
"""Model 1 meta-model: pooled three-outcome LightGBM selective abstention.

v2 events 2010-2024 (sealed 2025 excluded), labels target/stop/timeout
(ambiguous counted as stop, conservative; timeout term in expected R = 0).
9 expanding walk-forward folds, test years 2016-2024. Per fold: model A
trained before a 12-month calibration slice (purged of overlapping 48h
windows) sets the expected-net-R threshold at the calibration-slice
quantile targeting 26% coverage (trial 3, coverage alone, no outcome
grid search);
model B refit on all pre-test data (purged) scores the test year.
Primary endpoint: pooled sum of taken net R at 2x costs / eligible test
opportunities. Alpha gate: endpoint > 0 and taken >= 200.
Placebo: shuffled training labels, same pipeline.
Research only, not investment advice.
Usage: pip install lightgbm scikit-learn
  python3 model1.py AUD_USD_M1_2010_to_present.csv EUR_USD_M1_2010_to_present.csv GBP_USD_M1_2010_to_present.csv
"""


from __future__ import annotations

import argparse
import bisect
import csv
import json
import random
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
    depth_cap_atr: float | None = None  # v2: cap removed  # max pullback depth, xATR (None = no cap)
    rsi_thresh: float | None = 45.0   # long: RSI dip < this; short: > 100-this
    swing_window: int = 24            # bars for swing anchor
    use_4h_trend: bool = True
    use_daily_trend: bool = True
    trigger_window: int = 6           # bars to trigger after arming


V2 = Params()  # depth_cap_atr=None, all else frozen 7A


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
            swing_windows: tuple[int, ...] = (24,)) -> Prepared:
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
    event_list: list = field(default_factory=list)  # (bar_index, side)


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
                    counts.event_list.append((i, side, setup["setup_index"]))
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




# --------------------------------------------------------------------------
# Calibrated session spread schedule (spread_calibration.json, raise-only)
# --------------------------------------------------------------------------

PIP = 0.0001
PERIOD_START = datetime(2010, 1, 1, tzinfo=timezone.utc)
PERIOD_END = datetime(2025, 1, 1, tzinfo=timezone.utc)  # exclusive, sealed after
TIMEOUT_TRADING_HOURS = 48
BOOTSTRAP_REPS = 2000
BOOTSTRAP_SEED = 42

# recommended_pips per pair x session bucket (2026-12-24 calibration,
# 2,146,254 BA candles, 2019-2024 sampled Jan/Apr/Jul/Oct, raise-only).
SPREAD_PIPS = {
    "AUD_USD": {"tokyo": 1.5, "london": 1.3, "new_york": 1.3,
                "rollover": 4.0, "sunday_open_friday_close": 3.0},
    "EUR_USD": {"tokyo": 1.5, "london": 1.4, "new_york": 1.4,
                "rollover": 3.5, "sunday_open_friday_close": 2.4},
    "GBP_USD": {"tokyo": 1.9, "london": 1.8, "new_york": 1.8,
                "rollover": 6.0, "sunday_open_friday_close": 3.6},
}


def session_bucket(ts: datetime) -> str:
    """Identical to calibrate_spreads.py: NY local time buckets.
    sunday_open_friday_close Sun>=17/Fri>=16 NY; rollover 17-18 NY;
    tokyo 19-03 NY; london 03-08 NY; new_york 08-17 NY."""
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    ny = ts.astimezone(NY)
    weekday = ny.weekday()
    hour = ny.hour + ny.minute / 60.0
    if weekday == 5:
        return "sunday_open_friday_close"
    if weekday == 6 and hour >= 17.0:
        return "sunday_open_friday_close"
    if weekday == 4 and hour >= 16.0:
        return "sunday_open_friday_close"
    if 17.0 <= hour < 18.0:
        return "rollover"
    if hour >= 19.0 or hour < 3.0:
        return "tokyo"
    if hour < 8.0:
        return "london"
    return "new_york"


class SpreadSchedule:
    """Half-spread (price units) by pair/session, cached per UTC hour
    (bucket thresholds are integer NY hours, so constant within an hour)."""

    def __init__(self, pair: str):
        if pair not in SPREAD_PIPS:
            raise ValueError(f"no calibrated spread schedule for {pair}")
        self.pair = pair
        self.table = SPREAD_PIPS[pair]
        self._cache: dict[datetime, tuple[float, str]] = {}

    def spread_pips_at(self, ts: datetime) -> tuple[float, str]:
        key = ts.replace(minute=0, second=0, microsecond=0)
        hit = self._cache.get(key)
        if hit is None:
            bucket = session_bucket(ts)
            hit = (self.table[bucket], bucket)
            self._cache[key] = hit
        return hit


# --------------------------------------------------------------------------
# Triple-barrier labelling (adapted from slice.py, session spreads)
# --------------------------------------------------------------------------

@dataclass
class Label:
    outcome: str            # target | stop | ambiguous | timeout
    net_r_1x: float
    net_r_2x: float
    entry_time: datetime
    exit_time: datetime
    entry_spread_pips: float
    exit_spread_pips: float
    entry_session: str


def label_event(m1: list[Bar], m1_starts: list[datetime], side: int,
                decision_time: datetime, atr: float,
                schedule: SpreadSchedule,
                timeout_deadline: datetime) -> Label | None:
    """Entry next present M1 open >= decision_time, +/- half entry-session
    spread. Barriers +2/-1 xATR from executable entry. Exit executable
    price carries half the exit minute's session spread. Same-minute
    double touch = ambiguous -1R. Gap-through at gapping open.
    None if censored (data ends before barrier/timeout)."""
    idx = bisect.bisect_left(m1_starts, decision_time)
    if idx >= len(m1) or atr <= 0:
        return None
    entry_bar = m1[idx]
    entry_spread, entry_session = schedule.spread_pips_at(entry_bar.start)
    half_entry = entry_spread * PIP / 2.0
    entry = entry_bar.open + side * half_entry
    target = entry + side * 2.0 * atr
    stop = entry - side * 1.0 * atr

    def make(outcome: str, exit_mid: float, exit_time: datetime,
             exit_spread: float) -> Label:
        half_exit = exit_spread * PIP / 2.0
        exit_price = exit_mid - side * half_exit
        net_r = side * (exit_price - entry) / atr
        extra = (entry_spread + exit_spread) / 2.0 * PIP / atr
        return Label(outcome=outcome, net_r_1x=net_r,
                     net_r_2x=net_r - extra,
                     entry_time=entry_bar.start, exit_time=exit_time,
                     entry_spread_pips=entry_spread,
                     exit_spread_pips=exit_spread,
                     entry_session=entry_session)

    for j in range(idx, len(m1)):
        bar = m1[j]
        if bar.start > timeout_deadline:
            break
        exit_spread, _ = schedule.spread_pips_at(bar.start)
        half_exit = exit_spread * PIP / 2.0
        if side == 1:
            gap_target = bar.open - half_exit >= target
            gap_stop = bar.open - half_exit <= stop
            hit_target = bar.high - half_exit >= target
            hit_stop = bar.low - half_exit <= stop
        else:
            gap_target = bar.open + half_exit <= target
            gap_stop = bar.open + half_exit >= stop
            hit_target = bar.low + half_exit <= target
            hit_stop = bar.high + half_exit >= stop
        if j != idx and (gap_target or gap_stop):
            return make("target" if gap_target else "stop",
                        bar.open, bar.start, exit_spread)
        if hit_target and hit_stop:
            return make("ambiguous", stop + side * half_exit,
                        bar.start, exit_spread)
        if hit_target:
            return make("target", target + side * half_exit,
                        bar.start, exit_spread)
        if hit_stop:
            return make("stop", stop + side * half_exit,
                        bar.start, exit_spread)
        if bar.end >= timeout_deadline:
            return make("timeout", bar.close, bar.end, exit_spread)
    return None



# --------------------------------------------------------------------------
# Model 1: features, folds, training, alpha gate
# --------------------------------------------------------------------------

import math

PAIRS = ("AUD_USD", "EUR_USD", "GBP_USD")
SESSIONS = ("tokyo", "london", "new_york", "rollover",
            "sunday_open_friday_close")
CLASSES = ("target", "stop", "timeout")
TEST_YEARS = tuple(range(2016, 2025))  # 9 expanding folds
# Trial 3 (pre-registered 2026-12-24, 5-agent debate 5-0 conditional):
# threshold per fold = calibration-slice quantile of expected-net-R
# scores targeting 26% coverage (200/782 eligible), frozen by coverage
# alone. No outcome grid search, no feature/hyperparameter changes.
# Hard kill: if taken < 200 or endpoint <= 0 at 2x costs, Model 1 is
# killed immediately - no trial 4 tuning on this axis.
TARGET_COVERAGE = 0.26
MIN_TAKEN = 200
SEED = 42

FEATURE_NAMES = (
    ["pair_" + p for p in PAIRS] + ["side"]
    + ["session_" + s for s in SESSIONS]
    + ["hour_sin", "hour_cos", "dow_sin", "dow_cos",
       "atr_pips", "atr_ratio_50", "close_ema200_atr", "close_ema50_atr",
       "ema50_ema200_atr", "rsi", "rsi_extreme6", "slope_4h_atr",
       "slope_daily_atr", "dir_4h", "dir_daily", "pullback_depth_atr",
       "bars_since_arm", "tick_count_1h_log", "tick_count_ratio_24",
       "range_atr", "body_atr", "ret_6_atr", "ret_24_atr",
       "spread_pips", "spread_atr_ratio", "vol_ratio_6_50"]
)


@dataclass
class Event:
    pair: str
    side: int
    signal_time: datetime
    deadline: datetime
    features: list
    outcome: str
    net_r_1x: float
    net_r_2x: float
    cost_r_2x: float


def _slope_at(trend: TrendSeries, when: datetime, atr: float) -> float:
    idx = None
    lo, hi = 0, len(trend.bars)
    while lo < hi:
        mid = (lo + hi) // 2
        if trend.bars[mid].end <= when:
            idx = mid
            lo = mid + 1
        else:
            hi = mid
    if idx is None or idx < 6 or atr <= 0:
        return 0.0
    now, then = trend.ema50[idx], trend.ema50[idx - 6]
    if now is None or then is None:
        return 0.0
    return (now - then) / atr


def events_for_pair(m1: list[Bar], pair: str) -> tuple[list[Event], dict]:
    bars_1h = [b for b in resample(m1, 1) if is_eligible_1h(b)]
    trend_4h = make_trend(resample(m1, 4), min_minutes=120)
    trend_daily = make_trend(resample(m1, 24), min_minutes=300)
    prep = prepare(bars_1h, trend_4h, trend_daily)
    counts = run_variant(prep, V2)
    schedule = SpreadSchedule(pair)
    m1_starts = [b.start for b in m1]
    closes = [b.close for b in bars_1h]
    ema50 = ema_series(closes, 50)
    rsi = rsi_series(bars_1h, 14)
    events: list[Event] = []
    meta = {"events_total": counts.events, "labelled": 0,
            "excluded_sealed_tail": 0, "censored": 0}
    for idx, side, setup_idx in counts.event_list:
        signal = bars_1h[idx].end
        if not (PERIOD_START <= signal < PERIOD_END):
            continue
        end_idx = idx + TIMEOUT_TRADING_HOURS
        if end_idx >= len(bars_1h):
            meta["censored"] += 1
            continue
        deadline = bars_1h[end_idx].end
        if deadline >= PERIOD_END:
            meta["excluded_sealed_tail"] += 1
            continue
        atr = prep.atr[idx]
        label = label_event(m1, m1_starts, side, signal, atr,
                            schedule, deadline)
        if label is None:
            meta["censored"] += 1
            continue
        bar = bars_1h[idx]
        ema200 = prep.ema200[idx]
        e50 = ema50[idx] if ema50[idx] is not None else bar.close
        atr50 = prep.atr[idx - 50] if idx >= 50 and prep.atr[idx - 50] else atr
        spread_pips, session = schedule.spread_pips_at(signal)
        tick24 = statistics.fmean(
            b.volume for b in bars_1h[max(0, idx - 23):idx + 1]) or 1.0
        ranges6 = statistics.fmean(
            b.high - b.low for b in bars_1h[max(0, idx - 5):idx + 1])
        ranges50 = statistics.fmean(
            b.high - b.low for b in bars_1h[max(0, idx - 49):idx + 1]) or atr
        hour = signal.hour + signal.minute / 60.0
        dow = signal.weekday()
        rsi_now = rsi[idx] if rsi[idx] is not None else 50.0
        rsi_extreme = (prep.rsi_min6[idx] if side == 1
                       else prep.rsi_max6[idx])
        features = (
            [1.0 if pair == p else 0.0 for p in PAIRS]
            + [float(side)]
            + [1.0 if session == s else 0.0 for s in SESSIONS]
            + [math.sin(2 * math.pi * hour / 24),
               math.cos(2 * math.pi * hour / 24),
               math.sin(2 * math.pi * dow / 7),
               math.cos(2 * math.pi * dow / 7),
               atr / PIP, atr / atr50,
               side * (bar.close - ema200) / atr,
               side * (bar.close - e50) / atr,
               side * (e50 - ema200) / atr,
               rsi_now, rsi_extreme if rsi_extreme is not None else rsi_now,
               side * _slope_at(trend_4h, signal, atr),
               side * _slope_at(trend_daily, signal, atr),
               float(prep.dir_4h[idx]), float(prep.dir_daily[idx]),
               prep.depth[24][side][idx] / atr,
               float(idx - setup_idx),
               math.log1p(bar.volume), bar.volume / tick24,
               (bar.high - bar.low) / atr,
               side * (bar.close - bar.open) / atr,
               side * (bar.close - closes[max(0, idx - 6)]) / atr,
               side * (bar.close - closes[max(0, idx - 24)]) / atr,
               spread_pips, spread_pips * PIP / atr,
               ranges6 / ranges50]
        )
        assert len(features) == len(FEATURE_NAMES), (
            len(features), len(FEATURE_NAMES))
        outcome = "stop" if label.outcome == "ambiguous" else label.outcome
        events.append(Event(
            pair=pair, side=side, signal_time=signal, deadline=deadline,
            features=features, outcome=outcome,
            net_r_1x=label.net_r_1x, net_r_2x=label.net_r_2x,
            cost_r_2x=spread_pips * PIP / atr))
        meta["labelled"] += 1
    return events, meta


def make_model():
    """LightGBM preferred; sklearn HGB fallback; None if neither."""
    try:
        from lightgbm import LGBMClassifier
        return LGBMClassifier(
            n_estimators=300, learning_rate=0.03, num_leaves=15,
            max_depth=3, min_child_samples=40, subsample=0.8,
            subsample_freq=1, colsample_bytree=0.8, reg_lambda=1.0,
            random_state=SEED, verbose=-1), "lightgbm"
    except ImportError:
        pass
    try:
        from sklearn.ensemble import HistGradientBoostingClassifier
        return HistGradientBoostingClassifier(
            max_iter=300, learning_rate=0.03, max_leaf_nodes=15,
            max_depth=3, min_samples_leaf=40, l2_regularization=1.0,
            random_state=SEED), "sklearn_hgb_fallback"
    except ImportError:
        return None, None


def expected_r(probs: dict, cost_r_2x: float) -> float:
    return (2.0 * probs.get("target", 0.0)
            - 1.0 * probs.get("stop", 0.0)
            + 0.0 * probs.get("timeout", 0.0) - cost_r_2x)


def predict_expected(model, events: list[Event]) -> list[float]:
    if not events:
        return []
    raw = model.predict_proba([e.features for e in events])
    classes = [CLASSES[int(c)] if not isinstance(c, str) else c
               for c in model.classes_]
    out = []
    for row, event in zip(raw, events):
        probs = {cls: float(row[j]) for j, cls in enumerate(classes)}
        out.append(expected_r(probs, event.cost_r_2x))
    return out


def fit_model(events: list[Event], labels: list[str], model_factory):
    model, _name = model_factory()
    y = [CLASSES.index(lab) for lab in labels]
    model.fit([e.features for e in events], y)
    return model


def choose_threshold(calib: list[Event], scores: list[float]):
    """Trial 3: threshold = calibration quantile targeting TARGET_COVERAGE.

    Coverage alone decides: take the k-th highest calibration score as
    the threshold, k = ceil(TARGET_COVERAGE * n). Outcomes are never
    consulted for selection; the returned calibration endpoint is
    descriptive only. Ties at the threshold may push realised coverage
    above target. Empty calibration -> abstain-all (None, 0)."""
    if not calib or not scores:
        return None, 0.0
    ranked = sorted(scores, reverse=True)
    k = max(1, math.ceil(TARGET_COVERAGE * len(ranked)))
    threshold = ranked[k - 1]
    taken = [e for e, s in zip(calib, scores) if s >= threshold]
    endpoint = sum(e.net_r_2x for e in taken) / len(calib)
    return threshold, endpoint


def run_folds(events: list[Event], model_factory=make_model,
              placebo: bool = False) -> dict:
    events = sorted(events, key=lambda e: e.signal_time)
    rng = random.Random(123 if placebo else SEED)
    folds = []
    total_taken_r2 = 0.0
    total_taken_r1 = 0.0
    total_eligible = 0
    total_taken = 0
    rule_r2 = 0.0
    for year in TEST_YEARS:
        test_start = datetime(year, 1, 1, tzinfo=timezone.utc)
        test_end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
        calib_start = datetime(year - 1, 1, 1, tzinfo=timezone.utc)
        test = [e for e in events if test_start <= e.signal_time < test_end]
        calib = [e for e in events
                 if calib_start <= e.signal_time < test_start
                 and e.deadline < test_start]
        pre_calib = [e for e in events if e.signal_time < calib_start
                     and e.deadline < calib_start]
        pre_test = [e for e in events if e.signal_time < test_start
                    and e.deadline < test_start]
        fold = {"test_year": year, "eligible": len(test),
                "calib_events": len(calib), "train_events": len(pre_test),
                "threshold": None, "taken": 0, "coverage": 0.0,
                "mean_net_r_1x_taken": None, "mean_net_r_2x_taken": None,
                "endpoint_2x_per_eligible": 0.0,
                "rule_alone_mean_net_r_2x": (
                    round(statistics.fmean(e.net_r_2x for e in test), 4)
                    if test else None)}
        if test and calib and len(pre_calib) >= 100 and len(pre_test) >= 100:
            def labels_for(subset):
                labs = [e.outcome for e in subset]
                if placebo:
                    labs = labs[:]
                    rng.shuffle(labs)
                return labs
            model_a = fit_model(pre_calib, labels_for(pre_calib),
                                model_factory)
            threshold, calib_endpoint = choose_threshold(
                calib, predict_expected(model_a, calib))
            fold["threshold"] = threshold
            fold["calib_endpoint_2x"] = round(calib_endpoint, 4)
            if threshold is not None:
                model_b = fit_model(pre_test, labels_for(pre_test),
                                    model_factory)
                scores = predict_expected(model_b, test)
                taken = [e for e, s in zip(test, scores) if s >= threshold]
                fold["taken"] = len(taken)
                fold["coverage"] = round(len(taken) / len(test), 4)
                if taken:
                    fold["mean_net_r_1x_taken"] = round(
                        statistics.fmean(e.net_r_1x for e in taken), 4)
                    fold["mean_net_r_2x_taken"] = round(
                        statistics.fmean(e.net_r_2x for e in taken), 4)
                fold["endpoint_2x_per_eligible"] = round(
                    sum(e.net_r_2x for e in taken) / len(test), 4)
                total_taken += len(taken)
                total_taken_r1 += sum(e.net_r_1x for e in taken)
                total_taken_r2 += sum(e.net_r_2x for e in taken)
        total_eligible += len(test)
        rule_r2 += sum(e.net_r_2x for e in test)
        folds.append(fold)
    endpoint = total_taken_r2 / total_eligible if total_eligible else 0.0
    return {
        "folds": folds,
        "eligible_test_opportunities": total_eligible,
        "taken": total_taken,
        "coverage": round(total_taken / total_eligible, 4)
        if total_eligible else 0.0,
        "mean_net_r_1x_taken": round(total_taken_r1 / total_taken, 4)
        if total_taken else None,
        "mean_net_r_2x_taken": round(total_taken_r2 / total_taken, 4)
        if total_taken else None,
        "primary_endpoint_2x_per_eligible": round(endpoint, 4),
        "rule_alone_endpoint_2x_per_eligible": round(
            rule_r2 / total_eligible, 4) if total_eligible else None,
        "alpha_gate": {"endpoint_positive": endpoint > 0,
                       "taken_at_least_200": total_taken >= MIN_TAKEN,
                       "pass": endpoint > 0 and total_taken >= MIN_TAKEN},
    }


def build_report(pair_inputs, model_factory=make_model) -> dict:
    _model, model_name = model_factory()
    if _model is None:
        raise SystemExit(
            "lightgbm/scikit-learn not installed. Run:\n"
            "  pip install lightgbm scikit-learn")
    all_events: list[Event] = []
    pair_meta = {}
    for pair, m1 in pair_inputs:
        events, meta = events_for_pair(m1, pair)
        pair_meta[pair] = meta
        all_events.extend(events)
    outcome_mix: dict[str, int] = {}
    for e in all_events:
        outcome_mix[e.outcome] = outcome_mix.get(e.outcome, 0) + 1
    result = run_folds(all_events, model_factory)
    placebo = run_folds(all_events, model_factory, placebo=True)
    return {
        "model": model_name,
        "rule": "v2 trend-pullback events, pooled three-outcome meta-model",
        "period": "2010-2024 labelled; test folds 2016-2024; sealed 2025 excluded",
        "features": FEATURE_NAMES,
        "events_labelled": len(all_events),
        "outcome_mix": outcome_mix,
        "pairs": pair_meta,
        "threshold_policy": "trial 3: per-fold calibration-slice quantile "
                            "of expected net R targeting 26% coverage "
                            "(200/782), frozen by coverage alone; no "
                            "outcome grid search",
        "target_coverage": TARGET_COVERAGE,
        "trial_budget_note": "Trial 3 of budget 20, pre-registered "
                             "2026-12-24 after 5-agent debate (5-0 "
                             "conditional). No feature/hyperparameter "
                             "changes from trial 2.",
        "hard_kill_note": "HARD KILL: if taken < 200 or primary endpoint "
                          "<= 0 at 2x costs, Model 1 is killed "
                          "immediately - no trial 4 tuning on this axis.",
        "result": result,
        "placebo_shuffled_labels": {
            "taken": placebo["taken"],
            "primary_endpoint_2x_per_eligible":
                placebo["primary_endpoint_2x_per_eligible"],
            "alpha_gate_pass": placebo["alpha_gate"]["pass"]},
        "verdict": ("ALPHA GATE PASS" if result["alpha_gate"]["pass"]
                    else "ALPHA GATE FAIL"),
        "note": "Research labels on mid prices, calibrated spreads; "
                "ambiguous counted as stop; timeout expected-R term 0. "
                "Not investment advice.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csvs", nargs="+")
    parser.add_argument("--out", default="model1_report_trial3.json")
    args = parser.parse_args(argv)
    model, _name = make_model()
    if model is None:
        print("lightgbm/scikit-learn not installed. Run:\n"
              "  pip install lightgbm scikit-learn", file=sys.stderr)
        return 2
    pair_inputs = []
    for path in args.csvs:
        pair = Path(path).name.split("_M1_")[0]
        m1 = load_m1_csv(path)
        print(f"{pair}: {len(m1)} M1 bars loaded")
        pair_inputs.append((pair, m1))
    report = build_report(pair_inputs)
    Path(args.out).write_text(json.dumps(report, indent=2))
    result = report["result"]
    for fold in result["folds"]:
        print(f"{fold['test_year']}: eligible={fold['eligible']} "
              f"threshold={fold['threshold']} taken={fold['taken']} "
              f"endpoint2x={fold['endpoint_2x_per_eligible']} "
              f"rule2x={fold['rule_alone_mean_net_r_2x']}")
    print(f"\nTaken {result['taken']} / {result['eligible_test_opportunities']} "
          f"endpoint 2x per eligible = "
          f"{result['primary_endpoint_2x_per_eligible']} "
          f"(rule-alone {result['rule_alone_endpoint_2x_per_eligible']})")
    print(f"Placebo endpoint = "
          f"{report['placebo_shuffled_labels']['primary_endpoint_2x_per_eligible']}")
    print(f"{report['verdict']}  (gate: endpoint>0 and taken>=200)")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
