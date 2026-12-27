# Pre-registration: commodity weekend-gap continuation

**Frozen 2026-12-27, before any commodity data download.** Amendments
void the study. The scorer verifies this file's SHA-256 against the
blind audit record; any change after the audit aborts the study.

## Why this study, and why it is not a rescue

Three prior hypotheses were falsified under pre-registered terms and
remain closed: Forex trend-pullback, Forex volatility-compression
breakout (incl. cross-sectional Stage A), and equity-index overnight
gap fade (23,828 taken, −0.109R at 1×). None of their parameters,
subsets, or sign-flips may be reused. This study was selected on
2026-12-27 from a 5-agent review as a *distinct mechanism* on
*untouched instruments*, with the prior explicitly discounted because
the gap-fade failure suggested continuation as a direction. The gate
below is therefore kept hard.

## Mechanism

Weekend gaps in physical commodities disproportionately reflect
supply, weather, and geopolitical repricing that occurred while the
market was shut (OPEC decisions, crop weather, mine/port disruption,
war risk to energy flows). Physical hedging, inventory adjustment,
and margin-driven repositioning continue into the new week, so the
repricing persists rather than snapping back. This differs from an
equity-index overnight gap, which is mostly information incorporated
by the cash open and which empirically continued *against* a fade
entered an hour later. The rule trades **with** the weekend gap, but
only after first-hour confirmation that the repricing is persisting.

## Instruments (untouched, names unverified)

OANDA practice candidates: XAU_USD, XAG_USD, BCO_USD, WTICO_USD,
NATGAS_USD, XCU_USD, CORN_USD, WHEAT_USD, SOYBN_USD. Naming and
availability on the practice account are unverified. Unavailable
instruments are recorded blindly and skipped; **no substitutes**.
M1 mid candles, 2010-01-01 to 2025-01-01 exclusive, downloaded
resumably; CSVs stay local/gitignored.

## Frozen rule (one event per commodity per weekend)

All session anchors are America/New_York local time (DST-aware).

1. **Friday close**: close of the last M1 bar at/before Friday 17:30
   NY, required to be from Friday afternoon (≥12:00 NY).
2. **Reopen**: first M1 bar in [Sunday 17:00 NY, Monday 06:00 NY];
   its open is the gap price.
3. **Risk unit**: ATR14 on 1H bars (Wilder), computed only from
   hourly bars completed before Friday 17:00 NY. No lookahead.
4. **Gap filter**: |reopen_open − friday_close| ≥ 1.5 × ATR14(1H).
   (Chosen ex ante from cost arithmetic: smaller gaps cannot pay
   Sunday-evening spreads plus a 2× stress; larger thresholds
   collapse the sample below the power floor.)
5. **First-hour confirmation**: at reopen+60m, price must still be
   beyond the Friday close in the gap direction **and** the first
   hour itself must have moved in the gap direction. Otherwise no
   trade — an unconfirmed gap is treated as snap-back, not signal.
6. **Entry**: side = sign of gap; entry at the first M1 open after
   the decision time (reopen+60m).
7. **Exit**: target +1.5 × ATR, stop −1.0 × ATR, else flat at the
   last bar close at/before **Monday 16:55 NY** — before the 17:00
   rollover, so no overnight financing debit is incurred or modelled.
   Same-minute target+stop counts as stop. A bar opening beyond the
   stop fills at that open (gap-through), never flattered to −1R.
8. **Costs**: full spread charged once per trade (round trip) at 1×,
   doubled at 2×. Spread per commodity is the blind-audit
   Sunday-evening BA median, raise-only versus the assumed schedule
   in `commodity_common.py`.

Expected sample, stated in advance: ~780 weekends × 9 commodities;
if roughly a third of weekends clear the gap filter and ~55% of
those confirm, taken ≈ 1,100–1,600. If taken < 800 the gate fails
on power alone and the study dies underpowered — no threshold
loosening is permitted to fix that.

## Blind audit (strictly before any outcome)

`audit_commodities.py` computes coverage/history/spreads only: no
outcomes, labels, returns, event counts, or P&L. A commodity passes
iff history ≥ 10 years, weekend coverage (fresh Friday close +
reopen bar present) ≥ 70%, and spread/ATR14(1H) ≤ 0.25. The study
proceeds only if ≥ 5 of 9 pass; otherwise it aborts without
inspecting outcomes. Duplicate/out-of-order bars raise an error
rather than being silently sorted or double-counted.

## One-shot gate

`commodity_gap.py` runs **once**, only with a passing audit whose
preregistration hash matches this file, and refuses to overwrite an
existing report. PASS requires **all three**:

- taken ≥ 800
- mean net R > 0 at **2×** spread costs
- weekend-block sign-flip placebo p < 0.05 (whole weekends flipped
  together, preserving cross-commodity correlation; 9,999 reps,
  seed 42)

**FAIL = hard kill.** No subsets (including best-commodity-only), no
retuning, no sign-flip, no timing variants, no second loosening.
A PASS authorizes only a fresh pre-registered replication — **no
capital, no live trading, under any outcome of this study.**

## Known limitations, recorded in advance

- Mid-price research labels; Sunday-evening spreads are calibrated
  but fills are simulated, not executable proof.
- Placebo null is sign symmetry at weekend-block level; it tests the
  mean, not ranking skill.
- The continuation direction was suggested by the index gap-fade
  failure, so this is a discounted-prior hypothesis despite untouched
  instruments; the hard gate is the compensation.
- Exchange holidays are handled implicitly by the fresh-bar and
  reopen-window checks, not by a holiday calendar.
- CFD financing is avoided by construction (flat pre-rollover); if
  real financing were charged differently, the 2× spread stress is
  the buffer, not a guarantee.

Not investment advice. Research only.
