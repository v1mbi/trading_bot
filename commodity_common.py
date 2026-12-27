#!/usr/bin/env python3
"""Shared frozen definitions: commodity weekend-gap continuation study.

Frozen 2026-12-27 before any commodity data download. Amendments void
the study. Stdlib only.

Mechanism: weekend gaps in commodities disproportionately reflect
supply / weather / geopolitical repricing that occurred while the
market was shut. Unlike an index overnight gap (largely information
already incorporated by cash open), a commodity weekend gap is a
physical-market repricing that physical hedging and inventory
adjustment continue into the new week. The frozen rule therefore
trades WITH the gap, but only after first-hour confirmation that the
repricing is persisting rather than snapping back at the reopen.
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

NY = ZoneInfo("America/New_York")

# Candidate OANDA instrument names (INSTRUMENT_CCY convention;
# availability on iyeni's practice account is UNVERIFIED - download
# and audit handle missing instruments blindly, record them
# unavailable, and never substitute another instrument).
# instrument -> assumed spread in price units (conservative placeholder;
# blind audit calibrates Sunday-evening BA median, raise-only).
COMMODITIES = {
    "XAU_USD": 0.40,     # gold, USD/oz
    "XAG_USD": 0.025,    # silver, USD/oz
    "BCO_USD": 0.04,     # Brent crude, USD/bbl
    "WTICO_USD": 0.04,   # WTI crude, USD/bbl
    "NATGAS_USD": 0.012,  # natural gas, USD/MMBtu
    "XCU_USD": 0.003,    # copper, USD/lb
    "CORN_USD": 0.015,   # corn, USD/bu (quoted in dollars on OANDA)
    "WHEAT_USD": 0.02,   # wheat, USD/bu
    "SOYBN_USD": 0.03,   # soybeans, USD/bu
}

# Frozen rule parameters (pre-registration is governing).
GAP_MIN_ATR1H = 1.5       # |weekend gap| >= 1.5 x ATR14(1H, pre-weekend)
TARGET_ATR, STOP_ATR = 1.5, 1.0   # in ATR14(1H) units
CONFIRM_MINUTES = 60      # first hour after reopen must confirm
FLAT_TIME_NY = time(16, 55)       # flat by Monday 16:55 NY: before the
                                  # 17:00 rollover, so no financing debit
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


def prereg_hash(path="COMMODITY_GAP_PREREGISTRATION.md") -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_m1(path) -> list[Bar]:
    bars = []
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            ts = datetime.fromisoformat(row["time"].replace("Z", "+00:00"))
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
    """Wilder ATR14 after each hourly bar (None until 30 bars)."""
    out, atr, prev_close = [], None, None
    for i, (_o, h, l, c) in enumerate(rows):
        if prev_close is not None:
            tr = max(h - l, abs(h - prev_close), abs(l - prev_close))
            atr = tr if atr is None else (atr * 13 + tr) / 14
        out.append(atr if i >= 30 else None)
        prev_close = c
    return out


@dataclass
class Event:
    instrument: str
    weekend: date        # Friday date (cluster key for block placebo)
    decision: datetime   # reopen + 60m
    flat_by: datetime    # Monday 16:55 NY
    side: int            # +1 long (up-gap), -1 short (down-gap)
    atr: float           # ATR14(1H) pre-weekend, price units
    gap_atr: float       # signed gap / atr
    entry_ref: float     # price at decision (pre-cost)


def _ny(day: date, t: time) -> datetime:
    return datetime.combine(day, t, NY).astimezone(timezone.utc)


def weekend_anchors(friday: date):
    """(fri_close_ref, reopen_window_start, reopen_window_end, flat_by).

    All anchored to America/New_York so DST shifts are handled by the
    exchange clock, not UTC. Friday close reference is 17:30 NY (last
    bar at/before it, fresh within the afternoon). Reopen is the first
    bar in [Sunday 17:00 NY, Monday 06:00 NY]. Flat-by is Monday
    16:55 NY, before the 17:00 rollover: no financing debit.
    """
    sunday = friday + timedelta(days=2)
    monday = friday + timedelta(days=3)
    return (_ny(friday, time(17, 30)),
            _ny(sunday, time(17, 0)),
            _ny(monday, time(6, 0)),
            _ny(monday, FLAT_TIME_NY))


def find_events(instrument: str, bars: list[Bar]) -> list[Event]:
    """Frozen rule. One event per commodity per weekend (cluster).

    Event iff ALL of:
    1. Weekend gap |reopen_open - friday_close| >= 1.5 x ATR14(1H)
       measured pre-weekend (no lookahead).
    2. First-hour confirmation: close at reopen+60m is still beyond
       the Friday close in the gap direction AND the first hour itself
       moved in the gap direction (close60 vs reopen_open).
    Side = sign of gap (continuation). Decision at reopen+60m.
    """
    import bisect
    events = []
    if not bars:
        return events
    times = [b.ts for b in bars]
    hkeys, hrows = hourly_bars(bars)
    hatr = atr_series(hkeys, hrows)

    def last_bar_at_or_before(ts, earliest):
        i = bisect.bisect_right(times, ts) - 1
        if i < 0 or bars[i].ts < earliest:
            return None
        return bars[i]

    def first_bar_at_or_after(ts, latest):
        i = bisect.bisect_left(times, ts)
        if i >= len(bars) or bars[i].ts > latest:
            return None
        return bars[i]

    friday = max(PERIOD[0], bars[0].ts.date())
    friday += timedelta(days=(4 - friday.weekday()) % 7)
    end = min(PERIOD[1], bars[-1].ts.date())
    while friday < end:
        fri_ref, reopen_lo, reopen_hi, flat_by = weekend_anchors(friday)
        fri_bar = last_bar_at_or_before(
            fri_ref, _ny(friday, time(12, 0)))
        reopen = first_bar_at_or_after(reopen_lo, reopen_hi)
        if fri_bar is not None and reopen is not None:
            # ATR from hourly bars completed before Friday 17:00 NY.
            atr_cut = _ny(friday, time(17, 0))
            hi = bisect.bisect_right(
                hkeys, atr_cut - timedelta(hours=1)) - 1
            atr = hatr[hi] if hi >= 0 else None
            if atr and atr > 0:
                gap = reopen.o - fri_bar.c
                if abs(gap) >= GAP_MIN_ATR1H * atr:
                    side = 1 if gap > 0 else -1
                    decision = reopen.ts + timedelta(
                        minutes=CONFIRM_MINUTES)
                    confirm_bar = last_bar_at_or_before(
                        decision, reopen.ts)
                    if confirm_bar is not None:
                        beyond = side * (confirm_bar.c - fri_bar.c) > 0
                        hour_moved = side * (confirm_bar.c - reopen.o) > 0
                        if beyond and hour_moved:
                            events.append(Event(
                                instrument, friday, decision, flat_by,
                                side, atr, gap / atr, confirm_bar.c))
        friday += timedelta(days=7)
    return events


def settle(event: Event, bars: list[Bar], spread: float):
    """Net R at 1x and 2x spread costs; no financing (flat pre-rollover).

    Entry at first M1 open after decision. Target +1.5 ATR, stop
    -1 ATR, else flat at last bar close at/before Monday 16:55 NY.
    Same-minute target+stop counts as stop. A bar opening beyond the
    stop fills at that open (gap-through), never flattered to -1R.
    Returns None if unscoreable (no entry bar within 10m of decision,
    or no bars before flat-by).
    """
    import bisect
    times = [b.ts for b in bars]
    i = bisect.bisect_right(times, event.decision)
    if i >= len(bars) or bars[i].ts - event.decision > timedelta(minutes=10):
        return None
    entry_bar = bars[i]
    entry = entry_bar.o
    target = entry + event.side * TARGET_ATR * event.atr
    stop = entry - event.side * STOP_ATR * event.atr
    outcome, exit_price = "flat_close", None
    for bar in bars[i:]:
        if bar.ts > event.flat_by:
            break
        hit_t = bar.h >= target if event.side > 0 else bar.l <= target
        hit_s = bar.l <= stop if event.side > 0 else bar.h >= stop
        if hit_s:  # ambiguous same-minute = stop (conservative)
            gapped = bar.o < stop if event.side > 0 else bar.o > stop
            outcome = "stop"
            exit_price = bar.o if gapped else stop
            break
        if hit_t:
            outcome, exit_price = "target", target
            break
        exit_price = bar.c
    if exit_price is None:
        return None
    gross_r = event.side * (exit_price - entry) / event.atr
    spread_r = spread / event.atr
    return {
        "outcome": outcome,
        "gross_r": gross_r,
        "net_r_1x": gross_r - spread_r,
        "net_r_2x": gross_r - 2 * spread_r,
    }


def block_sign_flip_placebo(clustered: list[tuple[date, float]],
                            reps=PLACEBO_REPS, seed=SEED):
    """p-value for mean>0, flipping whole weekend clusters together.

    Preserves cross-commodity correlation within a weekend (a macro
    shock gaps gold, oil and copper together; flipping trades
    individually would pretend they are independent and understate
    the null variance). Limitation: sign-symmetry null, recorded in
    the preregistration.
    """
    if not clustered:
        return 1.0
    by_weekend: dict[date, list[float]] = {}
    for weekend, value in clustered:
        by_weekend.setdefault(weekend, []).append(value)
    clusters = list(by_weekend.values())
    n = len(clustered)
    observed = sum(v for _w, v in clustered) / n
    rng = random.Random(seed)
    ge = 0
    for _ in range(reps):
        total = 0.0
        for cluster in clusters:
            s = sum(cluster)
            total += s if rng.random() < 0.5 else -s
        if total / n >= observed:
            ge += 1
    return (1 + ge) / (reps + 1)


def mean(xs):
    return sum(xs) / len(xs) if xs else math.nan
