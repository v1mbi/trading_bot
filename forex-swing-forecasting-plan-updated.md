<!-- Text edition of the slim governing plan, updated 2026-12-26 with the index gap-fade verdict. PDF is formatted original. 123-page archive recoverable via git tag plan-123pp-final. -->

# Forex Swing Forecasting ML Project Plan — Slim Governing Edition

**Final verdict edition, slimmed 25 December 2026 at iyeni's instruction; index gap-fade verdict recorded 26 December 2026.** This document replaces the 123-page final verdict edition as the single governing source. The full 123-page text is archived locally as `forex-swing-forecasting-plan-archive-123pp.pdf` / `.md` and is recoverable from the git tag `plan-123pp-final` in `v1mbi/trading_bot` (tag to be applied by the parent/iyeni; see §16). Nothing in the slimming changes any result, gate, verdict, or stop term. Material was removed because it specified strategies that have been falsified, or systems that were never built and are no longer authorised — keeping their detailed specifications in a governing document invites resurrection by small tweaks on examined data, which the hard-kill terms forbid.

**Research and education only. Not investment advice. No capital is authorised under any outcome of this programme.**

---

## Contents

1. Status register — falsified, unbuilt, retained  
2. Final evidence and verdict  
3. Tombstone: Generator #1, trend-pullback meta-model  
4. Tombstone: Generator #2, volatility-compression breakout, and shadow Stage A  
4A. Tombstone: Equity-index overnight-gap fade  
5. Design lessons for a fresh study  
6. Reusable harness I — data audit and canonical dataset  
7. Reusable harness II — labelling, fills, and costs  
8. Reusable harness III — leakage control, splits, baselines, placebo  
9. Reusable harness IV — pre-registration, trial accounting, gates, kill rules  
10. Governing contracts, distilled  
11. Decision and override log, compressed  
12. Artefact and script inventory  
13. Pre-registration template for a fresh study  
14. Recognition list — resurrection variants that remain forbidden  
15. Glossary  
16. Reopening conditions, the closed index study, and changelog  

**How to read this document.** Sections 1–4A are the record: what was tested, what happened, and what is permanently stopped. Section 5 is lessons that may inform the design of a future fresh study, stated in advance; it authorises nothing by itself. Sections 6–10 are the reusable validation harness, retained because it is the programme's durable asset and transfers intact to any future pre-registered study. Sections 11–16 record who decided what, and the only conditions under which trading research may reopen. If any earlier edition, appendix, debate report, or script comment conflicts with this document, this document governs; the archive is evidence, not authority.

---

## 1. Status register — falsified, unbuilt, retained

The distinction in this register matters. A falsified idea was tested under pre-registered terms and failed; reviving it in altered form on the same data is searching until something passes. An unbuilt idea was never tested; removing it is a scope decision by iyeni, not a claim that it was tried and failed. Conflating the two would corrupt the trial record in both directions — overstating what the evidence killed, and understating what remains merely unexamined.

| Item | Status | Basis |
|---|---|---|
| Trend-pullback candidate generator (v2) + LightGBM meta-model ("Model 1") | **Falsified, permanently stopped** | Alpha gate failed in trial 3, 2026-12-24: 209 taken, endpoint −0.0128R at 2× costs. No trial 4. |
| Volatility-compression breakout generator ("Generator #2", ladder rung L5) | **Falsified, permanently stopped** | Alpha gate failed 2026-12-24: 103 taken, endpoint −0.0053R at 2×. No candidate #3 on this data. |
| Cross-sectional shadow Stage A (Gen2 L5, pair-blind, 12 untouched pairs) | **Falsified, hard kill** | One-shot test failed 2026-12-25: 783 taken, endpoint −0.0378R, placebo p=0.085. Stages B/C never ran. |
| Model 2 — neural volatility weighting over 50 formulas, bounded order placement | **Unbuilt, removed by iyeni's choice** | Explicitly requested by iyeni and designed in detail in the archive (§22/§22B); never trained because the base signal never passed its gate. Deleted from the governing plan 2026-12-25; recoverable from the archive/tag. Not falsified. |
| Kronos foundation-model challenger | **Unbuilt, removed by iyeni's choice** | Demoted to shadow challenger on external evidence; never run in this programme. Deleted from the governing plan 2026-12-25; recoverable from the archive/tag. Not falsified here. |
| OANDA broker-execution layer | **Unbuilt, removed** | Practice-only design in the archive (§23). No execution build is authorised until a fresh study passes its gate. |
| 4H challenger timeframe, BER/BP features | **Dormant / undefined, removed** | 4H was a pre-registered challenger never promoted; BER/BP were never formally defined and remain excluded from any future design until specified and ablated. |
| Validation harness (§§6–10) | **Retained, governing** | Data audit, labelling, cost model, leakage control, placebo, pre-registration, trial accounting, kill rules. |
| Sealed 2025 holdout | **Sealed, untouched** | Never trained on, never tested on, never opened. Remains sealed. |
| Equity-index overnight-gap fade | **Falsified, hard kill; study closed** | Pre-registered 2026-12-25 before any index download. Blind audit passed 8/8; one-shot test failed 2026-12-26: 23,828 taken, mean −0.109R at 1× / −0.247R at 2×, placebo p=1.0. No subsets or rescue variants (§4A). |

Two consequences follow from the register. First, no parameter, threshold, pair subset, coverage level, barrier geometry, or feature set from either dead generator may be re-tested on data already examined in this programme, under any name. The tombstones in §§3–4A exist precisely so a killed variant returning in new clothing can be recognised. Second, Model 2 and Kronos may not be cited as remedies for the failures above: an overlay refines an edge, it does not manufacture one, and both were gated behind base-signal evidence that never arrived. If either is ever revisited, it enters as a fresh pre-registered hypothesis on untouched data, with its own kill rule — not as a continuation of this programme.

---

## 2. Final evidence and verdict

### 2.1 What was tested

The programme asked whether selective, abstention-based machine learning could extract a tradeable edge from major-pair FX at 1H decision frequency. Two candidate generators assigned trade side; a pooled LightGBM meta-model scored each candidate's expected net R and abstained unless the score cleared a threshold chosen on calibration data only. Labels were triple-barrier: +2.0×ATR(14, Wilder, 1H) target, −1.0×ATR stop, 48-trading-hour timeout, resolved on 1-minute mid-price candles with calibrated session spreads. The primary endpoint, fixed before results, was portfolio net R at **2× modelled costs** per eligible opportunity, with abstentions and blocked trades scoring 0R and remaining in the denominator. The 2× bar was deliberate: a strategy that only survives exactly-modelled costs has no margin for spread widening, slippage, or fill degradation, and the cost model itself was built from mid prices plus assumed spreads — an approximation, not executable truth.

Data were iyeni's local M1 CSVs for AUD/USD, EUR/USD, and GBP/USD: OANDA v20 practice API, price type "M" (confirmed mid), tick-count volume, UTC bar-open timestamps, from 2010-01-03, kept local and gitignored. The repository holds code, manifests, and result JSONs, never the candles or credentials.

### 2.2 Evidence chain

| Stage | Result | Reading |
|---|---|---|
| Gate 0, data audit | **Pass with flags.** ~18.0M rows across three pairs, zero bad/duplicate/out-of-order/invalid rows; AUD flat-bar share 5.6% flagged. | Data were fit to test on. |
| Spread calibration (bid/ask sample, raise-only) | Liquid medians raised to EUR/USD 1.4, GBP/USD 1.8, AUD/USD 1.3 pips; rollover p95 up to 12.9 pips. | Assumed costs had been optimistic; calibration only ever raised them. |
| Gate 0B, event supply | **Pass.** 593 outcome-blind event clusters vs 360 floor (trend-pullback v2, after removing a structurally incompatible depth cap on counts only). | Enough independent events to test. |
| Baselines | Rule-alone −0.088R/trade at 1×, −0.184R at 2×; target rate 30.4% vs 33.3% gross breakeven. | The raw rule was not an edge; the meta-model had to add ~0.19R/taken at 2×. |
| Model 1, trials 1–3 | Trial 3: 209 taken, +0.046R at 1×, endpoint **−0.0128R** at 2×. Alpha gate fail; hard kill, no trial 4. | Filtering helped; not enough at survival costs. |
| Generator #2 (override) | Blind count 56 clusters (fail); one pre-declared blind loosening ladder accepted at L5 with 597 clusters; alpha gate: 103 taken, endpoint **−0.0053R** at 2×. Hard kill. | Same signature: survives near 1×, dies at 2×, coverage short. |
| Shadow Stage A (override) | 12 untouched pairs, 2,870 eligible, **783 taken**, mean −0.018R at 1× / −0.139R at 2×, endpoint **−0.0378R**, placebo p=0.085, below p95. **Fail — hard kill.** | Cleanest falsification: ample sample, unseen instruments, frozen threshold. Failed even at 1×. |

### 2.3 Verdict

On 2026-12-25 a five-agent debate (quant, statistician, risk, devil's advocate, builder) voted **5–0 to stop**, and iyeni accepted. Both generators are permanently stopped. There will be no rescue variants, pair subsets, coverage trials, or threshold tweaks on examined data. The sealed 2025 holdout remains sealed; shadow Stages B and C never ran and will not run under this programme. No capital, no live trading, no broker build.

The honest summary of the signal is narrow and worth stating precisely. The meta-model ranked trades better than random — Stage A beat its placebo median and cut rule-alone losses by roughly four-fifths — with a taken target-hit rate around 37% at 2:1 reward-to-risk, against breakeven of about 37.3% at 1× costs and 41.3% at 2×. A weak ranking signal killed by cost drag is, for trading purposes, indistinguishable from no signal: the gap to survival was about four percentage points of win rate, roughly two and a half standard errors at Stage A's sample size, and three separate tests agreed it was not there. The probability that the tested strategy holds a tradeable edge at 2× costs is a few percent at most. That is the deliverable: a clean negative result, obtained without funding a mirage, plus a harness that can be trusted to tell the truth again.


### 2.4 Trial ledger, in full

Every counted trial and one-shot test in the programme, with the gate each faced. This ledger is the multiplicity record: any future claim about this data must reckon with all of it, not the best line.

| # | Test | Terms frozen in advance | Taken | Endpoint at 2× | Verdict |
|---|---|---|---|---|---|
| — | Baselines (rule-alone, always-long/short, no-trade) | Same events/folds/costs as Model 1 | 1,292 labelled | −0.184R/trade rule-alone | Reference only |
| 1 | Model 1 trial 1 | Threshold grid incl. negative values, calibration-chosen | 174 / 782 | −0.0213R | Fail: endpoint, coverage |
| 2 | Model 1 trial 2 | Single change: threshold floor at 0 | 109 / 782 | +0.0018R | Fail: coverage <200 |
| 3 | Model 1 trial 3 | Coverage frozen 26% by calibration quantile; hard kill stated | 209 / 782 | −0.0128R | Fail: endpoint. Kill fired |
| — | Generator #2 blind count | Frozen spec, counts only | 56 clusters | — | Fail: supply <360 |
| — | Blind loosening ladder L1–L6 | Cumulative rungs, counts only, stop ≥400 | L5: 597 clusters | — | Accepted/refrozen |
| 4 | Generator #2 alpha gate | L5 verbatim, threshold floor 0 | 103 / 512 | −0.0053R | Fail: endpoint, coverage. Kill fired |
| 5 | Shadow Stage A | Hashed pre-registration, 12 untouched pairs, t\* frozen | 783 / 2,870 | −0.0378R | Fail: endpoint, placebo. Hard kill |

Outcome-blind diagnostics, the v2 depth-cap removal, and the ladder rung counts are not trials: no label or return was inspected before those decisions. Everything else that touched outcomes is in the table. The trial budget of twenty was never approached; the binding constraint was never budget but the hard kills, which fired at trials 3, 4, and 5 respectively. A programme that needs its full budget to reach a verdict is usually searching; this one reached verdicts early because the gates were honest.

### 2.5 Cost schedule that decided the gates

Calibrated session spreads (pips, raise-only against assumed schedules; liquid = London/New York hours):

| Pair | Liquid | Tokyo | Rollover median | Rollover p95 | Sunday-open/Friday-close |
|---|---|---|---|---|---|
| EUR/USD | 1.4 | 1.5 | 3.5 | ~9.4 | 2.4 |
| GBP/USD | 1.8 | 1.9 | 6.0 | ~12.9 | 3.6 |
| AUD/USD | 1.3 | 1.5 | 4.0 | — | 3.0 |

At typical 1H ATRs these spreads converted to roughly 0.12R per trade at 1× on taken Stage A trades — the entire gross edge, consumed. Two implications are retained as harness rules. First, assumed spreads are optimistic until calibrated against bid/ask data, so calibration is raise-only and precedes labelling. Second, session is a cost variable of the same order as signal quality: a design indifferent to when it trades is indifferent to its largest expense. Cross-pair Stage A calibration raised several schedules further (for example GBP/AUD liquid around 3.0 pips, rollover 15.0), which is why cross-sectional transfer tests must calibrate each instrument before labelling rather than importing major-pair costs.

### 2.6 What the evidence does not show

Precision about the negative result prevents both over- and under-claiming. The tests do not show that FX is unpredictable at all horizons, that meta-labelling is useless, that wider-barrier or limit-entry geometry would fail, or that Model 2 or Kronos would not help a different base signal; none of those was tested. They show that two specific, reasonable candidate generators, filtered by a competent meta-model under honest costs, did not clear a survival bar designed to leave margin for real-world friction — and that the cleaner and larger the test became, the clearer the shortfall was. The weak ranking signal (placebo p=0.085, target rate above gross breakeven) is consistent with a small real effect, with selection across a long search, or with both; the programme cannot distinguish those, and at 2× costs it does not need to, because none of the three readings is tradeable. False-negative risk is acknowledged in the record: a weak effect under a different cost structure might exist. The remedy for that possibility is a fresh study designed cost-first, not a reinterpretation of this one.


### 2.7 Worked example — how Stage A was run, and why its result is believed

Stage A is retained in detail because it is the programme's methodological high point and the template for any future one-shot test. The sequence was: five-agent design debate; pre-registration written, hashed, and committed before any Stage A download; frozen artefact produced by retraining on the original pairs only, with the threshold derived from purged out-of-fold scores at a pre-stated coverage; artefact hashes recorded; twelve untouched pairs downloaded with checkpoint/resume after the freeze; spreads calibrated raise-only and written to file before labelling; input verifier confirming completeness of all twelve series through 2024-12 and the absence of any prior report; single scorer run producing endpoint, placebo distribution over 9,999 within-pair permutations, and verdict; result committed either way. Two incidents are part of the record. An early scorer invocation ran on incomplete downloads after a rate-limit failure in a chained command block; it was stopped, declared invalid, and its numbers never used — the direct cause of the fail-fast chaining and verifier rules in §9. A scoring bug (binary-model probability shape) crashed the first complete run after labelling counts were printed but before any endpoint existed; the fix was mechanical, disclosed, and touched no parameter. Neither incident contaminated the endpoint, and both are recorded here rather than tidied away, because a one-shot test's credibility rests on exactly this kind of accounting. The result — 783 taken, endpoint −0.0378R, placebo p=0.085 — is believed not because the pipeline was flawless, but because every flaw was caught, declared, and shown not to reach the number that mattered.

---

## 3. Tombstone: Generator #1, trend-pullback meta-model

**Hypothesis.** In an established trend (higher-timeframe agreement), a pullback toward a long moving average followed by a resumption trigger offers favourable asymmetric continuation: the +2/−1 ATR barrier pair should be hit target-first more often than the 33.3% gross breakeven, and a meta-model should identify the subset where that is most true.

**Frozen design, summary only.** 1H decision bars anchored to New York 17:00; AUD/USD, EUR/USD, GBP/USD pooled; ATR(14) Wilder; +2.0/−1.0×ATR barriers, 48-trading-hour timeout, ambiguous same-minute double touches counted as stops, gap-through exits at the next present bar; entry at next present 1-minute open adjusted by half the calibrated spread; deterministic admission under USD-exposure caps; pooled three-outcome LightGBM meta-model over decision-time features; threshold chosen on a 12-month calibration slice by expected net R; nine expanding walk-forward folds, test years 2016–2024, 48-hour purge, sealed 2025 excluded throughout. Full pseudocode, parameter register, and feature list are in the archive and are deliberately not reproduced here: enough detail to recognise the strategy, not enough to retune it.

**Path to the test.** The originally frozen rule produced five events in sixteen years. An outcome-blind diagnostic — counts only, no labels or returns inspected — showed a maximum pullback-depth cap was structurally incompatible with reaching the reference average. The cap was removed as the single change (delegated choice, recorded), producing v2 with 1,514 pooled events and 593 Gate 0B clusters. This was calibration of event supply before outcomes existed, not tuning; the distinction is load-bearing and is preserved in the harness (§9).

**Trials.** Trial 1 allowed negative thresholds; the model took trades it expected to lose on, concentrated in one year, endpoint −0.0213R, 174 taken. Trial 2 pre-registered one change — a threshold floor at zero — and produced the programme's only positive endpoint, +0.0018R, on 109 taken: below the 200 minimum and therefore statistically meaningless. A five-agent debate then authorised exactly one further trial under frozen terms: coverage fixed at 26% by calibration quantile, hard kill if taken <200 or endpoint ≤0 at 2×, no trial 4. Trial 3 took 209, mean +0.046R at 1× and −0.048R at 2×, endpoint −0.0128R. **Alpha gate failed; hard kill fired.**

**Why it stays dead.** The best honest reading is a filter that roughly halved the rule's loss rate and survived unstressed costs at adequate coverage, but not the survival bar. Any further change — threshold, coverage, features, barriers, pairs — would be selected after seeing three trial outcomes on the same folds, which converts a falsification test into a search. The trial budget, the hard kill, and the 5–0 stop vote all say the same thing.

---

## 4. Tombstone: Generator #2, volatility-compression breakout, and shadow Stage A

**Hypothesis.** After a period of compressed volatility — low ATR percentile and a narrow prior-day range — a decisive break of the prior range in liquid hours begins a directional expansion that reaches +2 ATR before −1 ATR often enough to pay costs, with the same meta-model filtering as Generator #1.

**Authorisation.** This generator existed only because iyeni overrode a 3–1–1 stop vote after Model 1's kill, on builder guardrails: exactly one new candidate, pre-registered, then stop if it failed. The override and its terms were recorded as iyeni's decision; gates were not silently softened.

**Blind stage and ladder.** The frozen rule produced 56 event clusters against the 360 floor — a 6.4× miss, no labels computed. Iyeni overrode a further 3–2 stop vote to allow exactly one blind loosening ladder: six cumulative rungs declared in advance, counts and clusters only, stop at the first rung reaching 400 clusters, accept the final rung only if it reached 360, no branching, skipping, reordering, or second loosening. Rung L5 was accepted and refrozen verbatim at 597 clusters. The ladder is the correct way to fix event supply — outcome-blind, pre-declared, red-lined — and its details live in the archive and the trial ledger, not here.

**Alpha gate.** Rule-alone target rate 32.3%, −0.035R at 1× and −0.136R at 2×: nearer breakeven than trend-pullback, still negative. The meta-model took 103 trades (below the 200 floor), mean +0.078R at 1× and −0.026R at 2×, endpoint −0.0053R, placebo −0.0308. **Alpha gate failed on both endpoint and coverage; hard kill.** A post-hoc observation that GBP/USD alone was positive at 1× while AUD and EUR were negative is recorded as exploratory forever: selecting the winning pair after seeing results is textbook selection bias and earns no test on examined data.

**Shadow Stage A.** Iyeni overrode a 4–1 stop vote for one final, cleaner test: a no-capital cross-sectional shadow study. Forward-only testing was arithmetically infeasible (about eleven taken trades per year implies roughly seventeen years to reach 200), and the sealed 2025–26 period would yield only about twenty-one taken trades, so the design moved cross-sectionally. Stage 0 pre-registered and hashed the protocol before any download: Generator #2 at L5 only, a pair-blind model retrained on all 2010–2024 data from the original three pairs, threshold frozen at the score giving 20.1% out-of-fold coverage (t\* = 0.111226). Stage A then ran once on twelve untouched pairs, spreads calibrated raise-only before labelling, with a pass requiring endpoint >0 at 2×, above the 95th placebo percentile, and at least 200 taken. Result: 2,870 eligible, 783 taken, mean −0.018R at 1× and −0.139R at 2×, endpoint −0.0378R, placebo median −0.0536, p95 −0.0347, p=0.085. **Fail — hard kill, permanent stop for both generators.** Stages B (sealed holdout, descriptive only) and C (execution-cost shadow) were conditional on passing and never ran.

**Why it stays dead.** Stage A removed every excuse the earlier tests left open: sample size, instrument familiarity, threshold freedom, coverage. The model still ranked better than random and still lost money at unstressed costs. Multiplicity cuts against it further — the hypothesis reached Stage A because it was the best survivor of a long search, so p=0.085 overstates even the weak ranking evidence. Nothing on examined data can reopen this generator.

---

## 4A. Tombstone: Equity-index overnight-gap fade

**Hypothesis and frozen design.** Overnight gaps in equity indices, formed in thin liquidity, overshoot; when cash-market liquidity returns, price partially reverses toward the prior cash close. The study was pre-registered on 2026-12-25, before any index download, as a fresh mechanism-first test distinct from both dead FX generators. Eight OANDA index CFDs were used — NAS100, SPX500, US30, DE30, FR40, UK100, JP225, and AU200 — across US, European, UK, Japanese, and Australian sessions, with local cash-open times handled through named timezones and daylight-saving rules. The frozen rule made its decision sixty minutes after local cash open: if an index remained displaced by more than 0.5×ATR(14, 1H) from its prior cash close, fade the displacement toward that close. Barriers were +1.5×ATR target and −1×ATR stop, with a 24-trading-hour timeout, ambiguous touches counted conservatively, gap-through stops filled at the executable open under the guard patch applied before the scorer ran, and financing debited at 8% per year. The one-shot gate required at least 800 taken, mean net R greater than zero at 2× costs including financing, and placebo p<0.05. Failure was a hard kill, with no subsets or rescue variants.

**Blind audit.** The audit passed **8/8** before any outcome was computed. Every index supplied 15.0 years of M1 history, with session coverage from 0.89 (AU200) to 0.99 (the three US indices). Raise-only bid/ask-calibrated spreads were SPX500 0.6, FR40 1.5, UK100 1.6, NAS100 2.0, DE30 2.0, US30 3.0, AU200 3.2, and JP225 8.0 points. Data supply, coverage, and instrument availability were therefore not the limiting factors; the study proceeded exactly as pre-registered.

**One-shot result.** The scorer ran once and produced **23,828 taken** trades — nearly thirty times the minimum sample. The win rate was **38.0%**, below the 40.0% gross breakeven implied by +1.5/−1 geometry before costs. Mean net R was **−0.109R at 1× costs** and **−0.247R at 2× costs**, with sign-flip placebo **p=1.0**. **Verdict: FAIL — HARD KILL.** Unlike the FX generators, this hypothesis did not merely survive unstressed costs and die under the 2× survival bar; it lost money at 1×, so cost stress was not the deciding factor.

Every index was negative even at 1× costs, leaving no legitimate subset to rescue:

| Index | Taken | Mean R, 1× | Mean R, 2× |
|---|---:|---:|---:|
| NAS100 | 3,106 | −0.147 | −0.338 |
| SPX500 | 3,095 | −0.082 | −0.231 |
| US30 | 3,153 | −0.046 | −0.138 |
| DE30 | 2,894 | −0.054 | −0.123 |
| FR40 | 2,856 | −0.071 | −0.168 |
| UK100 | 2,954 | −0.086 | −0.192 |
| JP225 | 2,917 | −0.160 | −0.314 |
| AU200 | 2,853 | −0.235 | −0.474 |

**Closure.** The study is closed under its pre-registered terms: no subset or variant selected from these outcomes may be retested on the same index history. On 2026-12-26 iyeni chose to close it out, with **no new study yet**. Future work must begin as a fresh pre-registered hypothesis on untouched data.

---

## 5. Design lessons for a fresh study

These lessons may inform the design of a future study **stated in advance**. They may not be tuned, subset-validated, or parameter-selected on data this programme has examined. Any use requires a fresh pre-registered hypothesis on untouched data, its own kill rule, and the same 2× survival gate. Win rate is a diagnostic, not the objective: at 2:1 geometry the programme reached roughly 37% against 41.3% breakeven at 2×, and mechanically raising win rate by narrowing targets raises breakeven faster. The endpoint remains mean net R per eligible opportunity at 2× costs.

**Lesson 1 — cost-first geometry.** Modelled cost was about 0.12R per trade at 1×, 0.24R at 2×; that drag, not prediction quality alone, decided every gate. Wider barriers (for example +3/−1.5×ATR at the same ratio) roughly halve cost-per-R and pull 2× breakeven win rate from 41.3% toward 37%, at the price of longer holds, more timeouts, and greater regime exposure. Geometry must be chosen from cost arithmetic in the pre-registration, never searched over outcomes.

**Lesson 2 — liquid windows only.** Calibrated liquid spreads were 1.3–1.8 pips; rollover medians were 3.5–6.0 pips with p95 up to 12.9. Entries in thin sessions pay several times the cost for the same signal. A fresh design should ban rollover and thin-session entries in the frozen rule, and treat spread-to-ATR ratio as a hard eligibility gate, not a feature.

**Lesson 3 — selectivity needs sample scale.** The most selective slice (top ~14% of scores, trial 2) was the only positive reading; forcing 26% coverage diluted it. But selectivity without scale is untestable: distinguishing a true 45% win rate from 41.3% breakeven at conventional power needs roughly 1,100 independent taken trades, and a true 44% needs about 2,100. A fresh design must state its coverage floor and its event supply together, before download, and abort blind if supply cannot support the floor.

**Lesson 4 — earn the spread where possible.** Market entry pays the spread; a pullback limit entry earns part of it, at the cost of missed fills and adverse selection on the fills that do occur. That was Model 2's intent and it remains unbuilt. Any fresh design using limit entry must freeze fill modelling — trade-through requirements, expiry, partial fills, gap-through handling — before outcomes, and must not book price improvement that is not proven executable.

**Lesson 5 — mechanism features over technical features.** Thirty-five technical features ranked weakly (placebo p=0.085 on unseen pairs); that is close to their ceiling. Features with an economic reason to predict — rate differentials, positioning, session flows, forced-trading calendars — start from a mechanism: someone on the other side who must trade. A fresh hypothesis should name that counterparty in the pre-registration.

**What not to do.** No bigger models, neural overlays, or foundation models as a remedy for a negative base signal; they enlarge the search space and manufacture apparent improvement. Trying roughly a hundred variants on examined data inflates the best result by about two and a half standard errors — at Stage A's precision, almost exactly the win-rate gap that needed closing, with no edge at all. No threshold, pair, barrier, or coverage tuning on examined data. No reopening sealed 2025 to adjudicate a design choice. The equity-index gap-fade study (§4A) had the correct form — distinct mechanism, untouched instruments, frozen rule, blind audit before outcomes, hard kill — and was nevertheless falsified decisively. Correct form does not create an edge; it prevents a false one from being believed.

### 5.1 Lessons quantified

The arithmetic behind §5, for use in fresh pre-registrations. At +2/−1 geometry, gross expectancy per taken trade is 3p − 1 where p is target-hit rate; net expectancy subtracts cost-per-R. The programme's taken trades achieved p ≈ 0.37, gross ≈ +0.11R, against cost ≈ 0.12R at 1× and ≈ 0.24R at 2×. Closing the 2× gap by prediction alone required p ≈ 0.413, an improvement of about 4.3 percentage points — at Stage A's 783 taken trades, a standard error on p of roughly 1.7 points, so the gap was about two and a half standard errors: not a polish, a different strategy. Closing it by geometry instead: doubling both barriers to +4/−2 (or +3/−1.5 at the same ratio with proportionally longer timeout) roughly halves cost-per-R to ≈ 0.12R at 2×, moving breakeven p to about 0.373 — approximately what the dead generators already achieved, before accounting for the lower hit rate and longer exposure wider barriers bring. Closing it by session discipline: excluding rollover and thin-session entries removes trades paying three to four times liquid spreads; if a tenth of trades pay triple cost, they contribute roughly a quarter of total cost drag. Closing it by selectivity: trial 2's top-14% slice was the only positive reading, but at 109 taken its interval spanned zero comfortably; a design targeting that selectivity needs roughly seven times the eligible supply to reach 800 taken. None of these calculations selects a parameter for examined data. They size the design problem a fresh study must solve on paper before it downloads anything.

---

## 6. Reusable harness I — data audit and canonical dataset

**Inventory before acquisition.** Establish what data already exists before building any download pipeline. Record instruments, timeframe, date range, timezone, file format, volume meaning, source, and price type — bid, ask, mid, or a single unnamed series. An unconfirmed price type is an assumption in every downstream claim: no bid/ask rules, spread claims, or executable-fill claims may be built on a single series until the assumption is resolved or replaced with an explicit cost model. In this programme the series was confirmed mid (OANDA v20, price "M", tick-count volume, UTC bar-open) from iyeni's own download notebook, and bid/ask candles from the same API supplied spread calibration. Raw candles stay where the owner keeps them — here, local and gitignored — while manifests, hashes, code, and result files go to version control.

**Gate 0 audit.** Before any event is counted, a local auditor emits a compact manifest: file hashes, row counts by period, date range, gaps, duplicates, ordering, invalid OHLC rows, flat-bar share, and volume statistics. Duplicates and out-of-order bars are rejected, never silently sorted or deduplicated; silent repair hides feed faults and changes labels. Missing minutes mean no bar — prices are never forward-filled. Volume from tick counts is an activity feature only, renamed `tick_count` so nobody mistakes it for traded volume. The audit verdict is pass, pass-with-flags, or fail, with flags (such as AUD's 5.6% flat bars) carried into every later interpretation. Split boundaries freeze only after the audit settles coverage and gaps.

**Canonical resampling.** Decision bars are built causally from the 1-minute base: completed bars only, a stated session anchor (here New York 17:00), minimum coverage within the bar, and a freshness requirement on its final minutes. Warm-up produces no events. Indicator seeding and warm-up length are defined exactly, because two implementations of "EMA200" that seed differently are two different strategies. Volatility is computed from the single mid series; ask highs and bid lows are never mixed into a bar. Different volatility estimators are not interchangeable — sigma is not ATR — and any substitution requires recalibration of barrier geometry before, not after, testing.

**Outcome-blind event supply (Gate 0B).** Before any label or return is computed, count eligible events and, more importantly, independent event clusters: overlapping same-direction exposures merge transitively, because correlated trades are not independent samples however many rows the dataset holds. Report the funnel stage by stage so the binding constraint is visible — in this programme a depth cap, then a range cap, each invisible until the funnel was printed. Enforce blindness in code: a blind report containing a label or return field raises an error. If supply is short, loosening is permitted only while still outcome-blind, under a pre-declared ladder with red lines, stopping at the first rung that clears the floor and refreezing verbatim before any label exists. One ladder, ever, per generator.

### 6.1 Audit manifest — required fields

The manifest is the contract between raw data and every later claim. Minimum fields, per instrument: file name and SHA-256 hash; row count; first and last timestamp; timestamp format, timezone, and bar-open/bar-close convention; price type and source API parameters; volume meaning; duplicate count; out-of-order count; invalid OHLC count (high below low, close outside range, non-positive prices); gap distribution (count and maximum, with weekend gaps distinguished from intraweek gaps); flat-bar share (open = high = low = close); coverage by year and by session; and the auditor version that produced it. A manifest missing price type or timestamp convention is incomplete however clean the rows are, because both silently change labels. Hashes are recomputed at the start of any run that claims to use the canonical dataset; a mismatch stops the run. In this programme the three original files hashed to values recorded in the archive, totalled about 18.0M rows from 2010-01-03, and contained zero structural faults — the flat-bar flag on AUD/USD (5.6%, against 2.8% EUR and 3.7% GBP) being the only material caveat, indicating thinner quoting in some sessions and arguing for the spread-to-ATR eligibility gate that later designs retained.

### 6.2 Session and calendar discipline

Sessions are defined by local open and close in named timezones, with daylight-saving transitions handled by a timezone database, never by fixed UTC offsets. The decision-bar anchor, session boundaries for spread schedules, rollover windows, and weekend boundaries are all stated in the pre-registration and implemented once, in shared code, so the auditor, labeller, and scorer cannot disagree. Holidays are handled either by an explicit exchange calendar or by stale-bar detection — a session whose bars are absent or flat beyond a stated threshold produces no events — and the chosen method is recorded. The closed index study (§4A) is the worked example of why this matters: eight indices across five timezones, both hemispheres' DST, and a rule defined relative to local cash open. A one-hour calendar error there does not add noise; it tests a different hypothesis. Session definitions also drive costs: the same trade entered at rollover paid three to four times the liquid spread in this programme, so session is simultaneously a calendar fact, a cost variable, and an eligibility gate.

### 6.3 Indicator definitions

Any indicator entering a frozen rule is defined to reimplementation standard: formula, smoothing method (Wilder smoothing is not an exponential moving average with the same period), seeding, warm-up length in bars, handling of missing bars inside the window, and the exact bar at which the value becomes available for a decision. ATR(14) Wilder on completed 1H bars, RSI(14) Wilder, and EMA seeding with a multiple-of-period warm-up were the programme's conventions; a fresh study may choose others but must state them with the same precision. Features are decision-time only: a feature that uses the decision bar's close is available only after that bar completes, and entry is then the next present bar. Any feature whose availability timestamp cannot be stated does not enter the design.

---

---

## 7. Reusable harness II — labelling, fills, and costs

**Triple-barrier labelling.** Each candidate event is labelled by which barrier resolves first on the finest available bars: target, stop, or timeout. Barriers anchor to the executable entry price, not the signal close. Same-bar double touches, where bar data cannot order the touches, are ambiguous and counted conservatively as stops. An event that runs out of bars before its time barrier is censored and dropped — never labelled a timeout or assigned the last available price, which biases results near data and fold boundaries. Events resolving into a sealed period are excluded unlabelled. Timeout outcomes carry their realised mark, or a pre-declared expected-value term, stated in advance; the choice is part of the contract, not a post-hoc knob.

**Fills and gaps.** Entry occurs at the next present bar after the decision, adjusted by half the calibrated spread and a stated slippage allowance; decision-time information only, with latency scenarios declared. A bar opening beyond a stop fills at that first executable open, not at the stop price, and gap-throughs are flagged as their own cohort. A gap through the target is capped at the target unless price improvement is proven executable; expectancy must not be flattered by unfillable prices. Limit-entry designs additionally freeze trade-through, expiry, and partial-fill rules. Research labels on mid prices with modelled spreads are simulations, and every report says so; practice-account fills carry zero gate weight.

**One cost identity.** Costs enter exactly once, through one function: session-dependent calibrated spread, slippage, and financing where holding periods require it, converted to R at the event's own ATR. Calibration is raise-only — observed spreads may raise assumed costs, never lower them below the pre-registered schedule — and calibration completes before labelling. Report results at 1× costs descriptively and judge survival at 2×; a breakeven cost multiple may be reported but never used to rescue a failed gate. Session schedules matter: rollover and weekend-boundary spreads in this programme were multiples of liquid spreads, and any design that ignores session in costs is understating its largest expense. Spread-to-ATR eligibility gates keep cost-per-R bounded when volatility collapses.

**Sizing and portfolio reality.** Fixed fractional risk per trade, deterministic admission when candidates compete (a stated priority order, ties broken deterministically), caps on concurrent and same-direction exposure, and blocked or abstained opportunities scoring 0R inside the endpoint denominator. The endpoint is a portfolio quantity per eligible opportunity, not a per-taken-trade average that coverage choices can game. Drawdown breakers and kill-by-silence deadlines are part of the contract. Kelly-style sizing, if used at all, may only reduce size below the fixed fraction.

### 7.1 Labelling edge cases — rulings table

| Case | Ruling | Reason |
|---|---|---|
| Target and stop both touched within one finest bar | Ambiguous; counted as stop | Bar data cannot order touches; conservative direction only |
| Bar opens beyond stop | Fill at that open; flag gap-through cohort | Booking the stop price invents liquidity |
| Bar opens beyond target | Cap at target; flag cohort | Price improvement must be proven executable |
| Bars run out before timeout (data end, sealed boundary) | Censored; excluded unlabelled | Inventing an exit biases boundary folds |
| Missing minutes inside holding window | Resolution continues on present bars; freshness rules apply | Forward-filling fabricates prices |
| Timeout with position open | Realised mark at timeout, or pre-declared expected-value term | Choice frozen in advance, stated in report |
| Entry bar absent (gap after decision) | Next present bar within a stated staleness limit, else no trade | Prevents entries at stale prices |
| Financing over multi-day holds | Debited at stated annual rate, both sides unless mechanism justifies asymmetry | Overnight holding is not free |
| Spread at entry vs exit sessions differ | Cost uses each leg's session schedule | Rollover exits are expensive exits |

### 7.2 Sizing, caps, and admission — distilled values

The programme's confirmed risk frame, retained as the default for fresh studies unless a pre-registration argues otherwise from mechanism: fixed fractional risk of 0.5% of equity per trade, sized from stop distance with a volatility buffer; maximum two concurrent positions; aggregate open risk capped at 1.0% of equity and same-direction (shared-currency) risk at 0.75%; pending and unknown-state orders count as reserved risk; deterministic admission priority when candidates compete, with ties broken by a stated instrument order; drawdown breakers that halt new entries at stated thresholds; and a decision deadline after which silence kills the study. Caps operate inside the endpoint — a blocked trade scores 0R and stays in the denominator — so a design cannot improve its headline by generating candidates it could never have taken. These values are risk policy, not fitted parameters; changing them for a fresh study is a design decision to state in advance, and changing them after seeing results is a trial.

---

---

## 8. Reusable harness III — leakage control, splits, baselines, placebo

**Chronological evaluation only.** No random splits, ever. Expanding walk-forward folds with test blocks strictly after training data; calibration slices immediately before each test block; thresholds, preprocessing, and cost parameters fitted on training/calibration data only, fold-locally. Labels whose resolution windows overlap a test fold are purged from training, with embargo where reuse demands it. Cross-instrument correlation is handled by grouping: overlapping same-direction events are one cluster for supply counting and are never split across train and test in a way that leaks a shared move. When a second model consumes a first model's predictions, it receives purged out-of-fold predictions only. The final holdout stays sealed until design, defaults, and kill criteria are fixed, with an access log from the first training run; a holdout consulted during design is training data with extra steps.

**Effective sample size.** Eighteen million rows contained, for decision purposes, a few hundred independent clusters and at most a few thousand events. Report clusters, taken counts, and dependence-aware intervals (week-block bootstrap) beside every headline. Power arithmetic belongs in the pre-registration: if the design cannot distinguish a plausible edge from breakeven at attainable sample size, the study is exploratory and must be labelled as such, or redesigned cross-sectionally, or not run.

**Baselines on identical terms.** Every result is reported against rule-alone, always-long, always-short, no-trade, and momentum/mean-reversion references as applicable, on the same events, folds, and costs. A meta-model that merely halves a losing rule's losses has demonstrated filtering, not edge, and the report must say which. Directional accuracy, AUC, calibration, and win rate are diagnostics; the endpoint is net expectancy after stressed costs. Headline percentages from other projects are meaningless without universe, timeframe, horizon, costs, and test design attached.

**Placebo beside every trial.** Shuffled-label or sign-flip placebos run through the identical pipeline, with the real endpoint reported against the placebo distribution, not only against zero. Passing requires beating the placebo's 95th percentile as well as zero, because a pipeline with subtle leakage beats zero easily and beats its own placebo only if the signal is real. Placebo method, repetitions, and seed are frozen in advance; limitations (for example sign-flip symmetry assumptions) are recorded with the result.

### 8.1 Leakage catalogue

Leakage in this domain is rarely a single dramatic error; it is an accumulation of small conveniences. The catalogue below is checked, item by item, before any result is believed.

- **Label overlap.** Training events whose barrier windows extend into the test fold carry test-period information. Purge by resolution deadline, not signal time.
- **Calibration bleed.** Thresholds, scalers, imputers, or cost parameters fitted on data that includes the test block, however indirectly.
- **Feature availability.** Indicators using the forming bar, revised data, or values published after the decision timestamp.
- **Selection on outcomes.** Instruments, sessions, years, subgroups, or geometry chosen because they performed; includes "robustness checks" that quietly become the headline.
- **Threshold gridding.** Any parameter chosen by test performance, including coverage levels and abstention bands.
- **Stacked-model memorisation.** A second model trained on a first model's in-sample predictions learns the first model's overfit; purged out-of-fold predictions only.
- **Holdout erosion.** Repeated "final" looks, or design decisions justified by holdout behaviour. One look, pre-registered, or none.
- **Cost optimism.** Spreads from liquid hours applied to all hours, mid-price fills, ignored financing, unmodelled slippage — leakage of the economic kind, flattering every result equally.
- **Survivorship and instrument selection.** Universes chosen with knowledge of which instruments trended, ranged, or remained listed.
- **Preprocessing order.** Resampling, smoothing, or outlier treatment applied to the full series before splitting, smearing future information backwards.

### 8.2 Statistical reporting standard

Report, for every trial: eligible opportunities, taken count and coverage, cluster count, mean net R per taken trade at 1× and 2×, endpoint per eligible opportunity at 2×, target-hit rate with its breakeven at both cost levels, placebo distribution summary and percentile of the observed endpoint, week-block bootstrap interval for the endpoint, per-fold and per-instrument breakdowns (labelled descriptive, never as selection evidence), censored and ambiguous counts, and the trial's number against budget with inherited multiplicity. Intervals accompany every headline; a point estimate without an interval is an anecdote. Where taken counts are small, say so in the headline sentence, as trial 2's positive endpoint required. Power arithmetic — what effect size the attained sample could have distinguished from breakeven — belongs in the report, so a null result is correctly read as either "effect absent or too small to matter" or "test incapable of telling", and never blurred between the two. Stage A was the former; a forward-only shadow would have been the latter, which is why it was redesigned cross-sectionally before running.

---

---

## 9. Reusable harness IV — pre-registration, trial accounting, gates, kill rules

**Pre-register before touching outcomes.** Each study or trial records, before download or labelling as applicable: hypothesis and mechanism, instruments, frozen rule, feature list, model and hyperparameters, seed, threshold rule, barriers, cost schedule, primary endpoint, placebo method, sample-size floor, pass gate, hard kill, decision date, and what a pass authorises (replication, never capital directly). The document is hashed and committed; amendments void the study. Defaults are labelled confirmed, delegated, or proposed, with who chose them — a delegated default is recorded as delegated, not as the owner's pick.

**Spend trials without searching for a pass.** A trial budget caps total attempts; each trial states its single change and reason in advance. Thresholds are chosen on calibration data by a frozen rule — expected-value floor or coverage quantile — never gridded against test outcomes. Winning subgroups found after seeing results are selection bias, earning at most a fresh pre-registration on untouched data. Every trial report is kept, failures included, each in its own file; code may be overwritten, verdicts may not. Multiplicity is stated beside any p-value: a result that survived a long search is weaker than its nominal significance.

**Gates and hard kills.** Gates are sequential and blocking: data audit, event supply, baselines, alpha gate (endpoint >0 at 2×, minimum taken, above placebo p95), then — only on a pass — sealed-holdout or shadow validation, then replication. A hard kill fires automatically on its stated conditions; renegotiating it after the result is precisely what it exists to prevent. Silence past a decision deadline is a kill. Overrides of stop recommendations belong to iyeni alone, are recorded as overrides with tightened terms — untouched data, one shot, hard kill, stated scope — and those terms do not soften at the next failure. This programme's history (§11) is the worked example: three overrides, each honoured under stricter terms, each ending in the kill the terms specified.

**Run discipline.** Dependent commands chain fail-fast so an early failure stops the block; a verification checkpoint (expected outputs exist, are fresh, cover every instrument through the required end date) precedes any one-shot, irreversible, or commit step. Scripts exit nonzero on incomplete input and write results only on success. Long downloads checkpoint and resume, back off on rate limits, and distinguish authorization errors from throttling. If a downstream step ran on incomplete data, its result is declared invalid, its numbers are never quoted, and any contamination of a one-shot test is stated plainly before any rerun under pre-registered terms. One consistent interpreter owns the installed packages on the run machine, named identically in every command block.

### 9.1 Gate sequence

| Gate | Question | Evidence required | Failure consequence |
|---|---|---|---|
| 0 | Is the data fit to test on? | Audit manifest, hashes, price type confirmed | Stop; fix data or abort |
| 0B | Are there enough independent events? | Outcome-blind cluster count vs floor | One blind ladder, else stop |
| 1 | What do baselines earn? | Rule-alone and reference baselines, identical terms | Context for alpha gate; no pass/fail alone |
| 2 | Does the filtered strategy clear survival costs? | Alpha gate: endpoint >0 at 2×, taken floor, placebo p95 | Hard kill |
| 3 | Does it replicate untouched? | Fresh instruments or sealed holdout, one shot, pre-registered | Hard kill; no rescue variants |
| 4 | Are execution costs as modelled? | Forward shadow with bid/ask logging, fixed duration | Inconclusive or worse costs = kill |
| 5 | Is there a capital case? | Separate authorisation after replication and shadow | Default: no |

No gate may be skipped because a later gate looks more informative, and no gate's evidence may be generated before the previous gate passes — in particular, labels are not computed before event supply passes, and holdouts are not opened before the alpha gate passes. The sequence is what makes each stage's blindness meaningful.

### 9.2 Override protocol

An override is a recorded decision by iyeni to proceed past a stop recommendation or a fired kill, under tightened terms. The record states: the recommendation overridden and its vote, iyeni's instruction in their own terms, the single test the override authorises, the untouched-data requirement, the hard kill that will fire on failure, the scope limit (one generator, one ladder, one one-shot test), and the capital prohibition. Terms tighten at each successive override; they never loosen. An override does not retroactively convert a failed gate into a passed one, and the trial ledger continues to count. Three overrides were exercised in this programme and each bought exactly one honest test; the protocol is retained because it kept owner autonomy and evidentiary honesty compatible, which a flat prohibition or an unrecorded exception would not have.

---

---

## 10. Governing contracts, distilled

The archive accumulated governing sections through several hundred-agent revision rounds; their surviving substance is distilled here. Where the archive and this section differ, this section governs.

1. **One estimand.** Primary endpoint: portfolio net R at 2× modelled costs per eligible opportunity, abstentions and blocked trades scoring 0R in the denominator, summed over pre-registered folds, with week-block bootstrap intervals. No secondary metric can override it.
2. **One dataset contract.** Canonical hashed dataset, confirmed price type, causal resampling from the finest bars, missing bars never filled, volume meaning stated, raw data local, manifest versioned.
3. **One cost function.** Session-calibrated, raise-only, applied once, converted to R per event; survival judged at 2×, 1× reported descriptively.
4. **Outcome-blind supply first.** Clusters counted before labels exist; blindness enforced in code; one pre-declared loosening ladder maximum, refrozen before labelling.
5. **Leakage discipline.** Chronological folds, purge and embargo, fold-local calibration, purged out-of-fold predictions between stacked models, sealed holdout with access log.
6. **Deterministic admission.** Fixed fractional sizing, stated priority under caps, same-direction exposure limits inside the endpoint, drawdown breakers, kill-by-silence.
7. **Trial accounting.** Budget, single-change trials, frozen threshold rules, all reports kept, multiplicity stated, placebo beside every result.
8. **Hard kills bind.** Pre-registered failure conditions stop the line automatically. Overrides are the owner's, recorded, and tighten rather than loosen terms.
9. **No capital pathway inside a research programme.** A passed gate authorises fresh replication, then shadow validation of execution costs, in that order. Broker builds, live hosts, and order placement require separate authorisation after those steps; practice fills never count as evidence.
10. **Scope freeze.** Features, models, and instruments outside the pre-registration do not enter mid-study. Undefined features (BER/BP) stay excluded until formally specified and ablated in a fresh design. Dormant challengers stay dormant until their unlocking gate passes — and if it never passes, they are removed, as happened here.
11. **One clean source of truth.** Improvements merge into the governing document; superseded documents are archived or deleted at the owner's instruction, not left as competing authorities. This slim edition is that rule applied to the plan itself.
12. **Honest reporting.** Every headline carries its baseline, out-of-sample design, taken count, trial number against budget, placebo result, kill criterion, price-type assumption, cost schedule, censored-event and gap-fill handling, and data provenance. Synthetic-data results verify plumbing and are never quoted as market performance.

### 10.1 Reporting checklist — attached to every result

Before any number leaves the harness, confirm the report states: hypothesis and mechanism; instruments, data source, price type, and date range; frozen rule reference and pre-registration hash; eligible, taken, coverage, and cluster counts; endpoint at 2× with interval; mean per taken trade at 1× and 2×; target-hit rate and breakevens; baselines on identical terms; placebo method, percentile, and p-value; per-fold and per-instrument descriptive breakdowns; censored, ambiguous, and gap-through counts; cost schedule and calibration date; trial number, budget, and inherited multiplicity; gate faced and verdict; hard-kill status; capital statement; and known limitations, including any incident during the run. A result that cannot fill this checklist is not ready to be believed, however striking the headline.

---

## 11. Decision and override log, compressed

Full detail is in `DECISIONS.md` and the archive. The compressed record:

- **2026-12-18** — iyeni commissions the plan; BER/BP excluded until defined; research/education framing; Gmail/Calendar connection declined.
- **2026-12-22** — Eight build decisions accepted (1H primary, ATR(14) Wilder, +2/−1 barriers, 48 trading hours, trend-pullback side assignment, seed 42, NY 17:00 anchor, split discipline). Model 2 (neural weighting of all 50 volatility formulas, bounded buy/sell limits) explicitly requested by iyeni; designed as a constrained overlay, gated behind Model 1 evidence. Iyeni's own 2010-to-present M1 candles replace provider downloads; CSVs stay local and gitignored by iyeni's choice.
- **2026-12-24** — Revision rounds, frozen trend-pullback pseudocode, 15-fix amendment, broker-execution design (practice-only), evidence-logic section. Decision sheet confirmed by delegation ("you decide"): Gate 0B ≥360 clusters, trial budget 20, minimum taken 200, kill-by-silence, iyeni as seal holder. Evidence chain runs: Gate 0 pass with flags, calibration raise-only, outcome-blind diagnostic, v2 refreeze by delegation, Gate 0B pass (593), baselines negative, Model 1 trials 1–3, hard kill. Standing instruction set: five agents debate every decision needed from iyeni.
- **2026-12-24, overrides** — Iyeni overrides a 3–1–1 stop vote for exactly one new generator (volatility-compression breakout); overrides a 3–2 stop vote for one blind loosening ladder (L5 accepted, 597 clusters); generator fails its alpha gate (103 taken, −0.0053R); overrides a 4–1 stop vote for the cross-sectional shadow study under pre-registered one-shot terms.
- **2026-12-25** — Shadow Stage A fails on 12 untouched pairs (783 taken, −0.0378R, placebo p=0.085). Five-agent debate votes 5–0 stop; iyeni accepts. Final verdict recorded (§0E of the archive). Design lessons added at iyeni's request (§0F). Fresh equity-index gap-fade study pre-registered as a separate programme. Plan slimmed to this governing edition at iyeni's instruction, archive preserved; Model 2 and Kronos removed as unbuilt, by iyeni's choice, recoverable from the archive/tag.
- **2026-12-26** — Equity-index overnight-gap fade blind audit passes 8/8; one-shot test fails (23,828 taken, 38.0% win rate, −0.109R at 1× / −0.247R at 2×, placebo p=1.0). Hard kill; all eight indices negative at 1×. Iyeni chooses to record the verdict and close the study, with no new study yet.

The pattern in this log is the governance working as intended: recommendations to stop were made plainly, overrides were iyeni's to make and were recorded as such, each override bought exactly one honest test under tighter terms, and the final stop was accepted when the cleanest test failed. Neither the gates nor the overrides were ever silently rewritten after a result.

### 11.1 What the debates contributed

Five-agent debates (quant, statistician, risk, devil's advocate, builder) were iyeni's standing rule for decisions, and their votes are part of the evidence record: trial 3 authorised 5–0 under frozen terms; stop recommended 3–1–1 before Generator #2, 3–2 before the ladder, 4–1 before the shadow study, each overridden by iyeni under tightened terms; final stop 5–0, accepted; tuning on examined data refused 5–0; slimming this plan approved 3–2 with archive safeguards. The pattern worth retaining is structural, not numerical: a named devil's advocate whose job is to make the strongest case against the emerging consensus, a chair recommendation distinct from the vote count, flip conditions stated by each side, and the owner's decision recorded separately from both. Debates do not create evidence and their votes are never reported as results; they exist to surface the strongest objections before terms are frozen, when objections are still cheap.

---

## 12. Artefact and script inventory

Retained artefacts, so the record can be audited and the harness reused without resurrecting dead specifications. Repository: `v1mbi/trading_bot` (private). Candles and credentials are never in the repository.

| Artefact | Role | Status |
|---|---|---|
| `audit_local_candles.py`, `audit_manifest.json` | Gate 0 audit and manifest | Retained, reusable |
| `calibrate_spreads.py`, `spread_calibration.json` | Bid/ask raise-only spread calibration | Retained, reusable |
| `diagnose.py`, `diagnostic_*.json` | Outcome-blind funnel diagnostic | Retained as method example |
| `gate0b.py`, `gate0b_report.json` | Cluster counting, event-supply gate | Retained, reusable |
| `baselines.py`, `baselines_report.json` | Baseline ladder on identical terms | Retained, reusable |
| `model1.py`, `model1_report*.json` (trials 1–3) | Generator #1 and trial ledger | Tombstone; reports kept, no reruns for tuning |
| `gen2.py`, `gen2_blind.json`, `gen2_ladder.json`, `gen2_report.json` | Generator #2, ladder, alpha gate | Tombstone; reports kept |
| `PREREGISTRATION.md`, `freeze.py`, `download_pairs.py`, `stagea.py`, `shadow_common.py`, `verify_stagea_inputs.py`, `stagea_report.json`, `stagea_spread_calibration.json`, `artefacts/shadow_v1/` | Shadow Stage 0/A protocol, frozen model, one-shot result | Tombstone; frozen artefact kept for audit |
| `INDEX_GAPFADE_PREREGISTRATION.md`, `gapfade_common.py`, `download_indices.py`, `audit_indices.py`, `gapfade.py`, `index_audit.json`, `gapfade_report.json` | Equity-index gap-fade pre-registration, blind audit, one-shot result | Tombstone; study closed, reports kept, no reruns for tuning |
| Plan archive (123pp PDF/text), git tag `plan-123pp-final` | Full pre-slimming record | Evidence, not governing |
| `DECISIONS.md` | Decision and override log | Retained, append-only |

Scripts that encode dead generators remain in the repository as part of the trial ledger; deleting them would thin the audit trail. Their presence is not authorisation to rerun them against examined data in search of a better number. The verifier pattern (`verify_stagea_inputs.py`: completeness of inputs, freshness, no pre-existing report, checked before a one-shot step) is retained as a required component of any future one-shot run.

---

## 13. Pre-registration template for a fresh study

Any study reopening under §16 completes every field before download or labelling, hashes the document, and commits it. Blank fields void the study.

1. **Hypothesis and mechanism.** The effect, its direction, and the counterparty who must trade against it. Why it should persist after costs.
2. **Instruments and data.** Exact instruments, source, price type, timeframe, date range, timezone, session calendar including holidays and DST. Confirmation that the data are untouched by prior design decisions, or a precise account of what was seen.
3. **Frozen rule.** Entry, side, eligibility gates (including spread-to-volatility and session bans), decision time, latency, one-position and clustering rules. Pseudocode sufficient for an independent reimplementation to match event-for-event.
4. **Geometry.** Barriers or exit rule, timeout, ambiguous-touch handling, gap-through fills, censored-event handling, financing. Chosen from cost arithmetic, with the arithmetic shown: expected cost-per-R at 1× and 2×, breakeven win rate at both.
5. **Costs.** Session spread schedule and its calibration method (raise-only, before labelling), slippage, financing, spread-to-ATR eligibility bound.
6. **Model, if any.** Feature list with decision-time availability for each, model class, hyperparameters, seed, training windows, purge/embargo, calibration slice, threshold rule. No feature may be added after outcomes.
7. **Endpoint and gate.** Primary endpoint definition, minimum taken count with power arithmetic, pass conditions including placebo percentile, and what a pass authorises.
8. **Placebo.** Method, repetitions, seed, and its known limitations.
9. **Blind stage.** Event-supply floor, cluster definition, funnel reporting, blindness enforcement, and the single permitted loosening ladder with red lines, if any.
10. **Hard kill and decision date.** Failure conditions that stop the study automatically, the date by which a decision is taken, and kill-by-silence.
11. **Trial accounting.** Trial number against budget, multiplicity inherited from prior searches, and the ledger file where the result will be recorded either way.
12. **Run discipline.** Interpreter, fail-fast command chain, input verifier, checkpoint/resume for downloads, result files written only on success.
13. **Capital statement.** Explicit: no capital, no live orders, practice fills carry zero gate weight, pass authorises replication only.

---

## 14. Recognition list — resurrection variants that remain forbidden

The following are the same dead strategies in new clothing if applied to examined data, however they are labelled. The list is illustrative, not exhaustive; the test is whether parameters, subsets, or geometry were selected after seeing outcomes on that data.

- Trend-pullback with altered depth, band, RSI, slope, or trigger settings; any single-pair version; any coverage or threshold variant of trials 1–3.
- Compression breakout with altered percentile, range cap, break margin, window, or cooldown — including any ladder rung other than the refrozen L5, and including L5 itself retested for a better threshold.
- GBP/USD-only, or any pair subset chosen because it was positive; any session, year, or regime subset chosen the same way.
- Either generator with wider or narrower barriers, different timeout, or limit entry, validated on examined pairs. Geometry lessons (§5) apply to fresh designs on untouched data only.
- A neural overlay, volatility-formula weighting, or foundation-model features added to either dead generator and evaluated on examined data.
- Reopening sealed 2025 to check whether a variant "would have worked"; a single look converts it to examined data and destroys its only value.
- Re-running Stage A pairs with a retrained model, new threshold, or excluded pairs. Stage A was one-shot; its result stands.
- Equity-index gap fade with an altered gap threshold, decision delay, barrier geometry, timeout, session restriction, or index subset — including US30-only or any subset chosen because it was least negative. The gap-fade test was one-shot; its result stands.

Conversely, the following are legitimate and encouraged: reusing the harness scripts for a fresh hypothesis; citing the tombstones and trial ledger; designing cost-first geometry for untouched instruments; and proposing a genuinely fresh mechanism under a new pre-registration when iyeni chooses to reopen research. The line is not between ambition and caution. It is between designing before seeing outcomes and selecting after seeing them.

---

## 15. Glossary

- **Alpha gate** — the pre-registered pass/fail test for a candidate: endpoint >0 at 2× costs, minimum taken count, above placebo p95.
- **Cluster** — a set of overlapping same-direction events merged transitively; the unit of independent event supply.
- **Coverage** — taken trades divided by eligible opportunities; a selectivity measure, never a target to force.
- **Endpoint** — primary metric: portfolio net R at 2× costs per eligible opportunity, abstentions scoring 0R in the denominator.
- **Hard kill** — pre-registered failure conditions that stop a line of work automatically, without renegotiation after the result.
- **Meta-model / meta-labelling** — a model that scores candidate trades generated by a rule and abstains below a threshold, rather than generating trades itself.
- **Outcome-blind** — a stage where counts and supply are inspected but no label, return, or outcome-derived quantity is computed or viewed; enforced in code.
- **Placebo** — the identical pipeline run on shuffled labels or flipped signs, giving the null distribution the real endpoint must beat.
- **Purge / embargo** — removing training samples whose label windows overlap a test fold, and buffering reuse, to prevent leakage.
- **R** — risk unit: profit or loss divided by the trade's stop distance, so results are comparable across instruments and volatility regimes.
- **Raise-only calibration** — observed spreads may raise assumed costs above the pre-registered schedule, never lower them.
- **Sealed holdout** — data never trained on, tested on, or inspected during design, reserved for a single final check under pre-registered conditions.
- **Tombstone** — a summary record of a falsified strategy sufficient to recognise it, deliberately insufficient to retune it.
- **Trial** — any test that touches outcomes; counted against a budget, pre-registered, and kept in the ledger whatever the result.


---

## 16. Reopening conditions, the closed index study, and changelog

**Reopening.** Trading research under this plan's harness may reopen only as a fresh study: a new hypothesis with a named economic mechanism, stated in advance; untouched data; its own hashed pre-registration; sample scale adequate to its selectivity (§5, lesson 3); pass gate of endpoint >0 at 2× costs including financing, above placebo p95, with a pre-registered minimum taken count; hard kill on failure; and a pass authorising only fresh replication, not capital. Nothing on data examined by this programme — the original three pairs' 2010–2024 history, the twelve Stage A pairs, any subset, threshold, geometry, or feature variant of either dead generator — can satisfy these conditions. Sealed 2025 remains sealed and is not a resource for design decisions.

**The index gap-fade study** was the first study under these conditions and was governed by its own pre-registration (`INDEX_GAPFADE_PREREGISTRATION.md`, frozen 2026-12-25 before any index download). Its blind audit passed 8/8 and its one-shot test then failed decisively on 2026-12-26: 23,828 taken, 38.0% win rate, −0.109R at 1× and −0.247R at 2×, placebo p=1.0, every index negative at 1× (§4A). The hard kill fired and the study is closed, with no subsets or rescue variants. Iyeni has chosen no new study yet. The index history examined by that test is now examined data for any gap-fade variant and cannot be reused to select parameters.

**Changelog.** 15-page original plan (iyeni, 2026-12-18) → merged editions through 34, 46–47, 53, 68, 71, 78, 91, 100, 104, 102, 105, 116, and 118 pages under successive agent revision rounds → 121-page final verdict edition (§0E, 2026-12-25) → 123 pages with design lessons (§0F) → this slim governing edition (2026-12-25) → index gap-fade tombstone and closure recorded (2026-12-26). Removed in slimming: trend-pullback pseudocode and Generator #2 specification, parameter grids and tuning ranges, blind-ladder rung details, dead-model feature lists, Model 2 design including the 50 volatility formulas, Kronos material, broker-execution design, historical and superseded sections, and revision-mapping appendices. Retained: verdict and evidence, tombstones, lessons, harness, governing contracts, decision log, reopening conditions. The 123-page edition is archived locally (`forex-swing-forecasting-plan-archive-123pp.pdf` / `.md`) and recoverable from git tag `plan-123pp-final` once applied to `v1mbi/trading_bot`; the archive is evidence for audit and multiplicity accounting, and is not a governing document.

**Closing note.** This programme set out to build a forecasting bot and instead built something more valuable first: a falsification machine that could be trusted. It audited its own data, raised its own costs, counted its own events blind, purged its own leakage, ran its own placebos, pre-registered its own kills, and then obeyed them — repeatedly, including on instruments it had never seen and, in the index gap-fade test, on a sample of 23,828 trades. The strategies did not survive. The standard of evidence did, and it is the asset any future study starts with.
