# Pre-registration: Equity-Index Overnight-Gap Fade

Frozen 2026-12-25, before any index data download. Amendments void the study.
Research only, no capital under any outcome. Not investment advice.

## Hypothesis and mechanism

Overnight gaps in equity indices form in thin liquidity and overshoot;
cash-open institutional liquidity partially reverses them. Economically
distinct from the two stopped FX generators (this bets *against* the
initial move). Lessons from FX inform design only; no examined FX data
selects or validates any parameter here.

## Instruments (untouched)

Candidate OANDA index CFDs: NAS100_USD, SPX500_USD, US30_USD, DE30_EUR,
FR40_EUR, UK100_GBP, JP225_USD, AU200_AUD. Naming/availability on the
practice account is unverified; unavailable instruments are recorded
blindly during download and excluded by the audit, never substituted.

## Session calendar (local cash sessions, DST via IANA zones)

| Instrument | Zone | Cash open | Cash close |
|---|---|---|---|
| NAS100_USD, SPX500_USD, US30_USD | America/New_York | 09:30 | 16:00 |
| DE30_EUR | Europe/Berlin | 09:00 | 17:30 |
| FR40_EUR | Europe/Paris | 09:00 | 17:30 |
| UK100_GBP | Europe/London | 08:00 | 16:30 |
| JP225_USD | Asia/Tokyo | 09:00 | 15:00 |
| AU200_AUD | Australia/Sydney | 10:00 | 16:00 |

Weekdays only; exchange holidays are handled implicitly (no fresh bars at
decision time = no event). Prior cash close = last M1 close at/before the
previous weekday's cash close.

## Frozen rule (no fitting, no model)

- Decision time: cash open + 60 minutes. Price: last M1 close at/before
  decision (stale >10 min = no event).
- ATR(14) Wilder on UTC 1H bars completed before decision.
- If |price − prior cash close| > 0.5 × ATR: fade toward prior close
  (short an up-gap, long a down-gap). One event per index per session.
- Entry: next M1 open after decision. Target +1.5×ATR, stop −1×ATR,
  timeout 24 wall-clock hours (exit last M1 close before deadline).
  Same-minute target+stop counts as stop.
- Period: sessions 2010-01-01 to 2024-12-31. Sealed 2025 FX stays sealed.

## Costs

- Spread per index: blind BA calibration (median, sampled 2019–2024),
  raise-only vs assumed points in gapfade_common.INDICES; if BA sampling
  is impossible, assumed spreads stand and are flagged in the audit.
- Financing: 8% annual debit on notional, both sides, pro-rated by days
  held. Conservative placeholder frozen here; audit records it.
- 1× costs descriptive; 2× costs are the gate.

## Blind audit gate (before any outcomes)

audit_indices.py computes coverage/history/spreads only — no labels,
returns, or P&L. Index passes if: ≥10 years history, ≥70% weekday
session coverage at decision time, spread/median-ATR ≤ 0.25. Study
proceeds only if ≥5 indices pass; otherwise abort without inspecting
outcomes. gapfade.py refuses to run without a passing audit whose
SHA-256 of this file matches, and refuses to overwrite its report.

## Primary gate (one-shot)

PASS only if all of: taken ≥ 800; mean net R per taken trade > 0 at 2×
costs including financing; sign-flip placebo p < 0.05 (9,999 reps,
seed 42; tests mean under sign symmetry — recorded limitation).
Win rate is a diagnostic only; expectancy is the endpoint.

## Kill rules

Fail = hard kill: no subsets, retuning, geometry changes, or rescue
variants. Pass authorizes only a fresh pre-registered replication.
No capital, no live trading, under any outcome of this study.
