#!/usr/bin/env python3
"""Baseline ladder (next evidence rung), v2 rule, 2010-2024 only.

v2 = frozen section-7A trend-pullback, depth cap removed only
(Gate 0B PASS: 593 pooled clusters vs floor 360).
Events with signal in [2010-01-01, 2025-01-01) UTC only; sealed 2025+
holdout is never touched -- events whose 48-trading-hour timeout would
resolve on/after 2025-01-01 are excluded and counted, not labelled.

Each event labelled triple-barrier: +2xATR(14) target / -1xATR stop /
48 trading-hour timeout (end of 48th eligible 1H bar after trigger).
Entry next present M1 open after trigger hour closes, +/- half the
calibrated session spread; exit likewise half-spread of the exit
minute's session. Same-minute double touch = ambiguous, -1R
(conservative). Gap-through fills at the gapping open (executable).
Costs: 1x = calibrated spread; 2x = 1x minus one extra round-trip
spread cost ((entry+exit spread)/2 in R).

Calibrated spreads: spread_calibration.json 2026-12-24, OANDA BA
2019-2024 sampled months, raise-only recommended_pips per session
bucket (NY-time buckets identical to calibrate_spreads.py).

Baselines on identical events: rule-alone, always-long, always-short,
no-trade. Week-block bootstrap CI (seed 42) for pooled mean net R 2x.

RESEARCH LABELS on mid prices with assumed/calibrated spread -- not
executable outcomes, not investment advice.

Usage:
  python3 baselines.py AUD_USD_M1_2010_to_present.csv EUR_USD_M1_2010_to_present.csv GBP_USD_M1_2010_to_present.csv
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
                    counts.event_list.append((i, side))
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
# Events + baselines
# --------------------------------------------------------------------------

@dataclass
class Trade:
    pair: str
    event_side: int
    signal_time: datetime
    labels: dict            # baseline name -> Label


def trades_for_pair(m1: list[Bar], pair: str) -> tuple[list[Trade], dict]:
    bars_1h = [b for b in resample(m1, 1) if is_eligible_1h(b)]
    trend_4h = make_trend(resample(m1, 4), min_minutes=120)
    trend_daily = make_trend(resample(m1, 24), min_minutes=300)
    prep = prepare(bars_1h, trend_4h, trend_daily)
    counts = run_variant(prep, V2)
    schedule = SpreadSchedule(pair)
    m1_starts = [b.start for b in m1]
    trades: list[Trade] = []
    meta = {"m1_bars": len(m1), "eligible_1h_bars": len(bars_1h),
            "armed": counts.armed, "events_total": counts.events,
            "events_in_period": 0, "excluded_sealed_tail": 0,
            "censored": 0, "labelled": 0}
    for idx, side in counts.event_list:
        signal = bars_1h[idx].end
        if not (PERIOD_START <= signal < PERIOD_END):
            continue
        meta["events_in_period"] += 1
        end_idx = idx + TIMEOUT_TRADING_HOURS
        if end_idx >= len(bars_1h):
            meta["censored"] += 1
            continue
        deadline = bars_1h[end_idx].end
        if deadline >= PERIOD_END:
            # Would resolve inside sealed 2025+: exclude, never label.
            meta["excluded_sealed_tail"] += 1
            continue
        atr = prep.atr[idx]
        labels = {}
        for name, label_side in (("rule_alone", side),
                                 ("always_long", 1),
                                 ("always_short", -1)):
            labels[name] = label_event(m1, m1_starts, label_side, signal,
                                       atr, schedule, deadline)
        if any(v is None for v in labels.values()):
            meta["censored"] += 1
            continue
        trades.append(Trade(pair=pair, event_side=side,
                            signal_time=signal, labels=labels))
        meta["labelled"] += 1
    return trades, meta


def summarise(trades: list[Trade], baseline: str) -> dict:
    if baseline == "no_trade":
        return {"count": len(trades),
                "outcomes": {"no_trade": len(trades)},
                "target_rate": 0.0, "breakeven_target_rate": 0.3333,
                "target_rate_minus_breakeven": -0.3333,
                "mean_net_r_1x": 0.0, "mean_net_r_2x": 0.0,
                "total_net_r_1x": 0.0, "total_net_r_2x": 0.0}
    labels = [t.labels[baseline] for t in trades]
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
        "mean_net_r_1x": round(statistics.fmean(l.net_r_1x for l in labels), 4),
        "mean_net_r_2x": round(statistics.fmean(l.net_r_2x for l in labels), 4),
        "total_net_r_1x": round(sum(l.net_r_1x for l in labels), 2),
        "total_net_r_2x": round(sum(l.net_r_2x for l in labels), 2),
    }


def week_block_bootstrap(trades: list[Trade], baseline: str,
                         reps: int = BOOTSTRAP_REPS,
                         seed: int = BOOTSTRAP_SEED) -> dict:
    """Resample ISO weeks (signal week) with replacement; statistic =
    mean net R 2x over events in sampled weeks. Percentile 95% CI."""
    weeks: dict[datetime, list[float]] = {}
    for t in trades:
        monday = (t.signal_time - timedelta(days=t.signal_time.weekday())
                  ).replace(hour=0, minute=0, second=0, microsecond=0)
        weeks.setdefault(monday, []).append(t.labels[baseline].net_r_2x)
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
    return {
        "weeks": len(blocks), "reps": reps, "seed": seed,
        "mean_net_r_2x": round(statistics.fmean(
            t.labels[baseline].net_r_2x for t in trades), 4),
        "ci95_low": round(means[int(0.025 * reps)], 4),
        "ci95_high": round(means[min(reps - 1, int(0.975 * reps))], 4),
        "share_reps_positive": round(
            sum(1 for m in means if m > 0) / reps, 4),
    }


BASELINES = ("rule_alone", "always_long", "always_short", "no_trade")


def build_report(pair_inputs: list[tuple[str, list[Bar]]]) -> dict:
    all_trades: list[Trade] = []
    pair_meta = {}
    for pair, m1 in pair_inputs:
        trades, meta = trades_for_pair(m1, pair)
        pair_meta[pair] = meta
        all_trades.extend(trades)
    all_trades.sort(key=lambda t: t.signal_time)
    pairs = sorted({t.pair for t in all_trades})
    years = sorted({str(t.signal_time.year) for t in all_trades})
    report = {
        "rule": "v2: frozen 7A trend-pullback, depth cap removed only",
        "period": {"start_utc": PERIOD_START.isoformat(),
                   "end_utc_exclusive": PERIOD_END.isoformat(),
                   "sealed_holdout": "2025+ excluded; events resolving "
                                     "on/after 2025-01-01 excluded unlabelled"},
        "assumptions": {
            "price_type": "mid (OANDA price=M), volume=tick count",
            "barriers_atr": {"target": 2.0, "stop": 1.0},
            "timeout_trading_hours": TIMEOUT_TRADING_HOURS,
            "entry": "next present M1 open after trigger hour, "
                     "+/- half calibrated session spread",
            "ambiguous_same_minute": "-1R conservative",
            "gap_through": "fills at gapping open (executable)",
            "costs": "1x calibrated spread; 2x minus extra round-trip "
                     "spread ((entry+exit)/2 pips in R)",
            "spread_pips_recommended": SPREAD_PIPS,
            "spread_source": "spread_calibration.json 2026-12-24, OANDA BA "
                             "2019-2024 sampled months, raise-only",
        },
        "pairs": pair_meta,
        "events_labelled": len(all_trades),
        "baselines": {},
        "note": ("Research labels on mid prices with calibrated spread; "
                 "not executable outcomes or investment advice. "
                 "Target-rate breakeven 33.3% is the no-edge rate for "
                 "+2/-1 barriers before costs/timeouts."),
    }
    for baseline in BASELINES:
        entry = {
            "pooled": summarise(all_trades, baseline),
            "per_pair": {p: summarise([t for t in all_trades
                                       if t.pair == p], baseline)
                         for p in pairs},
            "per_year": {y: summarise(
                [t for t in all_trades if str(t.signal_time.year) == y],
                baseline) for y in years},
            "per_event_side": {
                "long_events": summarise(
                    [t for t in all_trades if t.event_side == 1], baseline),
                "short_events": summarise(
                    [t for t in all_trades if t.event_side == -1], baseline),
            },
        }
        if baseline != "no_trade":
            entry["week_block_bootstrap_net_r_2x"] = \
                week_block_bootstrap(all_trades, baseline)
        report["baselines"][baseline] = entry
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csvs", nargs="+", help="M1 CSV paths (all pairs)")
    parser.add_argument("--out", default="baselines_report.json")
    args = parser.parse_args(argv)
    pair_inputs = []
    for path in args.csvs:
        pair = Path(path).name.split("_M1_")[0]
        m1 = load_m1_csv(path)
        if not m1:
            print(f"No bars loaded from {path}.", file=sys.stderr)
            return 1
        print(f"{pair}: {len(m1)} M1 bars loaded")
        pair_inputs.append((pair, m1))
    report = build_report(pair_inputs)
    Path(args.out).write_text(json.dumps(report, indent=2))
    print(f"\nLabelled events 2010-2024: {report['events_labelled']}")
    for name in BASELINES:
        pooled = report["baselines"][name]["pooled"]
        print(f"{name:14s} n={pooled.get('count', 0)} "
              f"target_rate={pooled.get('target_rate')} "
              f"meanR 1x={pooled.get('mean_net_r_1x')} "
              f"2x={pooled.get('mean_net_r_2x')} "
              f"totalR 2x={pooled.get('total_net_r_2x')}")
    boot = report["baselines"]["rule_alone"]["week_block_bootstrap_net_r_2x"]
    print(f"Rule-alone week-block bootstrap 2x: mean {boot.get('mean_net_r_2x')} "
          f"95% CI [{boot.get('ci95_low')}, {boot.get('ci95_high')}] "
          f"({boot.get('weeks')} weeks, seed {BOOTSTRAP_SEED})")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
