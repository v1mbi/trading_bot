#!/usr/bin/env python3
"""Generator #2: volatility-compression breakout (frozen 2026-12-24).

One new candidate generator under iyeni's override after Model 1 kill.
Stage 1 (always, outcome-blind): cluster count vs floor 360, written to
gen2_blind.json; no labels computed. Stage 2 (only if blind passes and
--blind-only not given): baselines + pooled LightGBM meta-model, 9
purged expanding folds test 2016-2024, threshold grid floor at 0 chosen
on calibration only, placebo shuffled labels, alpha gate taken>=200 and
endpoint>0 at 2x costs. Hard kill: any gate fail -> generator discarded,
project stops, no candidate #3 on same data.

Frozen rule: 1H bars NY 17:00 anchor machinery, Wilder ATR(14), warmup
720 eligible bars; compression ATR <= 20th percentile (nearest-rank) of
trailing 720 ATR values excluding t AND prior-24-bar range <= 3.0xATR;
cost guard calibrated session spread/ATR <= 0.15; trigger close breaks
prior-24 high/low by >=0.10xATR, bar range >=0.8xATR, close in outer
quartile, trigger close 06:00-16:00 UTC inclusive; cooldown max one
candidate per pair per 48 eligible bars; entry next present M1 open
+/- half calibrated spread; barriers +2/-1xATR, 48 trading-hour timeout,
ambiguous same-minute -1R, gap-through at gapping open; clusters same
USD direction overlapping half-open 48h windows merge transitively.
Sealed 2025 excluded. Research only, not investment advice.

Blind loosening ladder (override 2026-12-24, counts only, cumulative):
  L1 trigger window 05-20 UTC, cooldown 24 bars
  L2 break margin 0.05xATR, breakout bar >=0.65xATR, outer-third close
  L3 prior-24 range cap 3.5xATR
  L4 compression percentile 30
  L5 range cap 4.0xATR, compression percentile 35
  L6 spread/ATR guard 0.20
Stop at first rung with >=400 pooled clusters; if none, accept final
rung only if >=360 clusters, else generator dies. No labels are viewed
during ladder selection. --ladder runs counts only and writes
gen2_ladder.json. Full mode runs the ladder, refreezes the selected
rung, then baselines/meta-model with that config, reporting the rung.

Usage:
  python3 gen2.py AUD_USD_M1_2010_to_present.csv EUR_USD_M1_2010_to_present.csv GBP_USD_M1_2010_to_present.csv --ladder
  pip install lightgbm scikit-learn
  python3 gen2.py AUD_USD_M1_2010_to_present.csv EUR_USD_M1_2010_to_present.csv GBP_USD_M1_2010_to_present.csv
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
# Generator #2: volatility-compression breakout (frozen 2026-12-24)
# --------------------------------------------------------------------------

import math

PAIRS = ("AUD_USD", "EUR_USD", "GBP_USD")
SESSIONS = ("tokyo", "london", "new_york", "rollover",
            "sunday_open_friday_close")
CLASSES = ("target", "stop", "timeout")
TEST_YEARS = tuple(range(2016, 2025))  # 9 expanding folds
MIN_TAKEN = 200
FLOOR_CLUSTERS = 360
SEED = 42
WARMUP_BARS = 720
COMPRESSION_PERCENTILE = 0.20
PRIOR_WINDOW = 24
PRIOR_RANGE_MAX_ATR = 3.0
SPREAD_ATR_MAX = 0.15
BREAK_MIN_ATR = 0.10
BREAK_BAR_RANGE_MIN_ATR = 0.8
COOLDOWN_BARS_GEN2 = 48
# Threshold policy frozen now (trial-2 style): grid floor at 0, chosen on
# calibration slice only, min 10 calibration taken; abstain-all allowed.
THRESHOLD_GRID = tuple(round(0.05 * i, 2) for i in range(13))  # 0..0.60
MIN_CALIB_TAKEN = 10

HARD_KILL_NOTE = (
    "HARD KILL: clusters < 360, taken < 200, or pooled 2x-cost endpoint "
    "<= 0 -> generator #2 discarded, project stops, no candidate #3 on "
    "the same data. Any threshold tweak after seeing results violates "
    "the override terms. Ladder selection is counts-only: stop at first "
    "rung >= 400 clusters, else accept final rung only if >= 360.")


@dataclass(frozen=True)
class GenConfig:
    """Rule parameters; defaults are the original frozen generator #2."""
    window_start_hour: int = 6
    window_end_hour: int = 16
    cooldown_bars: int = COOLDOWN_BARS_GEN2
    break_min_atr: float = BREAK_MIN_ATR
    break_bar_range_min_atr: float = BREAK_BAR_RANGE_MIN_ATR
    outer_fraction: float = 0.75
    prior_range_max_atr: float = PRIOR_RANGE_MAX_ATR
    compression_percentile: float = COMPRESSION_PERCENTILE
    spread_atr_max: float = SPREAD_ATR_MAX

    def to_jsonable(self) -> dict:
        return {
            "window_start_hour": self.window_start_hour,
            "window_end_hour": self.window_end_hour,
            "cooldown_bars": self.cooldown_bars,
            "break_min_atr": self.break_min_atr,
            "break_bar_range_min_atr": self.break_bar_range_min_atr,
            "outer_fraction": round(self.outer_fraction, 4),
            "prior_range_max_atr": self.prior_range_max_atr,
            "compression_percentile": self.compression_percentile,
            "spread_atr_max": self.spread_atr_max,
        }


BASE_CONFIG = GenConfig()
STOP_CLUSTERS = 400
# Cumulative loosening ladder, frozen 2026-12-24. Each rung inherits all
# previous overrides. L0 is the original frozen rule, for the record.
_LADDER_OVERRIDES = (
    ("L0", {}),
    ("L1", {"window_start_hour": 5, "window_end_hour": 20,
            "cooldown_bars": 24}),
    ("L2", {"break_min_atr": 0.05, "break_bar_range_min_atr": 0.65,
            "outer_fraction": 2.0 / 3.0}),
    ("L3", {"prior_range_max_atr": 3.5}),
    ("L4", {"compression_percentile": 0.30}),
    ("L5", {"prior_range_max_atr": 4.0, "compression_percentile": 0.35}),
    ("L6", {"spread_atr_max": 0.20}),
)


def ladder_configs() -> list[tuple[str, GenConfig]]:
    configs, merged = [], {}
    for name, overrides in _LADDER_OVERRIDES:
        merged = {**merged, **overrides}
        configs.append((name, replace(BASE_CONFIG, **merged)))
    return configs


def select_rung(cluster_counts: list[int]) -> int | None:
    """Index of selected rung: first >= STOP_CLUSTERS; else final rung
    only if >= FLOOR_CLUSTERS; else None (generator dies). Counts are
    in ladder order and may be truncated at the stopping rung."""
    for idx, count in enumerate(cluster_counts):
        if count >= STOP_CLUSTERS:
            return idx
    if cluster_counts and cluster_counts[-1] >= FLOOR_CLUSTERS:
        return len(cluster_counts) - 1
    return None

FEATURE_NAMES = (
    ["pair_" + p for p in PAIRS] + ["side"]
    + ["session_" + s for s in SESSIONS]
    + ["hour_sin", "hour_cos", "dow_sin", "dow_cos",
       "atr_pips", "atr_ratio_50", "close_ema200_atr", "close_ema50_atr",
       "ema50_ema200_atr", "rsi", "slope_4h_atr", "slope_daily_atr",
       "dir_4h", "dir_daily", "prior24_range_atr", "atr_percentile_720",
       "breakout_strength_atr", "tick_count_1h_log",
       "tick_count_ratio_24", "range_atr", "body_atr", "ret_6_atr",
       "ret_24_atr", "spread_pips", "spread_atr_ratio", "vol_ratio_6_50"]
)
assert len(FEATURE_NAMES) == 35, len(FEATURE_NAMES)


@dataclass
class RawEvent:
    """Outcome-blind candidate (stage 1). No label fields exist here."""
    pair: str
    side: int
    bar_index: int
    signal_time: datetime
    window_end: datetime
    window_truncated: bool
    atr: float
    atr_percentile: float
    prior24_range_atr: float
    breakout_strength_atr: float
    spread_pips: float
    session: str

    @property
    def usd_dir(self) -> int:
        return -self.side

    def to_jsonable(self) -> dict:
        return {"pair": self.pair, "side": self.side,
                "usd_dir": self.usd_dir,
                "signal_time_utc": self.signal_time.isoformat(),
                "window_end_utc": self.window_end.isoformat(),
                "window_truncated": self.window_truncated}


@dataclass
class PairData:
    pair: str
    m1: list
    bars_1h: list
    trend_4h: TrendSeries
    trend_daily: TrendSeries
    schedule: SpreadSchedule
    raw_events: list
    meta: dict


def percentile_rank(sorted_values: list[float], q: float) -> float:
    """Nearest-rank percentile: sorted[ceil(q*n)-1]."""
    if not sorted_values:
        raise ValueError("empty values")
    k = max(1, math.ceil(q * len(sorted_values)))
    return sorted_values[k - 1]


def generate_raw_events(bars_1h: list[Bar], pair: str,
                        schedule: SpreadSchedule,
                        config: GenConfig = BASE_CONFIG) -> list[RawEvent]:
    """Frozen compression-breakout rule. Decision-time data only:
    compression uses ATR trailing 720 bars EXCLUDING bar t and the
    prior-24 range excluding t; trigger uses bar t close/range."""
    atr = atr_series(bars_1h, 14)
    events: list[RawEvent] = []
    # Sliding sorted window of ATR values for bars [i-720, i)
    window: list[float] = []
    last_event_idx = -10 ** 9
    for i, bar in enumerate(bars_1h):
        # Maintain window = atr[i-720:i] (non-None only; ATR ready by 14,
        # warmup 720 guarantees full window before any signal).
        if i >= 1 and atr[i - 1] is not None:
            bisect.insort(window, atr[i - 1])
        drop = i - 1 - WARMUP_BARS
        if drop >= 0 and atr[drop] is not None:
            pos = bisect.bisect_left(window, atr[drop])
            if pos < len(window) and window[pos] == atr[drop]:
                del window[pos]
        if i < WARMUP_BARS or atr[i] is None or atr[i] <= 0:
            continue
        if len(window) < WARMUP_BARS:
            continue
        if i - last_event_idx < config.cooldown_bars:
            continue
        a = atr[i]
        # Trigger close within configured UTC window, inclusive.
        close_t = bar.end
        if not (config.window_start_hour <= close_t.hour
                <= config.window_end_hour):
            continue
        if (close_t.hour == config.window_end_hour
                and (close_t.minute or close_t.second)):
            continue
        # Compression state.
        threshold_atr = percentile_rank(window,
                                        config.compression_percentile)
        if a > threshold_atr:
            continue
        prior = bars_1h[i - PRIOR_WINDOW:i]
        prior_high = max(b.high for b in prior)
        prior_low = min(b.low for b in prior)
        prior_range = prior_high - prior_low
        if prior_range > config.prior_range_max_atr * a:
            continue
        # Cost guard.
        spread_pips, session = schedule.spread_pips_at(close_t)
        if spread_pips * PIP / a > config.spread_atr_max:
            continue
        # Trigger.
        bar_range = bar.high - bar.low
        if bar_range < config.break_bar_range_min_atr * a or bar_range <= 0:
            continue
        side = 0
        strength = 0.0
        if (bar.close >= prior_high + config.break_min_atr * a
                and bar.close >= bar.low + config.outer_fraction * bar_range):
            side, strength = 1, (bar.close - prior_high) / a
        elif (bar.close <= prior_low - config.break_min_atr * a
                and bar.close <= bar.low
                + (1.0 - config.outer_fraction) * bar_range):
            side, strength = -1, (prior_low - bar.close) / a
        if side == 0:
            continue
        end_idx = i + TIMEOUT_TRADING_HOURS
        if end_idx < len(bars_1h):
            window_end, truncated = bars_1h[end_idx].end, False
        else:
            window_end = close_t + timedelta(hours=TIMEOUT_TRADING_HOURS)
            truncated = True
        atr_pct = bisect.bisect_right(window, a) / len(window)
        events.append(RawEvent(
            pair=pair, side=side, bar_index=i, signal_time=close_t,
            window_end=window_end, window_truncated=truncated, atr=a,
            atr_percentile=atr_pct, prior24_range_atr=prior_range / a,
            breakout_strength_atr=strength, spread_pips=spread_pips,
            session=session))
        last_event_idx = i
    return events


def prepare_pair(m1: list[Bar], pair: str,
                 config: GenConfig = BASE_CONFIG,
                 generate: bool = True) -> PairData:
    bars_1h = [b for b in resample(m1, 1) if is_eligible_1h(b)]
    schedule = SpreadSchedule(pair)
    raw = generate_raw_events(bars_1h, pair, schedule, config) if generate else []
    return PairData(
        pair=pair, m1=m1, bars_1h=bars_1h,
        trend_4h=make_trend(resample(m1, 4), min_minutes=120),
        trend_daily=make_trend(resample(m1, 24), min_minutes=300),
        schedule=schedule, raw_events=raw,
        meta={"m1_bars": len(m1), "eligible_1h_bars": len(bars_1h)})


def with_config(pd_: PairData, config: GenConfig) -> PairData:
    """Same loaded/resampled pair, raw events regenerated under config."""
    return replace(pd_, raw_events=generate_raw_events(
        pd_.bars_1h, pd_.pair, pd_.schedule, config))


def cluster_events(events: list[RawEvent]) -> list[list[RawEvent]]:
    """Same USD direction, half-open [signal, window_end) overlap merges
    transitively; opposite directions never merge (plan section 24.2)."""
    clusters: list[list[RawEvent]] = []
    for usd_dir in (1, -1):
        group = sorted((e for e in events if e.usd_dir == usd_dir),
                       key=lambda e: e.signal_time)
        current: list[RawEvent] = []
        current_end = None
        for event in group:
            if current and event.signal_time < current_end:
                current.append(event)
                if event.window_end > current_end:
                    current_end = event.window_end
            else:
                if current:
                    clusters.append(current)
                current = [event]
                current_end = event.window_end
        if current:
            clusters.append(current)
    clusters.sort(key=lambda c: c[0].signal_time)
    return clusters


ALLOWED_BLIND_KEYS = {
    "rule", "outcome_blind", "note", "floor_clusters", "period",
    "period_start_utc", "period_end_utc_exclusive", "window_bars",
    "pairs", "m1_bars", "eligible_1h_bars", "events_total",
    "events_in_period", "events_long", "events_short", "events_by_year",
    "events", "pair", "side", "usd_dir", "signal_time_utc",
    "window_end_utc", "window_truncated", "clusters_in_period",
    "clusters_by_year", "clusters_by_usd_dir", "cluster_sizes",
    "max_cluster_size", "verdict", "pass", "margin", "hard_kill_note",
    "rung", "config", "rungs", "selected_rung", "accepted",
    "stop_clusters", "window_start_hour", "window_end_hour",
    "cooldown_bars", "break_min_atr", "break_bar_range_min_atr",
    "outer_fraction", "prior_range_max_atr", "compression_percentile",
    "spread_atr_max",
}
FORBIDDEN_BLIND_SUBSTRINGS = ("label", "return", "pnl", "profit", "net_r",
                              "target", "win_rate", "expectancy",
                              "outcome_r")


def assert_outcome_blind(obj, path: str = "report") -> None:
    if isinstance(obj, dict):
        for key, value in obj.items():
            if not (key in ALLOWED_BLIND_KEYS or key.isdigit()
                    or key in ("-1",) or key.endswith("_USD")):
                raise AssertionError(f"non-whitelisted key {path}.{key}")
            if any(s in key.lower() for s in FORBIDDEN_BLIND_SUBSTRINGS):
                raise AssertionError(f"outcome-flavoured key {path}.{key}")
            assert_outcome_blind(value, f"{path}.{key}")
    elif isinstance(obj, list):
        for idx, value in enumerate(obj):
            assert_outcome_blind(value, f"{path}[{idx}]")


def build_blind_report(pair_data: list[PairData], rung: str | None = None,
                       config: GenConfig | None = None) -> dict:
    """Stage 1: counts and event times only. Computes no labels."""
    pair_rows = {}
    all_raw: list[RawEvent] = []
    for pd_ in pair_data:
        all_raw.extend(pd_.raw_events)
        in_period = [e for e in pd_.raw_events
                     if PERIOD_START <= e.signal_time < PERIOD_END]
        by_year: dict[str, int] = {}
        for e in in_period:
            by_year[str(e.signal_time.year)] = \
                by_year.get(str(e.signal_time.year), 0) + 1
        pair_rows[pd_.pair] = {
            **pd_.meta,
            "events_total": len(pd_.raw_events),
            "events_in_period": len(in_period),
            "events_long": sum(1 for e in in_period if e.side == 1),
            "events_short": sum(1 for e in in_period if e.side == -1),
            "events_by_year": dict(sorted(by_year.items())),
        }
    in_period_all = [e for e in all_raw
                     if PERIOD_START <= e.signal_time < PERIOD_END]
    clusters = cluster_events(in_period_all)
    clusters_by_year: dict[str, int] = {}
    for cluster in clusters:
        year = str(cluster[0].signal_time.year)
        clusters_by_year[year] = clusters_by_year.get(year, 0) + 1
    sizes: dict[str, int] = {}
    for cluster in clusters:
        sizes[str(len(cluster))] = sizes.get(str(len(cluster)), 0) + 1
    report = {
        "rule": "generator #2: volatility-compression breakout, frozen "
                "2026-12-24 (override, one candidate, hard kill)",
        "outcome_blind": True,
        "note": ("Counts and event times only; no labels/returns "
                 "computed. usd_dir=-side; same-direction overlapping "
                 "half-open 48-trading-hour windows merge transitively."),
        "floor_clusters": FLOOR_CLUSTERS,
        "period": {"period_start_utc": PERIOD_START.isoformat(),
                   "period_end_utc_exclusive": PERIOD_END.isoformat()},
        "window_bars": TIMEOUT_TRADING_HOURS,
        "pairs": pair_rows,
        "events_total": len(all_raw),
        "events_in_period": len(in_period_all),
        "events": [e.to_jsonable() for e in
                   sorted(in_period_all, key=lambda e: e.signal_time)],
        "clusters_in_period": len(clusters),
        "clusters_by_year": dict(sorted(clusters_by_year.items())),
        "clusters_by_usd_dir": {
            "1": sum(1 for c in clusters if c[0].usd_dir == 1),
            "-1": sum(1 for c in clusters if c[0].usd_dir == -1),
        },
        "cluster_sizes": dict(sorted(sizes.items(),
                                     key=lambda kv: int(kv[0]))),
        "max_cluster_size": max((len(c) for c in clusters), default=0),
        "verdict": {"pass": len(clusters) >= FLOOR_CLUSTERS,
                    "margin": len(clusters) - FLOOR_CLUSTERS},
        "hard_kill_note": HARD_KILL_NOTE,
    }
    if rung is not None:
        report["rung"] = rung
    if config is not None:
        report["config"] = config.to_jsonable()
    assert_outcome_blind(report)
    return report


def run_ladder(pair_data: list[PairData]):
    """Counts-only cumulative loosening ladder. Evaluates rungs in
    order, stops at first >= STOP_CLUSTERS clusters; if none, accepts
    final rung only if >= FLOOR_CLUSTERS, else dies. No labels computed.
    Returns (ladder_report, selected_pair_data|None, final_pair_data,
    selected_rung|None, selected_config|None)."""
    rungs = []
    evaluated = []  # (name, config, pair_data, blind)
    for name, config in ladder_configs():
        rung_data = [with_config(pd_, config) for pd_ in pair_data]
        blind = build_blind_report(rung_data, rung=name, config=config)
        evaluated.append((name, config, rung_data, blind))
        rungs.append({
            "rung": name,
            "config": config.to_jsonable(),
            "pairs": {pair: {"events_in_period": row["events_in_period"],
                             "events_long": row["events_long"],
                             "events_short": row["events_short"]}
                      for pair, row in blind["pairs"].items()},
            "events_in_period": blind["events_in_period"],
            "clusters_in_period": blind["clusters_in_period"],
            "clusters_by_year": blind["clusters_by_year"],
            "clusters_by_usd_dir": blind["clusters_by_usd_dir"],
            "verdict": blind["verdict"],
        })
        if blind["clusters_in_period"] >= STOP_CLUSTERS:
            break
    counts = [r["clusters_in_period"] for r in rungs]
    selected_idx = select_rung(counts)
    # select_rung final-rung acceptance only applies if ladder ran to L6
    # or stopped early at >=STOP (handled by first-match). If truncated
    # early it is the stop rung; counts list aligns with evaluated.
    if selected_idx is not None:
        name, config, selected_data, _blind = evaluated[selected_idx]
    else:
        name, config, selected_data = None, None, None
    final_data = evaluated[-1][2]
    report = {
        "rule": "generator #2 blind loosening ladder, cumulative "
                "L1-L6, frozen 2026-12-24 (override, counts only)",
        "outcome_blind": True,
        "note": ("Counts only; no labels/returns computed during ladder "
                 "selection. Stop at first rung >= stop_clusters; else "
                 "accept final rung only if >= floor_clusters."),
        "floor_clusters": FLOOR_CLUSTERS,
        "stop_clusters": STOP_CLUSTERS,
        "period": {"period_start_utc": PERIOD_START.isoformat(),
                   "period_end_utc_exclusive": PERIOD_END.isoformat()},
        "window_bars": TIMEOUT_TRADING_HOURS,
        "rungs": rungs,
        "selected_rung": name,
        "accepted": selected_idx is not None,
        "verdict": {"pass": selected_idx is not None,
                    "margin": (counts[selected_idx] - FLOOR_CLUSTERS
                               if selected_idx is not None
                               else counts[-1] - FLOOR_CLUSTERS)},
        "hard_kill_note": HARD_KILL_NOTE,
    }
    assert_outcome_blind(report)
    return report, selected_data, final_data, name, config


# --------------------------------------------------------------------------
# Stage 2: labelling, baselines, meta-model (only if blind count passes)
# --------------------------------------------------------------------------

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
    labels: dict = field(default_factory=dict)  # baseline name -> Label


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


def label_pair_events(pd_: PairData) -> tuple[list[Event], dict]:
    bars_1h = pd_.bars_1h
    closes = [b.close for b in bars_1h]
    ema200 = ema_series(closes, 200)
    ema50 = ema_series(closes, 50)
    atr_all = atr_series(bars_1h, 14)
    rsi = rsi_series(bars_1h, 14)
    m1_starts = [b.start for b in pd_.m1]
    events: list[Event] = []
    meta = {"events_total": len(pd_.raw_events), "events_in_period": 0,
            "excluded_sealed_tail": 0, "censored": 0, "labelled": 0}
    for raw in pd_.raw_events:
        if not (PERIOD_START <= raw.signal_time < PERIOD_END):
            continue
        meta["events_in_period"] += 1
        idx, side, atr = raw.bar_index, raw.side, raw.atr
        deadline = raw.window_end
        if raw.window_truncated:
            meta["censored"] += 1
            continue
        if deadline >= PERIOD_END:
            meta["excluded_sealed_tail"] += 1
            continue
        labels = {}
        for name, label_side in (("rule_alone", side),
                                 ("always_long", 1),
                                 ("always_short", -1)):
            labels[name] = label_event(pd_.m1, m1_starts, label_side,
                                       raw.signal_time, atr,
                                       pd_.schedule, deadline)
        if any(v is None for v in labels.values()):
            meta["censored"] += 1
            continue
        bar = bars_1h[idx]
        e200 = ema200[idx] if ema200[idx] is not None else bar.close
        e50 = ema50[idx] if ema50[idx] is not None else bar.close
        atr50 = atr_all[idx - 50] if idx >= 50 and atr_all[idx - 50] else atr
        tick24 = statistics.fmean(
            b.volume for b in bars_1h[max(0, idx - 23):idx + 1]) or 1.0
        ranges6 = statistics.fmean(
            b.high - b.low for b in bars_1h[max(0, idx - 5):idx + 1])
        ranges50 = statistics.fmean(
            b.high - b.low for b in bars_1h[max(0, idx - 49):idx + 1]) or atr
        hour = raw.signal_time.hour + raw.signal_time.minute / 60.0
        dow = raw.signal_time.weekday()
        features = (
            [1.0 if pd_.pair == p else 0.0 for p in PAIRS]
            + [float(side)]
            + [1.0 if raw.session == s else 0.0 for s in SESSIONS]
            + [math.sin(2 * math.pi * hour / 24),
               math.cos(2 * math.pi * hour / 24),
               math.sin(2 * math.pi * dow / 7),
               math.cos(2 * math.pi * dow / 7),
               atr / PIP, atr / atr50,
               side * (bar.close - e200) / atr,
               side * (bar.close - e50) / atr,
               side * (e50 - e200) / atr,
               rsi[idx] if rsi[idx] is not None else 50.0,
               side * _slope_at(pd_.trend_4h, raw.signal_time, atr),
               side * _slope_at(pd_.trend_daily, raw.signal_time, atr),
               float(pd_.trend_4h.direction_at(raw.signal_time)),
               float(pd_.trend_daily.direction_at(raw.signal_time)),
               raw.prior24_range_atr, raw.atr_percentile,
               raw.breakout_strength_atr,
               math.log1p(bar.volume), bar.volume / tick24,
               (bar.high - bar.low) / atr,
               side * (bar.close - bar.open) / atr,
               side * (bar.close - closes[max(0, idx - 6)]) / atr,
               side * (bar.close - closes[max(0, idx - 24)]) / atr,
               raw.spread_pips, raw.spread_pips * PIP / atr,
               ranges6 / ranges50]
        )
        assert len(features) == len(FEATURE_NAMES)
        lab = labels["rule_alone"]
        outcome = "stop" if lab.outcome == "ambiguous" else lab.outcome
        events.append(Event(
            pair=pd_.pair, side=side, signal_time=raw.signal_time,
            deadline=deadline, features=features, outcome=outcome,
            net_r_1x=lab.net_r_1x, net_r_2x=lab.net_r_2x,
            cost_r_2x=raw.spread_pips * PIP / atr, labels=labels))
        meta["labelled"] += 1
    return events, meta


BASELINES = ("rule_alone", "always_long", "always_short", "no_trade")


def summarise(events: list[Event], baseline: str) -> dict:
    if baseline == "no_trade":
        return {"count": len(events), "outcomes": {"no_trade": len(events)},
                "target_rate": 0.0, "breakeven_target_rate": 0.3333,
                "mean_net_r_1x": 0.0, "mean_net_r_2x": 0.0,
                "total_net_r_1x": 0.0, "total_net_r_2x": 0.0}
    labels = [e.labels[baseline] for e in events]
    if not labels:
        return {"count": 0}
    outcomes: dict[str, int] = {}
    for lab in labels:
        outcomes[lab.outcome] = outcomes.get(lab.outcome, 0) + 1
    target_rate = outcomes.get("target", 0) / len(labels)
    return {
        "count": len(labels),
        "outcomes": {k: outcomes.get(k, 0) for k in
                     ("target", "stop", "ambiguous", "timeout")},
        "target_rate": round(target_rate, 4),
        "breakeven_target_rate": 0.3333,
        "target_rate_minus_breakeven": round(target_rate - 1.0 / 3.0, 4),
        "mean_net_r_1x": round(statistics.fmean(
            l.net_r_1x for l in labels), 4),
        "mean_net_r_2x": round(statistics.fmean(
            l.net_r_2x for l in labels), 4),
        "total_net_r_1x": round(sum(l.net_r_1x for l in labels), 2),
        "total_net_r_2x": round(sum(l.net_r_2x for l in labels), 2),
    }


def week_block_bootstrap(events: list[Event], baseline: str,
                         reps: int = BOOTSTRAP_REPS,
                         seed: int = BOOTSTRAP_SEED) -> dict:
    weeks: dict[datetime, list[float]] = {}
    for e in events:
        monday = (e.signal_time - timedelta(days=e.signal_time.weekday())
                  ).replace(hour=0, minute=0, second=0, microsecond=0)
        weeks.setdefault(monday, []).append(e.labels[baseline].net_r_2x)
    blocks = list(weeks.values())
    if not blocks:
        return {"weeks": 0}
    rng = random.Random(seed)
    means = []
    for _ in range(reps):
        total, n = 0.0, 0
        for _ in range(len(blocks)):
            block = blocks[rng.randrange(len(blocks))]
            total += sum(block)
            n += len(block)
        means.append(total / n)
    means.sort()
    return {"weeks": len(blocks), "reps": reps, "seed": seed,
            "mean_net_r_2x": round(statistics.fmean(
                e.labels[baseline].net_r_2x for e in events), 4),
            "ci95_low": round(means[int(0.025 * reps)], 4),
            "ci95_high": round(means[min(reps - 1, int(0.975 * reps))], 4),
            "share_reps_positive": round(
                sum(1 for m in means if m > 0) / reps, 4)}


def build_baselines(events: list[Event]) -> dict:
    out = {}
    for baseline in BASELINES:
        entry = {
            "pooled": summarise(events, baseline),
            "per_pair": {p: summarise([e for e in events if e.pair == p],
                                      baseline) for p in PAIRS},
            "per_year": {y: summarise(
                [e for e in events if str(e.signal_time.year) == y],
                baseline)
                for y in sorted({str(e.signal_time.year) for e in events})},
            "per_side": {
                "long": summarise([e for e in events if e.side == 1],
                                  baseline),
                "short": summarise([e for e in events if e.side == -1],
                                   baseline)},
        }
        if baseline != "no_trade" and events:
            entry["week_block_bootstrap_net_r_2x"] = \
                week_block_bootstrap(events, baseline)
        out[baseline] = entry
    return out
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
    """Trial-2 style, frozen: grid floor at 0 (never take model-negative
    trades), threshold maximising calibration endpoint subject to at
    least MIN_CALIB_TAKEN taken; abstain-all (None) if no grid point
    qualifies or best calibration endpoint <= 0."""
    best_threshold, best_endpoint = None, 0.0
    for threshold in THRESHOLD_GRID:
        taken = [e for e, s in zip(calib, scores) if s >= threshold]
        if len(taken) < MIN_CALIB_TAKEN:
            continue
        endpoint = sum(e.net_r_2x for e in taken) / len(calib)
        if endpoint > best_endpoint:
            best_threshold, best_endpoint = threshold, endpoint
    return best_threshold, best_endpoint


def run_folds(events: list[Event], model_factory=make_model,
              placebo: bool = False) -> dict:
    events = sorted(events, key=lambda e: e.signal_time)
    rng = random.Random(123 if placebo else SEED)
    folds = []
    total_taken_r2 = total_taken_r1 = rule_r2 = 0.0
    total_eligible = total_taken = 0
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


def build_stage2_report(pair_data: list[PairData], blind: dict,
                        model_factory=make_model, ladder: dict | None = None,
                        selected_rung: str | None = None,
                        config: GenConfig | None = None) -> dict:
    _model, model_name = model_factory()
    if _model is None:
        raise SystemExit(
            "lightgbm/scikit-learn not installed. Run:\n"
            "  pip install lightgbm scikit-learn")
    all_events: list[Event] = []
    pair_meta = {}
    for pd_ in pair_data:
        events, meta = label_pair_events(pd_)
        pair_meta[pd_.pair] = meta
        all_events.extend(events)
    all_events.sort(key=lambda e: e.signal_time)
    outcome_mix: dict[str, int] = {}
    for e in all_events:
        outcome_mix[e.outcome] = outcome_mix.get(e.outcome, 0) + 1
    result = run_folds(all_events, model_factory)
    placebo = run_folds(all_events, model_factory, placebo=True)
    gate_pass = bool(blind["verdict"]["pass"]
                     and result["alpha_gate"]["pass"])
    return {
        "generator": "generator #2: volatility-compression breakout, "
                     "frozen 2026-12-24",
        "model": model_name,
        "period": "2010-2024 labelled; test folds 2016-2024; "
                  "sealed 2025 excluded",
        "blind_stage": {"clusters_in_period": blind["clusters_in_period"],
                        "floor_clusters": FLOOR_CLUSTERS,
                        "pass": blind["verdict"]["pass"]},
        "ladder_rung": selected_rung,
        "ladder_config": config.to_jsonable() if config else None,
        "ladder": ({"rungs": [{"rung": r["rung"],
                               "events_in_period": r["events_in_period"],
                               "clusters_in_period":
                                   r["clusters_in_period"]}
                              for r in ladder["rungs"]],
                    "selected_rung": ladder["selected_rung"],
                    "accepted": ladder["accepted"]}
                   if ladder else None),
        "features": FEATURE_NAMES,
        "events_labelled": len(all_events),
        "outcome_mix": outcome_mix,
        "pairs": pair_meta,
        "baselines": build_baselines(all_events),
        "threshold_policy": "trial-2 style frozen: grid 0..0.60 step "
                            "0.05, floor at 0, calibration slice only, "
                            "min 10 calibration taken, abstain-all "
                            "allowed",
        "threshold_grid": list(THRESHOLD_GRID),
        "result": result,
        "placebo_shuffled_labels": {
            "taken": placebo["taken"],
            "primary_endpoint_2x_per_eligible":
                placebo["primary_endpoint_2x_per_eligible"],
            "alpha_gate_pass": placebo["alpha_gate"]["pass"]},
        "alpha_gate": {"clusters_at_least_360": blind["verdict"]["pass"],
                       "endpoint_positive":
                           result["alpha_gate"]["endpoint_positive"],
                       "taken_at_least_200":
                           result["alpha_gate"]["taken_at_least_200"],
                       "pass": gate_pass},
        "verdict": "ALPHA GATE PASS" if gate_pass else "ALPHA GATE FAIL",
        "hard_kill_note": HARD_KILL_NOTE,
        "note": "Research labels on mid prices, calibrated spreads; "
                "ambiguous counted as stop; timeout expected-R term 0. "
                "Not investment advice.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generator #2 vol-compression breakout: blind "
                    "loosening ladder, then baselines + meta-model.")
    parser.add_argument("csvs", nargs="+",
                        help="M1 CSV paths (all pairs, pooled)")
    parser.add_argument("--blind-only", action="store_true",
                        help="original frozen rule only: outcome-blind "
                             "cluster count, no labels computed")
    parser.add_argument("--ladder", action="store_true",
                        help="counts-only cumulative loosening ladder "
                             "L1-L6, writes gen2_ladder.json, no labels")
    parser.add_argument("--out-blind", default="gen2_blind.json")
    parser.add_argument("--out-ladder", default="gen2_ladder.json")
    parser.add_argument("--out-report", default="gen2_report.json")
    args = parser.parse_args(argv)
    pair_data = []
    for path in args.csvs:
        pair = Path(path).name.split("_M1_")[0]
        m1 = load_m1_csv(path)
        if not m1:
            print(f"No bars loaded from {path}.", file=sys.stderr)
            return 1
        print(f"{pair}: {len(m1)} M1 bars loaded")
        # Ladder/full modes regenerate per rung; skip base generation.
        pair_data.append(prepare_pair(m1, pair,
                                      generate=args.blind_only))
    if args.blind_only:
        blind = build_blind_report(pair_data, rung="L0",
                                   config=BASE_CONFIG)
        Path(args.out_blind).write_text(json.dumps(blind, indent=2))
        for pair, row in blind["pairs"].items():
            print(f"{pair}: events 2010-2024 = {row['events_in_period']} "
                  f"(long {row['events_long']}, short {row['events_short']})")
        verdict = "PASS" if blind["verdict"]["pass"] else "FAIL"
        print(f"\nBlind count: {blind['clusters_in_period']} pooled "
              f"clusters vs floor {FLOOR_CLUSTERS} -> {verdict} "
              f"(margin {blind['verdict']['margin']:+d})")
        print(f"Wrote {args.out_blind} (counts only, outcome-blind)")
        return 0
    # Ladder selection (counts only) for both --ladder and full mode.
    ladder, selected_data, final_data, rung, config = run_ladder(pair_data)
    Path(args.out_ladder).write_text(json.dumps(ladder, indent=2))
    for row in ladder["rungs"]:
        print(f"{row['rung']}: events={row['events_in_period']} "
              f"clusters={row['clusters_in_period']}")
    print(f"Wrote {args.out_ladder} (counts only, outcome-blind)")
    if rung is None:
        print(f"\nHARD KILL: ladder final rung "
              f"{ladder['rungs'][-1]['clusters_in_period']} clusters < "
              f"{FLOOR_CLUSTERS}; generator #2 discarded, no labels "
              f"computed, project stops.")
        # Blind record of final rung for the ledger.
        final_name, final_config = ladder_configs()[-1]
        blind = build_blind_report(final_data, rung=final_name,
                                   config=final_config)
        Path(args.out_blind).write_text(json.dumps(blind, indent=2))
        print(f"Wrote {args.out_blind} (final rung, outcome-blind)")
        return 0
    print(f"Selected rung {rung} "
          f"({ladder['rungs'][-1]['clusters_in_period']} clusters); "
          f"config refrozen for labelling/meta-model.")
    if args.ladder:
        return 0
    blind = build_blind_report(selected_data, rung=rung, config=config)
    Path(args.out_blind).write_text(json.dumps(blind, indent=2))
    print(f"Wrote {args.out_blind} (selected rung, outcome-blind)")
    model, _name = make_model()
    if model is None:
        print("lightgbm/scikit-learn not installed. Run:\n"
              "  pip install lightgbm scikit-learn", file=sys.stderr)
        return 2
    report = build_stage2_report(selected_data, blind, ladder=ladder,
                                 selected_rung=rung, config=config)
    Path(args.out_report).write_text(json.dumps(report, indent=2))
    base = report["baselines"]["rule_alone"]["pooled"]
    print(f"\nRung {rung}: labelled events {report['events_labelled']}  "
          f"rule-alone target_rate={base.get('target_rate')} "
          f"meanR 1x={base.get('mean_net_r_1x')} "
          f"2x={base.get('mean_net_r_2x')}")
    result = report["result"]
    for fold in result["folds"]:
        print(f"{fold['test_year']}: eligible={fold['eligible']} "
              f"threshold={fold['threshold']} taken={fold['taken']} "
              f"endpoint2x={fold['endpoint_2x_per_eligible']} "
              f"rule2x={fold['rule_alone_mean_net_r_2x']}")
    print(f"\nTaken {result['taken']} / "
          f"{result['eligible_test_opportunities']} endpoint 2x per "
          f"eligible = {result['primary_endpoint_2x_per_eligible']} "
          f"(rule-alone "
          f"{result['rule_alone_endpoint_2x_per_eligible']})")
    print(f"Placebo endpoint = "
          f"{report['placebo_shuffled_labels']['primary_endpoint_2x_per_eligible']}")
    print(f"{report['verdict']}  (rung {rung}; gate: clusters>=360, "
          f"endpoint>0, taken>=200)")
    if not report["alpha_gate"]["pass"]:
        print("HARD KILL: generator #2 discarded, project stops, "
              "no candidate #3.")
    print(f"Wrote {args.out_report}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
