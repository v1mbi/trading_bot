#!/usr/bin/env python3
"""EUR/USD vertical slice: plan Gates 0-1, end to end, stdlib only.

Pipeline (single pair, 1H primary, frozen trend-pullback rule):
  1. Load local EUR_USD M1 CSV (time,open,high,low,close,volume; UTC;
     OANDA mid prices, volume = tick count). Missing minute = no bar,
     never forward-filled.
  2. Canonical resample M1 -> 1H / 4H / daily, NY 17:00 anchored, with
     coverage gates (1H eligible at >=80% minute coverage and a bar in
     the final 5 minutes of the hour).
  3. Indicators on completed eligible bars: EMA50/EMA200 (SMA-seeded),
     Wilder ATR(14), Wilder RSI(14).
  4. Frozen trend-pullback event generation (plan section 7A summary):
     4H + daily EMA50 trend agreement, pullback to within 0.25xATR of the
     1H EMA200 with RSI dip below 45 (long; mirrored 55 for shorts),
     depth 0.5-2.0xATR, trigger = bullish/bearish close beyond prior
     bar's high/low within 6 bars, 4-bar cooldown.
  5. Outcome-blind event counts + gate-by-gate attrition (computed and
     reported before any label is looked at).
  6. Triple-barrier labels: entry next present M1 open after the trigger
     hour closes, +/- half the assumed spread; +2xATR target, -1xATR
     stop, 48 trading-hour timeout; same-minute double touch = -1R
     (ambiguous, conservative); gap-through fills at the gapping open.
  7. Baseline ladder on identical events: rule-alone net R at 1x and 2x
     assumed costs, always-long and always-short on the same events.

This is research tooling, not investment advice. Labels are research
labels on mid prices with an assumed spread, not executable outcomes.

Usage:
  python3 slice.py EUR_USD_M1_2010_to_present.csv --out report.json
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
PIP = 0.0001
ASSUMED_SPREAD_PIPS = 0.8          # EUR/USD liquid-hours assumed spread
MIN_COVERAGE = 0.8                 # 1H eligibility: >=80% of 60 minutes
FRESH_FINAL_MINUTES = 5            # ... and a bar in the final 5 minutes
COOLDOWN_BARS = 4
TIMEOUT_TRADING_HOURS = 48


# --------------------------------------------------------------------------
# Data structures
# --------------------------------------------------------------------------

@dataclass
class Bar:
    start: datetime                # UTC, bar open time
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0
    minutes: int = 1               # M1 bars aggregated into this bar
    expected_minutes: int = 1
    last_minute: datetime | None = None  # start of final M1 bar inside

    @property
    def end(self) -> datetime:
        return self.start + timedelta(minutes=self.expected_minutes)

    @property
    def coverage(self) -> float:
        return self.minutes / self.expected_minutes if self.expected_minutes else 0.0


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------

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
            bars.append(Bar(
                start=parse_time(row["time"]),
                open=float(row["open"]), high=float(row["high"]),
                low=float(row["low"]), close=float(row["close"]),
                volume=float(row.get("volume") or 0),
                minutes=1, expected_minutes=1,
                last_minute=parse_time(row["time"]),
            ))
    bars.sort(key=lambda b: b.start)
    # Drop exact duplicate timestamps, keep first.
    deduped: list[Bar] = []
    seen: set[datetime] = set()
    for bar in bars:
        if bar.start not in seen:
            seen.add(bar.start)
            deduped.append(bar)
    return deduped


# --------------------------------------------------------------------------
# Canonical resampling, NY 17:00 anchored
# --------------------------------------------------------------------------

def _anchor_start_utc(ts: datetime) -> datetime:
    """Most recent NY 17:00 at or before ts, as a UTC datetime."""
    ny = ts.astimezone(NY)
    anchor_date = ny.date() if ny.hour >= 17 else ny.date() - timedelta(days=1)
    anchor_ny = datetime(anchor_date.year, anchor_date.month, anchor_date.day,
                         17, 0, tzinfo=NY)
    return anchor_ny.astimezone(timezone.utc)


def bucket_start(ts: datetime, hours: int) -> datetime:
    """Start of the `hours`-long bucket containing ts, NY 17:00 anchored.

    For hours=1 this is the clock hour; for 4 it gives 17/21/01/05/09/13
    NY starts; for 24 the NY trading day. Elapsed time is measured in real
    seconds from the anchor, so DST transitions do not shift buckets.
    """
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
    if bar.coverage < min_coverage:
        return False
    if bar.last_minute is None:
        return False
    # Freshness: a present minute within the final minutes of the hour.
    fresh_from = bar.end - timedelta(minutes=FRESH_FINAL_MINUTES)
    return bar.last_minute >= fresh_from


# --------------------------------------------------------------------------
# Indicators (completed bars only, causal)
# --------------------------------------------------------------------------

def ema_series(values: list[float], period: int) -> list[float | None]:
    """EMA with SMA seed over the first `period` values; None during warmup."""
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
    """Wilder ATR; SMA seed of first `period` true ranges."""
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
    """Wilder RSI on closes; 100 when average loss is zero (and gain > 0)."""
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


# --------------------------------------------------------------------------
# Trend state from higher timeframes
# --------------------------------------------------------------------------

@dataclass
class TrendSeries:
    """Completed-bar EMA50 trend lookup: value known only after bar end."""
    bars: list[Bar]
    ema50: list[float | None]

    def direction_at(self, when: datetime) -> int:
        """+1 up, -1 down, 0 unknown/no trend, using last bar ended <= when.

        Requires close vs EMA50 and EMA50 slope over 6 bars to agree.
        """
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
# Frozen trend-pullback event generation (section 7A summary)
# --------------------------------------------------------------------------

@dataclass
class Event:
    side: int                      # +1 long, -1 short
    trigger_index: int             # index into eligible 1H bars
    trigger_time: datetime         # trigger bar end (decision time)
    atr: float
    setup_index: int


@dataclass
class Attrition:
    eligible_1h_bars: int = 0
    indicator_ready_bars: int = 0
    trend_pass_bars: int = 0
    pullback_pass_bars: int = 0
    setups_armed: int = 0
    setups_expired_or_invalidated: int = 0
    events: int = 0
    events_long: int = 0
    events_short: int = 0
    events_by_year: dict = field(default_factory=dict)


def generate_events(bars_1h: list[Bar], trend_4h: TrendSeries,
                    trend_daily: TrendSeries) -> tuple[list[Event], Attrition]:
    """State machine per side: IDLE -> ARMED (pullback) -> event on trigger.

    Long rules (shorts mirrored, RSI threshold 55):
      trend: 4H and daily direction both +1 at the 1H bar close.
      pullback (arm): low <= EMA200 + 0.25*ATR, close >= EMA200 - 0.5*ATR,
        RSI dipped <45 within the last 6 bars, depth from the prior
        24-bar swing high to the recent pullback low within 0.5-2.0*ATR.
      trigger: within 6 bars of arming, bullish close (close > open)
        above the prior bar's high, trend intact, close >= EMA200-0.5*ATR.
      invalidation/expiry: close < EMA200 - 0.5*ATR, trend lost, or
        6 bars pass without a trigger. 4-bar cooldown after each event.
    """
    closes = [b.close for b in bars_1h]
    ema200 = ema_series(closes, 200)
    atr = atr_series(bars_1h, 14)
    rsi = rsi_series(bars_1h, 14)
    attrition = Attrition(eligible_1h_bars=len(bars_1h))
    events: list[Event] = []
    armed: dict[int, dict] = {}    # side -> {setup_index, expires_index}
    cooldown_until = -1

    for i, bar in enumerate(bars_1h):
        if ema200[i] is None or atr[i] is None or rsi[i] is None or i < 24:
            continue
        attrition.indicator_ready_bars += 1
        direction_4h = trend_4h.direction_at(bar.end)
        direction_daily = trend_daily.direction_at(bar.end)
        trend_side = direction_4h if direction_4h == direction_daily else 0
        if trend_side != 0:
            attrition.trend_pass_bars += 1

        # Expire / invalidate armed setups first.
        for side in list(armed):
            setup = armed[side]
            invalid = (
                trend_side != side
                or (side == 1 and bar.close < ema200[i] - 0.5 * atr[i])
                or (side == -1 and bar.close > ema200[i] + 0.5 * atr[i])
                or i > setup["expires_index"]
            )
            if invalid:
                del armed[side]
                attrition.setups_expired_or_invalidated += 1

        # Trigger check (before arming a new setup on the same bar).
        triggered = False
        if i > cooldown_until:
            for side in list(armed):
                prior = bars_1h[i - 1]
                if side == 1:
                    hit = bar.close > bar.open and bar.close > prior.high
                else:
                    hit = bar.close < bar.open and bar.close < prior.low
                if hit and trend_side == side:
                    events.append(Event(side=side, trigger_index=i,
                                        trigger_time=bar.end, atr=atr[i],
                                        setup_index=armed[side]["setup_index"]))
                    attrition.events += 1
                    if side == 1:
                        attrition.events_long += 1
                    else:
                        attrition.events_short += 1
                    year = str(bar.end.year)
                    attrition.events_by_year[year] = (
                        attrition.events_by_year.get(year, 0) + 1)
                    del armed[side]
                    cooldown_until = i + COOLDOWN_BARS
                    triggered = True
                    break
        if triggered or trend_side == 0 or i <= cooldown_until:
            continue
        if trend_side in armed:
            continue

        # Pullback (arm) check for the trend side.
        side = trend_side
        recent_rsi = [r for r in rsi[max(0, i - 5):i + 1] if r is not None]
        if side == 1:
            swing = max(b.high for b in bars_1h[i - 24:i])
            pullback_low = min(b.low for b in bars_1h[max(0, i - 5):i + 1])
            depth = swing - pullback_low
            pullback = (
                bar.low <= ema200[i] + 0.25 * atr[i]
                and bar.close >= ema200[i] - 0.5 * atr[i]
                and recent_rsi and min(recent_rsi) < 45.0
                and 0.5 * atr[i] <= depth <= 2.0 * atr[i]
            )
        else:
            swing = min(b.low for b in bars_1h[i - 24:i])
            pullback_high = max(b.high for b in bars_1h[max(0, i - 5):i + 1])
            depth = pullback_high - swing
            pullback = (
                bar.high >= ema200[i] - 0.25 * atr[i]
                and bar.close <= ema200[i] + 0.5 * atr[i]
                and recent_rsi and max(recent_rsi) > 55.0
                and 0.5 * atr[i] <= depth <= 2.0 * atr[i]
            )
        if pullback:
            attrition.pullback_pass_bars += 1
            attrition.setups_armed += 1
            armed[side] = {"setup_index": i, "expires_index": i + 6}

    return events, attrition


# --------------------------------------------------------------------------
# Triple-barrier labelling on M1 bars
# --------------------------------------------------------------------------

@dataclass
class Label:
    outcome: str                   # target | stop | ambiguous | timeout
    net_r_1x: float
    net_r_2x: float
    entry_time: datetime
    exit_time: datetime


def label_event(m1: list[Bar], m1_starts: list[datetime], side: int,
                decision_time: datetime, atr: float,
                spread_pips: float = ASSUMED_SPREAD_PIPS,
                timeout_deadline: datetime | None = None) -> Label | None:
    """Label one event. Entry: next present M1 open at/after decision_time,
    adjusted by half the assumed spread against the trader. Exit prices
    likewise carry half-spread. Returns None if censored (data ends
    before any barrier/timeout)."""
    import bisect
    idx = bisect.bisect_left(m1_starts, decision_time)
    if idx >= len(m1) or atr <= 0:
        return None
    half = spread_pips * PIP / 2.0
    entry_bar = m1[idx]
    entry = entry_bar.open + side * half
    target = entry + side * 2.0 * atr
    stop = entry - side * 1.0 * atr
    if timeout_deadline is None:
        timeout_deadline = entry_bar.start + timedelta(
            hours=TIMEOUT_TRADING_HOURS)

    def make_label(outcome: str, exit_mid: float, exit_time: datetime) -> Label:
        exit_price = exit_mid - side * half
        net_r = side * (exit_price - entry) / atr
        # 2x costs: one extra full spread round trip vs the 1x label.
        extra = spread_pips * PIP / atr
        return Label(outcome=outcome, net_r_1x=net_r,
                     net_r_2x=net_r - extra,
                     entry_time=entry_bar.start, exit_time=exit_time)

    for bar in m1[idx:]:
        if bar.start > timeout_deadline:
            break
        # Gap-through: the open is already beyond a barrier.
        if side == 1:
            gap_target = bar.open >= target + half
            gap_stop = bar.open <= stop + half
            hit_target = bar.high - half >= target
            hit_stop = bar.low - half <= stop
        else:
            gap_target = bar.open <= target - half
            gap_stop = bar.open >= stop - half
            hit_target = bar.low + half <= target
            hit_stop = bar.high + half >= stop
        if bar is not entry_bar and (gap_target or gap_stop):
            outcome = "target" if gap_target else "stop"
            return make_label(outcome, bar.open, bar.start)
        if hit_target and hit_stop:
            # Same-minute double touch: ambiguous, conservative -1R.
            label = make_label("ambiguous", stop + side * half, bar.start)
            label.net_r_1x = -1.0
            label.net_r_2x = -1.0 - spread_pips * PIP / atr
            return label
        if hit_target:
            return make_label("target", target + side * half, bar.start)
        if hit_stop:
            return make_label("stop", stop + side * half, bar.start)
        if bar.end >= timeout_deadline:
            return make_label("timeout", bar.close, bar.end)
    return None  # censored: ran out of data


def timeout_deadline_for(event: Event, bars_1h: list[Bar]) -> datetime:
    """End of the 48th eligible 1H bar after the trigger bar.

    Counting eligible trading hours (not wall-clock) is what makes the
    48-trading-hour timeout skip weekends. Falls back to wall-clock
    +48h if fewer than 48 eligible bars remain (label then likely
    censored)."""
    idx = event.trigger_index + TIMEOUT_TRADING_HOURS
    if idx < len(bars_1h):
        return bars_1h[idx].end
    return event.trigger_time + timedelta(hours=TIMEOUT_TRADING_HOURS)


# --------------------------------------------------------------------------
# Baseline ladder
# --------------------------------------------------------------------------

def summarise_labels(labels: list[Label]) -> dict:
    if not labels:
        return {"count": 0}
    outcomes: dict[str, int] = {}
    for label in labels:
        outcomes[label.outcome] = outcomes.get(label.outcome, 0) + 1
    return {
        "count": len(labels),
        "outcomes": outcomes,
        "target_rate": round(outcomes.get("target", 0) / len(labels), 4),
        "mean_net_r_1x": round(statistics.fmean(l.net_r_1x for l in labels), 4),
        "mean_net_r_2x": round(statistics.fmean(l.net_r_2x for l in labels), 4),
        "total_net_r_1x": round(sum(l.net_r_1x for l in labels), 2),
        "total_net_r_2x": round(sum(l.net_r_2x for l in labels), 2),
    }


def run_slice(m1: list[Bar], spread_pips: float = ASSUMED_SPREAD_PIPS) -> dict:
    bars_1h_all = resample(m1, 1)
    bars_1h = [b for b in bars_1h_all if is_eligible_1h(b)]
    trend_4h = make_trend(resample(m1, 4), min_minutes=120)
    trend_daily = make_trend(resample(m1, 24), min_minutes=300)

    # Outcome-blind stage: events + attrition before any label exists.
    events, attrition = generate_events(bars_1h, trend_4h, trend_daily)

    m1_starts = [b.start for b in m1]
    rule_labels: list[Label] = []
    always_long: list[Label] = []
    always_short: list[Label] = []
    censored = 0
    for event in events:
        deadline = timeout_deadline_for(event, bars_1h)
        label = label_event(m1, m1_starts, event.side, event.trigger_time,
                            event.atr, spread_pips, deadline)
        if label is None:
            censored += 1
            continue
        rule_labels.append(label)
        long_label = label_event(m1, m1_starts, 1, event.trigger_time,
                                 event.atr, spread_pips, deadline)
        short_label = label_event(m1, m1_starts, -1, event.trigger_time,
                                  event.atr, spread_pips, deadline)
        if long_label is not None:
            always_long.append(long_label)
        if short_label is not None:
            always_short.append(short_label)

    return {
        "data": {
            "m1_bars": len(m1),
            "first_bar_utc": m1[0].start.isoformat() if m1 else None,
            "last_bar_utc": m1[-1].start.isoformat() if m1 else None,
            "resampled_1h_bars": len(bars_1h_all),
            "eligible_1h_bars": len(bars_1h),
            "ineligible_1h_bars": len(bars_1h_all) - len(bars_1h),
        },
        "assumptions": {
            "pair": "EUR_USD",
            "price_type": "mid (OANDA price=M), volume=tick count",
            "assumed_spread_pips": spread_pips,
            "barriers_atr": {"target": 2.0, "stop": 1.0},
            "timeout_trading_hours": TIMEOUT_TRADING_HOURS,
            "min_1h_coverage": MIN_COVERAGE,
        },
        "outcome_blind": {
            "eligible_1h_bars": attrition.eligible_1h_bars,
            "indicator_ready_bars": attrition.indicator_ready_bars,
            "trend_pass_bars": attrition.trend_pass_bars,
            "pullback_pass_bars": attrition.pullback_pass_bars,
            "setups_armed": attrition.setups_armed,
            "setups_expired_or_invalidated":
                attrition.setups_expired_or_invalidated,
            "events": attrition.events,
            "events_long": attrition.events_long,
            "events_short": attrition.events_short,
            "events_by_year": dict(sorted(attrition.events_by_year.items())),
        },
        "labels": {"labelled": len(rule_labels), "censored": censored},
        "baselines": {
            "rule_alone": summarise_labels(rule_labels),
            "always_long_same_events": summarise_labels(always_long),
            "always_short_same_events": summarise_labels(always_short),
            "no_trade": {"count": len(rule_labels), "mean_net_r_1x": 0.0,
                         "mean_net_r_2x": 0.0},
        },
        "note": ("Research labels on mid prices with assumed spread; "
                 "not executable outcomes or investment advice. "
                 "Gate 0B minimum-event checks and fold structure are "
                 "applied on top of these outcome-blind counts."),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv", help="EUR_USD M1 CSV path")
    parser.add_argument("--out", default="report.json")
    parser.add_argument("--spread-pips", type=float,
                        default=ASSUMED_SPREAD_PIPS,
                        help="assumed spread in pips (default 0.8)")
    args = parser.parse_args(argv)
    m1 = load_m1_csv(args.csv)
    if not m1:
        print("No bars loaded.", file=sys.stderr)
        return 1
    report = run_slice(m1, spread_pips=args.spread_pips)
    Path(args.out).write_text(json.dumps(report, indent=2))
    blind = report["outcome_blind"]
    rule = report["baselines"]["rule_alone"]
    print(f"M1 bars: {report['data']['m1_bars']}  "
          f"eligible 1H: {report['data']['eligible_1h_bars']}")
    print(f"Outcome-blind events: {blind['events']} "
          f"(long {blind['events_long']}, short {blind['events_short']}) "
          f"from {blind['setups_armed']} armed setups")
    print(f"Rule-alone: {rule}")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
