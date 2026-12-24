#!/usr/bin/env python3
"""Calibrate assumed FX spreads from OANDA bid/ask (price="BA") M1 candles.

Runs on iyeni's Mac with their own OANDA *practice* credentials. This script
never embeds credentials: it reads OANDA_API_KEY / OANDA_ACCOUNT_ID from the
environment, falling back to `import config` (the pattern in demo.ipynb, where
config.py sits beside the notebook and must stay gitignored).

Design choices (see README.md):
  * Bounded pre-2025 window by default (2019-2024), sampled months
    (Jan/Apr/Jul/Oct) so the request count stays modest and resumable.
  * Spread per candle = ask close - bid close, in pips (1 pip = 0.0001 for
    AUD/USD, EUR/USD, GBP/USD). Incomplete candles are skipped.
  * Spreads are accumulated as a histogram quantized to 0.1 pip per
    (pair, session bucket), so checkpoint files stay small and percentiles
    are exact at that quantization.
  * Raise-only comparison: the recommended schedule value for a bucket is
    max(assumed, observed median). Calibration can raise the assumed
    schedule, never lower it. p90/p95/p99 are reported for the stress view.
  * Core statistics are pure stdlib and testable offline; oandapyV20 is
    imported lazily, only when actually fetching.

Usage:
  python3 calibrate_spreads.py --dry-run          # print plan, no network
  python3 calibrate_spreads.py                    # fetch + calibrate
  python3 calibrate_spreads.py --from 2022-01-01 --to 2024-12-31 \
      --sample-months 1,4,7,10 --out spread_calibration.json
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

PIP = 0.0001
PAIRS = ("AUD_USD", "EUR_USD", "GBP_USD")

# Assumed liquid-hours spread schedule from the plan (pips).
ASSUMED_LIQUID_PIPS = {"EUR_USD": 0.8, "GBP_USD": 1.2, "AUD_USD": 1.0}

# Session multipliers applied to the liquid base to get the assumed value
# for each bucket (plan's assumed session spread schedule, simplified to
# the buckets this script reports).
SESSION_MULTIPLIERS = {
    "tokyo": 1.5,
    "london": 1.0,
    "new_york": 1.0,
    "rollover": 4.0,
    "sunday_open_friday_close": 3.0,
}
SESSIONS = tuple(SESSION_MULTIPLIERS)

NY = ZoneInfo("America/New_York")


# --------------------------------------------------------------------------
# Session bucketing
# --------------------------------------------------------------------------

def session_bucket(ts: datetime) -> str:
    """Mutually exclusive session bucket for a UTC timestamp.

    Buckets are defined on New York local time (the plan's NY 17:00 anchor),
    so they track DST automatically:
      sunday_open_friday_close: Sun >=17:00 NY, or Fri >=16:00 NY
      rollover:                 17:00-18:00 NY Mon-Thu
      tokyo:                    19:00-03:00 NY (overnight / Asia)
      london:                   03:00-08:00 NY
      new_york:                 08:00-17:00 NY (incl. London/NY overlap)
    Saturday timestamps (rare stray bars) fall into sunday_open_friday_close.
    """
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    ny = ts.astimezone(NY)
    weekday = ny.weekday()  # Mon=0 .. Sun=6
    hour = ny.hour + ny.minute / 60.0
    if weekday == 5:  # Saturday
        return "sunday_open_friday_close"
    if weekday == 6 and hour >= 17.0:  # Sunday open
        return "sunday_open_friday_close"
    if weekday == 4 and hour >= 16.0:  # Friday close
        return "sunday_open_friday_close"
    if 17.0 <= hour < 18.0:  # daily rollover
        return "rollover"
    if hour >= 19.0 or hour < 3.0:
        return "tokyo"
    if hour < 8.0:
        return "london"
    return "new_york"


# --------------------------------------------------------------------------
# Spread statistics (histogram based, checkpoint friendly)
# --------------------------------------------------------------------------

class SpreadHistogram:
    """Counts of spreads quantized to 0.1 pip (key = round(pips * 10))."""

    def __init__(self, counts: dict[int, int] | None = None):
        self.counts: Counter[int] = Counter(counts or {})

    def add_pips(self, pips: float) -> None:
        if pips < 0 or math.isnan(pips) or math.isinf(pips):
            return
        self.counts[int(round(pips * 10))] += 1

    @property
    def n(self) -> int:
        return sum(self.counts.values())

    def _sorted_items(self) -> list[tuple[int, int]]:
        return sorted(self.counts.items())

    def percentile(self, q: float) -> float | None:
        """Nearest-rank percentile in pips; q in [0, 100]."""
        n = self.n
        if n == 0:
            return None
        rank = max(1, math.ceil(q / 100.0 * n))
        cumulative = 0
        for key, count in self._sorted_items():
            cumulative += count
            if cumulative >= rank:
                return key / 10.0
        return self._sorted_items()[-1][0] / 10.0

    def summary(self) -> dict:
        n = self.n
        if n == 0:
            return {"count": 0, "median": None, "p90": None, "p95": None,
                    "p99": None, "mean": None, "min": None, "max": None}
        total = sum(key * count for key, count in self.counts.items())
        keys = [key for key, _ in self._sorted_items()]
        return {
            "count": n,
            "median": self.percentile(50),
            "p90": self.percentile(90),
            "p95": self.percentile(95),
            "p99": self.percentile(99),
            "mean": round(total / n / 10.0, 4),
            "min": keys[0] / 10.0,
            "max": keys[-1] / 10.0,
        }

    def to_jsonable(self) -> dict[str, int]:
        return {str(k): v for k, v in self.counts.items()}

    @classmethod
    def from_jsonable(cls, data: dict) -> "SpreadHistogram":
        return cls({int(k): int(v) for k, v in data.items()})


def assumed_spread_pips(pair: str, session: str) -> float:
    return round(ASSUMED_LIQUID_PIPS[pair] * SESSION_MULTIPLIERS[session], 4)


def raise_only_recommendation(pair: str, session: str, stats: dict) -> dict:
    """Calibration may raise the assumed schedule, never lower it."""
    assumed = assumed_spread_pips(pair, session)
    median = stats.get("median")
    p95 = stats.get("p95")
    if median is None:
        return {"assumed_pips": assumed, "recommended_pips": assumed,
                "raised": False, "note": "no observations; assumed kept"}
    recommended = max(assumed, median)
    note = "raised to observed median" if recommended > assumed else "assumed kept (observed median at or below assumed)"
    if p95 is not None and p95 > 2.0 * assumed:
        note += "; WARNING p95 exceeds 2x assumed"
    return {"assumed_pips": assumed, "recommended_pips": recommended,
            "raised": recommended > assumed, "note": note}


# --------------------------------------------------------------------------
# Candle parsing
# --------------------------------------------------------------------------

def parse_candle_time(text: str) -> datetime:
    """Parse OANDA RFC3339 timestamps (nanosecond precision tolerated)."""
    cleaned = text.strip()
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    # Trim fractional seconds to microseconds for fromisoformat.
    if "." in cleaned:
        head, tail = cleaned.split(".", 1)
        frac = ""
        rest = ""
        for i, ch in enumerate(tail):
            if ch.isdigit():
                frac += ch
            else:
                rest = tail[i:]
                break
        cleaned = head + "." + (frac[:6].ljust(6, "0")) + rest
    dt = datetime.fromisoformat(cleaned)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def candle_spread_pips(candle: dict) -> float | None:
    """Spread at candle close from a price='BA' candle, or None to skip."""
    if not candle.get("complete", False):
        return None
    try:
        bid_close = float(candle["bid"]["c"])
        ask_close = float(candle["ask"]["c"])
    except (KeyError, TypeError, ValueError):
        return None
    spread = (ask_close - bid_close) / PIP
    if spread < 0:
        return None
    return spread


# --------------------------------------------------------------------------
# Fetch planning (bounded, sampled months)
# --------------------------------------------------------------------------

def parse_sample_months(text: str) -> list[int] | None:
    """'1,4,7,10' -> [1,4,7,10]; 'all' -> None (every month)."""
    if text.strip().lower() == "all":
        return None
    months = sorted({int(part) for part in text.split(",") if part.strip()})
    if not months or any(m < 1 or m > 12 for m in months):
        raise ValueError(f"invalid --sample-months: {text!r}")
    return months


def month_chunks(start: date, end: date,
                 sample_months: list[int] | None) -> list[tuple[date, date]]:
    """Calendar-month chunks [chunk_start, chunk_end) intersecting the range,
    restricted to sampled months when given."""
    chunks: list[tuple[date, date]] = []
    cursor = date(start.year, start.month, 1)
    while cursor <= end:
        nxt = date(cursor.year + (cursor.month == 12), cursor.month % 12 + 1, 1)
        if sample_months is None or cursor.month in sample_months:
            chunk_start = max(cursor, start)
            chunk_end = min(nxt, end + timedelta(days=1))
            if chunk_start < chunk_end:
                chunks.append((chunk_start, chunk_end))
        cursor = nxt
    return chunks


def build_plan(pairs: list[str], start: date, end: date,
               sample_months: list[int] | None) -> dict:
    chunks = month_chunks(start, end, sample_months)
    # Rough upper bound: ~31k minutes/month, 5000 candles/request.
    est_requests = len(pairs) * sum(
        math.ceil(((b - a).days * 1440) / 5000) for a, b in chunks)
    return {
        "pairs": pairs,
        "from": start.isoformat(),
        "to": end.isoformat(),
        "sample_months": sample_months if sample_months else "all",
        "months_per_pair": len(chunks),
        "chunks": [[a.isoformat(), b.isoformat()] for a, b in chunks],
        "estimated_max_requests": est_requests,
        "granularity": "M1",
        "price": "BA",
    }


# --------------------------------------------------------------------------
# Checkpoint / aggregation state
# --------------------------------------------------------------------------

class CalibrationState:
    def __init__(self):
        self.histograms: dict[str, dict[str, SpreadHistogram]] = defaultdict(
            lambda: {s: SpreadHistogram() for s in SESSIONS})
        self.completed_chunks: set[str] = set()
        self.candles_seen = 0
        self.candles_skipped = 0

    def add_candle(self, pair: str, candle: dict) -> bool:
        spread = candle_spread_pips(candle)
        if spread is None:
            self.candles_skipped += 1
            return False
        ts = parse_candle_time(candle["time"])
        self.histograms[pair][session_bucket(ts)].add_pips(spread)
        self.candles_seen += 1
        return True

    def to_jsonable(self) -> dict:
        return {
            "completed_chunks": sorted(self.completed_chunks),
            "candles_seen": self.candles_seen,
            "candles_skipped": self.candles_skipped,
            "histograms": {
                pair: {s: h.to_jsonable() for s, h in sessions.items()}
                for pair, sessions in self.histograms.items()
            },
        }

    @classmethod
    def from_jsonable(cls, data: dict) -> "CalibrationState":
        state = cls()
        state.completed_chunks = set(data.get("completed_chunks", []))
        state.candles_seen = int(data.get("candles_seen", 0))
        state.candles_skipped = int(data.get("candles_skipped", 0))
        for pair, sessions in data.get("histograms", {}).items():
            for session, hist in sessions.items():
                state.histograms[pair][session] = SpreadHistogram.from_jsonable(hist)
        return state

    def save_checkpoint(self, path: Path) -> None:
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(self.to_jsonable()))
        tmp.replace(path)

    @classmethod
    def load_checkpoint(cls, path: Path) -> "CalibrationState":
        if path.exists():
            return cls.from_jsonable(json.loads(path.read_text()))
        return cls()

    def report(self, plan: dict) -> dict:
        pairs_report = {}
        for pair in plan["pairs"]:
            sessions_report = {}
            for session in SESSIONS:
                stats = self.histograms[pair][session].summary()
                sessions_report[session] = {
                    **stats,
                    **raise_only_recommendation(pair, session, stats),
                }
            pairs_report[pair] = sessions_report
        return {
            "generated_utc": datetime.now(timezone.utc).isoformat(),
            "plan": {k: v for k, v in plan.items() if k != "chunks"},
            "candles_seen": self.candles_seen,
            "candles_skipped": self.candles_skipped,
            "method": ("spread = ask close - bid close per complete M1 candle, "
                       "pips; recommended = max(assumed, observed median) "
                       "(raise-only)"),
            "pairs": pairs_report,
        }


# --------------------------------------------------------------------------
# OANDA fetching (only place network/credentials are touched)
# --------------------------------------------------------------------------

def load_credentials() -> tuple[str, str]:
    api_key = os.environ.get("OANDA_API_KEY")
    account_id = os.environ.get("OANDA_ACCOUNT_ID")
    if api_key and account_id:
        return api_key, account_id
    try:
        import config  # iyeni's local config.py, as in demo.ipynb
        return config.OANDA_API_KEY, config.OANDA_ACCOUNT_ID
    except Exception as exc:  # noqa: BLE001 - surface a clear message
        raise SystemExit(
            "No credentials: set OANDA_API_KEY and OANDA_ACCOUNT_ID, or run "
            "beside a config.py defining them (keep config.py gitignored)."
        ) from exc


def fetch_chunk(client, instruments_module, pair: str,
                chunk_start: date, chunk_end: date,
                state: CalibrationState, sleep_s: float,
                max_retries: int = 4) -> None:
    """Paginate one month chunk with count=5000, from/to bounded."""
    cursor = datetime(chunk_start.year, chunk_start.month, chunk_start.day,
                      tzinfo=timezone.utc)
    end_dt = datetime(chunk_end.year, chunk_end.month, chunk_end.day,
                      tzinfo=timezone.utc)
    while cursor < end_dt:
        # OANDA rejects count together with from+to; use from+count and
        # stop/filter at end_dt ourselves.
        params = {
            "granularity": "M1",
            "price": "BA",
            "count": 5000,
            "from": cursor.strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        candles = None
        for attempt in range(max_retries):
            try:
                req = instruments_module.InstrumentsCandles(
                    instrument=pair, params=params)
                client.request(req)
                candles = req.response.get("candles", [])
                break
            except Exception as exc:  # noqa: BLE001 - backoff then re-raise
                if attempt == max_retries - 1:
                    raise
                wait = min(60.0, (2 ** attempt) * 2.0)
                print(f"  request failed ({exc!r}); retry in {wait:.0f}s",
                      file=sys.stderr)
                time.sleep(wait)
        if not candles:
            break
        last_time = None
        for candle in candles:
            ts = parse_candle_time(candle["time"])
            if ts >= end_dt:
                continue
            state.add_candle(pair, candle)
            last_time = ts
        if last_time is None:
            break
        next_cursor = last_time + timedelta(minutes=1)
        if next_cursor <= cursor:  # defensive: never loop forever
            break
        cursor = next_cursor
        if sleep_s > 0:
            time.sleep(sleep_s)


def run_fetch(plan: dict, checkpoint_path: Path, sleep_s: float,
              environment: str) -> CalibrationState:
    try:
        import oandapyV20
        import oandapyV20.endpoints.instruments as instruments
    except ImportError as exc:
        raise SystemExit(
            "oandapyV20 is not installed. Run: pip install oandapyV20"
        ) from exc
    api_key, _account_id = load_credentials()
    client = oandapyV20.API(access_token=api_key, environment=environment)
    state = CalibrationState.load_checkpoint(checkpoint_path)
    chunks = [(date.fromisoformat(a), date.fromisoformat(b))
              for a, b in plan["chunks"]]
    total = len(plan["pairs"]) * len(chunks)
    done = 0
    for pair in plan["pairs"]:
        for chunk_start, chunk_end in chunks:
            key = f"{pair}:{chunk_start.isoformat()}:{chunk_end.isoformat()}"
            done += 1
            if key in state.completed_chunks:
                print(f"[{done}/{total}] skip (checkpoint) {key}")
                continue
            print(f"[{done}/{total}] fetching {key}")
            fetch_chunk(client, instruments, pair, chunk_start, chunk_end,
                        state, sleep_s)
            state.completed_chunks.add(key)
            state.save_checkpoint(checkpoint_path)
    return state


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--from", dest="start", default="2019-01-01",
                        help="window start YYYY-MM-DD (default 2019-01-01)")
    parser.add_argument("--to", dest="end", default="2024-12-31",
                        help="window end YYYY-MM-DD inclusive (default 2024-12-31, pre-2025)")
    parser.add_argument("--sample-months", default="1,4,7,10",
                        help="comma list of months to sample, or 'all' (default 1,4,7,10)")
    parser.add_argument("--pairs", default=",".join(PAIRS),
                        help="comma list of instruments")
    parser.add_argument("--out", default="spread_calibration.json")
    parser.add_argument("--checkpoint", default="spread_calibration.checkpoint.json")
    parser.add_argument("--sleep", type=float, default=0.25,
                        help="seconds between requests (rate-limit friendly)")
    parser.add_argument("--environment", default="practice",
                        choices=["practice", "live"],
                        help="OANDA environment (default practice)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the fetch plan and exit; no network, no credentials")
    args = parser.parse_args(argv)

    start = date.fromisoformat(args.start)
    end = date.fromisoformat(args.end)
    if end < start:
        parser.error("--to must be on/after --from")
    pairs = [p.strip() for p in args.pairs.split(",") if p.strip()]
    plan = build_plan(pairs, start, end, parse_sample_months(args.sample_months))

    if args.dry_run:
        print(json.dumps(plan, indent=2))
        print("Dry run: no network calls made, no credentials read.")
        return 0

    state = run_fetch(plan, Path(args.checkpoint), args.sleep, args.environment)
    report = state.report(plan)
    Path(args.out).write_text(json.dumps(report, indent=2))
    print(f"Wrote {args.out}: {state.candles_seen} candles used, "
          f"{state.candles_skipped} skipped.")
    for pair in pairs:
        for session in SESSIONS:
            row = report["pairs"][pair][session]
            print(f"  {pair} {session:28s} n={row['count']:7d} "
                  f"median={row['median']} p95={row['p95']} "
                  f"assumed={row['assumed_pips']} "
                  f"recommended={row['recommended_pips']}"
                  f"{' RAISED' if row['raised'] else ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
