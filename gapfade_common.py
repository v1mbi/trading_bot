#!/usr/bin/env python3
"""Shared frozen definitions: index overnight-gap fade study.

Frozen 2026-12-25 before any index data download. Amendments void study.
Stdlib only.
"""
from __future__ import annotations

import csv
import hashlib
import math
import random
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

# Candidate OANDA instrument names (naming convention INSTRUMENT_CCY;
# availability on iyeni's practice account is UNVERIFIED - download/audit
# handle missing instruments blindly and record them unavailable).
INDICES = {
    # instrument: (tz, cash_open, cash_close, assumed_spread_points)
    "NAS100_USD": ("America/New_York", time(9, 30), time(16, 0), 2.0),
    "SPX500_USD": ("America/New_York", time(9, 30), time(16, 0), 0.6),
    "US30_USD": ("America/New_York", time(9, 30), time(16, 0), 3.0),
    "DE30_EUR": ("Europe/Berlin", time(9, 0), time(17, 30), 1.5),
    "FR40_EUR": ("Europe/Paris", time(9, 0), time(17, 30), 1.5),
    "UK100_GBP": ("Europe/London", time(8, 0), time(16, 30), 1.5),
    "JP225_USD": ("Asia/Tokyo", time(9, 0), time(15, 0), 8.0),
    "AU200_AUD": ("Australia/Sydney", time(10, 0), time(16, 0), 2.0),
}
GAP_MIN_ATR = 0.5
TARGET_ATR, STOP_ATR = 1.5, 1.0
TIMEOUT_HOURS = 24          # wall-clock from decision (CFD trades ~24h)
DECISION_AFTER_OPEN_MIN = 60
FINANCING_ANNUAL = 0.08     # conservative CFD financing debit, both sides
MIN_TAKEN = 800
PLACEBO_REPS, SEED = 9999, 42
PERIOD = (date(2010, 1, 1), date(2025, 1, 1))  # end exclusive


@dataclass
class Bar:
    ts: datetime
    o: float
    h: float
    l: float
    c: float


def prereg_hash(path="INDEX_GAPFADE_PREREGISTRATION.md") -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def session_times(instrument: str, day: date):
    """(decision_utc, cash_close_utc) for a local session date, DST-aware."""
    tz_name, open_t, close_t, _ = INDICES[instrument]
    tz = ZoneInfo(tz_name)
    decision = datetime.combine(day, open_t, tz) + timedelta(
        minutes=DECISION_AFTER_OPEN_MIN)
    close = datetime.combine(day, close_t, tz)
    return (decision.astimezone(timezone.utc),
            close.astimezone(timezone.utc))


def prev_weekday(day: date) -> date:
    day -= timedelta(days=1)
    while day.weekday() >= 5:
        day -= timedelta(days=1)
    return day


def load_m1(path) -> list[Bar]:
    bars = []
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            ts = datetime.fromisoformat(
                row["time"].replace("Z", "+00:00"))
            bars.append(Bar(ts, float(row["open"]), float(row["high"]),
                            float(row["low"]), float(row["close"])))
    # Reject, never silently repair: a duplicated month appended after a
    # crash/resume (rows flushed before checkpoint saved) must stop the
    # audit/scorer, not quietly double-count bars.
    for prev, cur in zip(bars, bars[1:]):
        if cur.ts <= prev.ts:
            raise ValueError(
                f"duplicate/out-of-order bar {cur.ts.isoformat()} "
                f"after {prev.ts.isoformat()} in {path}")
    return bars


def last_close_before(bars, ts, max_age_min=10, times=None):
    """Close of last bar starting at/before ts, None if stale/missing."""
    import bisect
    if times is None:
        times = [b.ts for b in bars]
    idx = bisect.bisect_right(times, ts) - 1
    if idx < 0:
        return None
    bar = bars[idx]
    if (ts - bar.ts) > timedelta(minutes=max_age_min):
        return None
    return bar.c


def hourly_bars(bars):
    hourly = {}
    for b in bars:
        key = b.ts.replace(minute=0, second=0, microsecond=0)
        cur = hourly.get(key)
        if cur is None:
            hourly[key] = [b.o, b.h, b.l, b.c]
        else:
            cur[1] = max(cur[1], b.h)
            cur[2] = min(cur[2], b.l)
            cur[3] = b.c
    keys = sorted(hourly)
    return keys, [hourly[k] for k in keys]


def atr_series(keys, rows):
    """Wilder ATR14 value after each hourly bar (None until 30 bars)."""
    out, atr, prev_close = [], None, None
    for i, (_o, h, l, c) in enumerate(rows):
        if prev_close is not None:
            tr = max(h - l, abs(h - prev_close), abs(l - prev_close))
            atr = tr if atr is None else (atr * 13 + tr) / 14
        out.append(atr if i >= 30 else None)
        prev_close = c
    return out


def atr14_1h(bars, before: datetime):
    keys, rows = hourly_bars([b for b in bars if b.ts < before])
    series = atr_series(keys, rows)
    for k, a in zip(reversed(keys), reversed(series)):
        if k + timedelta(hours=1) <= before:
            return a
    return None


@dataclass
class Event:
    instrument: str
    decision: datetime
    side: int            # +1 long (fade down-gap), -1 short (fade up-gap)
    atr: float
    gap_atr: float
    entry_ref: float     # price at decision (pre-cost)


def find_events(instrument: str, bars: list[Bar]) -> list[Event]:
    """Frozen rule. One event per index per session (cluster)."""
    events = []
    if not bars:
        return events
    import bisect
    times = [b.ts for b in bars]
    hkeys, hrows = hourly_bars(bars)
    hatr = atr_series(hkeys, hrows)
    day = max(PERIOD[0], bars[0].ts.date())
    end = min(PERIOD[1], bars[-1].ts.date() + timedelta(days=1))
    while day < end:
        if day.weekday() < 5:
            decision, _close = session_times(instrument, day)
            _d, prev_close_ts = session_times(
                instrument, prev_weekday(day))
            price = last_close_before(bars, decision, times=times)
            prior_close = last_close_before(bars, prev_close_ts, times=times)
            if price is not None and prior_close is not None:
                hi = bisect.bisect_right(
                    hkeys, decision - timedelta(hours=1)) - 1
                atr = hatr[hi] if hi >= 0 else None
                if atr and atr > 0:
                    gap = price - prior_close
                    if abs(gap) > GAP_MIN_ATR * atr:
                        events.append(Event(
                            instrument, decision,
                            -1 if gap > 0 else 1, atr,
                            gap / atr, price))
        day += timedelta(days=1)
    return events


def settle(event: Event, bars: list[Bar], spread_points: float):
    """Net R at 1x and 2x costs incl. financing; None if unscoreable."""
    import bisect
    times = [b.ts for b in bars]
    i = bisect.bisect_right(times, event.decision)
    if i >= len(bars) or bars[i].ts - event.decision > timedelta(minutes=10):
        return None
    entry_bar = bars[i]
    half = spread_points / 2.0
    entry = entry_bar.o + event.side * half
    target = entry + event.side * TARGET_ATR * event.atr
    stop = entry - event.side * STOP_ATR * event.atr
    deadline = event.decision + timedelta(hours=TIMEOUT_HOURS)
    outcome, exit_ts, exit_price = "timeout", None, None
    for bar in bars[i:]:
        if bar.ts > deadline:
            break
        hit_t = bar.h >= target if event.side > 0 else bar.l <= target
        hit_s = bar.l <= stop if event.side > 0 else bar.h >= stop
        if hit_s:  # ambiguous same-minute counts as stop (conservative)
            # Gap-through: a bar opening beyond the stop fills at that
            # open, not at the stop - booking the stop would flatter R.
            gapped = bar.o < stop if event.side > 0 else bar.o > stop
            outcome, exit_ts = "stop", bar.ts
            exit_price = bar.o if gapped else stop
            break
        if hit_t:
            outcome, exit_ts, exit_price = "target", bar.ts, target
            break
        exit_ts, exit_price = bar.ts, bar.c
    if exit_price is None:
        return None
    gross_r = event.side * (exit_price - entry_bar.o) / event.atr
    days = max(0.0, (exit_ts - entry_bar.ts).total_seconds() / 86400.0)
    financing_r = (FINANCING_ANNUAL / 365.0) * days * entry_bar.o / event.atr
    spread_r = spread_points / event.atr
    return {
        "outcome": outcome,
        "gross_r": gross_r,
        "net_r_1x": gross_r - spread_r - financing_r,
        "net_r_2x": gross_r - 2 * spread_r - 2 * financing_r,
        "days_held": days,
    }


def sign_flip_placebo(values: list[float], reps=PLACEBO_REPS, seed=SEED):
    """p-value for mean>0 under sign symmetry. Limitation recorded in
    preregistration: tests mean, not ranking skill."""
    if not values:
        return 1.0
    observed = sum(values) / len(values)
    rng = random.Random(seed)
    ge = 0
    for _ in range(reps):
        flipped = sum(v if rng.random() < 0.5 else -v for v in values)
        if flipped / len(values) >= observed:
            ge += 1
    return (1 + ge) / (reps + 1)


def mean(xs):
    return sum(xs) / len(xs) if xs else math.nan
