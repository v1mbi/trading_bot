#!/usr/bin/env python3
"""Gate 0B cluster counter (plan section 24.2), v2 rule frozen 2026-12-24.

v2 = frozen section-7A trend-pullback rule with ONE change: depth cap
removed (depth floor 0.5xATR kept). Diagnostic showed depth cap was the
binding constraint (EUR funnel 2920 -> 4 bars; 5 pooled events/16y).

OUTCOME-BLIND: counts and event times only. No labels, returns, barrier
outcomes or P&L are computed; report keys are whitelist-checked and any
outcome-flavoured key raises before writing.

Clustering (section 24.2): usd_dir = -side for all three pairs (long
EUR/USD = short USD). Events in the same USD direction whose half-open
48-trading-hour windows [signal, window_end) overlap merge transitively
into one cluster. Opposite USD directions never merge. Window end =
end of the 48th eligible 1H bar after the signal bar (approx; flagged
if beyond available bars). Verdict: >=360 pooled clusters with signal
in 2010-2024.

Usage:
  python3 gate0b.py AUD_USD_M1_2010_to_present.csv EUR_USD_M1_2010_to_present.csv GBP_USD_M1_2010_to_present.csv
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
# Gate 0B events + clustering (section 24.2)
# --------------------------------------------------------------------------

FLOOR_CLUSTERS = 360
PERIOD_START = datetime(2010, 1, 1, tzinfo=timezone.utc)
PERIOD_END = datetime(2025, 1, 1, tzinfo=timezone.utc)  # exclusive
WINDOW_BARS = 48


@dataclass
class Event:
    pair: str
    side: int            # +1 long pair, -1 short pair
    signal_time: datetime
    window_end: datetime
    window_truncated: bool = False

    @property
    def usd_dir(self) -> int:
        return -self.side

    def to_jsonable(self) -> dict:
        return {
            "pair": self.pair,
            "side": self.side,
            "usd_dir": self.usd_dir,
            "signal_time_utc": self.signal_time.isoformat(),
            "window_end_utc": self.window_end.isoformat(),
            "window_truncated": self.window_truncated,
        }


def events_for_pair(m1: list[Bar], pair: str) -> tuple[list[Event], dict]:
    bars_1h = [b for b in resample(m1, 1) if is_eligible_1h(b)]
    trend_4h = make_trend(resample(m1, 4), min_minutes=120)
    trend_daily = make_trend(resample(m1, 24), min_minutes=300)
    prep = prepare(bars_1h, trend_4h, trend_daily)
    counts = run_variant(prep, V2)
    events: list[Event] = []
    for idx, side in counts.event_list:
        signal = bars_1h[idx].end
        end_idx = idx + WINDOW_BARS
        if end_idx < len(bars_1h):
            window_end, truncated = bars_1h[end_idx].end, False
        else:
            # Beyond available bars: calendar approximation, flagged.
            window_end = signal + timedelta(hours=WINDOW_BARS)
            truncated = True
        events.append(Event(pair=pair, side=side, signal_time=signal,
                            window_end=window_end,
                            window_truncated=truncated))
    meta = {"m1_bars": len(m1), "eligible_1h_bars": len(bars_1h),
            "armed": counts.armed}
    return events, meta


def cluster_events(events: list[Event]) -> list[list[Event]]:
    """Transitive overlap merging within each USD direction.

    Half-open windows [signal, window_end): an event starting exactly
    at the running cluster end does NOT merge. Opposite usd_dir never
    merges, even if windows overlap.
    """
    clusters: list[list[Event]] = []
    for usd_dir in (1, -1):
        group = sorted((e for e in events if e.usd_dir == usd_dir),
                       key=lambda e: e.signal_time)
        current: list[Event] = []
        current_end: datetime | None = None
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


ALLOWED_KEYS = {
    "rule", "outcome_blind", "note", "floor_clusters", "period",
    "period_start_utc", "period_end_utc_exclusive", "window_bars",
    "pairs", "m1_bars", "eligible_1h_bars", "armed", "events_total",
    "events_in_period", "events_long", "events_short", "events_by_year",
    "events", "pair", "side", "usd_dir", "signal_time_utc",
    "window_end_utc", "window_truncated", "clusters_in_period",
    "clusters_by_year", "clusters_by_usd_dir", "cluster_sizes",
    "max_cluster_size", "verdict", "pass", "margin",
}
FORBIDDEN_SUBSTRINGS = ("label", "return", "pnl", "profit", "net_r",
                        "target", "win_rate", "expectancy", "outcome_r")


def assert_outcome_blind(obj, path: str = "report") -> None:
    if isinstance(obj, dict):
        for key, value in obj.items():
            if not (key in ALLOWED_KEYS
                    or key.isdigit() or key in ("-1",)
                    or key.endswith("_USD")):
                raise AssertionError(f"non-whitelisted key {path}.{key}")
            if any(s in key.lower() for s in FORBIDDEN_SUBSTRINGS):
                raise AssertionError(f"outcome-flavoured key {path}.{key}")
            assert_outcome_blind(value, f"{path}.{key}")
    elif isinstance(obj, list):
        for idx, value in enumerate(obj):
            assert_outcome_blind(value, f"{path}[{idx}]")


def build_report(pair_inputs: list[tuple[str, list[Bar]]]) -> dict:
    all_events: list[Event] = []
    pair_rows = {}
    for pair, m1 in pair_inputs:
        events, meta = events_for_pair(m1, pair)
        all_events.extend(events)
        in_period = [e for e in events
                     if PERIOD_START <= e.signal_time < PERIOD_END]
        by_year: dict[str, int] = {}
        for e in in_period:
            by_year[str(e.signal_time.year)] = \
                by_year.get(str(e.signal_time.year), 0) + 1
        pair_rows[pair] = {
            **meta,
            "events_total": len(events),
            "events_in_period": len(in_period),
            "events_long": sum(1 for e in in_period if e.side == 1),
            "events_short": sum(1 for e in in_period if e.side == -1),
            "events_by_year": dict(sorted(by_year.items())),
        }
    in_period_all = [e for e in all_events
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
        "rule": "v2: frozen 7A trend-pullback, depth cap removed only",
        "outcome_blind": True,
        "note": ("Counts and event times only; no labels/returns computed. "
                 "usd_dir=-side; same-direction overlapping half-open "
                 "48-trading-hour windows merge transitively."),
        "floor_clusters": FLOOR_CLUSTERS,
        "period": {"period_start_utc": PERIOD_START.isoformat(),
                   "period_end_utc_exclusive": PERIOD_END.isoformat()},
        "window_bars": WINDOW_BARS,
        "pairs": pair_rows,
        "events_total": len(all_events),
        "events_in_period": len(in_period_all),
        "events": [e.to_jsonable() for e in
                   sorted(in_period_all, key=lambda e: e.signal_time)],
        "clusters_in_period": len(clusters),
        "clusters_by_year": dict(sorted(clusters_by_year.items())),
        "clusters_by_usd_dir": {
            "1": sum(1 for c in clusters if c[0].usd_dir == 1),
            "-1": sum(1 for c in clusters if c[0].usd_dir == -1),
        },
        "cluster_sizes": dict(sorted(sizes.items(), key=lambda kv: int(kv[0]))),
        "max_cluster_size": max((len(c) for c in clusters), default=0),
        "verdict": {
            "pass": len(clusters) >= FLOOR_CLUSTERS,
            "margin": len(clusters) - FLOOR_CLUSTERS,
        },
    }
    assert_outcome_blind(report)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csvs", nargs="+",
                        help="M1 CSV paths (all pairs, pooled)")
    parser.add_argument("--out", default="gate0b_report.json")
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
    for pair, row in report["pairs"].items():
        print(f"{pair}: events 2010-2024 = {row['events_in_period']} "
              f"(long {row['events_long']}, short {row['events_short']}; "
              f"total incl. outside period {row['events_total']})")
    verdict = "PASS" if report["verdict"]["pass"] else "FAIL"
    print(f"\nGate 0B: {report['clusters_in_period']} pooled clusters "
          f"vs floor {FLOOR_CLUSTERS} -> {verdict} "
          f"(margin {report['verdict']['margin']:+d})")
    print(f"Clusters by year: {report['clusters_by_year']}")
    print(f"Wrote {args.out} (counts only, outcome-blind)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
