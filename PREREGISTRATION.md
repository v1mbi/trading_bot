# Shadow Study Pre-registration — Stage 0 + Stage A (frozen 2026-12-24)

Status: FROZEN before any Stage A download or labelling. Amendments void the study.
Research only. No capital, no live trading, under any outcome.

## Why
Both generators (trend-pullback v2, volatility-compression breakout Gen2-L5)
failed the alpha gate on AUD/EUR/GBP_USD 2010-2024 at 2x calibrated costs.
Forward shadow at ~11 taken/year cannot reach 200 taken in finite time.
Stage A is a one-shot cross-sectional falsification test on untouched
instruments. It is a fresh study, not a rescue. Nominal significance is
weakened by generator-selection history; a pass starts replication, it does
not prove a tradeable edge.

## Frozen generator: Gen2 L5 only
Volatility-compression breakout, exactly as ladder-selected:
window 05-20 UTC, cooldown 24 bars, break margin 0.05xATR, breakout bar
>=0.65xATR, outer-third close, prior-24 range <=4.0xATR, ATR(14) <=35th
percentile of trailing 720 eligible 1H bars (excl. t), spread/ATR <=0.15,
warmup 720 bars. Entry next present M1 open +/- half calibrated session
spread. Barriers +2.0/-1.0xATR(14), 48 trading-hour timeout, ambiguous
same-minute -1R, gap-through at gapping open. Trend-pullback excluded.
GBP-only claim exploratory forever.

## Model and threshold (frozen in Stage 0, before Stage A download)
Pooled LightGBM 3-outcome (target/stop/timeout), retrained on all eligible
Gen2-L5 events 2010-2024, original 3 pairs, pair-blind features (pair
one-hots dropped; 32 features), hyperparameters identical to gen2.py
(300 trees, lr 0.03, leaves 15, depth 3, min_child 40, subsample 0.8,
colsample 0.8, reg_lambda 1.0, seed 42).
Threshold t*: from 9-fold purged expanding OOF scores (test 2016-2024,
train purged deadline<test start), the score value giving 20.1% coverage
(top ceil(0.201*N) OOF scores; t* = lowest taken score). Recorded
numerically in artefacts/shadow_v1/config.json, hashed in manifest.sha256.
Expected R = 2*P(target) - P(stop) - cost_R_2x. No re-tuning ever.

## Stage A instruments (untouched, pre-registered)
USD_JPY, USD_CHF, USD_CAD, NZD_USD, EUR_GBP, EUR_JPY, EUR_CHF, GBP_JPY,
AUD_JPY, NZD_JPY, EUR_AUD, GBP_AUD. OANDA practice M1 mid (price=M),
2010-01-01 to 2024-12-31. Pip size 0.01 for JPY pairs, 0.0001 otherwise.

## Spread calibration before labelling
BA candles (price=BA), sampled months Jan/Apr/Jul/Oct 2019-2024, spread =
ask close - bid close in pips, median per pair x session bucket (NY-time
buckets as calibrate_spreads.py). Recommended = max(assumed, observed
median), raise-only. Assumed liquid base pips (pre-registered formula):
USD majors (USD_JPY/CHF/CAD, NZD_USD) 1.4; EUR_GBP 1.5; EUR_CHF 1.8;
EUR_AUD/GBP_AUD 2.2; JPY crosses (EUR/GBP/AUD/NZD_JPY) 2.2.
Session multipliers: tokyo 1.5, london 1.0, new_york 1.0, rollover 4.0,
sunday_open_friday_close 3.0. Calibration completes and is written to
stagea_spread_calibration.json BEFORE any event labelling.

## Hypothesis and pass rule (one-shot, no peeking)
Primary endpoint = sum(net R at 2x costs of taken) / N eligible events
(abstentions score 0). Pass requires ALL: endpoint > 0 at 2x costs,
taken >= 200, endpoint above 95th percentile of placebo distribution.
Placebo: 9,999 permutations of model scores within pair (taken count per
pair preserved), seed 42, p = (1 + #placebo >= observed) / 10000.
Week-block bootstrap CI reported descriptively.
Endpoint >0 with CI including 0 is not a pass beyond the rule above;
taken <200 is underpowered fail. No interim looks.

## Kill rules
Stage A fail = hard kill, permanent stop for both generators, no rescue
variants, no pair subsets, no threshold tweaks. Sealed 2025+ original-pair
data stays sealed unless Stage A passes (Stage B, descriptive only).
Any parameter change, live attempt, or capital discussion = immediate kill.

## Interpretation locked in advance
Pass authorizes only a fresh pre-registered replication. No capital.
Fail closes the project on this hypothesis family.
