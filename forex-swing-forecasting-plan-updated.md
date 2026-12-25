# Forex Swing Forecasting ML Project Plan (final verdict edition, 123 pages)

Text edition, revised 25 December 2026: FINAL VERDICT (§0E) plus §0F design lessons for a fresh study (lessons only; verdict, gates and results unchanged; examined data cannot select parameters). Gate 0 PASS WITH FLAGS; Gate 0B PASS (593 clusters vs 360 floor); baselines negative; Model 1 killed after trial 3 (209 taken, endpoint -0.0128R at 2x); generator #2 killed at its alpha gate (L5, 103 taken, endpoint -0.0053R); shadow Stage A on 12 untouched pairs FAIL (2,870 eligible, 783 taken, endpoint -0.0378R, placebo p=0.085) — hard kill. Five-agent debate voted 5-0 to stop on 2026-12-25 and iyeni accepted: both generators permanently stopped, Model 2/Kronos dormant and unbuilt, sealed 2025 holdout remains sealed, no capital. Reopening only as a fresh pre-registered hypothesis on untouched data. Both models trained on iyeni's local M1 CSVs (gitignored). PDF is formatted original.

RESEARCH PLAN · FINAL VERDICT EDITION · 25 DECEMBER 2026




Forex Swing Forecasting
ML Project Plan
Updated: iyeni's 2010-to-present 1-minute single-series data for both models,
calibrated-spread triple-barrier labelling,
selective abstention meta-labelling, Kronos as shadow challenger,
and Model 2: neural volatility weighting for bounded order placement (§22),
revised by a 100-agent review (Appendix B), amended by a 50-agent review: 15 fixes
(§2B, §7A), revised again by a second 100-agent review: 50 edits (§2C, Appendix C),
plus broker execution via OANDA v20, practice-only (§23), §24 evidence logic, and
first evidence (§0D)


   Pairs: AUD/USD · EUR/USD · GBP/USD                   Decision bars: 1H primary; 4H challenger, Kronos and Model
   2 dormant until Model 1 evidence (§16B)             Base layer: 1-minute single OHLC series (OANDA v20
   practice API, price "M", confirmed mid; no bid/ask columns), 2010 to present, local CSVs
   Barriers: +2.0×ATR target / −1.0×ATR stop / 48 trading hours                Primary endpoint: portfolio net R at 2x
   costs per eligible opportunity (§11B); m-star >= 2 (§12B)              Primary rule: trend-pullback v2 FROZEN
   2026-12-24 — depth cap removed on outcome-blind counts, delegated choice (§0D, §7A)



The 24 December 2026 revision applies fifty edits adjudicated by 100 agents in ten panels, consolidated
in sections 2A-22A with a full revision log in Appendix B; confirmed decisions were preserved where
panels proposed overturning them, with tensions recorded. A 50-agent review then amended the frozen
rule with 15 fixes (§2B, §7A.1-7A.8). A second 100-agent revision round (50 edits, §2C, Appendix C)
then consolidated the plan to one pooled 1H programme: blocking Gate 0B event supply, three-outcome
Model 1, one cost function with m-star frontier, deterministic cap admission, one ledger/scorecard,
challengers dormant; confirmed decisions preserved with tensions logged for iyeni (§21B). Round-2
governing pages supersede earlier prose where they differ. A 50-agent design review then added §23:
how approved Model 2 buy/sell limit geometry reaches OANDA v20 (practice-only, live host blocked until
gates and shadow validation pass), replacing the demo notebook's market-order path. Earlier layers
(Amendment A-09, research addendum, Kronos evidence, Model 2 design §22, data revision to iyeni's
local M1 CSVs §6) remain as rationale and history. Both models train on that data; spreads are
calibrated raise-only (§0D) and shadow bid/ask must still validate fills before capital.

   Research and education only. Nothing in this plan is a promise or implication of profit, and no
   performance result has yet been earned (§0D). Every performance claim must survive purged out-of-
   sample evaluation after realistic costs before it is believed, and the pre-registered kill criteria in §15
   and §22.12 can stop the project.

Status labels used throughout: Decision = settled in this plan. Proposed default = a starting value awaiting explicit
confirmation; changing it after seeing test results counts as a trial. Excluded / deferred = not in the MVP until its gate
passes.
Forex Swing Forecasting ML Project Plan - Updated - research/education only                                              1 / 123
Contents
0A      Governing-precedence map: what is true where
0B      Decision sheet: CONFIRMED 2026-12-24 (delegated choice)
0C      Executive summary: how to build this, in order
0D      Evidence record 2026-12-24: Gate 0, calibrated spreads, trend-pullback v2 frozen
0E      Final evidence and verdict 2026-12-25: both generators stopped, hard kill honoured
0F      Design lessons for a fresh study 2026-12-25: cost-first geometry, liquid windows, selectivity, limit entry, economic
        features (lessons only; verdict unchanged)
1       What changed in this revision
2       Conflicts reconciled
2A      The 24 December 100-agent revision: what changed
2B      The 50-agent amendment: 15 fixes to the frozen rule
2C      Revision round 2: 100 agents, 50 edits, governing contract; tensions for iyeni
2D      Revision round 3: 100 agents, 50 edits, cut first; governing contract; tensions for iyeni
3       Verdict: a selective abstention system
4       Objective, estimand and success metrics
5       Ranked strategy stack and agreed architecture
5A      Scope freeze and gated build order
6       Data: iyeni's 1-minute single-series CSVs, 2010 to present
6A      Data contract and blocking audit gate
7       Labelling: triple barriers on a single price series, assumed-spread costs
7A      Frozen executable signal and labelling contract — trend-pullback v2 FROZEN 2026-12-24, depth cap removed
        (§0D, §7A.1-7A.8)
8       Features
9       Models: baseline ladder, LightGBM champion, Kronos challenger
9A-9B     Feature dictionary; baselines, calibration and abstention
10      Kronos evidence on EUR/USD H1 and the three-point gate
11      Validation and the train / calibrate / test split
11A     Validation hardening: fold manifest, trial ledger, sealed holdout
12      Execution, costs and transaction-cost analysis
12A-12C     One cost ledger; cost model v1; BA spread calibration: DONE 2026-12-24, raise-only schedule frozen (§0D)
13      Risk and portfolio construction
13A     Portfolio risk budget: one USD book, numeric caps
14      Mathematical foundations
15      Kill criteria and open disagreements
16      Engineering blueprint and build order
15A-16C     Kill/promotion gates; reproducibility; EUR/USD vertical slice logic
17      Panel debates + fifty improvements: consolidated (round 3)
19      Research addendum and sources
20      Small details and proposed defaults
21      Open-decisions checklist
21A     Evidence gate checklist: blocking versus parked
22      Model 2: neural volatility weighting and bounded order placement
22A     Model 2 hardening: stacking, grid honesty, shadow gate
23      Broker execution: OANDA v20 - Model 2 limits to protected GTD orders, practice-only
24      Evidence logic: audit verdict, Gate 0B clusters, registry, scope freeze, ladder, reading path
A       Appendix: amendments A-01 to A-08, terms and report template
B       Appendix B: revision log - all fifty edits mapped
C       Appendices C-D: revision round 2 and 3 logs - all edits mapped


   How to read: §0E final verdict first, §0F design lessons (fresh-study only, verdict unchanged), then
   §0A–§0D precedence, decisions, build order, evidence + v2 freeze; §1–§5 what and why; §6–§13
   specification; §7A frozen rule; §22 Model 2 (dormant); §23 broker (practice-only); §24 evidence logic.
Forex
   §2DSwing Forecasting
        governs    whereML Project
                           sectionsPlandiffer.
                                       - Updated - research/education only                           2 / 123
0A. Governing-precedence map: what is true where

This plan grew by amendment, so earlier prose is often rationale or history, not instruction. Precedence,
highest first: §0E (final evidence and verdict, 2026-12-25) for the outcome and stop terms, then §0D
(evidence record and the v2 freeze), then §24 (evidence machinery) and §2D > round-2 lettered
contracts (§6B–§22B, §12C/§16C logic) > §7A frozen rule for signal/label mechanics > base sections
(§3–§21) > appendices (record only). Confirmed decisions are never superseded by a panel; tensions
are logged (§0B), not silently resolved.

 Governing section      What it governs                                             What it supersedes / how to read earlier text

 §2D Round-3            Endpoint & denominator, Gate 0B clusters, binary            Supersedes every earlier section where they differ. In
 contract               admission, one cost identity, one registry, canonical       particular: m-star deleted (cover, §11B, §12B, §21B
                        dataset/seal, scope freeze, dormancy, anti-censoring.       mentions are history); no cap-resizing (§13B, §9C); no
                                                                                    per-pair Gate 0B minima (§7B); drawdown reported, not
                                                                                    halted, before Gate 6 (§13B staged halt is history).
 §6B Dataset, Gate 0,   Immutable raw CSVs, one builder, 50-of-60 eligibility,      Supersedes §6/§6A resampling & coverage rules (0.8
 seal                   Gate 0 table, bounded BA calibration, 2025 seal.            gate, 55-min rule deleted). Read with §2D: hashed CSVs
                                                                                    are truth, derived tables are caches; Jan 2026 is label
                                                                                    tail only.
 §7A Frozen signal &    Exact trend-pullback v2 state machine (depth floor          Supersedes §7 prose and the original frozen
 labels                 0.5·ATR, no depth cap, frozen 2026-12-24, §0D), ATR/        pseudocode. This is the executable rule; paraphrases
                        trend definitions, entry, +2/−1 barriers, 48h timeout,      elsewhere do not amend it. Parameter changes after fold
                        costs in label, golden vectors (§7A.7), 15-fix log (§7A.    results = counted trials.
                        8).
 §7B Gate 0B &          Outcome-blind supply gate, pooled inference, week-          Supersedes §7A.6 floors in form only: §2D replaces per-
 pooled inference       block resampling, fragility = report-only, 1H-only scope.   pair/fold minima with one pooled cluster floor (≥360, §0B
                                                                                    confirmed). No loosening the rule to manufacture supply.
 §9C Model 1            One pooled LightGBM three-outcome classifier;               Supersedes §9/§9A/§9B binary meta-label, per-pair
 decision rule          expected net R; one threshold; fixed 0.5% sizing;           models/thresholds, separate abstention band. §2D
                        uncensored reporting.                                       deletes its cap-resizing exception; equal-coverage
                                                                                    baselines are diagnostics.
 §11B Endpoint,         Sole primary endpoint, 48h+lookback purge/embargo,          Supersedes §11/§11A/§15A endpoint variants (per-
 purge, ledger          thresholds frozen on inner validation, gate scorecard       taken-trade etc. are diagnostics). §2D: denominator
                        discipline.                                                 frozen incl. blocked=0; one run registry replaces
                                                                                    separate ledger/manifest/scorecard documents.
 §12B Cost model v1     One cost function, executable fills, adverse-side           Supersedes §12/§12A cost prose; no component
                        barriers, gap fills, financing, stop slippage.              deducted twice. §2D deletes m-star as gate/report:
                                                                                    report 1× (descriptive) and 2× (sole endpoint) only.
 §12C BA calibration    Bounded pre-2025 sampled bid/ask fetch, session             Governs calibration method over §6B/§12 summaries.
 logic                  buckets, raise-only schedule update, calibration            One-way only (§2D): may raise assumptions or stop
                        artefact. Run 2026-12-24: liquid bases EUR 1.4 / GBP        progression; never reprices history or rescues a failed
                        1.8 / AUD 1.3 pips frozen (§0D).                            gate.
 §13B Admission &       Confirmed caps (max 2, 0.5%/trade, 1.0% aggregate,          Supersedes §13/§13A cap prose. §2D overrides its
 caps                   0.75% same-direction USD), ranking by expected net R        resize-to-allowance rule: admit whole at 0.5% or skip
                        then pair A–Z, planned-risk definition, gap loss.           whole (so at most one same-direction trade). Caps/
                                                                                    numbers themselves are confirmed, not superseded.
 §16B Build order &     Strictly sequential build, scope freeze, reproducibility    Supersedes §5A/§16/§16A build-order prose. §2D
 shadow                 freeze, passive BA logger, shadow pass conditions, kill/    tightens it: only the EUR/USD slice until Gate 2; nothing
                        restart rule.                                               else unfreezes before the Gate 6 verdict.
 §16C EUR/USD           Exact first-build logic: NY 17:00 resampling, coverage      Governs slice implementation over §16B summary.
 vertical slice         gates, frozen events, outcome-blind counts, labels,         Plumbing/baseline evidence only — a slice result is not a
                        baseline ladder, report artefact.                           performance claim and cannot change any frozen
                                                                                    parameter.
 §22B Model 2           Overlay-v1 only (abstain/scale 0–1.0, frozen −1/+2 ATR      Supersedes §22/§22A as build instruction: §22 detail is
 dormant                geometry), 50 formulas by family, ridge benchmark           parked design. §2D extends dormancy to Gate 6 (not
                        gate before any neural stage.                               Gate 3); confirmed §22 grid stays parked, never silently
                                                                                    activated.
 §23 Broker execution   GTD limit/stop entries, absolute attached stop/target,      Supersedes the demo notebook's market-order path and
 (OANDA v20)            risk sizing, pending-order cap reservation, persist-        any live-execution prose. Design only (§2D): no adapter
                        before-send, broker-truth reconciliation, kill switch,      build or practice orders before Gate 6 + shadow +
                        practice-only lock.                                         separate written amendment.



   Reading rule: implement from the governing column only. Base sections explain why; appendices
   prove
Forex     what
      Swing      changed.
            Forecasting      Numbers
                        ML Project         appearing
                                   Plan - Updated       only in superseded
                                                  - research/education only prose are not gates or thresholds. 3 / 123
0B. Decision sheet: CONFIRMED 2026-12-24 (delegated choice)

   Status: CONFIRMED 2026-12-24 — delegated choice. iyeni delegated with “you decide”; the values
   below are Muse's picks recorded as delegated, not iyeni's own picks. Rows restating earlier confirmed
   decisions (news blackout, 4H challenger, Model 2 grid, caps) keep that status. Per §2D, every blank
   affecting eligibility, costs, sizing, blackout, promotion or killing is now filled, dated and frozen before
   Gate 0B counts events; no exception is granted after viewing fold performance. Changing any row
   before its stated freeze point is free; after it, the cost column applies.


 Decision                  Confirmed value (delegated)               Rationale (one line)                 Cost of changing it later

 Gate 0B cluster floor     ≥360 clusters pooled, 2010–2024           Preserves §7A.6 magnitude (40        Free before counts
 (§2D, §7B)                (one floor; pair mix diagnostic)          effective/fold × 9) in §2D single-   viewed; after = new trial +
                                                                     floor form.                          fresh blind counts.

 Trial budget (§11B)       20 counted trials for Model 1 v1,         Enough for threshold/feature         Free before Gate 1;
                           hard stop; exploratory runs marked        variants; small enough that          overrun after = version
                           non-evidence                              deflation stays honest.              killed (§11B).

 Minimum taken count       ≥200 taken trades pooled across 9         Below this, week-block intervals     Free before fold results;
 (§11B)                    folds at frozen threshold                 are too wide to promote on;          lowering after = counted
                                                                     §7A.6 wanted 30/fold.                trial, no rescue.

 Decision date (§11B,      Gate 6 promote/kill recorded within       Prevents indefinite limbo and        Free to set a calendar
 §16B)                     10 trading days of pooled fold            post-hoc scope creep (§16B           date instead, before Gate
                           report; silence = kill                    default-applies rule).               1.

 Seal holder (§6B,         iyeni holds the 2025 seal; opening        Solo project: the person risking     Free before opening; any
 §2D)                      needs dated registry entry + hash         capital authorises the one-shot      unlogged access voids the
                           check                                     holdout read.                        seal.

 News blackout (§2C,       Keep confirmed −30/+15 min (not           Confirmed decision; wider            Widening later = counted
 §21B)                     panels' −30/+30)                          blackout censors more                trial; never applied
                                                                     denominator events for               retroactively.
                                                                     unproven gain.

 4H challenger (§2C,       Keep dormant per confirmed                Confirmed 1H-primary/4H-             Deleting = free anytime;
 §16B)                     decision; zero build until after Gate 6   challenger; dormancy costs           activating = counted trial,
                                                                     nothing, deletion is iyeni's call.   own frozen rule.

 Model 2 grid (§22,        Confirmed grid parked; overlay v1 =       Grid variant is a separate           Free before Model 2
 §22B)                     frozen −1/+2 ATR geometry only            strategy needing counterfactual      training; activating grid =
                                                                     replay + fresh holdout.              new strategy/trial family.

 Regressor vs three-       Three-outcome classifier; expected        Matches barrier payoff incl.         Switching after results =
 outcome (§9C, §2D)        net R from calibrated probabilities       timeouts; regressor was a            counted trial + fresh
                                                                     round-3 tension, not adopted.        untouched evidence.

 Caps in endpoint          Caps inside the endpoint: cap-            Portfolio-realistic; uncensored      Moving caps out after
 (§2D, §13B)               blocked events score 0, stay in           signal stats remain diagnostics      results = new endpoint =
                           denominator                               (§9C).                               new trial family.

 Shadow minima             60 trading days + 30 signals as a         Calendar-bound; starting the         Free before shadow
 (§16B, §21B)              gate (not observation only), stressed     passive logger now is the only       starts; weakening after =
                           windows incl.                             way to have it later.                no capital progression.


Freeze mechanics: copy this table into the run registry with the 2026-12-24 confirmation date, the delegated-choice
marker and the config hash (§2D one registry). Rows restating iyeni's earlier confirmed decisions are included so the
sheet is complete in one place; they are kept, not reopened.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                       4 / 123
0C. Executive summary: how to build this, in order

The system: a selective-abstention meta-labelling programme on AUD/USD, EUR/USD and GBP/USD. A
frozen trend-pullback rule (§7A) proposes 1H swing events with +2×ATR target / −1×ATR stop / 48 trading-
hour timeout; one pooled LightGBM three-outcome model (§9C) estimates target/stop/timeout probabilities
and trades only when expected net R clears a frozen threshold, under confirmed portfolio caps (max 2
concurrent, 0.5% per trade, 1.0% aggregate, 0.75% same-direction USD). Training data is iyeni's local
2010-to-present 1-minute mid-price CSVs (OANDA price "M", confirmed); spreads are calibrated raise-only
(§0D), stressed at 2× in the sole primary endpoint (§2D). Kronos, the 4H challenger, Model 2's neural
volatility overlay (all 50 formulas) and the OANDA v20 broker layer (§23) are designed but dormant until
Model 1 earns promotion.

Honest status (2026-12-24, §0D): Gate 0 PASS WITH FLAGS (18.0M rows, zero faults, AUD flat flag);
spreads calibrated raise-only, wider than assumed (EUR 1.4 / GBP 1.8 / AUD 1.3 pips); v1 produced 5
events in 16 years blind, so v2 (depth cap removed, delegated) is frozen with 1,514 pooled events. No
returns viewed; hypothesis untested, low prior. Superseded by §0E (2026-12-25): the hypothesis was
tested and failed; both generators are permanently stopped, no capital.

 Step (strictly in order)         Artefact that proves it                               Stop rule

 0. §0B confirmed                 Decision sheet copied into registry, dated +          Done — no blank remains (§2D); registry
 2026-12-24 (delegated)           hashed.                                               copy is the only outstanding artefact.

 1. Audit manifest (Gate 0)       DONE 2026-12-24: PASS WITH FLAGS, 18.0M               Changed byte = dataset v2; flag stays a
                                  rows, 0 bad/duplicate/invalid, AUD flat 5.6% flag;    watch item.
                                  splits frozen, 9 folds + sealed 2025 holdout
                                  (§0D).

 2. Start passive BA              Calibration DONE 2026-12-24: 2,146,254 BA             Logger is calendar-bound — delay cannot
 logger; calibrate spreads        candles, raise-only schedule frozen (§0D,             be recovered. Calibration never lowers
                                  §12C). Passive logger still to start (§16B).          costs.

 3. Outcome-blind event           Diagnostic DONE blind: v1 = 5 pooled events;          Clusters < 360 = stop/simplify. From the v2
 counts (Gate 0B)                 v2 frozen (depth cap removed) = 1,514 pooled          freeze, never loosen §7A to manufacture
                                  events (§0D). Formal §24.2 cluster count on v2:       supply.
                                  Gate 0B PASS, 593 clusters vs 360 floor
                                  (§0E).

 4. EUR/USD vertical slice        One pair, 1H, one pre-2025 fold end-to-end per        Plumbing only: no performance claim;
                                  §16C; golden vectors pass (§7A.7).                    cannot change thresholds/features/costs.

 5. Baseline ladder               Take-all, equal-coverage random, trend-only,          Model 1 must beat baselines at equal
                                  logistic — identical events, folds, caps, costs       coverage or it did not happen.
                                  (§9B/§9C).

 6. Pooled 9-fold alpha           Three-outcome LightGBM, one threshold;                Fail = kill this version. No rescue by
 gate                             endpoint = portfolio net R at 2× costs per eligible   retuning, Model 2, Kronos or 4H (§16B).
                                  opportunity, blocked = 0 (§2D/§11B); week-block
                                  bootstrap.

 7. Sealed 2025 holdout,          Opened by seal holder (§0B) only after fold           Scored once, reported separately, never
 once                             verdict passes, code/costs/threshold frozen           pooled or reused.
                                  (§6B).

 8. Shadow, then dormant          60 days / 30 signals shadow gate (§16B); only         Practice fills carry zero gate weight until
 branches                         after Gate 6: 4H, Kronos, Model 2 overlay, §23        shadow passes; live host stays blocked.
                                  broker build — each a counted trial.



   Do not build yet: Model 2, Kronos, 4H challenger, broker adapter, dashboard, new pairs/timeframes/
   feature families. Scope freeze (§16B/§2D). Final verdict (§0E): both generators failed the alpha gate
   and are permanently stopped; do not build any of the above on this evidence.
Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                      5 / 123
0D. Evidence record 2026-12-24: Gate 0, calibrated spreads, rule v2

On 24 December 2026 iyeni ran the three evidence artefacts this plan was waiting on, on the local Mac,
and pushed the outputs to the repo ( audit_manifest.json , spread_calibration.json ,
 diagnostic_eur/gbp/aud.json ). This section is the governing record of what they showed and what
changed because of them. Everything here is outcome-blind: no label, return, win rate or R statistic was
computed at any point, so the refreeze below costs no trial and selects nothing on performance.

Gate 0: PASS WITH FLAGS — splits frozen

 Pair             Rows            Span (UTC)                            Bad / duplicate / invalid OHLC        Flat bars

 AUD/USD          5,895,018       2010-01-03 to 2026-11-09              0/0/0                                 5.6% — flag

 EUR/USD          6,108,018       2010-01-03 to 2026-11-09              0/0/0                                 2.8%

 GBP/USD          5,996,379       2010-01-03 to 2026-11-09              0/0/0                                 3.7%


18.0M rows in total, zero bad rows, zero duplicates, zero out-of-order timestamps, zero invalid OHLC in
any pair, headers as expected, SHA-256 hashes recorded in the manifest. Under §24.1 that is PASS WITH
FLAGS: the single flag is AUD/USD flat bars at 5.6% (quiet-hours stale quotes), carried as a watch item —
eligibility and flat-bar handling stay exactly as specified, and any AUD-specific result must be read with the
flag attached. The split calendar is frozen from this manifest: 9 folds from 2010 plus the sealed 2025
holdout (§6B, §11B); 2026 data is label tail / prospective only. A changed byte in any CSV is dataset v2
and reopens Gate 0.

BA spread calibration: done, raise-only, wider than assumed
The §12C calibration ran over 2,146,254 complete OANDA price-"BA" M1 candles (2019–2024, sampled
months Jan/Apr/Jul/Oct, pre-2025 so the seal is untouched). Real spreads are materially wider than the
assumed schedule, which is exactly what raise-only calibration exists to catch before labels freeze:

 Liquid base (London / New York)                       Assumed           Observed median           Frozen (raise-only)

 EUR/USD                                               0.8 pips          1.4 pips                  1.4 pips

 GBP/USD                                               1.2 pips          1.8 pips                  1.8 pips

 AUD/USD                                               1.0 pips          1.3 pips                  1.3 pips


 Frozen bucket spread (pips)                 Tokyo       London         New York      Rollover     Sun open / Fri close

 EUR/USD                                     1.5         1.4            1.4           3.5          2.4

 GBP/USD                                     1.9         1.8            1.8           6.0          3.6

 AUD/USD                                     1.5         1.3            1.3           4.0          3.0


Every session bucket follows the same rule — frozen value = max(assumed, observed median) from
 spread_calibration.json (§12, §12C tables updated). Rollover medians are 3.4–6.0 pips with p95 up to
12.9 pips (GBP/USD); the tail warnings stand even where a median did not raise a bucket. Consequence,
stated plainly: the 2x-cost survival gate just got harder, in the honest direction. No later rung may use
cheaper costs than this schedule.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                               6 / 123
0D (continued). The v1 rule was dead; trend-pullback v2 is frozen

Outcome-blind diagnostic: one binding constraint
The EUR/USD vertical slice and the three-pair diagnostic ( diagnose.py , counts only, outcome-blind
enforced in code) ran the frozen v1 rule (§7A as amended by the 15 fixes) over the full history. The EUR/
USD funnel shows where events die:

 Stage (EUR/USD, 100,158 eligible 1H bars)                                                            Bars / events

 Trend agreement (4H + daily)                                                                         58,559

 EMA200 touch within 0.25·ATR, close guard held                                                       3,638

 … and RSI dip (min RSI14 < 45)                                                                       2,920

 … and depth in [0.5, 2.0]·ATR from the 24-bar swing extreme                                          4

 Events triggered (v1, EUR/USD)                                                                       1 in 16 years


Pooled across the three pairs, v1 produced 5 events in 16 years (EUR 1, GBP 3, AUD 1) against a Gate
0B floor of 360 pooled clusters. One-at-a-time loosening isolated the cause: band, RSI, trend-agreement
and trigger-window variants each gained single digits, while the depth cap was lethal. Structurally, a
pullback that reaches EMA200 in an established trend has almost always travelled more than 2.0·ATR from
the 24-bar swing extreme, so the cap and the touch test contradict each other. The EMA200 close guard
(close beyond EMA200 ∓ 0.5·ATR invalidates) already prevents broken-trend entries; the cap was
redundant as well as fatal.

Decision (delegated): remove the depth cap only — v2 FROZEN 2026-12-24
iyeni delegated the choice ("you choose"). The decision, recorded as delegated: trend-pullback v2 = v1
with the depth cap removed and nothing else changed. Depth floor 0.5·ATR kept (a pullback must still
have travelled); touch band, RSI 45/55, swing window 24, trend agreement, trigger, barriers, timeout, caps
and costs all unchanged. Alternatives rejected: cap at 6·ATR (1,284 pooled events — keeps an arbitrary
number the diagnostic showed binding at every level) and multi-parameter loosening such as band 1.0 + no
cap + RSI 50 (3,181 events — three changes at once, a weaker and less falsifiable claim). Single-
parameter removal is the cleanest refreeze: the hypothesis is otherwise untouched.

 v2 events (outcome-blind, full history)                   EUR/USD            GBP/USD     AUD/USD         Pooled

 Triggered events                                          597                486         431             1,514 (~90/year)

 Long / short                                              289 / 308          271 / 215   225 / 206       785 / 729


   Freeze terms. v2 is frozen 2026-12-24 in §7A. Because no return was viewed, this refreeze is not a
   counted trial and does not consume the §0B budget of 20. From this freeze onward the old
   prohibitions bind in full: any further parameter change is a counted trial, Gate 0B may not be met by
   loosening, and the formal §24.2 cluster count (2010–2024, overlapping 48h windows merged) must still
   be run on v2 — 1,514 raw events make ≥360 clusters likely, not proven. Depth itself becomes a
   recorded feature/diagnostic, so whether deep pullbacks behave differently is answered by data, not
   assumed by a cap.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                              7 / 123
0E. Final evidence and verdict — 25 December 2026

Verdict: STOP. Both candidate generators are permanently stopped. This section is the governing
record of the complete evidence chain run on 24–25 December 2026 and of the decision that closed the
programme. It supersedes every earlier status line in this plan, including any statement that Gate 0B, the
baseline ladder, or the alpha gate was still pending. The pre-registered kill terms were honoured: no rescue
variant, no subset, no threshold tweak after results. Research and education only; no capital was, or is to
be, committed on this evidence.

The evidence chain, in order

 Stage                    Result                                                                                     Gate

 Gate 0 — data            PASS WITH FLAGS: 18.0M M1 rows (AUD 5,895,018; EUR 6,108,018; GBP                          PASS
 audit (§0D)              5,996,379), 2010-01-03 to 2026-11-09, zero bad / duplicate / out-of-order / invalid-
                          OHLC rows; single flag AUD/USD flat bars 5.6%. Splits frozen: 9 folds plus sealed 2025
                          holdout. BA spread calibration raise-only: liquid EUR 1.4 / GBP 1.8 / AUD 1.3 pips.

 Gate 0B — event          Trend-pullback v2 (depth cap removed outcome-blind, §0D): 593 pooled clusters              PASS
 supply                   2010–2024 vs 360 floor (margin +233; 1,294 events in period; every year 22–47
                          clusters).

 Baseline ladder          Rule-alone negative on 1,292 labelled events: target rate 30.4% vs 33.3% breakeven,        —
                          mean −0.088R at 1× costs, −0.184R at 2×; every pair negative at 1×. The rule is a
                          candidate generator, not an edge; the meta-model had to add ≈0.19R per taken trade at
                          2× to break even.

 Model 1 (trend-          Trial 1: endpoint −0.0213R/eligible at 2×, 174 taken — FAIL. Trial 2 (threshold floor 0,   FAIL
 pullback meta-           pre-registered): endpoint +0.0018R but 109 taken < 200 — FAIL. Trial 3 (coverage-
 model), trials 1–3       quantile threshold, 5-agent debate 5–0, hard kill agreed in advance): 209 taken,
                          endpoint −0.0128R at 2× — FAIL. Hard kill fired: Model 1 killed, no trial 4.


Pattern already visible at this point: a weak ranking signal that survives 1× costs in selective form but dies
at the 2× survival bar, with coverage and endpoint trading off against each other. Nothing in trials 1–3
licensed loosening the gate; each change was pre-registered before its run and the kill terms were set
before trial 3, not after it.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                           8 / 123
0E (continued). Generator #2 and the cross-sectional shadow test

iyeni overrode a 3–1–1 stop vote to authorise exactly one new candidate generator, and later a 3–2 stop
vote to authorise one blind loosening ladder; both overrides were recorded with guardrails rather than
treated as silent gate changes. A further override authorised a no-capital shadow study on untouched
instruments. Each step below was frozen before its result was seen.

 Stage                       Result                                                                             Gate

 Generator #2 —              Frozen spec produced 56 clusters vs 360 floor (60 events) — the conjunction        FAIL
 volatility-                 strangled supply. No labels computed.                                              (blind)
 compression
 breakout, blind
 count

 Blind loosening             Counts only, cumulative, no branching: L0 56 → L1 66 → L2 84 → L3 245 →            PASS
 ladder L1–L6                L4 355 → L5 597 clusters, accepted and refrozen verbatim (ATR percentile           (supply)
                             ≤35, prior-24 range ≤4.0×ATR, spread/ATR ≤0.15, window 05–20 UTC,
                             cooldown 24h). L6 never reached; no second loosening permitted.

 Generator #2 alpha          865 labelled events; rule-alone −0.035R at 1× / −0.136R at 2× (target 32.3%).      FAIL
 gate (L5)                   Meta-model: 103 taken (< 200), endpoint −0.0053R at 2×, placebo −0.0308 —
                             FAIL on both economics and coverage. Hard kill under the override terms; no
                             candidate #3 on this data.

 Shadow Stage 0 —            Pre-registration hashed before any download or labelling. Gen2 L5 only; pair-      FROZEN
 freeze                      blind model retrained 2010–2024 on the original three pairs; threshold frozen at
                             20.1% coverage, t* = 0.111226, verified against the committed artefact.

 Shadow Stage A —            USD/JPY, USD/CHF, USD/CAD, NZD/USD, EUR/GBP, EUR/JPY, EUR/CHF,                     FAIL —
 12 untouched pairs,         GBP/JPY, AUD/JPY, NZD/JPY, EUR/AUD, GBP/AUD; spreads calibrated raise-             HARD
 one shot                    only before labelling. 2,870 eligible, 783 taken (27% coverage); mean taken        KILL
                             −0.018R at 1×, −0.139R at 2×; endpoint −0.0378R per eligible; placebo
                             median −0.0536, p95 −0.0347, p = 0.085. Pass required endpoint > 0 at 2×
                             AND above placebo p95 AND ≥200 taken.


Stage A is the cleanest falsification of the three: ample sample (783 taken), instruments never used in
design, frozen threshold, calibrated costs — and it failed even at 1× costs, not merely at the 2× survival bar.
The model ranked better than random (placebo p = 0.085, endpoint far above rule-alone −0.197R), so
weak ranking information may exist; a real-but-untradeable effect is, for trading purposes, the same as an
absent one. Implied gross edge ≈ +0.103R/trade against ≈0.121R modelled cost.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                               9 / 123
0E (continued). Decision, stop terms, and what survives

Decision
On 25 December 2026 a five-agent debate (quant, statistician, risk, devil's advocate, builder) voted 5–0 to
stop, record this final verdict, and update the plan. Zero votes for a new-hypothesis override in the same
breath as the failure, and zero for building Model 2 / Kronos on a negative-expectancy base signal —
overlays refine edge, they do not manufacture ≈0.14R per trade of it. iyeni accepted the stop.

Stop terms (binding)
- Both generators permanently stopped: trend-pullback v2 meta-model and volatility-compression
  breakout (all ladder rungs). No rescue variants, subsets (including GBP-only, which was positive at 1× in-
  sample and is exploratory forever, never confirmatory), coverage trials, or threshold tweaks on examined
  data.
- Model 2 and Kronos remain dormant and unbuilt. Their designs (§22, §10) stay in this plan as record;
  the failed alpha gate never unlocked them, and the stop does not activate them.
- Sealed 2025 holdout remains sealed. It was never opened — Stages B and C of the shadow protocol
  were conditional on Stage A passing and therefore never ran. The seal is preserved for a future fresh
  study, not spent on a failed one.
- No capital, no live trading, under any outcome of this programme. The §23 broker layer remains
  practice-only design; nothing here authorises an order.

What survives: reusable assets
The negative result is the deliverable, and it was bought cheaply — before capital, before Model 2, before
the broker build. The machinery transfers intact to any future study: the Gate 0 audit and manifest
discipline, raise-only BA spread calibration, outcome-blind diagnostics and blind ladders, triple-barrier
labelling on mid prices with calibrated costs, purged walk-forward with calibration slices, placebo testing,
pre-registration with hashed artefacts, and hard-kill terms agreed before results. Honouring the kill is what
makes the next pre-registration credible.

Reopening condition
This programme reopens only as a fresh study: a genuinely new economic hypothesis stated in advance,
tested on untouched data (forward shadow or theoretically chosen new instruments), with its own pre-
registration, frozen rules and threshold, ≥200 taken, and the same gate that just failed — endpoint > 0 at 2×
costs and above the 95th placebo percentile. Nothing on already-examined data counts, and a pass would
authorise only a fresh replication, not capital.

Final line: Gate 0 passed, Gate 0B passed, baselines negative, Model 1 killed after trial 3, generator #2
killed at its alpha gate, Stage A failed on untouched pairs. The plan worked as designed — it stopped a
weak signal from becoming an expensive one.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                           10 / 123
0F. Design lessons for a fresh study — 25 December 2026

Status: lessons only. This section changes nothing in §0E. The verdict, gates, results and stop terms
stand exactly as recorded: both generators permanently stopped, no rescue variants, Model 2/Kronos
dormant, sealed 2025 sealed, no capital. What follows is what the evidence teaches about designing a
future study — it is not a modification of the dead models, and none of it may be applied to them.

   Binding constraint: examined data (2010–2024 original pairs, generator #2 ladder, shadow Stage A
   pairs) cannot select parameters for any future study. Lessons may inform design choices stated in
   advance; they may not be validated, tuned or subset-selected on data already seen. Any use of these
   lessons requires a fresh pre-registered hypothesis on untouched data, its own kill rule, and the same
   2×-cost gate. A design that needs examined data to choose its numbers is a rescue variant, whatever it
   is called.


Why win rate is the wrong target
Stage A taken trades won about 37% at +2R/−1R geometry. Breakeven was 33.3% gross, about 37.3% at
1× costs and about 41.3% at 2× costs — so the shortfall was roughly 4 percentage points of win rate, or
0.139R per trade at survival costs. Win rate alone is gameable: narrowing the target raises it mechanically
while raising breakeven faster. The endpoint remains mean net R per eligible opportunity at 2× costs; win
rate is a diagnostic, never the objective.

Lesson 1 — Attack costs first: cost-first geometry
Modelled cost was about 0.12R per trade at 1×, which consumed the entire gross edge (about +0.11R).
The largest design lever is therefore geometry, not prediction: wider barriers (for example +3/−1.5×ATR
instead of +2/−1×ATR) roughly halve cost-per-R and pull the 2× breakeven win rate from about 41.3%
toward about 37%. The trade-off is real — win rate falls as targets move further away, holding time and
financing grow, and fewer independent trades fit in a sample — so geometry must be chosen in the pre-
registration from cost arithmetic, not searched over outcomes. Longer horizons and lower-turnover designs
are the same lesson in another form: every unit of R must pay the spread fewer times.

Lesson 2 — Liquid windows only
Calibrated liquid-session spreads were 1.3–1.8 pips; rollover medians were 3.5–6.0 pips with p95 up to
12.9. A fresh design should restrict entries to liquid windows (for example London/New York overlap for FX,
cash-session hours for indices) and ban rollover and thin-session entries outright, in the frozen rule.
Session restriction is a cost decision made before outcomes exist; choosing sessions because they
backtested well is selection.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                         11 / 123
0F (continued). Selectivity, entry, features — and what not to do

Lesson 3 — Selectivity needs a floor and sample scale
Trial 2's top ~14% of scores was the only positive slice; forcing 26% coverage in trial 3 diluted it. A fresh
design may pre-register higher selectivity — but selectivity is bought with sample size: distinguishing a true
45% win rate from 41.3% breakeven needs roughly 1,100 independent taken trades, and smaller edges
need several thousand. The pre-registration must therefore scale eligible supply first (more instruments,
longer untouched history, or higher event frequency) and state the taken-trade floor before any download.
Raising selectivity after seeing coverage results is tuning.

Lesson 4 — Limit entry earns part of the spread
Market entry pays the spread; a pullback limit entry earns part of it, at the cost of missed fills and adverse
selection on the fills that do occur. That was Model 2's design intent (§22–§23) and it remains unbuilt
because the base signal failed first. In a fresh study, entry mechanics belong in the frozen specification with
explicit fill modelling — trade-through fills, expiry, and missed-fill accounting — not added after a market-
entry version disappoints.

Lesson 5 — Economic features over technical ones
The 35 technical features ranked weakly (Stage A placebo p=0.085): real filtering, near its ceiling. A fresh
hypothesis should start from a mechanism — who must trade, what flow is forced, what liquidity is thin —
and use features that measure that mechanism (rate differentials, positioning, session flows, financing)
rather than more transformations of the same candles. Mechanism first, features second, model last.

What not to do
No bigger models as a remedy: Kronos, neural overlays or extra formula families enlarge the search space
over the same weak signal and manufacture apparent win-rate gains on examined data — trying about 100
null variants produces roughly the +4.3pp improvement that was missing, with no edge at all. No threshold
tweaks, pair subsets, barrier searches or coverage adjustments on examined data. No reopening sealed
2025 to arbitrate design choices.

   How these lessons may be used: only inside a fresh pre-registered study — new economic
   mechanism stated in advance, untouched data, frozen geometry/session/selectivity/entry rules, taken-
   trade floor stated before download, endpoint > 0 at 2× costs including financing, above placebo p95,
   hard kill on failure, no capital on a pass (replication first). The equity-index overnight-gap fade study
   designed 2026-12-25 is an example of that form; it inherits none of the dead generators' parameters.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                             12 / 123
1. What changed in this revision

The original plan proposed forecasting major directional swings on 1H/4H candles for AUD/USD, EUR/USD
and GBP/USD, with frozen Kronos embeddings feeding a regularised LightGBM or linear head, triple-
barrier labels at +2.0×ATR / −1.0×ATR, quantile-regression uncertainty bands, and evaluation after spreads
and slippage. That core survives. What changed is the order of trust: data and execution realism now come
first, a calibrated tabular model is the champion, and Kronos must earn its place.

 Area              Original plan           This revision

 Base data         5–10 years of 1H/       iyeni's three local 1-minute CSVs, 2010 to present, single OHLC series per pair
                   4H OHLC                 with tick-count volume and NO bid/ask columns; storage and labelling layer for
                                           BOTH models, costs by assumed spread schedule; 15m/1H/4H derived causally
                                           (§6, §12)

 Core model        Frozen Kronos           Calibrated LightGBM meta-labelling champion; Kronos demoted to shadow
                   backbone +              challenger (§3, §9–§10)
                   LightGBM head

 Labels            Triple barrier on       Single-series research labels: first touch on 1-minute high/low adjusted by
                   decision candles        assumed half-spread; timeouts scored in net R; same-minute ambiguity
                                           conservative (§7)

 Features          Close, price delta,     Capped 30–50 point-in-time features; BER/BP excluded until formally defined
                   BER, BP, session,       (§8)
                   USD proxy

 Validation        Walk-forward with       Chronological train/calibrate/test, purging, sealed holdout, trial registry, deflated
                   embargo                 inference (§11)

 Primary           Net expectancy,         Net expectancy in R after conservative costs is primary; the rest are secondary
 metric            profit factor,          diagnostics (§4)
                   Sharpe/Sortino,
                   pinball

 Risk              Per-trade risk +        One portfolio book: net-USD/gross heat caps, volatility sizing, drawdown
                   USD correlation         breakers (§13)
                   cap

 Execution         Fixed +2/−1×ATR         Model 2 (§22): neural weighting of all 50 volatility methods, bounded limit/TP/
 geometry          barriers                stop grid scored by a single-series simulator with assumed-spread fills; pure
                                           profit maximisation and live capital vetoed until gates pass AND a real bid/ask
                                           feed validates fills

 Governance        Amendments              Plus fifty numbered improvements, composite kill criteria, open-decisions
                   A-01 to A-08            checklist (§15, §18, §21), and §24 evidence logic: audit-verdict rules, Gate 0B
                                           cluster algorithm, run-registry schema with trial-budget enforcement, mechanical
                                           scope freeze, evidence ladder, governing-only reading path; 2026-12-24
                                           evidence (§0D): Gate 0 PASS WITH FLAGS, raise-only calibrated spreads,
                                           outcome-blind diagnostic killing the v1 depth cap, trend-pullback v2 frozen
                                           (delegated choice, no returns seen, not a counted trial)




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                 13 / 123
Five bodies of work were folded in. First, Amendment A-09 moved the project onto 1-minute base data and,
after a three-agent debate, added fifty improvements, a sourced research addendum, an exact split
specification and a small-details review. Second, an independent test of zero-shot Kronos on EUR/USD H1
returned negative evidence and a proposed three-point gate. Third, 100 tech-finance role agents in 10
panels debated strategy; their synthesis and chair adjudications are incorporated in §3, §5, §15 and §17,
while the 90 individual specialist positions are summarised through their chairs rather than reproduced.
Fourth, a 30-agent debate in three panels (architecture/objective, order-placement mathematics, validation/
risk) designed Model 2; §22 reconciles their adjudications into one constrained specification and records
which variants were vetoed or demoted to ablations. Fifth, on 22 December 2026 the plan was adapted to
the      training     data     iyeni    actually     holds      —       AUD_USD_M1_2010_to_present.csv,
EUR_USD_M1_2010_to_present.csv and GBP_USD_M1_2010_to_present.csv (about 365–380 MB each,
kept local and gitignored) — which start in 2010, not c. 2014, and carry one OHLC series per pair with no
bid/ask split. Sixth, on 24 December 2026 iyeni asked for the system to communicate with the broker the
way the demo notebook does when Model 2 produces buy/sell limits; a 50-agent design review turned that
into §23, a governed OANDA v20 execution layer - GTD limit/stop entries with absolute attached stop/
target, persist-before-send ledger, broker-truth reconciliation - practice-only until every gate and shadow
validation pass. Seventh, the two reference implementations built on 24 December 2026 - BA spread
calibration (23/23 tests) and the EUR/USD vertical slice (19/19 tests), neither yet run on real data - had
their logic folded into the plan as governing specification (§12C, §16C) at iyeni's direction, so the plan
carries the method whether or not the scripts are ever run. That single fact changes the data layer, the
meaning of the labels, the cost model, the Model 2 fill simulator and every acceptance gate; §6 states the
new contract and each later section follows it.

   Improvement pass (no new agent round): front matter §0A-§0C was added to fix the review
   weaknesses — layering without a precedence map, predeclared blanks left open, and no single build-
   order checklist. §0A states what supersedes what; §0B fills every blank/tension; iyeni delegated (“you
   decide”) and the sheet is CONFIRMED 2026-12-24 as a delegated choice, not iyeni's own picks
   (confirmed decisions restated, not reopened); §0C is the practical path from audit manifest to alpha
   gate. No governing rule, cap, barrier or gate was changed by this pass.


2. Conflicts reconciled

Merging several reviews creates contradictions unless they are settled in writing. The following rulings
govern wherever an earlier section of the original plan says otherwise.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                         14 / 123
 Conflict                 Ruling in this revision

 Kronos: core             Shadow challenger. Kronos features may not influence model selection until they beat the no-
 backbone vs              Kronos ladder and shuffled-Kronos controls out-of-sample after conservative costs (§10). No
 unproven                 fine-tuning before that gate.

 BER and BP               Excluded until formally defined. Each needs a formula, units, lookback, availability lag and
 features                 economic interpretation, then leakage tests and an ablation to remain (improvement 23).

 Defaults: 1H,            Proposed defaults, not confirmed decisions. They are frozen for the first experiment so
 ATR(14) Wilder, 48       results are interpretable, and any change is logged as a trial (§20).
 trading hours, seed
 42

 Accuracy vs              Net expectancy in R after conservative costs is primary. Directional accuracy and AUC
 expectancy               never rank models; calibration, coverage and drawdown are secondary.

 Quantile bands vs        Barrier-outcome probabilities are the MVP target. Quantile regression (10/50/90) is Phase 2 with
 barrier probabilities    a defined target (improvement 32).

 Advanced math            Fractional differentiation, GARCH, entropy, CPCV, meta-label variants and Kronos fine-tuning
 upfront vs later         are phase-gated behind ablations (improvement 49), not day-one scope.

 Mean reversion           Separate sleeve. +2/−1 barriers are a trend payoff; range-fading is labelled and evaluated
 inside the trend         separately (§5).
 label

 Long history vs          Keep the full 2010-onward history for regime coverage (it now includes the euro-area crisis, the
 broker-matched           2013 taper tantrum and the 2015 CHF shock), weight validation toward recent years, and report
 recent data              results with and without pre-2014 and pre-2020 data.

 Bid/ask execution        The files govern. Training uses the single OHLC series for both models. There is no observed
 data vs the files        spread anywhere in training: spread, slippage and swap are an assumed, session-dependent
 iyeni actually has       schedule (§12), stressed at 1×/2×/3× with breakeven cost as a headline metric. No result may
                          be described as executable fills. A real bid/ask feed (broker demo/live shadow, or a Dukascopy/
                          HistData validation sample) must validate the assumed costs before any capital.

 Price type of the        Confirmed mid (2026-12-24). iyeni's notebook (demo.ipynb) shows the CSVs came from the
 single series            OANDA v20 practice API via oandapyV20 InstrumentsCandles, granularity M1, price parameter
                          "M" with mid OHLC fields; volume is OANDA tick count and timestamps are UTC bar-open.
                          Checklist item 18 is resolved; no bid/ask-series sensitivity is required. The same API can fetch
                          price "BA" bid/ask candles for spread calibration and shadow validation (item 19).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                            15 / 123
2A. The 24 December 100-agent revision: what changed

One hundred agents in ten panels reviewed this plan; each chair adjudicated exactly five edits, fifty in total.
This edition applies them as consolidated amendments (sections 2A, 5A, 6A, 7A, 9A-9B, 11A, 12A, 13A,
15A-16A, 21A, 22A) so original numbering and cross-references stay stable. Appendix B maps every edit
to where it was applied, merged with a duplicate from another panel, tightened where the plan already
covered it, or recorded as a tension. No performance statistic has been added: nothing here has been
earned on iyeni's data yet.

- What genuinely changed: a gated build order (5A); a blocking data-audit gate and canonical
  resampling rule (6A); a frozen executable signal/labelling contract (7A); nested selection with coverage
  floors and equal-coverage baselines (9A-9B); a fold manifest, trial ledger and holdout protocol (11A); one
  versioned cost ledger and shared execution simulator (12A); numeric portfolio risk caps and joint portfolio
  simulation (13A); pre-registered kill/promotion gates (15A); reproducibility and golden-fixture testing
  (16A); an evidence checklist (21A); and Model 2 stacking, grid-recalibration and shadow-gate hardening
  (22A).
- Decisions preserved: the eight decisions accepted on 22 December 2026 govern wherever older text
  still says proposed - trend-pullback side rule, 1H primary with 4H challenger, ATR(14) Wilder,
  +2xATR/-1xATR barriers, 48 trading hours, BER/BP excluded until defined, seed 42, New York 17:00
  anchor - as do the confirmed Model 2 defaults in section 22.2 (grid, clip, expiry, fill hurdle, risk cap, Stage
  A/B/C). Checklist items 2-5 and 16 are therefore resolved for version 1; 21A records this.
- Frozen primary rule (24 December 2026): iyeni confirmed freezing the exact trend-pullback
  pseudocode into §7A; a 50-agent review then amended it with 15 fixes (§2B), so §7A.1-7A.8 —
  definitions, state machine, pseudocode, entry/labels/costs, gates/risk, meta-model interface, test vectors,
  fix log — is amended and re-frozen 2026-12-24. Every numeric parameter is pre-registered; changing
  any of them after seeing fold results counts as a trial in the ledger. Checklist item 4 (primary side rule) is
  therefore resolved.
- Tensions recorded, not silently applied: three panels proposed deferring Model 2 and Kronos to a
  non-binding appendix. That would overturn confirmed design, so instead their build and promotion are
  gated behind Model 1 evidence (5A) while section 22 stays binding. The neural panel's tighter grid
  envelope (stop 0.8-1.2xATR, take-profit/stop at least 1.8) conflicts with the confirmed grid and is logged
  in Appendix B as proposed, for decision before any Model 2 training - not adopted here.

   Reading rule: where an amendment page and an earlier section differ, the amendment governs. Where
   an amendment and a confirmed decision differ, the confirmed decision governs and Appendix B flags
   the tension.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                               16 / 123
2B. The 50-agent amendment: 15 fixes to the frozen rule

After the trend-pullback pseudocode was frozen into §7A, 50 agents in five panels (signal quality,
implementation correctness, labelling/costs, meta-model interface, risk/portfolio) reviewed it. All five panels
voted amend, do not freeze as-is: the hypothesis is coherent, but two honest implementers could still
produce different trades, and event supply was unproven. iyeni approved applying all 15 ranked fixes (5
panels × 3). Section 7A is therefore amended and re-frozen 2026-12-24 as §7A.1-7A.8, before any fold
has run and before any return has been viewed, so the amendment costs no trial; every later change
counts as one (§11A). Confirmed parameters are unchanged unless a fix explicitly rewords them.

- Closed definitions (§7A.1-7A.8): completed bars only, EMA seeding/warmup, slope formula and units,
  swing anchor, touch-versus-close tests, re-arming, short mirror (RSI 55), entry staleness, trading-hour
  counting, blackout calendar, cooldown scope, simultaneous-signal priority and USD-cap meaning are all
  pinned. Any unspecified case is no trade.
- State machine + golden vectors (§7A.2, §7A.7): one deterministic state machine per pair, worked long
  and short test vectors and edge cases; two independent implementations must match trade-for-trade
  before training.
- Event supply proven blind (§7A.6): outcome-blind counts and gate-by-gate attrition with a pre-
  registered minimum effective event count per fold, reported before returns are viewed; fragility
  neighbours and ablations are pre-registered diagnostics, counted as trials, never used for selection.
- Labels, meta-model, risk (§7A.4-7A.6): executable-side price/cost model with financing and 2x
  sensitivity, ungated labels for every signal, separate outcome classes, frozen feature contract, coverage
  floors, matched-coverage baselines, exact sizing, and frozen drawdown behaviour.

Panel conflicts, reconciled

 Conflict         Panels                           Resolution in §7A

 Entry            15 min vs 5 min                  5 minutes (stricter, two panels) plus 0.25xATR chase limit
 staleness

 News             ±15 vs ±30 min                   Confirmed -30/+15 min (§12A) kept
 blackout

 USD caps         0.75% per trade, 1.0%            Confirmed numbers kept: 0.5% per trade, 1.0% aggregate, 0.75%
                  same-direction proposed          same-direction; meaning now defined as gross planned stop loss incl.
                                                   costs, no netting

 Side scope       Long-only proposed vs            Confirmed mirrored rule kept; claims reported per side, short mirror is
                  mirrored rule                    part of this freeze (RSI 55)

 Timeout          48th 1H close vs first 1m        Expiry at close of 48th completed 1H bar; exit at that bid close, or first
 exit             open after                       present 1m open if missing/blackout

 Swing            Prior-24-bar extreme vs          Prior 24 completed 1H bars (bounded, reproducible)
 anchor           extreme since trend began

Full mapping of all 15 fixes: §7A.8. Where §7A.1-7A.8 and earlier sections differ, §7A governs for the primary rule.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                17 / 123
2C. Revision round 2: 100 agents, 50 edits, one governing contract

A second 100-agent review (10 panels x 5 ranked edits: strategy, Model 1 ML, Model 2 neural, data, costs,
validation, risk, microstructure, software, governance) hunted contradictions, redundancy, over-engineering
and solo-builder blockers in the 78-page plan. All 50 edits are applied below, duplicates consolidated once,
deletions included. Full mapping: Appendix C. Where round-2 text and earlier sections differ, round-2
governing pages (2C, 6B, 7B, 9C, 11B, 12B, 13B, 16B, 21B, 22B) govern; earlier prose is rationale and
history, not a second specification.

- One pooled 1H programme. Model 1 is one pooled three-outcome LightGBM across AUD/USD, EUR/
  USD, GBP/USD (pair categorical), one threshold per fold, no per-pair models or thresholds (§9C). Pair/
  fold/direction/regime slices are diagnostics only, subject to one predeclared concentration rule (§7B).
- Event supply is now blocking (Gate 0B). Frozen-rule counts, outcome-blind, with minima per pair/fold/
  direction/regime, distinct entry weeks and USD-episode concentration, before any label or return is
  viewed. Unmet minima trigger only the predeclared fallback (merge folds, pool, or stop that pair) - never
  loosening the frozen rule (§7B).
- Challengers dormant, not parallel. 4H, Kronos and Model 2 add no build, tuning, calibration, gate or
  ledger work until pooled 1H Model 1 passes its evidence gates; each later activation is one counted trial
  and cannot rescue a failed 1H result (§16B, §22B).
- One cost function, executable fills, break-even frontier. Spread charged once through fills, financing
  per 17:00 New York crossing (triple Wednesday), gap-through-stop at first tradable price, and m-star
  (spread+slippage multiplier at zero expected net R) with gate m-star >= 2 (§12B).
- One endpoint, one ledger, one scorecard. Sole primary endpoint in §11B; CPCV/PBO requirements
  deleted; RUN_LEDGER.csv plus a one-page gate scorecard replace the separate fold-manifest/trial-
  ledger/decision-log artefacts (manifests are machine-generated from the ledger).
- Deterministic admission under the confirmed caps. Rank by expected net R, resize only to remaining
  cap allowance with a 0.25% floor, never queue or displace; cap rejections logged separately from
  abstentions (§13B).

   Net effect: build scope shrinks to one vertical slice (EUR/USD, 1H, one pre-2025 fold, one command)
   before any expansion (§16B). Page count rises only because the governing contracts and the 50-edit
   mapping are now explicit; what must be built before first evidence is materially smaller.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                          18 / 123
2C (continued). Conflicts reconciled; tensions left for iyeni

Panels disagreed with each other, and some edits proposed overturning decisions iyeni has confirmed.
Confirmed decisions were not silently overturned: the compatible part was applied and the tension logged
here and in §21B for iyeni to decide.

 Conflict         Positions                                         Resolution

 Admission        Full 0.5% only, skip if cap binds (ML,            Resize to remaining allowance, floor 0.25% (§13B): full-
 sizing           Data, Software) vs resize/truncate to             size-only would silently turn the confirmed 0.75% same-
                  allowance (Strategy, Model 2, Costs,              direction cap into a 0.5% ban on concurrent same-
                  Risk, Microstructure)                             direction trades. Edge-scaled sizing remains prohibited.

 Primary          Net R per eligible opportunity (Validation)       Per eligible opportunity (§11B) - abstentions/cap-blocked
 endpoint         vs mean net R per taken trade                     score zero, so shrinking the denominator cannot pass.
                  (Governance)                                      Per-taken-trade is a diagnostic with a minimum taken
                                                                    count.

 Spread           Bounded 2019-2024 bid/ask sample                  Both, bounded: pre-2025 sample sets a raise-only
 calibration      before label freeze (Data) vs shadow-             recent-spread floor before labels freeze; it is not historical
                  only, never historical (Costs, Validation)        validation. Shadow is the forward pass/fail gate (§6B,
                                                                    §12B).

 News             -30/+30 min (Microstructure) vs                   Confirmed -30/+15 kept; widening is iyeni’s call (§21B).
 blackout         confirmed -30/+15

 Tie-break        EUR,GBP,AUD priority (Strategy) vs pair           Pair name A-Z after expected net R (§13B).
                  name A-Z (majority)


Tensions with confirmed decisions (not overturned)
- 4H challenger: panels voted delete; iyeni confirmed 1H primary with 4H challenger. Applied: dormant
  until 1H passes, then one counted trial with its own frozen rule/horizon/labels. Deletion remains iyeni’s
  decision.
- Model 2 grid: panels voted freeze geometry (-1/+2 ATR) and delete grid variants incl. the proposed
  tighter grid (stop 0.8-1.2 ATR, reward/risk >=1.8). iyeni confirmed the §22 grid/defaults. Applied: Model 2
  v1 is abstain/scale overlay only; confirmed grid stays parked, usable only as a separate strategy with
  counterfactual replay (§22B). Which grid, if any, is iyeni’s pre-training decision.
- Aggregate cap: panels voted delete 1.0% aggregate as redundant. Confirmed caps kept in full (max 2,
  0.5% per trade, 1.0% aggregate, 0.75% same-direction); aggregate retained as a binding assertion,
  rechecked before placement (§13B).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                  19 / 123
2D. Revision round 3: 100 agents, 50 edits, cut first

Round 3 (record: forex-plan-revision-round-3.md , 2026-12-24) was instructed to prefer cutting over
adding. Its compatible edits are applied below as the governing contract: where any earlier section
conflicts with §2D, §2D wins and the earlier text is superseded, not a second option. Appendix D maps all
50 edits as Applied, Merged or Partial - tension.

What actually changed
- One endpoint, frozen denominator. Pooled portfolio net R at 2x costs per eligible opportunity, summed
  over all 9 folds (never a mean of fold means); abstained, blackout-blocked and cap-blocked events score
  0R and stay in the denominator. Folds, pairs, coverage, Sharpe and drawdown are descriptive only and
  cannot pass, fail or rescue a gate.
- Gate 0B counts clusters, not signals. Overlapping 48-hour same-USD-direction signals are one
  cluster; one predeclared cluster floor governs. Raw counts and pair mix are diagnostics.
- Deterministic binary admission. Fixed 0.5% risk, admit whole or skip whole, ranked by expected net R;
  no resizing, queueing, replacement or file-order allocation.
- Costs cut to one identity. Half-spread each side plus slippage each side, doubled once at 2x. m-star is
  deleted as a gate and as reporting; only 1x (descriptive) and 2x (sole endpoint) are reported.
- One run registry replaces the separate fold manifest, trial ledger and scorecard prose; the scorecard is
  a generated view. One canonical dataset replaces separately sealed derived layers.
- Bloat deleted: the historical §17 panel-debate and §18 fifty-improvements body (7 pages) is replaced by
  one consolidation page; governing content lives in the sections and appendices that absorbed it.

   Not deleted, against several panels: Model 2 weighting all 50 volatility formulas, Kronos shadow, the
   4H challenger and the confirmed caps (max 2 concurrent, 1.0% aggregate, 0.75% same-direction
   USD, 0.5% per trade) stay, because iyeni explicitly requested or confirmed them. Round 3 instead
   tightens their dormancy: no build, design work, trials or influence on Model 1 before the Gate 6 verdict.
   Deleting them remains iyeni's call, logged in Appendix D.


One registry
- The append-only run registry is the sole validation record: one row per fold, one pooled row, one sealed-
  holdout row, plus one line per exploratory run marked non-evidence, each with code/data/config hashes,
  dates, eligible opportunities, trades taken and skipped by cap, total net R at 2x and the endpoint. No
  number outside the registry supports a gate decision; corrections are new rows.

Broker layer: designed, not built; anti-censoring
- §23 stays as iyeni requested, as design only: no adapter build, order placement or practice trading
  before the Gate 6 verdict, shadow bid/ask validation and a separate written amendment. Until then:
  immutable signal/order-intent records and simulated fills only; practice fills/spreads/P&L carry zero gate,
  endpoint or calibration weight. Live execution is out of scope; practice-only locks stand.
- Scored windows halt only for operational faults (duplicate order, mismatch, stale heartbeat, rejected stop,
  margin breach), never for P&L, drawdown or market opinion; an intervened trade stays in the endpoint at
  the worse of protocol/actual exit. Drawdown is reported everywhere, halted nowhere before Gate 6; no
  variable/partial sizing before Gate 6.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            20 / 123
2D (continued). Governing contract I: endpoint, supply, admission,
costs

Primary endpoint (sole pass/fail claim)
- Endpoint = total realised portfolio net R at 2x costs summed across all 9 folds, divided by total eligible
  opportunities summed across all 9 folds. An eligible opportunity is every frozen §7A event passing the
  pre-model data-quality rules, counted once at decision time, before scoring, thresholding, news blackout
  and caps.
- Abstained, below-threshold, blackout-blocked and cap-blocked events score 0R and remain in the
  denominator. A taken trade contributes realised net profit / equity immediately before entry / 0.005, so 1R
  always means 0.5% of equity.
- The sealed 2025 holdout uses the identical formula, is reported separately, is scored once, and is never
  pooled with the folds. Per-taken-trade, per-pair, per-fold, annualised and equal-coverage endpoint
  variants are deleted as decision rules.
- Uncertainty is a calendar-week block bootstrap resampling all pairs together, because overlapping 48-
  hour USD trades are not independent. Secondary statistics are computed only after the endpoint is
  locked.

Gate 0B event supply
- Gate 0B counts event clusters: signals with overlapping 48-hour windows and the same USD direction
  form one cluster regardless of pair. It passes or fails only against one minimum cluster floor, filled in
  before any labels or model scores are inspected. Per-pair minima are deleted; raw signal count and pair
  mix are diagnostics only. Low supply or low coverage is a reported result, never a reason to loosen §7A,
  lower the bar or split by pair after seeing folds.

Admission under the confirmed caps
- Caps stand as confirmed: max 2 concurrent, 1.0% aggregate, 0.75% same-direction USD, 0.5% per
  trade. Admission is binary and size is fixed: at each decision time rank admissible signals by expected
  net R descending, then pair name ascending; admit whole only if every cap still holds after admission,
  otherwise skip whole. No resizing (so the 0.75% cap admits at most one same-direction trade at full
  size), no queueing, no reconsideration on a later bar, no displacing or resizing open positions. Cap-
  skipped events score 0R, stay in the denominator, and are logged with rank and binding cap in the one
  admission ledger.

Costs: one identity, no m-star, no repricing
- Cost per completed trade = half the entry spread + half the exit spread + stated slippage on each side,
  converted to R by the initial stop distance. The 2x stress doubles that round-trip total once; no full spread
  is charged on each side. Report 1x for description and 2x as the sole endpoint; all other multiplier
  sensitivity rows are deleted and 1x never selects anything.
- The assumed schedule is frozen and hashed before Gate 0B, with every pair/session spread, slippage
  per side and the shadow stop tolerance filled in: Gate 0B cannot start with a blank. §12C bid/ask
  calibration stays as iyeni requested, but one-way only: it may raise future assumptions or stop
  progression to capital; it never lowers historical costs, reprices trades, revises labels/thresholds/folds/
  holdout, or converts a failed gate into a pass. A revised schedule is a new counted trial needing fresh
  untouched evidence.



Forex Swing Forecasting ML Project Plan - Updated - research/education only                             21 / 123
2D (continued). Governing contract II: data, scope, dormancy

Canonical dataset and seal
- Canonical dataset v1 is the three named OANDA mid M1 CSVs, identified in one manifest by file name,
  SHA-256, byte size, row count, first/last timestamp, duplicate and gap counts. Training and feature
  construction end 2024-12-31; sealed holdout events start only in calendar 2025; January 2026 rows are
  a label-resolution tail only, never features, training, calibration or selection; rows after the manifest freeze
  date are quarantined unopened. Gate 0 reports only hashes/timestamp counts for the sealed period. Any
  changed byte is dataset v2, voids the seal and all results, and needs a new sealed period.
- The hashed CSVs are the only source of truth. Bars, features, labels and fold files are deterministic
  caches rebuilt from CSVs plus recorded code commit and config hash, never sealed or audited
  separately. Gate 0 blocks only on hash, schema/UTC validity, duplicate/gap counts and outcome-blind
  Gate 0B counts; the EUR/USD slice may start once the EUR/USD file passes, AUD/USD and GBP/USD
  must pass before pooled training.

Scope freeze and unfreeze ladder
- Until the EUR/USD 1H slice runs end to end (raw M1, audit, 1H bars, frozen §7A events, triple-barrier
  labels, one fold, LightGBM, 2x costs, net R report) and passes Gate 2, the only code built is that slice.
  The slice is a plumbing smoke test: no performance claim, and it cannot change thresholds, features,
  labels, costs, caps or gates. After a written Gate 2 pass, exactly one item unfreezes: extending identical
  code to AUD/USD and GBP/USD for the pooled model. Nothing else unfreezes before the Gate 6
  promote-or-kill verdict.
- Before Gate 0B counts events, every blank affecting eligibility, costs, sizing, news blackout, promotion or
  killing is filled, dated and frozen in a one-page decision sheet; an unfilled blank takes its stated default
  and no exception is granted after viewing fold performance.

Model 1 discipline
- One pooled model and one decision rule for all three pairs, every fold and the holdout. Per-pair models,
  calibration or thresholds are prohibited; any such variant is a new counted trial and voids the sealed-
  holdout claim. The decision bar is frozen before fold results are viewed. The panels' regressor-instead-of-
  three-outcome proposal conflicts with the round-2 pooled three-outcome contract and the Governance
  panel's retention of it, so it is logged as a tension for iyeni, not silently swapped in; calibration remains
  only as needed to form expected net R, with no per-pair recalibration and no threshold search on the fold
  being scored.

Dormant branches: kept, tightened
- Model 2 (all 50 volatility formulas), Kronos and the 4H challenger are kept at iyeni's direction but fully
  dormant: no code, schema fields, config flags, trials, result inspection or influence on Model 1 features,
  thresholds, stops, sizing or scope before Gate 6. Activation afterwards needs a separate dated pre-
  registration (inputs by volatility family, ridge comparator first, search space, fresh untouched evaluation,
  trial budget, endpoint, stopping rule) written before any data work. If revived, an overlay may only veto or
  reduce a Model 1 trade within the caps; it may never create a trade, increase size, move or widen a stop,
  extend the horizon or override a blackout. The parked Model 2 grid is not a pending decision under this
  version.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                22 / 123
3. Verdict: a selective abstention system

The 100-agent debate reached a blunt consensus, and this plan adopts it: the best bot is not a better
price forecaster. It is a selective abstention system. Simple, hypothesis-first trade candidates — mainly
trend-pullback setups on 1H with 4H/daily trend agreement — are taken only when a calibrated LightGBM
meta-model says expected value clears spread, slippage, swap and a safety margin, inside liquid London/
New York windows, outside hostile news and rollover windows, and under one portfolio-level USD risk
budget. The default action is no trade.

Every panel independently converged on the same diagnosis: at 1H in major FX pairs, costs, session and
liquidity regime, correlation across the three USD pairs, and overfitting destroy more expectancy than
model choice creates. Direction over a 48-trading-hour barrier is close to noise; spread widening, gap-
through stops and swap are not, and they correlate with losses. A single-series backtest with no spread
deducted therefore flatters expectancy systematically — which is exactly the trap iyeni's files set, since they
contain no bid/ask split. This plan defuses it by charging an assumed spread on every entry and exit (§12)
and by refusing to call any historical result an executable fill.

• Build order follows the diagnosis: audit iyeni's files and build the assumed-spread replay first,
  baselines second, calibrated meta-labelling third, paper-trading controls on a real bid/ask feed fourth,
  Kronos last (§16).
• Abstention is a feature, not a failure. Coverage–risk reporting shows what expectancy is bought by
  trading less (improvement 16).
• One book, not three bets. AUD/USD, EUR/USD and GBP/USD share the USD leg; sizing and caps are
  portfolio-level (§13).

4. Objective, estimand and success metrics

Objective
Train an end-to-end machine-learning pipeline that estimates, for a pre-assigned long or short swing
candidate on AUD/USD, EUR/USD or GBP/USD, the probabilities of three competing outcomes — profit
barrier first, stop barrier first, or timeout — under volatility-adjusted barriers of +2.0×ATR and −1.0×ATR
with a fixed trading-time expiration, and trades only when calibrated expected value clears full costs by a
preset margin.

This replaces two earlier formulations that do not survive contact with noisy FX markets: predicting an
exact future peak or trough price, and requiring forecasts to land within a fixed 5% band of the realised
move. Both demanded impractical precision (roughly 10–13 pips on these pairs) and said nothing about
whether a trade was worth taking after costs.

Estimand and the no-edge base rate
The primary estimand is P(profit barrier first | event, side, features at decision time), with stop-first and
timeout as competing outcomes (improvement 1). Under a driftless random walk with +2×ATR / −1×ATR
barriers and no timeout, the profit-first probability is 1/(1+2) = 33.3%, not 50%. Every model is reported
against that base rate and against the empirical timeout-adjusted base rate. A model that is "right" 40% of
the time may be excellent or useless depending on timeouts, payoffs and costs — which is why accuracy
never ranks models here.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                             23 / 123
Metrics, in priority order

 Priority       Metric                               Role

 Primary        Net expectancy in R after            The decision metric. 1R = initial stop distance converted to account
                conservative costs                   currency at entry, including the assumed spread charged at entry (§12);
                                                     no spread is observed in the training data.

 Secondary      Log-loss, Brier score,               Is the probability honest? Calibration is fitted on a purged slice (§11).
                reliability by decile/pair/regime

 Secondary      Coverage–risk curve; trades          What does selectivity buy, and is the trade count large enough to
                after abstention                     believe?

 Secondary      Profit factor, Sharpe/Sortino        Portfolio-level diagnostics; never computed on pooled event R-
                on the equity curve, max             multiples.
                drawdown

 Secondary      PSR / DSR with trial count           Deflated inference after multiple testing (§14).
                and MinTRL

 Phase 2        Pinball loss and interval            Only once the quantile target is defined (improvement 32).
                coverage (10/50/90)


Uncertainty is dependence-aware: confidence intervals for expectancy, profit factor and Sharpe come from
a stationary/block bootstrap over calendar time (block length at least the maximum label horizon) or week-
clustered robust standard errors (improvement 19). Results are reported by pair, year, session and volatility
regime; a pooled average alone is not sufficient.

5. Ranked strategy stack and agreed architecture

Ranked strategy stack (100-agent synthesis)
   1. Cost- and liquidity-gated meta-labelling — build first. Transparent trend-pullback candidates on
      1H with 4H/daily trend agreement; LightGBM predicts target/stop/timeout probabilities from
      stationary multi-timeframe returns, volatility, assumed-cost state, tick-count activity, session and
      calendar features; calibrated on a separate purged fold; trade only when lower-confidence
      expected R clears full costs by a preset margin.
   2. Execution and transaction-cost replay as a separate system. 1-minute single-series replay with
      entry latency, gap-through stops and an assumed session-dependent spread schedule (§12),
      reporting breakeven cost; then demo/paper trading on a real bid/ask feed reconciling every fill,
      rejection, swap and stop against the assumed costs. Broker and venue choice are part of the
      strategy.
   3. Macro/regime gate, not macro features everywhere. Slow state variables (two-year yield-
      differential change, OIS path change, real yields, risk regime) decide whether trading is permitted.
      Tier-1 releases are blackout or downsize windows first; point-in-time surprise features are a later
      ablation.
   4. Separate mean-reversion sleeve. Range-only, separately labelled and evaluated, never blended
      into the trend-payoff classifier.
   5. Carry/swap as gate and sizing adjustment. Not standalone 48-hour alpha; heavy swap changes
      expected value and crowded carry adds crash skew.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                24 / 123
5A. Scope freeze and gated build order

Version 1 is built as a vertical slice, one gate at a time. No gate starts until the prior gate's exit evidence is
signed off in the decision log (16A). This sequences the work; it does not delete any accepted component.

 Gate     Work                                                                Exit evidence

 0        Data audit, frozen splits, data contract (6A)                       Signed manifest; fold manifest frozen

 1        One pair end to end: trend-pullback rule, triple-barrier labels,    Golden-fixture tests pass; rule baseline
          assumed costs, reporting (7A, 12A)                                  reported

 2        Three-pair rule baseline, joint portfolio simulation (13A)          Per-pair and portfolio results at 1x-3x costs

 3        Calibrated LightGBM meta-label, selective abstention, nested        Beats equal-coverage baselines net of costs,
          purged evaluation (9A-9B, 11A)                                      or stops

 4        Cost and session stress, including survival at 2x costs             Breakeven cost multiple at least 2; no
                                                                              catastrophic liquidity regime

 5        Sealed 2025 holdout, opened once (11A)                              Pre-registered pass/fail/inconclusive verdict

 6        Shadow bid/ask validation, then paper trading                       Observed spread/fill within preset tolerance


- Challengers off the critical path, not out of the plan: Model 2 (all 50 volatility formulas, bounded grid,
  section 22), Kronos shadow challenger, the 4H challenger, dashboard, broker integration and live trading
  keep their specifications and confirmed defaults, behind feature flags with no shared code path into
  Model 1. Kronos runs as an isolated optional shadow job that can fail without blocking Model 1.
  Unlocking any challenger requires Gate 4 to pass; if Gate 3 or 4 fails, stop and diagnose Model 1 - do not
  build Model 2 or Kronos as a rescue.
- Cut order if a gate slips twice: Kronos first, then Model 2, then the third pair. Each gate carries a
  timebox in solo-builder hours or weeks, an owner, and a definition of done (15A).

     Tension: the governance, software and strategy panels proposed moving Model 2/Kronos to a
     deferred, non-binding appendix. Rejected as an overturn of confirmed design; gating achieves the
     same protection. See Appendix B (S5, W5, G1).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                              25 / 123
   6. Kronos challenger arm. Identical splits, calibration, abstention and costs; promoted only under
      the §10 gate. No fine-tuning before it passes.
   7. Later, only if the core survives: a wider FX universe (10–20 pairs) for cross-sectional/carry/value
      ranking, constrained contextual-bandit sizing or early exit, and a compact TCN. End-to-end
      reinforcement learning, chart CNNs, generic sentiment and unbounded AutoML were vetoed.

Architecture the panels agreed on
• Data: iyeni's three local 1-minute CSVs (2010 to present, single OHLC series, tick-count volume), kept
  local and gitignored with a hashed manifest in the repo; immutable point-in-time store derived from them
  (event time, ingest time, source, checksum, revisions as new versions), explicit session/DST calendar,
  quality flags, quarantine-not-delete, snapshot hashes pinned to every experiment. One shared
  deterministic feature/label builder for research, backtest, paper and live.
• Model: pooled LightGBM champion with pair/session indicators (pair-specific heads as a pre-registered
  comparison), regularised logistic and no-change/momentum/mean-reversion rules as baselines to beat.
• Execution: marketable-limit entries capped at a small ATR fraction with expiry as the default; in historical
  simulation fills are assumed-spread fills (§7, §22.8), and passive limits are only ever promoted after a
  shadow test on a real bid/ask feed with fill-conditioned expectancy including non-fills. Server-side OCO
  stop/target, idempotent order IDs, persistent journal, reconciliation, heartbeat and stale-quote checks. No
  prime brokerage, colocation or FIX purchase at this scale.
• Risk: volatility-targeted sizing with net-USD and gross heat caps and overlapping-trade accounting;
  stepwise de-risking before a drawdown halt. Shrunk quarter-Kelly may only reduce size below the
  volatility cap, never raise it.
• Validation: pre-registered purged walk-forward (train/calibrate/test), every trial counted, sealed terminal
  holdout touched once, shuffled-label and shuffled-Kronos placebos, block-bootstrap intervals, deflated
  inference.
• Platform: boring Python, containerised idempotent scheduled job, golden-file tests, hash-locked data/
  features/labels/configs, paper-first with rationale and override logging. Rust, streaming and Kubernetes
  are deferred; latency is irrelevant at 1H.
• Governance: own-account, low-turnover; data/broker permissions and tax treatment confirmed before
  live capital; immutable decision/order/fill ledger; kill switch independent of the model process.

6. Data: iyeni's 1-minute single-series CSVs, 2010 to present




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            26 / 123
Decision: train both models on iyeni's files
The training data for both Model 1 and Model 2 is fixed: iyeni's three local files
AUD_USD_M1_2010_to_present.csv (about 365 MB), EUR_USD_M1_2010_to_present.csv (about 380
MB) and GBP_USD_M1_2010_to_present.csv (about 373 MB). Earlier drafts of this plan assumed 1-
minute bid/ask candles from c. 2014; that assumption is withdrawn. The files start in 2010 and contain one
OHLC series per pair — there are no bid and ask columns, and therefore no observed spread
anywhere in training. Everything downstream (labels §7, features §8, costs §12, Model 2 fills §22.8, gates
§15/§22.12) is written for that reality.

 Property           What the files contain (confirmed from iyeni's screenshot, 22 Dec 2026)

 Columns            time, open, high, low, close, volume — a single OHLC series per pair; no bid/ask split

 Timestamps         RFC 3339 UTC with nanosecond precision and Z suffix (e.g. 2010-01-03T17:53:00.000000000Z); no
                    timezone conversion needed or permitted

 Start              2010-01-03 17:53 UTC for EUR/USD — the Sunday market open; about four more years than the c.
                    2014 assumption, covering the euro-area crisis, 2013 taper tantrum and 2015 CHF shock

 Prices             5-decimal quotes (pipette precision)

 Volume             Small integers (1, 2, 4, 5, 8 in the opening minutes): tick count, renamed tick_count everywhere; an
                    activity feature only, never traded volume, never a liquidity guarantee

 Sparse             Quiet minutes are simply absent — no filler or forward-filled bars. A missing minute means no bar,
 minutes            and the pipeline must never invent one (§6 resampling rules)

 Source /           CONFIRMED 2026-12-24: OANDA v20 practice API via oandapyV20 InstrumentsCandles, granularity
 price type         M1, price "M", mid OHLC fields; volume = OANDA tick count; timestamps UTC bar-open. The same
                    API can fetch price "BA" bid/ask candles for spread calibration/shadow validation (§12, item 19)

 Storage            Files stay local and gitignored (they exceed GitHub per-file limits and do not belong in git). The repo
                    holds code, this plan, and a data manifest: filenames, row counts, date ranges and SHA-256 hashes,
                    so any run can prove it used identical data


Row-count planning estimate, to be replaced by the audit: a five-day 24-hour week gives at most about
374,000 minutes per pair per year, so 2010 to late 2026 caps at roughly 6.3 million bars per pair before
holidays and illiquid gaps. File sizes imply roughly 5.7–6.1 million rows per pair (about 17–18 million across
the three pairs), with early years sparser. These are estimates for compute budgeting only; the audit
establishes exact counts, and effective sample size remains far below row count (§11).

Use the 1-minute series as the storage and labelling base layer: it determines when barriers were
touched and supplies sub-bar volatility inputs for Model 2. It is not a cost layer — costs come from the
assumed spread schedule in §12. Do not feed raw 1-minute sequences into Kronos, and do not train either
model on every 1-minute bar; learning happens on resampled decision-timeframe events (Model 1) and
Model 1 candidate events (Model 2).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                           27 / 123
Why 1-minute, and its limits
• Barrier resolution: 1-minute high/low resolves most first-touch ordering that would be ambiguous inside
  1H/4H candles.
• No execution realism from the data itself: with one price series, spread and slippage cannot be
  measured, only assumed. The assumed schedule (§12) is therefore conservative, session-dependent,
  stressed at 2×, and validated against a real bid/ask feed before capital — historical results are research
  labels, never executable fills.
• Event supply: a CUSUM or trend-pullback filter can select swing candidates from a 2010-onward history
  without forcing the models to learn from every redundant minute.
• Rows are not independent samples. Overlapping labels, shared USD exposure and a limited number
  of macro regimes mean effective sample size is far below 17 million. Purging, embargoing, uniqueness
  weighting and sub-period checks remain mandatory.
• Ambiguity is reduced, not removed. If both barriers touch within one minute, the event is ambiguous
  and handled conservatively in the headline result (improvement 10).
• ATR stays on the swing timeframe, computed from completed decision bars. The 1-minute series does
  not redefine the size of a swing.
• Era effects are expected: tick density, quoting precision and session coverage in 2010–2013 may differ
  from recent years. The audit reports density by year, and results are reported with and without pre-2014
  data so a denser modern feed cannot silently flatter or poison the long history.

Storage layout and minimum schema

  data/local_csv/    # iyeni's three CSVs, gitignored, read-only originals
  data/manifest.json # filenames, rows, ranges, SHA-256 (committed to repo)
  data/raw_1m/pair=EURUSD/year=2010/*.parquet   (immutable, partitioned)
  data/derived_15m/ data/derived_1h/ data/derived_4h/
  data/events/       # candidate event timestamps
  data/labels/       # triple-barrier outcomes and touch times
  data/features/     # decision-time features only
  data/kronos_features/ # cached challenger features, by checkpoint/version



  timestamp_utc     # bar open time, half-open [start, end), plus available_at_utc
  pair
  open, high, low, close   # single series; price_type = mid (confirmed: OANDA price "M", item
  18 resolved)
  tick_count        # source 'volume' column; activity only, never traded volume
  source            # OANDA v20 practice API, oandapyV20 InstrumentsCandles, M1, price "M"
  quality_flags     # flat, gap, holiday, rollover, suspect spike, sparse


Never silently mix feeds or timestamp conventions, and never fabricate bid/ask columns from the single
series: synthetic bid/ask may be reconstructed only inside the cost/simulator layer from the assumed
spread (§12), clearly labelled as assumed. Derived 15m/1H/4H bars are built only from completed 1-minute
bars: a decision at time t may use only bars fully closed by t. Resampling anchor (proposed: New York
17:00 rollover day) and completeness flags follow improvement 42, with the sparse-minute rules below.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                          28 / 123
Resampling rules for sparse minutes
• Missing minute = no bar. Prices are never forward-filled to create a tradable minute. A gap is
  information (illiquidity or feed absence), not a flat price.
• Derived bar construction: open = first present minute open, high = max of present highs, low = min of
  present lows, close = last present minute close, tick_count = sum of present tick counts. Every derived
  bar carries minutes_present and coverage = minutes_present / minutes_expected_in_trading_time.
• Coverage gate: a 1H decision bar is event-eligible only if coverage is at least 0.8 (proposed default,
  frozen before training) and its final 5 minutes contain at least one present bar, so the decision price is
  fresh. Ineligible bars produce no events and are counted by pair/year/session; features that need the bar
  are marked unavailable, not imputed from stale prices.
• Barrier scan across gaps: the 1-minute scan simply has no bar to touch in a missing minute. If price
  gaps across a barrier between the last present bar and the next present bar, the gap-through rule applies
  (§7): fill at the next present bar adjusted by assumed spread, never at the barrier price.
• Weekend/holiday gaps are masked by the trading calendar and never counted as missing-data failures;
  unexplained in-session gaps are audit findings.

Calendar, provenance and quality gates
A canonical FX trading calendar specifies the trading week and day, the 17:00 New York rollover boundary,
Sunday open, Friday close, holidays and illiquid periods. An expected-minute calendar per pair classifies
every absent minute as weekend, holiday/illiquidity, sparse-but-plausible (low tick activity), provider gap, or
unexplained (improvement 34, adapted: with a single series there is no crossed-quote or spread check to
run). Timestamps are already UTC; the audit still verifies the open- vs close-time convention by checking
Sunday-open and Friday-close alignment and DST-week session patterns (improvement 35).

Provenance is recorded in the manifest: filenames, sizes, SHA-256 hashes, row counts, timestamp ranges,
download/source details once iyeni confirms them, price-type assumption, and licence constraints if any.
Original CSVs are preserved unchanged; ingestion is idempotent on (pair, timestamp_utc) and any
corrected file arrives as a new versioned snapshot with a new hash, never an overwrite (improvements 33,
44).

Data audit of iyeni's files (build step 1, pass/fail gates)
Before any feature or label is built, the auditor runs on the three files iyeni supplies and reports, per pair:
exact date range and row count; coverage against the expected-minute trading calendar by year and
session; duplicates and non-monotonic timestamps; invalid OHLC (high below max(open,close), low above
min(open,close), non-positive prices); flat bars (open=high=low=close) and their tick_count; tick_count
distribution by era; price-precision changes; largest unexplained in-session gaps; and era changes in
minute density (especially 2010–2013 vs recent years). A failed gate quarantines the affected partition with
reason codes and blocks downstream training (improvement 43, adapted). Only after the audit passes are
split boundaries frozen (§11).

   1. Timestamps monotonic, unique per pair, stored in UTC; open- vs close-time convention
      documented and tested.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                             29 / 123
6A. Data contract and blocking audit gate

No fold boundary, feature, label or training run exists until this gate passes. The pipeline fails loudly on
audit errors; a failed partition is quarantined with reason codes, never silently repaired.

- Signed manifest per CSV (committed; raw files read-only and gitignored): SHA-256 hash, row count,
  first/last timestamp, source if known, inferred timezone and daylight-saving rule, timestamp convention
  (bar open or close), confirmed price type (OANDA mid), decimal precision, schema and types, tick-count
  definition, duplicate and out-of-order rows, non-positive prices, OHLC ordering violations, zero-range and
  stale-price runs, extreme one-minute jumps, and gap counts by duration, year, weekday, session,
  weekend and holiday. Suspect bars are quarantined under pre-registered causal rules with an audit log;
  spikes are never silently deleted.
- Coverage table: usable 1H bars, candidate signals, labelled events and positive rate by pair, fold, year
  and session, after exclusions. Timezone (UTC bar-open) and price type (OANDA mid) are confirmed; if
  the audit contradicts either, all results are labelled research-only and capital use is prohibited until
  resolved.
- Canonical M1-to-1H rule: one time module owns the timestamp convention, conversion to America/
  New_York for the 17:00 anchor across daylight-saving changes, London/New York session boundaries in
  local time, DST-mismatch flag, and a pinned US/UK/euro-area/Australia holiday calendar. Bins state
  boundary ownership; open is first, high max, low min, close last, tick count summed; every 1H bar stores
  source M1 count and a completeness flag. A full trading hour has at least 55 observed M1 bars; the
  section 6 event-eligibility gate (coverage at least 0.8 with a fresh final 5 minutes) still governs entries, and
  a sensitivity excluding sub-55 bars is reported. Sunday-open, Friday-close, holiday and DST partial bars
  are flagged and excluded from entries, ATR, features and labels unless an explicit rule covers them.
  Features are available only after the 1H bar closes, from minutes strictly before decision time. Prices are
  never forward-filled or interpolated across a gap, weekend or holiday; missing bars are flagged, never
  treated as zero volatility.
- Tick count is feed-specific activity, not volume: report its yearly distribution; the primary model uses
  only within-pair, within-session-hour trailing percentiles (9A), with a with-and-without ablation. Staleness
  measures (share of zero-change M1 bars) accompany it.
- Storage: raw CSVs convert once, read-only and immutable, to versioned Parquet partitioned by pair and
  year, UTC timestamps, schema version, float64 prices until the feature stage. One batch Polars/DuckDB
  pipeline and one manifest JSON; no feature store, streaming ingestion or data lake before shadow
  validation. Golden tests cover DST transitions, Sunday open, Friday close, missing minutes and fold
  boundaries.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                30 / 123
6B. Canonical dataset, Gate 0, calibration and seal (round 2)

Canonical dataset rule. Raw M1 CSVs are immutable. One versioned builder produces the only
downstream tables: validated M1, 1H and 4H bars in New York 17:00-anchored bins labelled by UTC start
(open first, high max, low min, close last, volume summed), with expected M1 count, observed unique M1
count and a completeness flag. Model 1, baselines and all folds read these tables; nothing resamples raw
CSVs independently. Expected minutes come from the frozen trading calendar in the run ledger, excluding
weekends and the daily 17:00-18:00 New York break. Gaps are recorded, never forward-filled.

- Eligibility (replaces the 0.8 coverage gate, 55-minute rule and sub-55 sensitivity, all deleted): a 1H
  bar is signal-eligible only if at least 50 expected M1 minutes are present including first and last, with
  consistent OHLC; a 4H bar (parked challenger) requires four eligible 1H bars. Ineligible bars generate no
  signal, do not update ATR(14) or trend-pullback state, and do not count toward the 48 trading-hour
  horizon.
- Gate 0 table: by pair, year, session and fold - expected/observed unique minutes, duplicates, out-of-
  order rows, invalid OHLC, longest gap, gaps crossing bar boundaries, ineligible-bar rate, dropped
  candidate events counted outcome-blind. Any unresolved duplicate, nonmonotonic timestamp or OHLC
  violation blocks Gate 0. Ineligible rate above 5% in a pair-fold quarantines that pair-fold pending
  investigation; it halts other pairs only if timestamp integrity fails globally. Fold boundaries freeze only after
  this table passes. Any data replacement/rebuild = new dataset version, Gate 0 restarts, manifest
  invalidated, logged as a trial.
- Bounded spread calibration before Gate 0 sign-off and label freeze: fetch OANDA price "BA" M1 for
  the first full trading week of each quarter, 2019-2024 only, never the sealed 2025 holdout. Per pair/
  session, observed spread = ask close minus bid close per minute; frozen schedule = greater of assumed
  value and 90th percentile observed. Publish dates, minute counts, percentiles and hash in the cost
  ledger. This sets a recent-spread floor only; it does not validate 2010-2018 spreads, for which m-star/2x
  survival is a sensitivity assumption, not proof. Later shadow data may only raise the schedule and force
  restatement, never lower it after results are seen. Overlapping session/news/rollover/volatility multipliers:
  apply the single largest only, never their product.
- Seal and 2026: all data from 2025-01-01 is sealed; 2025 is the primary holdout, opened once after the
  pooled fold verdict passes with code, costs and threshold frozen, by the named seal holder, every access
  logged. All 2026 bars are excluded from training, tuning, thresholds, baselines, spread calibration and
  reporting until the Gate 6 decision is recorded; thereafter forward shadow only, never to revise model,
  thresholds, folds or costs. Any earlier inspection of post-2024 outcomes, or change after holdout scoring,
  voids the sealed claim, ends this design version, and requires a new version, new untouched holdout
  and new trial entry. Spread calibration uses pre-2025 data or future live shadow quotes only;
  recalibration after unsealing is a trial and burns 2025 for the changed claim.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                 31 / 123
   2. Weekend, holiday, DST and rollover gaps masked, never forward-filled as tradable bars; sparse
      minutes handled by the resampling rules above.
   3. Flat, duplicated and suspect-spike candles flagged, with counts by pair and year; suspect bars
      quarantined with reason codes (improvement 40). Flat bars with tick_count of 1 in quiet hours are
      expected in this data and are flagged, not deleted.
   4. OHLC invariants hold on every bar; price precision and tick_count sanity checked by era. (No bid/
      ask invariant exists to check — that absence is itself recorded.)
   5. Resampled OHLC reconciles with underlying present 1-minute bars within a stated tolerance, with
      coverage flags attached.
   6. Shifting future 1-minute bars changes no feature, event, ATR value or assumed-cost state available
      at decision time.
   7. Same-minute double-barrier touches counted and handled by the documented conservative rule.
   8. Completeness, duplicate, flat-bar, unexplained-gap and ambiguity rates gate each partition by pair/
      year/session.
Bid/ask validation now has a first-choice source: OANDA price "BA" candles from the same v20 practice
API that produced the mid CSVs, fetched for overlapping periods to calibrate the assumed spread schedule
(item 19) and for shadow validation; external sources (Dukascopy/HistData extract, intended broker demo/
live feed) remain optional cross-checks, used only to check whether the assumed spread schedule (§12)
and label outcomes are realistic over an overlapping recent period — close differences, assumed-vs-
observed spread by session, missing minutes, and triple-barrier label agreement (improvement 41,
adapted). Bid/ask candles are calibration/validation data, not training data; note Dukascopy terms restrict
automated bulk copying, which is another reason external extracts stay a small validation sample. Final
cost validation is reserved for the intended broker feed in shadow trading.

7. Labelling: triple barriers on a single price series, assumed-spread
costs

Event generation
Candidates come from a hypothesis-first primary rule, not from every bar. The debate synthesis puts
transparent trend-pullback candidates first (1H setup with 4H/daily trend agreement), and that rule is now
frozen as exact pseudocode in §7A.1-7A.8 (amended and re-frozen 2026-12-24): causal inputs, trend
state, pullback setup, trigger, invalidation, entry/barriers, cooldown and portfolio gates are all specified
before training. A CUSUM event filter remains only as a counted-trial variant (improvement 7). Event counts
and class balance by pair, year and session are reported before any model is trained.

Each event contributes one labelled observation with a pre-assigned side, or the task is explicitly three-
class/competing-risk. Mirrored long/short rows, if ever generated, share an event_group_id, stay in the
same fold, and are never counted as independent samples (improvement 6). What assigns the side is now
settled: the frozen trend-pullback pseudocode in §7A.1-7A.8 (amended and re-frozen 2026-12-24) assigns
side s, and the meta-label target is defined against it. Any CUSUM-direction, momentum/mean-reversion or
three-class alternative is a variant of the frozen rule and counts as a trial.

Barrier construction and first-touch scan
   1. Compute ATR from completed decision-timeframe bars available at decision time t (proposed
      default: ATR(14), Wilder smoothing, 1H bars; warm-up excluded from events).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                          32 / 123
   2. Anchor barriers to the assumed-spread-adjusted entry price, not an undefined close. Reference
      price is the single series (confirmed OANDA mid, price "M"); a long enters at reference + half the
      assumed spread (§12), a short at reference − half. Long: target entry + 2.0×ATR, stop entry −
      1.0×ATR. Short: mirrored.
   3. Entry timing is explicit: a signal from a bar closing at t enters no earlier than the next present 1-
      minute bar after t plus a stated latency (proposed: next present 1-minute open, adjusted by
      assumed half-spread). Primary entry requires the first present 1-minute open within 5 minutes of
      trigger close and within the 0.25xATR chase limit (§7A.4); 0/1/5-minute latency is a sensitivity.
      Otherwise the event expires unentered, logged with reason, never filled at a stale price
      (improvement 3, adapted).
   4. Scan subsequent present 1-minute bars on the single series, adjusted by the assumed half-spread
      at that minute's session: a long target touches when (high − half-spread) reaches the target and its
      stop when (low − half-spread) reaches the stop; a short mirrors with (low + half-spread) and (high +
      half-spread). These are single-series research labels, not observed executable touches
      (improvement 2, adapted).
   5. If price gaps through a barrier — including across absent minutes — exit at the first subsequently
      present bar's price adjusted by assumed half-spread and slippage, not the barrier price, and flag
      weekend/holiday/news/gap-throughs separately (improvement 4, adapted).
   6. The vertical barrier is defined in trading time (proposed: 48 trading hours), with weekend, holiday
      and feed-gap handling stated explicitly.
   7. Record label (+1 target, −1 stop, 0 timeout), touch_time_utc, holding trading and clock minutes,
      exit_reason, ambiguous_same_minute, and realised net R for every class.

Timeouts, ambiguity and costs inside the label
Timeout is an outcome with a payoff, not a discard: 48 trading hours means 48 eligible completed 1H bars
(§7A.4); timeouts exit at that bar executable close (or first present 1m open if missing/blackout), adjusted
by assumed half-spread and slippage, and record realised net R as a separate class. Reporting always
decomposes P(target), P(stop), P(timeout) and mean net R within each class (improvement 5). Same-
minute double touches take the conservative outcome in the headline result, or are excluded only with
best-case/worst-case sensitivity bounds alongside; ambiguity rate is reported by pair, year, session, regime
and rollover/news state (improvement 10).

Costs are applied once and consistently, and in this plan they are always assumed, never observed: entry
and exit prices are adjusted by the assumed half-spread for that pair and session (§12), then slippage,
commission and financing/rollover are added. The half-spread adjustment and a separate spread deduction
must never both be charged. A decision-time tradability mask (fresh present bar, assumed spread cap
relative to stop distance, sufficient tick_count activity, derived-bar coverage gate passed, outside excluded
windows) logs rejected events with reasons, and filtered and unfiltered cohorts are both reported so the
selection effect stays visible (improvement 9, adapted).

Concurrency and average sample uniqueness are computed from actual label start and end times across
all three pairs jointly, and uniqueness is passed as sample_weight — as a variant to ablate, since evidence
(§19) shows it stabilises estimates without guaranteeing better discrimination. The label engine itself is
chunked with an overlap halo of at least the maximum horizon, benchmarked, and property-tested against
a brute-force reference on random slices covering equality touches, gaps, expiration boundaries, stale bars
and ambiguous minutes (improvement 45). A naive event-by-event Python scan over millions of bars is not
acceptable; use Numba or vectorised chunking.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            33 / 123
7A. Frozen executable signal and labelling contract

AMENDED AND RE-FROZEN 2026-12-24. The trend-pullback pseudocode frozen earlier today was
reviewed by 50 agents in five panels; all five voted amend. iyeni approved applying their 15 ranked fixes
(§2B, fix log §7A.8) before any fold ran or any return was viewed. This section (§7A.1-7A.8) is now the
complete, executable contract: definitions, state machine, pseudocode, entry/label/cost model, gates and
risk, meta-model interface, golden test vectors and the fix log. It is implemented exactly as written in the
config (§16A); the meta-label target is defined by this contract.

   Unspecified case = no trade. All indicators use completed bars only, timestamped at bar close in
   UTC with the NY 17:00 daily anchor. ATR14 and RSI14 are 1H Wilder indicators. EMA seeding,
   warmup, slope formula and units, swing anchor, depth start, touch-versus-close tests, prior high,
   bullish/bearish close, setup expiry, reset and re-arm rules, the exact short mirror (RSI 55), entry
   staleness, spread/slippage schedule, trading-hour counting, blackout calendar, cooldown scope,
   simultaneous-signal priority and USD-cap meaning are specified in §7A.1-7A.5 with worked long and
   short test vectors (§7A.7). If a case is not specified, the signal does not trade and the case is logged.

- Determinism gate: two independent implementations must produce identical event lists on the golden
  vectors (§7A.7) and on a shared data slice before training begins; any mismatch is a specification bug,
  fixed and re-frozen before outcomes are viewed, never patched after.
- Event-supply gate: freezing is conditional on the outcome-blind event-count and attrition report (§7A.6)
  meeting the pre-registered minimum effective event count in every fold. If it fails, the rule is not frozen for
  training; any loosened filter is a new counted trial, re-frozen before returns are viewed.
- Freeze rule: parameter values are set once, before results. Changing any parameter, definition or
  interpretation after seeing fold results counts as a trial in the ledger (§11A); variants are selected on inner
  folds only, never on outer-fold or holdout performance. CUSUM remains only a counted-trial variant.
Reading order: §7A.1 definitions, §7A.2 state machine, §7A.3 pseudocode, §7A.4 entry, labels and costs,
§7A.5 gates, sizing and drawdown, §7A.6 meta-model interface, event supply and fragility, §7A.7 test
vectors, §7A.8 fix log.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                               34 / 123
7A.1 Definitions: bars, indicators, trend

Bars and timestamps
- All bars are anchored to New York 17:00 (America/New_York, DST-aware), labelled by close time in
  UTC, and built only from present 1m bars. 1H bars close on the hour NY time; 4H blocks run
  17:00-21:00-01:00-05:00-09:00-13:00-17:00 NY; the daily bar runs 17:00 to 17:00 NY.
- A 1H, 4H or daily value is readable only after its close; forming bars are never read. Missing minutes
  create no synthetic bar and are never forward-filled as tradable.
- A derived bar is eligible only if present-minute coverage is at least 0.8 of expected trading minutes and a
  present 1m bar exists in its final 5 minutes. Ineligible bars are flagged, excluded from indicator updates,
  and cannot arm, trigger or expire a setup; the state machine simply does not advance on them (the 48-
  trading-hour clock, §7A.4, counts eligible bars only).

Indicators (exact)
- EMA(N): k = 2/(N+1), seeded by the simple mean of the first N eligible closes, then EMA = k·close + (1-
  k)·EMA_prev. Signals are disabled until 5N eligible bars exist for every EMA used (EMA200_1H: 1000
  1H bars; EMA50_4H: 250 4H bars; EMA50_day: 250 daily bars).
- ATR14: Wilder ATR(14) on eligible completed 1H bars unless stated otherwise; true range uses the prior
  eligible 1H close; seeded by the mean of the first 14 true ranges, then ATR = (13·ATR_prev + TR)/14.
  The ATR used for barriers is taken at trigger-bar close and frozen at signal time.
- RSI14: Wilder RSI(14) on eligible completed 1H closes, seeded by mean gain/loss over the first 14
  changes, then Wilder smoothing. RSI is undefined (no signal) during warmup.
- Slope: slope_4H = (EMA50_4H now − EMA50_4H 6 completed 4H bars ago) / ATR14_1H, in ATR units
  per 6 bars; only its sign is tested. slope_day is the same construction on daily EMA50 over 6 completed
  daily bars, divided by ATR14_1H.

Trend state (at each eligible closed 1H bar t)

  trend_4H  = +1 if close_4H > EMA50_4H and slope_4H > 0
              -1 if close_4H < EMA50_4H and slope_4H < 0
               0 otherwise (equality anywhere => 0)
  trend_day = +1 if close_day > EMA50_day and slope_day > 0
              -1 if close_day < EMA50_day and slope_day < 0
               0 otherwise
  side s = trend_4H if trend_4H == trend_day != 0 else 0    # agreement or no signal


close_4H / close_day are the closes of the most recent completed 4H/daily bars at time t. Daily agreement now
requires close and slope, mirroring the 4H test (fix: daily agreement meaning).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                           35 / 123
7A.2 The setup state machine (one per pair)

Each pair runs exactly one instance. Windows are inclusive and count eligible completed 1H bars. Long
wording below; the short mirror is in §7A.3. At most one armed setup and one open position per pair;
duplicate triggers from one setup are impossible by construction.

 State               Entered when                                     Exits to

 IDLE                Start; after expiry, invalidation, exit +        ARMED on first bar satisfying every arming test; stays
                     cooldown, or reset                               IDLE otherwise

 ARMED (bar          Arming tests pass at close of a (below)          TRIGGERED on trigger test within bars a..a+5; IDLE on
 a)                                                                   expiry/invalidation

 TRIGGERED           Trigger test passes at close of t                OPEN if entry fills under §7A.4-7A.5; IDLE (logged
                                                                      expired/blocked) otherwise

 OPEN                Entry fill                                       COOLDOWN at exit (target/stop/gap/timeout)

 COOLDOWN            Exit bar close                                   IDLE after 4 eligible completed 1H bars


Arming tests (all must hold at close of bar a, s = +1)
- Trend: s = +1 at a. Touch (intrabar low, close-confirmed): low_a ≤ EMA200_1H + 0.25·ATR14 and
  close_a > EMA200_1H − 0.5·ATR14 (trend not broken). The signed distance (close_a − EMA200_1H)/
  ATR14 is recorded.
- Swing anchor and depth: swing_high = highest high of the 24 eligible 1H bars before a (a excluded).
  Depth = (swing_high − low_a)/ATR14 must be at least 0.5 inclusive, with no upper cap (v2, frozen
  2026-12-24, §0D: the v1 cap of 2.0·ATR produced 5 pooled events in 16 years outcome-blind). Depth is
  measured to the arming bar low, recorded as a feature/diagnostic, and not re-measured later.
- Momentum dip: min RSI14 over the inclusive 6-bar window a−5..a is strictly below 45 (RSI = 45 does
  not arm).

Trigger, expiry, invalidation, re-arm
- Trigger at close of t in a..a+5 (6 inclusive bars, arming bar may itself trigger only if it also passes the
  trigger test): close_t strictly above high_t−1 (prior eligible 1H bar) and close_t strictly above open_t
  (bullish close), with s still +1. Equality never triggers. RSI crossing 50 is not required; it is recorded as a
  feature.
- Expiry: no trigger by close of a+5. Invalidation: close ≤ EMA200_1H − 0.5·ATR14, or s ≠ +1, at any bar
  a..a+5. Either returns the pair to IDLE with reason logged.
- Re-arm / reset: after expiry or invalidation the pair cannot re-arm until price has left the pullback zone —
  a close strictly above EMA200_1H + 0.5·ATR14 (long) — or 6 eligible 1H bars have passed, whichever
  first. This prevents one long pullback minting repeated setups. Cooldown after exit (§7A.5) is separate
  and additional.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                36 / 123
7A.3 Frozen pseudocode and the short mirror

  for each pair in [AUD/USD, EUR/USD, GBP/USD]:      # tie-break order, 7A.5
    for each eligible closed 1H bar t (state machine, 7A.2):
      s = side(t)                                    # 7A.1; 0 => no arming
      if IDLE and re-arm allowed and arming tests pass (7A.2):
          state = ARMED(a = t)
      elif ARMED and t in a..a+5:
          if invalidated(t): state = IDLE; log(reason)
          elif trigger(t):   signal(pair, s, t, ATR14 at t); state = TRIGGERED
          elif t == a+5:     state = IDLE; log(expired_setup)
      # TRIGGERED handled by entry/gates (7A.4-7A.5); OPEN/COOLDOWN per 7A.2



 Element           Long (s = +1)                                              Short (s = −1, exact mirror)

 Trend             close > EMA50, slope > 0 (4H and daily)                    close < EMA50, slope < 0 (4H and daily)

 Touch             low ≤ EMA200 + 0.25·ATR; close > EMA200 −                  high ≥ EMA200 − 0.25·ATR; close < EMA200 +
                   0.5·ATR                                                    0.5·ATR

 Swing             Highest high, prior 24 eligible 1H bars                    Lowest low, prior 24 eligible 1H bars
 anchor

 Depth (v2)        (swing_high − low_a)/ATR ≥ 0.5, no cap                     (high_a − swing_low)/ATR ≥ 0.5, no cap

 RSI dip           min RSI14 (a−5..a) < 45                                    max RSI14 (a−5..a) > 55

 Trigger           close > high_t−1 and close > open_t                        close < low_t−1 and close < open_t

 Invalidation      close ≤ EMA200 − 0.5·ATR or s ≠ +1                         close ≥ EMA200 + 0.5·ATR or s ≠ −1

 Re-arm reset      close > EMA200 + 0.5·ATR or 6 bars                         close < EMA200 − 0.5·ATR or 6 bars

 Entry fill        mid open + ½spread + slippage                              mid open − ½spread − slippage

 Barriers          TP entry + 2·ATR; SL entry − 1·ATR                         TP entry − 2·ATR; SL entry + 1·ATR


Claims are reported per side as well as pooled; a side that fails its coverage floor (§7A.6) supports no
claim. Parameter register (v2, frozen 2026-12-24, §0D): EMA50 slope window 6; EMA200_1H; touch
0.25·ATR; RSI 45/55, window 6; depth ≥0.5·ATR, no cap (v2); setup life 6 bars; swing window 24; barriers
+2/−1·ATR14; timeout 48 trading hours; cooldown 4 bars; entry staleness 5 min; chase limit 0.25·ATR.
Variants of any of these are counted trials, inner-fold selection only.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                             37 / 123
7A.4 Entry, barriers, labels and costs

Price basis and costs (executable side, charged once)
- Source prices are confirmed mid (OANDA v20 practice API, price "M"; checklist item 18 resolved
  2026-12-24), so the half-spread reconstruction is exact in form; spread magnitude was calibrated raise-
  only against OANDA price "BA" bid/ask candles on 2026-12-24 (§0D, §12C); the frozen schedule in §12
  is the cost input. Long entry fill = eligible 1m mid open + ½ assumed spread (pair, session) + session
  slippage; short mirrors. The pair-by-session spread, slippage and financing table (§12/§12A cost ledger,
  versioned and hashed) is published before freezing; no label is final without it.
- Stop = entry fill − s·1.0·ATR14 and target = entry fill + s·2.0·ATR14, fixed for the life of the trade,
  ATR14 frozen at trigger close. 1R is the 1.0·ATR14 barrier distance; reported net R is realised P&L
  divided by planned 1R value, after all costs, so a clean stop is slightly worse than −1R and gaps can be
  much worse. Worst-case loss is not capped at 1 ATR.
- Barrier monitoring walks present 1m bars in timestamp order, including the entry minute after the
  entry open, on the executable side: for a long, reconstructed bid high/low = mid high/low − ½ that
  minute's assumed spread; target touches when bid high ≥ target, stop when bid low ≤ stop; shorts mirror
  on ask. Non-gap barrier exit fill = barrier − s·slippage (no favourable slippage on target).
- Gap-through stop: fill at first available executable open beyond the stop, minus s·slippage (worse than
  −1R, charged in full). Gap-through target: fill at target − s·slippage (capped, never better). Same-
  minute double touch: ambiguous-stop outcome, scored at net −1R before any additional gap
  adjustment; ambiguity rate reported by pair/session, with an exclude-ambiguous sensitivity.
- Financing: rollover swap deducted for each NY 17:00 rollover crossed (Wednesday triple, weekend/
  holiday per ledger), long/short rates from the cost ledger. Sensitivity: all labels rerun at 2x spread and
  slippage; survival at 2x costs is required (§9B, §12A).

Entry staleness, timeout, outcome classes
- Staleness/chase: entry only at the first present 1m open within 5 minutes after trigger close, only if that
  mid open is at most 0.25·ATR14 beyond trigger close in the trade direction, and only outside entry
  blackouts (§7A.5). Otherwise the signal expires unentered, logged with reason; it is never filled at a stale
  price and never queued. Latency scenarios (0/1/5 min) are sensitivities, not the primary label.
- 48 trading hours = 48 eligible completed 1H bars closing after entry, excluding weekend closure (Fri
  17:00 to Sun 17:00 NY) and full holidays; ineligible/missing bars do not advance the clock. Timeout is
  evaluated at the close of the 48th such bar; exit fill = executable close of that bar − s·slippage, or, if that
  bar is missing/ineligible or in a blackout, the first present 1m open after expiry, executable-adjusted.
  Barrier monitoring runs until the timeout exit.
- Outcome classes, recorded separately: target, stop, ambiguous-stop, gap-stop, gap-target, timeout
  (with realised net R, never recoded as win/loss, never excluded or truncated), plus expired-unentered
  and gate-blocked (§7A.5). Labels whose window crosses a major unexplained gap or a fold boundary
  are censored/excluded under the pre-registered rule (§11A) and counted.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                               38 / 123
7A.5 Gates, admission, sizing and drawdown

Admission (deterministic, no queue)
- Signals are admitted in trigger-close time order; ties break AUD/USD, then EUR/USD, then GBP/
  USD. Exits in a minute are processed before entries in that minute. A signal blocked by concurrency,
  caps, cooldown, blackout, spread cap or drawdown halt is discarded, never queued, logged with its
  blocking reason, and still labelled ungated (§7A.6) so gates cannot censor the training population.
- Concurrency: one open position per pair, maximum 2 concurrent, no pyramiding. Cooldown: 4 eligible
  completed 1H bars per pair starting at the exit bar close, after any exit. Spread cap: no entry if assumed
  spread at entry exceeds 2x the pair liquid-hours base or the §12A spread/ATR cap.
- Blackouts block entries only (pending triggers expire; open positions are never force-exited, barriers
  stay live, widened assumed spreads apply): rollover 16:55-17:10 America/New_York; Sunday reopen
  until 17:10 NY; scheduled high-impact USD or pair-currency releases 30 minutes before to 15 minutes
  after on the named frozen calendar version recorded in the run manifest (point-in-time vintage; revisions
  never backfilled). No new entries in the final 4 hours before Friday close (§13A).

What the USD caps mean (confirmed numbers, now defined)
- Caps limit planned stop loss including entry/exit costs, as a percentage of account equity marked
  immediately before entry: per trade ≤ 0.5%, aggregate gross open ≤ 1.0%, same-direction USD
  gross ≤ 0.75%. Gross means no netting benefit for opposite directions; two aligned USD positions are
  one concentrated bet. Realised gap, swap, spread and slippage losses are charged in full even if they
  exceed planned risk.
- Sizing: lots = allowed risk / value of 1.25·ATR14 (1.0·ATR barrier + 0.25·ATR gap/slippage sizing buffer;
  barriers stay +2/−1·ATR), converted at pip value in account currency, rounded down to the tradable lot
  increment. Skip the trade if the minimum lot would breach any cap or required margin would exceed 25%
  of equity. No averaging down, martingale or size increase after losses; Kelly may only reduce size
  (§13A).

Frozen drawdown behaviour (simulated identically in backtest)
- New entries halt for the rest of the NY trading day after realised-plus-open loss reaches 2.0% of equity at
  the prior 17:00 NY mark. At 5.0% peak-to-current drawdown, both risk caps halve until drawdown
  recovers below 2.5%. At 10.0%, no new entries for 20 trading days, then resumption only at halved caps
  until drawdown recovers below 2.5%. Breaker state is persisted, resets only as stated, and every cap,
  margin, cooldown, blackout, gap, timeout and drawdown decision is logged (§13A joint simulation).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                           39 / 123
7A.6 Meta-model interface, event supply, fragility

Feature, label and population contract
- Features are frozen at trigger-bar close and may use only completed bars and calendar information
  available at that timestamp. Entry price, entry-bar data, barrier-path data, revised calendars and all later
  information are forbidden features. The training label and all reported performance use realised net R
  after entry/exit spread, slippage, financing, gap fills and timeout exit (§7A.4).
- Every candidate is logged once with generation time, gate outcome and reason, score, abstention
  decision and realised net R, producing separate pre-gate, post-gate, scored and taken populations. A
  label is generated for every valid signal before portfolio gates; gates affect the executed-trade backtest
  only. Abstained events score 0 against rule-alone. Thresholds are selected inside training folds only
  (§9B).
- Coverage floors (pre-registered): per outer fold, at least 100 scored events pooled, at least 30 taken
  events pooled, taken coverage at least 20% of scored pooled and at least 10% per pair and per side. If a
  floor fails, the model is reported non-operational/inconclusive for that slice and the threshold may not
  be retuned to rescue it. Report take-all, matched-coverage random abstention, trend-only, pullback-
  without-trigger and regularised logistic baselines after costs, with uncertainty clustered across
  overlapping USD exposure periods and effective sample size beside raw counts (§9B).

Outcome-blind event supply (before any return is viewed)
- Before viewing returns, report outcome-blind event counts and gate-by-gate attrition by pair, side,
  year, fold and regime: bars eligible, trend-agreement bars, armed, triggered, expired, invalidated,
  blackout/cooldown/concurrency/cap-blocked, entered; including overlap and clustering across the three
  USD pairs and the thinning effect of concurrency, cooldown and blackouts. No expectancy, win rate or R
  statistic appears in this report.
- Minimum effective events: freezing for training requires, in every fold, at least 40 effective events
  pooled and at least 20 raw signals per pair, where effective events count connected clusters of
  overlapping 48-hour label windows across pairs (uniqueness-weighted count reported alongside). If the
  minimum is not met, the rule is not frozen, the shortfall is reported as a finding (event scarcity/adverse
  selection is itself evidence), and any loosened filter is a new counted trial re-frozen before returns are
  viewed.

Pre-registered fragility diagnostics (no winner selection)
- Report one-at-a-time neighbouring values — proximity 0.15/0.35·ATR, depth floor 0.4/0.6·ATR and a
  report-only depth-cap diagnostic at 4/6·ATR (v2 has no cap; reimposing one is a counted trial), RSI 40/50
  (mirror 60/50), setup life and RSI window 4/8 bars, slope window 4/8 — plus ablations removing each of:
  daily agreement, 4H agreement, RSI dip, depth floor, EMA200 proximity. These are diagnostics only:
  every variant counts in the trial ledger with multiplicity control (Holm), no variant may be selected from
  these results, and the frozen rule must also survive doubled spread and slippage. A rule whose event
  count or sign flips under neighbours is reported as fragile, not retuned.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            40 / 123
7B. Gate 0B event supply, pooled inference, fragility (round 2)

Gate 0B, event supply (blocking, before any label is computed). Run the frozen trend-pullback rule
outcome-blind and freeze in the run ledger the minimum raw and non-overlapping events required per pair,
fold, direction, and pre-entry trend-strength and ATR-percentile regime, plus the maximum share from one
USD-wide episode and the minimum distinct entry weeks. Publish counts before and after the 48 trading-
hour horizon and portfolio caps. If any minimum is unmet, apply only the predeclared fallback: merge
adjacent folds in the stated pooling order, pool pairs, or stop Model 1 for that pair. Never loosen the frozen
rule, change timeframe, or lower thresholds to manufacture supply — binding in full from the v2 freeze of
2026-12-24 (§0D: the single pre-return, outcome-blind v1→v2 refreeze, delegated and not a counted trial,
is the recorded exception that this sentence now guards against repeating); insufficient supply is a stop or
simplification result. Event counts are a gate, not a passive diagnostic - wording treating them as such is
deleted. This extends the §7A.6 blind counts (40 effective pooled / 20 raw per pair-fold floors remain until
iyeni changes them pre-results).

- Pooled primary inference: primary Model 1 is pooled across the three pairs, pair categorical, abstention
  threshold chosen on pooled inner-fold expected net R only. Report raw events, distinct entry weeks and
  concurrent-event clusters. All intervals and gate tests resample whole calendar blocks containing
  overlapping 48-hour outcomes, preserving cross-pair USD correlation. Pair, fold, direction and regime
  slices are diagnostics only and may not select thresholds or justify parameter changes, except this
  predeclared concentration rule: Model 1 does not pass if positive taken-trade net R is confined to a single
  pair, fold, or pre-entry trend-strength tercile (terciles from entry-available data only). Pair-specific models
  and regime-specific thresholds are deferred unless Gate 0B minima are met.
- Fragility is report-only: diagnostics may not alter the frozen rule, features, labels, threshold method,
  timeframe or fold boundaries after labels or fold results are seen. Any loosening or other rule change
  starts a new trial family, is entered in the ledger, resets the sealed-holdout claim, and requires fresh
  outcome-blind Gate 0B counts. Diagnostic language inviting post hoc rescue is deleted.
- Scope until evidence: Model 1 is 1H only for building and evaluation. The confirmed 4H challenger,
  Kronos and Model 2 are dormant (§16B, §22B): no parallel 4H state-machine, resampling, ATR, overlap,
  fold or ledger work in Model 1. Any later 4H test is a new counted trial with its own frozen rule, horizon,
  labels and threshold; 48 trading hours is 12 4H bars, so it is a different strategy, cannot rescue a failed
  1H result, and cannot be selected against 1H on the same folds.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                               41 / 123
7A.7 Golden test vectors (long, short, edge cases)

Both independent implementations must reproduce these exactly, plus unit tests for gaps, ambiguity,
timeout, staleness and concurrent signals, before training. Prices are mid unless stated; ATR14 = 0.0010
throughout.

                Long vector                                                   Short vector (mirror)

 Trend          4H close > EMA50_4H, slope_4H > 0; daily same => s =          4H close < EMA50_4H, slope_4H < 0; daily
                +1                                                            same => s = −1

 Arm bar a      EMA200 = 1.1000; low_a = 1.1002 ≤ 1.10025; close_a =          EMA200 = 1.1000; high_a = 0.9998 ≥
                1.1006 > 1.0995                                               0.99975; close_a = 0.9994 < 1.0005

 Depth          swing_high (prior 24) = 1.1020; (1.1020−1.1002)/0.0010        swing_low (prior 24) = 0.9980;
                = 1.8 ≥ 0.5 (v2, no cap)                                      (0.9998−0.9980)/0.0010 = 1.8 ≥ 0.5 (v2, no
                                                                              cap)

 RSI            min RSI14 a−5..a = 42 < 45                                    max RSI14 a−5..a = 58 > 55

 Trigger t =    open_t = 1.1008, high_t−1 = 1.1010, close_t = 1.1012 >        open_t = 0.9992, low_t−1 = 0.9990, close_t
 a+2            both                                                          = 0.9988 < both

 Entry          Next 1m mid open 1.1013 within 5 min, chase 0.0001 ≤          Next 1m mid open 0.9987 within 5 min; fill =
                0.25·ATR; spread 0.0002, slippage 0.00002 => fill             0.9987 − 0.0001 − 0.00002 = 0.99858
                1.10142

 Barriers       TP 1.10342, SL 1.10042 (bid-side monitoring)                  TP 0.99658, SL 0.99958 (ask-side
                                                                              monitoring)


Edge cases (each is a unit test)

 Case                  Required behaviour

 Equality              close_t = high_t−1, RSI dip = 45 (55 short), slope = 0, close = EMA50: no trigger / no arm / trend
                       0. Depth exactly 0.5: arms (inclusive floor). Depth above 2.0: arms (v2, no cap, §0D). Depth below
                       0.5: no arm.

 Staleness /           First present 1m open at +6 min, or chase > 0.25·ATR, or blackout active: signal expires
 chase                 unentered, reason logged, ungated label still stored.

 Same minute           One 1m bar touches both barriers: ambiguous-stop, net −1R, counted in ambiguity rate.

 Gaps                  Gap through stop fills at first executable open beyond stop (worse than −1R); gap through target
                       fills at target − slippage, never better.

 Timeout               48th eligible 1H bar closes with neither barrier touched: timeout class, realised net R kept, never
                       recoded win/loss. Weekend minutes do not advance the clock.

 Concurrency           Three simultaneous triggers, 2 slots: admitted in AUD/USD, EUR/USD, GBP/USD order; third
                       discarded, logged, labelled ungated. Exits processed before entries.

 Re-arm                After expiry inside the zone, no re-arm until close beyond EMA200 ± 0.5·ATR or 6 eligible bars
                       pass.

 Warmup /              Fewer than 5N eligible bars for any EMA, or only a forming 4H/daily bar available: no signal.
 forming bars




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                            42 / 123
7A.8 Fix log: all 15 fixes mapped (1 of 2)

 #     Fix (50-agent discussion, 2026-12-24)                                            Applied where

 S1    Signal quality 1: close every definition; unspecified = no trade                 §7A intro, §7A.1-7A.5, §7A.7

 S2    Signal quality 2: outcome-blind counts/attrition; minimum effective events per   §7A.6; freeze condition §7A
       fold

 S3    Signal quality 3: fragility neighbours + ablations, diagnostics only, 2x costs   §7A.6

 I1    Implementation 1: NY 17:00 anchoring, close-labelled UTC, completed bars         §7A.1
       only, no synthetic bars

 I2    Implementation 2: EMA k/seed/5N warmup; Wilder RSI/ATR; slope formula/           §7A.1
       units; daily agreement

 I3    Implementation 3: single state machine, windows, expiry, trigger, entry,         §7A.2-7A.3, §7A.5 (staleness 5
       ordering, cooldown                                                               min, §2B)

 L1    Labelling 1: executable price/cost model, financing, published table, 2x         §7A.4
       sensitivity

 L2    Labelling 2: ATR at trigger close; staleness/chase; ambiguity; 48-trading-       §7A.1, §7A.4
       hour clock


Source: trend-pullback 50-agent discussion, five panels, each chair returning exactly three ranked fixes; all
five panels voted amend. Wording is applied verbatim in substance; where panels conflicted with each
other or with confirmed decisions, §2B records the reconciliation and the confirmed decision governs.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                        43 / 123
7A.8 Fix log: all 15 fixes mapped (2 of 2)

 #      Fix (50-agent discussion, 2026-12-24)                                 Applied where

 L3     Labelling 3: ungated labels for all signals; outcome classes;         §7A.4-7A.6 (blackout -30/+15, caps
        blackouts; priority; caps                                             confirmed, §2B)

 M1     Meta-model 1: features frozen at trigger close; forbidden features;   §7A.6, §7A.4
        net-R label; timeout kept

 M2     Meta-model 2: executable state machine, golden examples, two          §7A.2, §7A.7 (mirrored sides kept, per-
        implementations identical                                             side claims, §2B)

 M3     Meta-model 3: population accounting, coverage floors, matched         §7A.6, §9B
        baselines, clustered uncertainty

 R1     Risk 1: risk budget and sizing exact (1.25·ATR buffer, rounding,      §7A.5 (confirmed 0.5/1.0/0.75% kept,
        margin cap)                                                           §2B)

 R2     Risk 2: deterministic admission, clocks, blackouts, stale-trigger     §7A.5, §7A.4
        expiry, timeout fill

 R3     Risk 3: frozen drawdown behaviour and full audit logging              §7A.5, §13A


Status after this amendment: §7A.1-7A.8 is amended and re-frozen 2026-12-24. Remaining pre-training
conditions are mechanical, not discretionary: golden-vector agreement between two implementations (§7A.
7), the outcome-blind event-supply report meeting its minima (§7A.6), the published cost-ledger table (§7A.
4), and the data-audit gate (§6A). Any change after fold results are seen counts as a trial (§11A).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                        44 / 123
8. Features

The v1 tabular feature set is capped and frozen at roughly 30–50 features (improvement 24): multi-horizon
log returns, ATR percentage, realised and range volatility, candle body/range position, distance from
moving averages, session encodings, cross-pair returns and the USD proxy, assumed-cost state,
tick_count activity, minute-coverage, and regime indicators. Raw price levels are excluded — AUD/USD
near 0.65 and GBP/USD near 1.27 cannot share a level feature — and any scaling is fit inside the training
fold only.

• Point-in-time audit for every feature: formula, inputs, units, lookback, availability lag, missing-data rule
  and normalisation scope, in a feature lag table the future-shift leakage test runs against (improvement
  23).
• BER and BP are excluded until formally defined (§2). The original plan assumed ratio-normalised,
  stationary BER/BP; that assumption is unverified and cannot enter the MVP.
• Session features: sin/cos encodings of UTC hour and day-of-week, supplemented by minutes since/to
  London, New York, Tokyo and Sydney boundaries in local time, DST-mismatch flags, and minutes to/
  from rollover, because UTC hour alone changes meaning across DST transitions (improvement 26).
• Cross-pair synchronisation: the USD proxy formula and weights are published (proposed default:
  equal-weighted sign-adjusted average of the three pairs’ log returns). Inputs must come from bars
  completed by decision time, joined with as-of logic and a maximum staleness limit; stale cross-pair
  features are marked unavailable, not forward-filled (improvement 25).
• Assumed-cost-state features known at decision time (assumed spread relative to ATR from the §12
  schedule, session, tick_count activity, bar coverage) let the meta-model abstain when trading would be
  expensive. These encode the cost assumption, not an observed quote, and must be labelled as such in
  the feature lag table.
• Economic calendar layer: minutes to/from CPI, NFP, FOMC, ECB, BoE and RBA releases; surprise
  values only after release; announcement windows evaluated as a separate cohort or abstention rule
  (§19).
• Macro as gate: slow state variables (yield-differential and OIS path changes, real yields, risk regime)
  permit or veto trading rather than flooding every hourly bar (§5). Sparse releases enter as timestamped
  event states with decay, never as revised levels copied across bars.
• Missing-data policy: no silent forward-fill across gaps. Each feature declares maximum staleness,
  imputation (none, training-fold median, or flag-only) and whether missingness blocks the event. Clipping
  thresholds are fit on the training fold only.
Stationarity transforms from the original plan are retained: log returns r_t = ln(P_t / P_{t−1}), fold-local z-
scores z_t = (x_t − μ_train) / σ_train, and cyclical encodings sin(2πh/24), cos(2πh/24) so 23:00 and 00:00
remain adjacent. Fractional differentiation is a Phase 2 ablation (§14), not an MVP feature.

9. Models: baseline ladder, LightGBM champion, Kronos challenger




Forex Swing Forecasting ML Project Plan - Updated - research/education only                             45 / 123
Baseline ladder on identical events and folds
Every candidate is evaluated on the same events, labels, folds, costs and abstention rules (improvement
17). The ladder, in order: unconditional barrier base rates; momentum and mean-reversion rules;
regularised logistic regression; LightGBM tabular; Kronos-only; tabular + Kronos. Null models and placebos
sit alongside: always-long/always-short, random-entry placebos with matched holding-time and cost
distribution, label-shuffle/block-permutation tests, and a shuffled-Kronos placebo (improvement 18). Ridge
appears only for an explicitly defined regression target, never as an undefined classification baseline.

Repository roles from the original plan are narrowed accordingly. microsoft/qlib becomes an optional
evaluation/reporting adapter once Parquet predictions exist, not the data backbone for three FX pairs.
ZakOth/Stock-Prediction-Models supplies reference LSTM/GRU scripts for quick benchmark comparisons
only. shiyu-coder/Kronos runs as an isolated offline feature extractor for the challenger arm. None of the
three is load-bearing for the MVP (improvement 49).

Champion: calibrated LightGBM meta-labelling
The champion separates direction from selection. A transparent primary rule proposes the side; a pooled
LightGBM model across the three pairs (with pair/session indicators) predicts target/stop/timeout
probabilities from the §8 features. Probabilities are calibrated — Platt, isotonic or temperature scaling
chosen by event count — on a purged validation slice disjoint from training and test (improvement 15). The
trade/no-trade threshold is chosen on validation data by expected net R using calibrated probabilities,
class-conditional payoffs and cost state, not by a fixed 0.5 cutoff (improvement 16). Pair-specific heads are
a pre-registered comparison, since macro drivers differ by pair; the pooled model is the default because
effective samples are scarce.

Model complexity is justified against effective, not raw, sample size: raw events, sum of uniqueness
weights, effective sample size (Σw)²/Σw², and distinct weeks/months/regimes are reported per fold
(improvement 11). Class imbalance is reported per fold; the default is no oversampling or SMOTE on
overlapping time-series events.

Challenger: Kronos, under contract
Kronos is a two-stage system — a tokenizer quantises OHLCV/amount K-lines into hierarchical discrete
tokens and a decoder-only Transformer forecasts them autoregressively — pre-trained on over 12 billion K-
line records from 45+ exchanges. The widely quoted "+93%" figure is a relative RankIC improvement over
general time-series foundation models, not 93% directional accuracy, and must never be cited as accuracy
(§19). Published checkpoints are Kronos-mini (4.1M parameters, 2,048 context), Kronos-small (24.7M,
512) and Kronos-base (102.3M, 512); Kronos-large weights are not public. Tokenizer and checkpoint are
pinned together with revision/hash, licence and context length (improvement 27).

• Input contract: resampled candles, never raw 1-minute history. At 512-candle context, 15m bars cover
  about 5.3 trading days, 1H about 21.3, 4H about 85.3 (roughly 17 calendar weeks). Volume/amount are
  omitted by default for spot FX; tick count appears only as a sensitivity variant (improvement 28).
• Feasibility spike first: verify on one pair/timeframe whether hidden states are extractable without
  forking. If not, use sampled forecast paths/quantiles as features, or fork deliberately. Exactly one primary
  route is chosen and rejected routes recorded.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            46 / 123
9A. Feature dictionary and Model 1 training discipline

Leakage, train-serve skew and unauditable feature families are specification failures, not modelling
choices. This page freezes how Model 1 inputs and training are governed.

- One canonical point-in-time feature builder and a frozen feature dictionary: for every input, formula,
  window, lag, availability time, closed-bar rule, missing-value rule, normalisation fitted on training data
  only, and pooled versus pair-specific choice. Completed 4H bars only; cross-pair features only from bars
  closed before entry. ATR-normalised distances; raw price levels excluded. Session encoded cyclically
  with minutes to rollover, minutes since reopen, holiday flag and scheduled-news proximity from data
  available at decision time. Raw tick-count volume is banned from the primary model (6A); BER/BP
  remain excluded until defined, and the 50 volatility formulas are not Model 1 inputs.
- Declared primary: one pooled LightGBM with pair as a categorical feature, declared before holdout
  results; three pair-specific heads are a trial-counted ablation, not a post-hoc rescue. Sample-uniqueness
  weights for overlapping labels, a fixed class-weight rule, a small fixed hyperparameter budget searched
  only inside training folds, early stopping on a purged inner slice, seed stability across at least 5 seeds
  (seed 42 is the registered primary), locked library versions, and a run registry entry per run (16A). No
  SHAP reporting, feature store, microservices or broad automated search in version 1.
- Challenger discipline: Kronos and Model 2 stay gated behind Model 1 beating the 9B baselines net of
  2x costs. Until then Kronos is zero-shot shadow only on identical entries, barriers, horizon, timestamps
  and costs, with pinned version, context, normalisation and a pre-registered promotion/rejection rule;
  Model 2 cannot alter side, veto or resize Model 1 trades during validation.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                          47 / 123
9B. Baselines, calibration and abstention: equal coverage or it did
not happen

Accuracy and AUC never promote a model. The +2/-1 ATR geometry needs over one-third wins before
costs; every claim is net expectancy in R after costs, with coverage and trade count beside it.

- Nested selection: in each outer fold, LightGBM, early stopping, calibrator, feature selection,
  hyperparameters and abstention threshold are fitted only on purged inner training data, frozen, then the
  outer fold is scored once; the same frozen rule meets the sealed 2025 holdout once. Pooled out-of-fold
  predictions must never be used to tune calibration or thresholds and then support the headline result.
  Purge overlapping 48-hour labels; embargo at least 48 trading hours plus the longest feature lookback.
  Platt versus isotonic is chosen by inner calibration sample size, not by outer results.
- Equal-coverage baselines, per pair and fold: trend-pullback alone (always-take), trend-only, pullback-
  without-trigger, random-side or random-entry placebo and random abstention at equal coverage, and
  regularised logistic regression (§7A.6 coverage floors apply). LightGBM must beat all of them on net
  expectancy in R after costs, including survival at 2x costs, or the project stops rather than adding
  complexity. Report win, loss and timeout rates, coverage, trade count, net expectancy, payoff, drawdown,
  break-even win rate, Brier score, calibration, and realised R by probability decile - pooled and by pair,
  session and year - with block-bootstrap confidence intervals and effective sample size. Abstained signals
  score zero in the comparison against the primary rule alone.
- Threshold on expected net R, not probability alone: one pre-registered threshold rule, chosen on
  inner purged validation and locked before each outer fold, accepting only when calibrated net expected
  value after pair, side and session costs exceeds a stated multiple of estimated round-trip cost (12A). Pre-
  register the threshold grid, minimum coverage and minimum trades per fold and pair; a fold below its
  floor is inconclusive, not retuned. Report the risk-coverage curve - coverage, trades, expectancy and
  drawdown together - stratified by entry session, since 1H ATR(14) mixes quiet and active hours.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                           48 / 123
9C. Model 1: three-outcome expectation, one decision rule (round 2)

Model 1 is one pooled LightGBM multiclass classifier across AUD/USD, EUR/USD and GBP/USD, pair
as categorical feature, estimating calibrated probabilities of target-first, stop-first and timeout within 48
trading hours. Expected net R = 2 x p-target - 1 x p-stop + p-timeout x (training-fold mean timeout R for that
pair) - round-trip cost in R at the assumed spread. The three probabilities are calibrated jointly by
temperature scaling on inner-validation data only. Trade only when expected net R is at or above the fold-
frozen threshold; hit probability alone never gates a trade. The binary meta-label, binary calibration, every
expected-R-from-win-probability formula, and separate per-pair models are deleted.

- Threshold: chosen from a pre-registered coarse grid on inner-validation trades, pooled across pairs, by
  mean realised net R after assumed costs with timeouts at realised R, subject to pre-registered minimum
  coverage and minimum validation event count, frozen before the outer fold is scored. No per-pair
  threshold search. If the minimum event count is unmet, that fold abstains entirely and is reported as
  insufficient evidence, not retuned. Survival at twice assumed costs is a stress result (m-star, §12B), not
  baked into the base threshold.
- One decision rule: the expected-net-R threshold is the abstention rule. There is no separate abstention
  band and no second coverage gate (both deleted). Calibration is performed once, jointly, reported
  diagnostically by decile of predicted versus realised net R. Equal-coverage baselines are matched-
  coverage diagnostics only and never select the threshold; minimum coverage is solely an eligibility
  constraint on threshold selection.
- Fixed sizing is deliberate variance control: 0.5% risk per admitted trade (cap-resizing under §13B
  excepted); expected net R ranks and gates but does not scale size. Probability- or expected-R-scaled
  sizing only as a pre-registered counted trial after Gate 3. Implied edge-scaled sizing language elsewhere
  is deleted.
- Uncensored reporting: signal-level coverage, calibration and expected net R include all eligible signals
  at intended size before caps; portfolio results report executed trades only, capacity rejections separately.
  Equal coverage is defined on admitted trades, not raw events.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            49 / 123
• Label-relevant forecast features: if sampled paths are used, derive the fraction hitting +2×ATR before
  −1×ATR, timeout frequency, terminal-return and excursion quantiles, and path dispersion. Sample count,
  temperature, top-p and seed policy are pre-registered with Monte Carlo error reported (improvement 30).
• Dimensionality cap: pooling plus PCA or a regularised projection fit only on each training fold, capping
  the Kronos block at a pre-set size (for example 32–64 features) for the first head (improvement 31).
• Contamination honesty: document pretraining sources and cutoff if available. If overlap cannot be ruled
  out, label historical Kronos results potentially contaminated and emphasise post-cutoff or untouched-
  holdout performance (improvement 29).
• No inherited demo numbers: the upstream fine-tuning/backtest pipeline is a demonstration excluding
  portfolio optimisation, costs, slippage and market impact. This project supplies those layers itself.
Quantile regression for swing magnitude (10th/50th/90th percentiles, pinball loss, non-crossing outputs,
coverage against unconditional and volatility-scaled baselines) is deferred to Phase 2 with an exactly
defined target (improvement 32). If conformal wrapping is used, it must be a time-series-aware weighted/
adaptive variant with rolling conditional coverage monitored, described as empirically calibrated rather than
guaranteed (§19).

10. Kronos evidence on EUR/USD H1 and the three-point gate

Independent evidence (MQL5, October 2026)
An independent test ran zero-shot greedy Kronos on EUR/USD H1 over April–June 2025: 947 forecasts,
256-bar context, 16-bar horizon, volume/amount manufactured from tick volume, strict closed-bar context,
scored against the no-change (random-walk) baseline with moving-block bootstrap intervals (24-forecast
blocks, 2,000 resamples). Source: MQL5 Articles, "Foundation Models for Trading (Part III)", 12 October
2026 — https://www.mql5.com/en/articles/24221

 Result                   Value

 RMSE skill ratio vs      Above 1.0 at every horizon 1–16 (best 1.071 at 7 bars, 1.403 at 16 bars); bootstrap intervals
 no-change                stayed above 1.0. Point forecasts were less accurate than predicting no move.

 Directional              51.83% overall, 95% interval 47.47–56.38% (about 503 effective independent predictions, not
 accuracy                 15,121). At horizons 1–9, always predicting "up" (53–54% up-moves in that window) beat the
                          model.

 Threshold-rule           Traced to EUR/USD rising about 3.7% over the window (longs +$328.70, shorts −$108.50; t ≈
 profit                   0.47 before costs).


What this does and does not say: it does not test this plan’s challenger design — frozen Kronos features
feeding a trained, calibrated head on triple-barrier labels with an abstention gate. It does cover one
planned pair at the proposed 1H decision timeframe, and it is negative. Caveats: one pair, two months,
greedy rather than sampled-and-averaged paths, and synthetic tick-volume features that §9 omits by
default. Kronos direction on this exact setup is unproven until it earns its place.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                          50 / 123
Proposed three-point Kronos gate
The following gate was proposed with the evidence note and is adopted here as the promotion rule,
pending explicit confirmation (§21). Before Kronos features may influence any model selection:

   1. Kronos-derived features must beat the no-Kronos baseline ladder out-of-sample on net
      expectancy in R after conservative costs.
   2. They must beat shuffled/placebo Kronos features on the same folds, with a confidence interval
      on the difference.
   3. Any Kronos point-forecast feature reports its no-change skill ratio per horizon with block-
      bootstrap intervals, not directional percentage alone.
If the gate fails, Kronos is dropped and the LightGBM baseline continues; nothing else in the plan depends
on it. The challenger arm runs identical splits, calibration, abstention and costs, promoted only if it improves
log-loss and net expectancy across most purged folds. Fine-tuning or LoRA waits until after the gate
(improvements 18, 49, 50).

11. Validation and the train / calibrate / test split

Do not use a random or shuffled split, and do not split by row count. Split chronologically by event
decision time, because overlapping triple-barrier labels, shared USD exposure and regime persistence
make random folds leak. This section is the exact protocol; improvement 12 requires it to be pre-specified
in full.

Recommended structure
• Warm-up: exclude the initial period needed for the longest feature lookback, ATR, CUSUM state and
  Kronos context. Warm-up data may feed features but produces no training events.
• Development period (about 85% of calendar time): expanding-window walk-forward evaluation. Each
  fold fits on the past, calibrates and selects thresholds on a later validation slice, and tests on the next
  unseen block.
• Final holdout (about 15% of calendar time): the most recent period, untouched until configuration,
  primary metric and kill criteria are frozen, then used once for final reporting — never for feature,
  timeframe, checkpoint, threshold or hyperparameter selection. If the Kronos pretraining cutoff is known,
  prefer a holdout after it; if unknown, label Kronos holdout comparisons potentially contaminated.
• Calibration slice: inside each fold, the most recent 6–12 months before the test block, excluded from
  model fitting for that fold, used for probability calibration and abstention-threshold selection. If events are
  sparse, lengthen the slice rather than calibrating on a handful of trades.
• Test blocks: 12 months by default; 6-month blocks only if each still contains enough effective events to
  estimate expectancy and calibration. Fewer, longer folds beat many noisy ones.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                               51 / 123
Illustrative calendar for 2010 to late 2026

 Stage                      Fit (train)             Calibrate / select threshold       Test

 Fold 1                     2010–2014               2015                               2016

 Fold 2                     2010–2015               2016                               2017

 Fold 3                     2010–2016               2017                               2018

 Fold 4                     2010–2017               2018                               2019

 Fold 5                     2010–2018               2019                               2020

 Fold 6                     2010–2019               2020                               2021

 Fold 7                     2010–2020               2021                               2022

 Fold 8                     2010–2021               2022                               2023

 Fold 9                     2010–2022               2023                               2024

 Final holdout              2010–2023               2024                               2025–late 2026


The 2010 start buys roughly four extra years and about nine walk-forward folds instead of five, including
genuinely different regimes (euro-area crisis aftermath, taper tantrum, CHF shock, Brexit, COVID, 2022
rate shock) — but early years are sparser, so fold event counts, not calendar years, decide whether a fold
is informative. Exact boundaries are set after the audit of iyeni's files (§6) from audited start/end dates,
coverage by era and event counts, then frozen in the experiment registry; splits are not frozen before the
audit passes. In later folds, earlier test years may enter training because they are in the past relative to the
new test block; model selection across folds is still counted in the trial registry and deflated inference.

Leakage rules at every boundary
   1. Assign each event to a fold by decision time, then purge any training/calibration event whose label
      outcome window overlaps the next validation/test block. A training label must end before the
      evaluation block begins.
   2. Keep mirrored long/short rows, same-timestamp cross-pair events and all event_group_id
      members in the same fold.
   3. Fit all preprocessing inside the training part of each fold: normalisation, BER/BP statistics (if ever
      defined), fractional-differentiation order, GARCH parameters, embedding PCA/projection, feature
      selection, assumed-cost schedule parameters (if ever recalibrated) and regime quantiles.
   4. Tune hyperparameters with nested purged time splits inside training data only. The calibration slice
      selects calibration/abstention; the test block selects nothing.
   5. In CPCV-style fold reuse, embargo training samples immediately after each test block for at least
      the maximum label horizon in trading time. In pure walk-forward, any extra gap is a pre-registered
      conservatism, not a substitute for purging.
   6. Report for every fold and the holdout: calendar span, raw events, effective sample size, class/
      timeout rates, trades after abstention, and net expectancy with dependence-aware intervals. A fold
      with too few effective trades is inconclusive, not averaged away.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                              52 / 123
11A. Validation hardening: fold manifest, trial ledger, sealed holdout

Purged out-of-fold is unauditable without exact dates, boundary rules and a complete record of what was
tried. This page makes validation mechanical.

- Outer folds evaluate only. The 9 expanding folds are evaluation; LightGBM hyperparameters,
  calibration map, abstention threshold, Kronos settings and Model 2 weights/grid are selected only in
  nested inner purged folds inside each outer training period (9B, 22A). Fold boundaries freeze from the
  audit manifest before tuning, aligned to complete trading days, in a machine-readable fold manifest:
  exact train, calibration, purge, embargo and test dates for all 9 folds, label-overlap counts and class
  balance per fold and pair. Purge by label end time - every training sample whose 48-trading-hour label
  window overlaps the test block - and embargo at least the longer of 48 trading hours and the longest
  feature lookback plus ATR Wilder warm-up after each test block. Trading hours are defined across
  weekends, holidays, DST, M1 gaps and incomplete labels on the NY 17:00 anchor. Scalers, imputers,
  feature selection, calibration and volatility weights refit inside each fold; assertions prove every training
  label ends before its test start.
- Trial ledger: one append-only ledger, started before any run, logging every configuration tried - pairs,
  1H/4H variants, feature sets, hyperparameters, thresholds, seeds, spread assumptions, Kronos variants,
  Model 2 grid cells, failed runs and manual reruns. The Deflated Sharpe Ratio return series, zero
  benchmark, skew, kurtosis, variance of trial Sharpes, effective trial count and effective-sample-size
  discount for overlapping labels and correlated pairs are predefined; if the ledger is incomplete, DSR is
  demoted from promotion gate to diagnostic.
- Sealed 2025 holdout: data hash, code, config, features, thresholds, one evaluation script, access log,
  single primary metric, cost assumption, minimum trade count, expected interval width and pass/fail/
  inconclusive rules freeze before opening; whether post-2025 rows are excluded and whether Model 2/
  Kronos get any holdout look is stated in advance. One opening only, by the named owner; any
  debugging or retuning after opening reclassifies 2025 as development data and requires a new
  untouched forward shadow period. The holdout is technically sealed (16A), and stays out of audit
  thresholds, spread, completeness, calibration and grid choices.
- Inference: primary metric is net expectancy in R per taken trade and per opportunity at 1x and 2x costs.
  Report pooled, per-fold and per-pair results with week-block bootstrap intervals clustered across all three
  USD pairs, effective number of independent bets, and no Sharpe annualisation from overlapping trades
  without the overlap adjustment.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                             53 / 123
11B. Primary endpoint, purge, one ledger (round 2)

Sole primary endpoint: total portfolio-simulated net R at 2x assumed costs divided by all eligible frozen-
rule opportunities across purged outer folds, pooled across AUD/USD, EUR/USD and GBP/USD, 1H only.
Abstentions and cap-blocked opportunities score zero. Every comparator uses the same denominator and
cap simulator. Net R per executed/taken trade, per-pair results, 4H, Model 2 and Kronos are diagnostics
only and cannot rescue a failed primary endpoint. The threshold is chosen only on inner validation within
each training fold. Promotion requires the lower week-block bootstrap bound to exceed zero, always-take,
and equal-coverage random abstention; every gate passes; the predeclared minimum taken-trade count is
met; the trial budget is not overrun. Any gate failure, budget overrun, gate waiver or blank predeclared field
kills this version. Fill trial budget, minimum taken-trade count and decision date before Gate 1; blanks block
progress. No rule, label, threshold, spread or cost change may be retested on the same folds or the 2025
holdout.

- Unified purge/embargo (replaces the differing formulas in §9B, §11A, §22A): purge and embargo
  every fold and holdout boundary by 48 trading hours plus the longest feature lookback. Events whose
  label window crosses a boundary are dropped from training and scoring. Freeze model and baseline
  thresholds on training/inner-validation only, targeting the same validation coverage, applied unchanged
  to the test fold. Realised test coverage is an outcome; never re-match coverage using test-fold scores,
  labels or trade counts.
- Gate decisions use the traded portfolio: portfolio-simulated net R after all caps, not summed per-pair
  trade R. Per-pair, per-fold and per-timeframe verdicts are diagnostics only.
- One ledger, one scorecard: RUN_LEDGER.csv is the sole append-only record for folds, trials,
  decisions, scope changes and gate verdicts (date, gate, fold/holdout, data hash, code commit, trial count,
  verdict, evidence path, reason); no other governance document is authoritative. The fold manifest is
  machine-generated from the ledger, not hand-maintained. A one-page gate scorecard is the sole
  promotion authority: each gate binary pass/fail against thresholds frozen before results, one pass, fail
  and expiry line per gate; precedence data audit, then pooled equal-coverage baseline, then 2x cost
  survival (m-star), then shadow bid/ask. A fail at any level blocks promotion regardless of later or per-pair
  passes. Separate decision log, trial ledger, fold-manifest document and duplicate gate records are
  deleted; the run table holds only trial count, config hash, data hash, fold dates, coverage and verdict.
- Deleted machinery: every CPCV and PBO requirement is deleted - one frozen config cannot estimate
  PBO and it duplicates walk-forward plus holdout. Historical CPCV/PBO mentions (§14, §18, §19) are
  non-governing. Survival at 2x assumed spreads is sensitivity analysis for history (§12B), not proof of
  historical cost robustness.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            54 / 123
Expanding windows are the default for statistical power. A rolling window (for example the most recent 6
years) is one pre-declared, trial-counted variant; searching many window lengths and reporting the best
belongs in the trial registry and DSR calculation. CPCV/PBO runs once, on the frozen final configuration,
as a diagnostic — never for model selection (improvement 13). Regimes are fixed ex ante from training-fold
quantiles, with pre-declared stress slices (2011 euro-area crisis, 2013 taper tantrum, 2015 CHF-shock
spillovers, 2016 Brexit referendum, 2020 COVID volatility, 2022 rate-shock USD trend), a with/without
pre-2014 sensitivity, and a leave-one-era-out check (improvement 21).

12. Execution, costs and transaction-cost analysis

Execution is part of the strategy, not plumbing after the model. For a system risking 1×ATR to make 2×ATR,
the plausible edge is mostly cost avoidance and loss avoidance. But iyeni's training files contain no bid/ask
split (§6), so historical fills remain reconstructed — but the spread schedule is now calibrated against
observed bid/ask (§0D), charged on every simulated entry and exit, stressed hard, and to be validated on
a real feed before capital. Any result that only works at 1× is treated as not working.

Spread schedule: CALIBRATED raise-only 2026-12-24 (§0D)
Liquid bases below are the raise-only calibrated values from 2,146,254 OANDA bid/ask candles (§0D,
§12C): each is max(previously assumed, observed median), frozen 2026-12-24 before any label or fold
result. They replaced assumed EUR 0.8 / GBP 1.2 / AUD 1.0 pips, which the calibration showed were too
tight. Session buckets take their frozen pair-by-session values from spread_calibration.json under the
same raise-only rule (rollover medians 3.4–6.0 pips, p95 to 12.9); the multipliers below remain the floor
structure where an observed median did not raise a bucket. Changing any value after seeing test results
counts as a trial. One pip = 0.0001 for all three pairs.

 Pair              Calibrated spread, liquid hours (pips)                      Half-spread charged per side (pips)

 EUR/USD           1.4 (was 0.8 assumed)                                       0.7

 GBP/USD           1.8 (was 1.2 assumed)                                       0.9

 AUD/USD           1.3 (was 1.0 assumed)                                       0.65


                                                   Spread multiplier
 Session / state                                                              Notes
                                                   on base

 London–New York overlap, London                   1.0×                       Liquid reference state
 morning

 Tokyo / Sydney hours                              1.5×                       Thinner; AUD/USD least affected, sensitivity
                                                                              reported

 New York afternoon after London close             1.3×                       Liquidity decays

 Sunday open first 2 hours; Friday final 2         3.0×                       Weekend gap risk priced in; trading here is gated
 hours                                                                        off by default

 Daily rollover window (17:00 New York             4.0×                       Blackout/downsize by default; multiplier applies to
 ±30 min)                                                                     any exit forced through it

 Tier-1 news window (±15 min CPI/NFP/              3.0×                       Blackout by default; multiplier prices exits that
 FOMC/ECB/BoE/RBA)                                                            cannot avoid it

 Volatility stress (ATR(14) above training-        1.5× additional            Spreads widen when barriers are hit; this is the
 fold 90th percentile)                                                        honest direction




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                  55 / 123
How the schedule is charged: the single series is confirmed mid (OANDA price "M", item 18 resolved), so a
long enters at reference + half-spread and exits at reference − half-spread; a short mirrors. The half-spread
used is the schedule value for that pair, session and state at the minute of entry or exit — so a trade
entered in liquid hours and stopped out at rollover pays liquid entry and rollover exit, as it would live. Price
type is confirmed mid (OANDA price "M"), so no bid/ask-series sensitivity is required; spread magnitude
calibration uses OANDA price "BA" candles (item 19).

• Slippage is assumed and asymmetric: entry/exit market slippage 0.2 pips in liquid hours (scaled by
  the session multiplier), stop-market slippage 0.5 pips, gap-through exits at the next present bar with no
  barrier-price fill, and no assumed price improvement anywhere. Report breakeven additional slippage in
  pips and R (improvement 38).
• Swap is bounded, not observed: long/short swap by pair including triple-swap day from the intended
  venue where available; otherwise bounded sensitivity scenarios (zero, current-rate, 2× current-rate),
  never current rates silently applied to all history back to 2010 (improvement 39). Carry also acts as a
  gate and sizing adjustment (§5).
• Cost stress is a headline result: net expectancy at 1×, 1.5×, 2× and 3× the assumed spread/slippage
  schedule, under stressed rollover spreads, and the breakeven cost multiple — the schedule multiple at
  which expectancy reaches zero — reported beside every headline number. Acceptance requires survival
  at 2× (§15, §22.12); a result that dies at 1.5× is not robust (improvement 22). The breakeven multiple is
  the single most honest number this data can produce, because it states how wrong the spread
  assumption may be before the edge vanishes.
• Entry mechanics: marketable-limit entries capped at a small ATR fraction with expiry; expired signals
  are cancelled, never chased. In historical simulation, fills are assumed-spread fills (§7, §22.8); passive-
  limit promotion requires a shadow test on a real bid/ask feed with fill rate, markouts and fill-conditioned
  expectancy including non-fills, because passive fills are adversely selected in ways a single series
  cannot show.
• Order safety: server-side OCO stop/target brackets confirmed by the broker, idempotent order IDs, no
  blind retries after timeout, persistent journal, continuous reconciliation, heartbeat and stale-quote checks,
  and an acknowledged flatten/kill switch.
• Venue validation: demo first for safety and reconciliation, then micro-size comparison across venues if
  feasible. Demo fills cannot prove live slippage, rejects or stop behaviour. Prime brokerage and colocation
  are rejected at this scale. Observed demo/live spreads by session are compared with the assumed
  schedule; if observed spreads exceed assumed by more than the pre-set tolerance, the schedule is
  revised upward and historical results are restated before any size increase.
• Announcement and rollover windows: tier-1 releases and the daily rollover are blackout or downsize
  windows by default.
The replay system reports implementation shortfall against the single-series arrival reference, decomposed
into assumed spread, delay, assumed slippage and gap components — labelled assumed, because none
of it is observed in training data. Median round-trip shortfall above roughly 0.10–0.15×ATR at the 1×
schedule, or a breakeven cost multiple below 2, is a kill criterion (§15). Weekend holding is an explicit yes/
no per configuration; if yes, gap-through and swap stress tests are mandatory, informed by the weekend-
gap distribution measured in iyeni's own files during the audit (§19).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                              56 / 123
12A. One cost ledger, one execution simulator, honest fills

The single M1 series is confirmed mid (OANDA v20 practice API, price "M", 2026-12-24): bid is
reconstructed as mid minus half the assumed spread, ask as mid plus half, until the schedule is calibrated
against OANDA price "BA" bid/ask candles from the same API. Longs enter at ask and exit at bid, shorts
reversed; barriers trigger on the executable side, not mid; spread is charged once per round trip. One
shared simulator serves labels, backtest, shadow and live.

- Versioned cost ledger, identical in labelling, backtest, shadow and live code and hashed into every run
  manifest: frozen spread table by pair and session bucket (Asia, London, New York overlap, rollover,
  Sunday open, Friday close, holiday, scheduled-news states - three to four liquidity buckets plus stressed-
  state multipliers, not minute-level spreads), daylight-saving state, named broker, account type and
  capture date once known, commission, slippage rule, long/short swap with Wednesday triple rollover and
  weekend/holiday holding, lot step, minimum lot, tick value, account-currency conversion and rounding.
  Applying a modern schedule back to 2010 is an assumption, not observed history, and gets an era
  sensitivity. The section 12 schedule is the initial version of this ledger.
- Fill rules: closed 1H signal only, earliest fill the next tradable M1 price after stated latency; same-M1
  take-profit/stop resolves stop-first; gap-through-stop fills at the first available price; no favourable
  slippage on take-profit; stop slippage charged separately from spread. A Model 2 buy-limit fills in the
  base case only on trade-through by at least max(1 tick, 25% of the assumed session spread), no earlier
  than the next M1 bar, with frozen expiry, cancellation on invalidation, one live order per signal, tick
  rounding and minimum stop distance; mere touch is an optimistic sensitivity only, missed winners
  counted, unfilled/expired orders scored as zero, expectancy reported per signal with fill rate, time to fill
  and post-fill adverse excursion by pair, fold and session. Promotion requires survival at 2x costs under
  this rule plus a worse-fill sensitivity.
- Cost stress, not a binary gate: pre-registered grid at 1x, 1.5x, 2x and 3x with a breakeven cost
  multiplier; spread, slippage and commission scale, swap stays at schedule with a separate stressed-
  swap case, and spread/slippage/swap are also stressed separately with no catastrophic result in any
  liquidity regime. Report by pair, session and fold: gross and net expectancy in ATR units, R and pips,
  mean round-trip cost, cost/ATR, and break-even win rate (1 + cost in ATR units) / 3 before timeout and
  swap adjustments, timeouts included, plus one combined stress (wide spreads, adverse stop slippage,
  weekend gap, delayed entry). Thresholds are selected on primary costs only; stress is pass/fail, never a
  tuning set. Hard-reject when spread/ATR exceeds a pre-set cap.
- News and rollover: point-in-time calendar for FOMC, CPI, US payrolls, ECB, BoE, RBA and tier-one
  pair-relevant releases; no new entries or limit placements from 30 minutes before to 15 minutes after
  high-impact releases as the pre-registered default (trading through with widened spread/slippage is an
  ablation), with a stated rule for positions already open. No new entries or limit fills 16:55-17:10 New York
  time or during Sunday reopen until spreads normalise; existing stops remain live. Results split by entry
  session, news window, holiday, rollover crossing, weekend crossing and volatility regime; news losses
  are never excluded after seeing outcomes. Shadow validation must be able to falsify these assumptions:
  minimum duration, trade count, session/news coverage, logged quoted spread, fill rate, latency and
  slippage versus assumption, and a pre-set halt if realised costs exceed the model, before capital.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            57 / 123
12B. Cost model v1: one function, executable fills, m-star (round 2)

Cost model v1 is the only cost model. One function takes pair, side, entry/exit time, entry/exit mid and
exit reason, and returns entry fill, exit fill, spread cost, slippage, financing and net R. Net R = gross R minus
entry half-spread, exit half-spread, entry slippage and exit slippage, all divided by the initial ATR risk
distance, minus financing for each 17:00 New York rollover crossed. Financing uses a signed per-pair, per-
side nightly rate table frozen in the ledger before fold 1, including triple Wednesday and weekend holding
where the broker applies them; if historical financing is unavailable, a frozen adverse per-night charge by
pair/direction, tested at double. Labels, thresholding, baselines, backtests and gates use this same identity;
no module deducts any component again. Separate spread sensitivity tables and repeated deductions are
deleted. Each cost layer has one owner: assumed session spreads are the base case, the 2x/m-star test is
reported sensitivity, shadow bid/ask is the promotion gate and replaces the assumed schedule rather than
adding to it.

- Executable fills (only convention): a signal at a completed 1H close fills no earlier than the first M1
  open at least one minute later (within the §7A.4 five-minute staleness and 0.25xATR chase limits), each
  leg paying half the assumed spread for its own fill timestamp; barrier checks, entries and exits in the
  17:00 New York hour use the widest rollover bucket. Barriers are tested on the adverse executable side:
  for longs, target requires mid at or above target plus half-spread, stop triggers at mid at or below stop
  plus half-spread; reversed for shorts. Stop-first if one M1 bar touches both. A gap through a barrier fills at
  the first tradable M1 open beyond it, never the barrier price - realised loss may exceed 1R, reported
  separately, never clipped; take-profit fills capped at the barrier. Stop exit also deducts the frozen stop-
  slippage allowance (ATR units, set before fold 1, checked against the worse of barrier and next M1
  open). Spread is charged once per round trip through fills, never again as a net-R deduction. Wording
  deducting costs only after mid-price labels is deleted.
- Missing minutes while open: resolve at first resumed price - beyond stop = stop with realised gap loss
  incl. beyond -1R; beyond target = excluded as ambiguous (stop may have hit first); inside both = trade
  continues, missing minutes do not count toward 48 trading hours. Report gap-stop and ambiguous-
  exclusion rates by pair/fold.
- Break-even frontier replaces the ambiguous 2x gate: per fold, pair and session report spread, stop
  slippage and financing separately, and m-star, the multiplier on spread plus slippage at which expected
  net R reaches zero, financing at its frozen table and also under separate 2x financing stress. Gate
  passage requires aggregate m-star >= 2. Any pair-session cell with positive gross R turning negative
  below m-star 1.5 is reported fragile and cannot be hidden by pooling. 1.5x/2x runs are sensitivity reports
  from this frontier, not extra gates.
- Blackouts and calendar risk: no new entry fill 16:55-17:10 New York or Friday 16:00 to Sunday 17:10;
  exits remain active. Confirmed news blackout -30/+15 minutes around scheduled high-impact releases
  for either currency stands (panels proposed -30/+30; §21B); stops stay live through news. Positions stay
  open over weekends, the 48 trading-hour clock pauses only while the market is closed, gap loss and
  financing still accrue. Latency budgets, tick-level session diagnostics and sub-minute execution
  discussion are deleted for this 1H system; session is retained only for spreads, blackouts, rollover and
  financing. Labels, backtest, shadow and live replay call the same fill function and log signal and fill times.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                               58 / 123
12C. BA spread calibration: governing logic (reference
implementation)

Decision. The assumed spread schedule (§12, §12B) is calibrated against real OANDA bid/ask candles by
the exact logic below, before label freeze (§6B, §21B). This is now governing specification, not a
suggestion to run a script: any implementation that produces the calibration artefact must follow it, and
deviations are ledger entries. A reference implementation exists ( calibrate_spreads.py , 23/23 offline
synthetic tests passing); it was run on real data on 2026-12-24 (2,146,254 candles, §0D), and the raise-
only schedule it produced is frozen into §12.

Fetch contract: bounded, pre-2025, sampled
- Instruments AUD_USD , EUR_USD , GBP_USD ; M1 granularity; price: "BA" (bid and ask series), the
  same OANDA v20 candle endpoint iyeni's notebook uses for mid ( price: "M" , §6).
- Window 2019-01-01 to 2024-12-31, sampled months Jan/Apr/Jul/Oct only. The bound is deliberate:
  recent enough to price current spreads, entirely pre-2025 so the sealed holdout stays untouched, and
  sampled so the fetch is a floor-check, not a second dataset. Widening the window or months after seeing
  results is a counted trial.
- Pagination: count=5000 candles per request, 0.25s between requests, retry with backoff on transient
  errors. Progress checkpoints after every month chunk to spread_calibration.checkpoint.json ; re-
  running resumes where it left off, deleting the checkpoint restarts. A dry-run mode prints the fetch plan
  with no network.
- Credentials from OANDA_API_KEY / OANDA_ACCOUNT_ID environment variables if set, otherwise the
  untracked config module (notebook pattern, §23.2); practice environment is the default. No
  credential enters the repo, the plan, or the output artefact.

Measurement: one spread per complete candle
- Spread per candle = ask close minus bid close, in pips; incomplete candles are skipped, never
  interpolated.
- Spreads are histogrammed at 0.1-pip quantization per pair x session bucket, so percentiles are exact at
  that resolution and checkpoints stay small (counts, not candles, are stored).
- Reported per pair x session: count, median, p90, p95, p99 spread in pips, beside the assumed value
  and the raise-only recommendation (next page).
Close-to-close spread is a sampling convention, not an executable quote at signal time; it prices the
schedule's level, while the forward shadow bid/ask stage (§16B) remains the pass/fail check on fills. The
two must not be conflated or double-charged (§12B: one cost owner per layer).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                         59 / 123
12C (continued). Session buckets, raise-only rule, artefact

Session buckets: New York time, DST-aware, mutually exclusive
Buckets are defined on New York local time (the plan's NY 17:00 anchor), so they track DST automatically;
every candle lands in exactly one bucket and the London/New York overlap counts as New York:

 Bucket                                 NY local time                                      Assumed multiplier

 sunday_open_friday_close               Sun from 17:00, Fri from 16:00 (Sat strays here)   3.0x

 rollover                               17:00-18:00 Mon-Thu                                4.0x

 tokyo                                  19:00-03:00 (overnight / Asia)                     1.5x

 london                                 03:00-08:00                                        1.0x

 new_york                               08:00-17:00, incl. London/NY overlap               1.0x


Pre-calibration assumed liquid-hours bases were EUR/USD 0.8, GBP/USD 1.2, AUD/USD 1.0 pips (bucket
= base x multiplier). The 2026-12-24 run raised the liquid bases to EUR 1.4 / GBP 1.8 / AUD 1.3 pips and
froze every bucket at max(assumed, observed median) per spread_calibration.json (§0D); rollover
medians 3.4–6.0 pips, p95 to 12.9, warnings recorded.

Raise-only recommendation
- Recommended = max(assumed, observed median) per pair x session. Calibration can raise an
  assumed spread, never lower it: a cheap recent sample is not permission to assume cheaper history.
- A bucket with no observations keeps its assumed value and says so; silence is never read as zero spread.
- Warning flag when observed p95 exceeds 2x assumed: that bucket's stress assumption gets a second
  look before Gate 1, and the flag is reported even where the median does not raise the schedule. The
  median sets the level; the tail sets the worry.
- Published 2026-12-24 (§0D): the calibrated schedule is frozen into the ledger (dates, counts, percentiles,
  hash - §21B) and feeds cost model v1 (§12B) and the vertical slice's spread input (§16C). Changing it
  after fold results is a trial.

Artefact and limits
Output is one small spread_calibration.json : fetch plan, per pair x session counts and percentiles,
assumed vs recommended with raised/warning flags. The candles themselves are not kept as a dataset
and never enter training. Honest limit: this is a bounded recent-sample floor, not historical validation of
2010-era spreads - early-fold costs stay an assumption, which is exactly why survival at 2x costs (m-star,
§12B) and shadow bid/ask validation remain gates rather than decorations.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                60 / 123
13. Risk and portfolio construction

AUD/USD, EUR/USD and GBP/USD are largely one correlated USD exposure, not three independent bets.
Results are therefore simulated at portfolio level with explicit rules for simultaneous positions, no
pyramiding unless specified, maximum concurrent trades, net USD delta cap, margin use and capital
allocation (improvement 20). Per-pair backtests summed as if diversified are vetoed.

• One book: volatility-targeted sizing with net-USD and gross heat caps and overlapping-trade accounting.
  When signals align, fund the best expectancy per unit of correlated risk at reduced total size.
• Covariance cap: with weight vector w and rolling covariance Σ, portfolio variance is wᵀΣw; when
  correlations spike toward +1 in USD macro events, sizes scale down by √(σ²_budget / σ²_port). Σ is
  Ledoit–Wolf shrunk for stability (§14).
• Kelly discipline: fractional Kelly f* = c × (W − (1−W)/b), c in [0.1, 0.25], may only reduce size below the
  volatility cap, never raise it, and not at all until calibration is proven out-of-sample. Full Kelly and margin-
  based sizing are vetoed.
• Loss is not capped at −1R: gap-through stops, assumed-spread widening at rollover/news and swap
  can exceed the stop distance; stress tests assume so, and live spread widening beyond the schedule is
  a halt trigger.
• Drawdown breakers: stepwise de-risking before a pre-committed halt (panel proposals ranged 8–15%;
  exact number is an open decision, §21), plus maximum daily loss, spread-spike, feed-staleness and
  clock-drift halts, each with a stated reset authority.
• Abstention as risk control: trade only when lower-confidence, cost-adjusted expected value clears
  breakeven by the preset margin, inside liquid sessions and outside blackout windows.

14. Mathematical foundations

The original plan’s mathematics is retained, mapped to the four pipeline stages where each equation lives,
with advanced methods phase-gated so scope cannot creep.

Stage 1 — Data prep (inputs X)
• Log returns: r_t = ln(P_t / P_{t−1}), preferred for time-additivity and approximate symmetry across pairs.
• Fold-local z-score: z_t = (x_t − μ_train) / σ_train, with μ and σ computed strictly inside each training fold.
• Cyclical time: UTC hour h mapped to sin(2πh/24), cos(2πh/24); supplemented by local-session features
  (§8).

Stage 2 — Labelling (target y)
• True range and ATR: TR_t = max(H_t−L_t, |H_t−C_{t−1}|, |L_t−C_{t−1}|); ATR is the Wilder-smoothed
  average over the proposed 14 decision bars, warm-up excluded, weekend-gap handling stated
  (improvement 8).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                61 / 123
• Barriers: long target = entry + 2.0×ATR, stop = entry − 1.0×ATR, vertical expiration at t + T in trading
  time; shorts mirrored. Label +1/−1/0 by first touch, realised net R stored for every class.
• CUSUM events: S⁺_t = max(0, S⁺_{t−1} + r_t), S⁻_t = min(0, S⁻_{t−1} + r_t); emit when max(S⁺, −S⁻) ≥ h,
  then reset (§7).
• Sample uniqueness: concurrency c_t counts active labels sharing bar t across all pairs; average
  uniqueness ū_i = (1/(t_{i,1}−t_{i,0}+1)) Σ 1/c_t, passed as sample_weight and ablated.

Stage 3 — Model training (objective)
• Log-loss for barrier probabilities: L = −(1/N) Σ [y ln p + (1−y) ln(1−p)] (multiclass form for three
  outcomes), with calibration on the validation slice. Raw accuracy is not an objective.
• Pinball loss (Phase 2 quantiles): L_τ(y, ŷ) = max(τ(y−ŷ), (τ−1)(y−ŷ)) for τ in {0.10, 0.50, 0.90}.

Stage 4 — Evaluation and execution (outside the model)
• Net expectancy: E[R] = W×R_avg_win − (1−W)×R_avg_loss − C_R, C_R being round-trip costs in R-
  multiples. Primary metric (§4).
• Brier score: BS = (1/N) Σ (p_i − o_i)², with reliability/resolution decomposition.
• Profit factor: gross profit / |gross loss| after costs; unstable when the loss count is small.
• Sharpe/Sortino: annualised on the equity curve with stated annualisation, never on pooled event R.
• Fractional Kelly and USD variance cap: as specified in §13.

Advanced foundations (phase-gated, ablation-earned)
From López de Prado, Advances in Financial Machine Learning (2018), Engle/Bollerslev volatility
modelling, Yang–Zhang range estimation, Bailey–López de Prado multiple-testing work, and Ledoit–Wolf
shrinkage. Each enters only when its phase gate passes and it improves out-of-sample performance by
ablation (improvement 49).

• Fractional differentiation: (1−B)^d on log prices, weights w_k = −w_{k−1}(d−k+1)/k truncated at |w_k| <
  1e-4, minimum d in (0,1) (typically 0.3–0.5 for FX) passing an Augmented Dickey-Fuller test inside each
  training fold.
• GARCH(1,1): σ²_t = ω + α r²_{t−1} + β σ²_{t−1}, α+β < 1, long-run variance ω/(1−α−β); lagged point-in-
  time σ_t as feature or barrier scaler alongside ATR.
• Yang–Zhang: σ²_YZ = σ²_o + k σ²_c + (1−k) σ²_rs, k = 0.34/(1.34 + (n+1)/(n−1)). Optional until daily/
  open-gap assumptions are adapted to 24-hour FX bars and it passes an ablation.
• Probabilistic/Deflated Sharpe: PSR adjusts for length, skewness and kurtosis; DSR benchmarks
  against the expected maximum Sharpe after N trials, SR_0 = √Var[SR] × [(1−γ)Φ⁻¹(1−1/N) + γΦ⁻¹(1−1/
  (Ne))], γ ≈ 0.5772. Report MinTRL alongside; DSR/PBO do not fix look-ahead, feed bias or unrealistic
  costs.
• CPCV: combinatorial purged cross-validation for the Sharpe distribution; once, on the frozen
  configuration, as a diagnostic (improvement 13).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            62 / 123
13A. Portfolio risk budget: one USD book, numeric caps

AUD/USD, EUR/USD and GBP/USD share the USD leg; aligned entries are one concentrated bet. Per-pair
limits alone understate correlated loss, so one portfolio budget binds every model. Model 2 and Kronos get
no separate budget; Kronos has no sizing influence.

- Caps: maximum two concurrent positions, one per pair, no pyramiding; maximum aggregate open stop
  risk 1.0% of marked-to-market equity; maximum same-direction USD risk 0.75% gross, no netting (§7A.5
  defines all caps as planned stop loss incl. costs; per trade 0.5%); admission is deterministic in trigger-
  close order, ties AUD/USD, EUR/USD, GBP/USD, blocked signals discarded and logged, never queued
  (§7A.5); maximum trades per pair per week is pre-registered. Report exposure time, turnover,
  concurrency and portfolio drawdown beside per-trade R.
- Sizing formula: account currency, pip-value conversion, contract value, lot step, minimum lot, leverage,
  margin and notional caps are specified in the cost ledger (12A). Lots = equity x risk fraction / ((stop
  distance in pips + spread and slippage buffer in pips) x pip value per lot in account currency), with 0.5%
  risk per trade as the pre-registered starting cap (the confirmed Model 2 f_risk cap), lots rounded down,
  trade skipped if the minimum lot exceeds the budget, notional capped when the ATR stop is unusually
  small, and size recalculated after Model 2 selects its bounded limit/take-profit/stop so the overlay cannot
  silently raise risk. The network may only reduce size or abstain. No averaging down, martingale, or size
  increase after losses. Kelly sizing never raises size: fixed-fractional governs version 1, and any
  fractional-Kelly calculation (section 13, registry entry 39) may only reduce below the cap - the risk panel's
  outright Kelly ban is recorded in Appendix B.
- Breakers and kill switches: marked-to-market equity including open positions; frozen numeric
  behaviour in §7A.5: 2.0% daily loss halts entries for the NY day, 5.0% drawdown halves caps until below
  2.5%, 10.0% drawdown halts entries 20 trading days then resumes halved; NY 17:00 reset, breaker state
  persisted, no automatic reset beyond §7A.5. Kill switches for stale data, spread blowout versus the
  assumed schedule, abnormal slippage, broker disconnect, failed stop confirmation and duplicate orders,
  with broker-side stops remaining in place and a manual kill switch. The same breakers are simulated in
  the backtest, or live drawdown will not match reported drawdown.
- Weekend: 48 hours are trading hours, pausing over weekends and holidays in labels and live trading;
  positions may hold over the weekend with swap/triple swap charged and Sunday-reopen spread
  widened; no new entries in the final four hours before Friday close; gaps through stops fill at the first
  tradable price. Survival is required under a stressed correlated USD gap-fill assumption alongside the 2x
  cost test.
- Joint simulation: one chronological portfolio simulation across all three pairs on purged out-of-fold
  signals - shared capital, margin, overlap, priority and breaker rules, rejected trades counted - replacing
  summed per-pair results. Report per fold and on the sealed holdout: equity curve, maximum drawdown
  and duration, time under water, worst day and week, exposure time, concurrent count, tail loss and loss
  clustering, plus a forced simultaneous-entries stress where USD gaps and all stops slip together.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                             63 / 123
13B. Admission, planned risk, drawdown, gaps (round 2)

Admission is part of the strategy, not simulator order. Confirmed caps stand: maximum 2 concurrent
positions, one per pair, 0.5% planned risk per trade, 1.0% aggregate, 0.75% same-direction USD. At each
decision bar, rank eligible signals by expected net R descending, ties by pair name A to Z, and admit in that
order, sizing each at the smallest of 0.5%, remaining aggregate allowance, and (if USD exposure matches
an open trade) remaining same-direction allowance - so a second same-direction trade risks 0.25% and an
opposite-direction trade 0.5%. Skip if scaled risk would be below 0.25% (half the per-trade cap), if two
positions are open, or if that pair is already open; no new admission for a pair until exit plus one closed 1H
bar. Cap precedence: same-direction first, then aggregate, then per-trade. A later signal never displaces,
resizes or queues behind an open trade; cap-blocked signals are rejected, never queued, resized later or
substituted, and logged with rank, expected net R and blocking cap, separately from abstentions. Identical
sizing, admission, overlap suppression and caps in Model 1, equal-coverage baselines, folds, sealed
holdout, shadow and live; event-level results reported separately from admitted-portfolio results. The 1.0%
aggregate cap is retained as a binding assertion (gross open planned risk never exceeds 1.0%, rechecked
immediately before placement) - panels proposed deleting it as redundant; confirmed numbers were kept
(§2C).

- Planned risk and USD direction, defined once: planned risk is loss to the initial stop before costs and
  gaps, as a percentage of marked-to-market equity at entry, locked until exit; costs are charged separately
  in net R and favourable movement does not release risk. Long any pair is short USD; short any pair is
  long USD. Open planned risk sums gross; opposite-direction trades do not offset. No averaging down,
  stop widening or resizing open trades. Caps are nominal, not maximum loss.
- Drawdown response (one staged rule, simulated identically): marked-to-market equity from its peak
  since the start of the current fold, holdout, shadow or live segment. After 5% peak-to-trough drawdown,
  halve per-trade and same-direction caps for new entries; after 10%, stop new entries pending manual
  review recorded in the ledger. If equity falls 2% from the prior New York 17:00 anchor, no new entries
  until the next anchor. Open trades are never resized by this rule. A logged restart after review sets a new
  peak at restart equity. (Consistent with §7A.5; this wording governs.)
- Gap loss is realised loss: gap-through-stop exits fill at the first tradable price beyond the stop in
  backtest, shadow and live, never the stop price. Report loss in excess of planned risk, in R and percent
  of equity, per fold and holdout. No new entry while aggregate marked-to-market open loss exceeds 1.0%
  of equity. m-star/2x cost survival does not substitute for gap-realised accounting; no separate gap
  reserve is introduced.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            64 / 123
• Entropy regimes: rolling Shannon/Lempel–Ziv entropy H(X) = −Σ p(x) log₂ p(x); high entropy triggers
  abstention. Deferred behind ablation.
• Ledoit–Wolf shrinkage: Σ_shrunk = δF + (1−δ)Σ_sample, feeding the §13 USD variance cap.

15. Kill criteria and open disagreements

Composite kill criteria (pre-register before training)
Stop or demote the system if any of these fire. They are frozen before final evaluation, with data hash,
code/config versions, seeds, primary metric/configuration and holdout period under an access log; negative
results are archived in full (improvement 50).

• Not net-positive after stressed costs (2× assumed spread schedule, delayed entry, gap-through stops) in
  two consecutive purged walk-forward folds, or breakeven cost multiple below 2 on the pooled out-of-
  sample result.
• Median round-trip assumed implementation shortfall above roughly 0.10–0.15×ATR at the 1× schedule,
  or — once shadow trading on a real bid/ask feed begins — observed spreads/slippage/rejects beyond
  the pre-registered tolerance versus the assumed schedule.
• Locked test plus at least 200 prospective shadow signals on a real bid/ask feed (the single-series
  history cannot supply these) without positive net expectancy after observed and stressed costs and
  acceptable calibration. A failed locked test is not retuned; a new hypothesis requires a new pre-registered
  experiment.
• Kronos arm fails the §10 gate (kill Kronos, not necessarily the bot).
• Any unreconciled position, stale/gapped-data trade, or duplicate-order incident in paper trading (kill live
  progression until fixed and re-drilled).
• Baselines cannot beat base-rate, momentum and mean-reversion references net of conservative costs
  — shelve the strategy rather than adding complexity.

Genuine disagreements left open (test, do not argue)
• Pooled model vs pair-specific heads.
• Passive-limit vs marketable-limit entry (shadow-test both; expired signals cancelled, never chased).
• News blackout vs event-catalyst trading (blackout first; event sleeve only with point-in-time consensus/
  vintage data).
• Keep three USD pairs vs expand the universe first (keep three for the core; expansion is a separate
  project).
• Rolling vs expanding walk-forward windows (pre-registered comparison).

16. Engineering blueprint and build order




Forex Swing Forecasting ML Project Plan - Updated - research/education only                           65 / 123
Lean stack, decoupled layers

 Layer                   Technology                                  Responsibility

 Data & features         Polars/Pandas + Parquet                     Columnar ingestion, stationary transforms, versioned
                                                                     artifacts

 Labelling & splits      Custom Python (NumPy/Numba)                 Purged walk-forward, CUSUM, triple barrier, uniqueness

 Baselines &             LightGBM, scikit-learn                      Calibrated probabilities, quantile regression (Phase 2)
 heads

 Econometrics            statsmodels, arch                           ADF for FFD, GARCH(1,1) — phase-gated

 Kronos challenger       PyTorch, shiyu-coder/Kronos                 Offline feature extraction, cached to Parquet

 Costs &                 Custom costs.py; optional qlib              Regime-aware costs, net expectancy, DSR, USD cap
 evaluation              adapter


  data/raw_1m/ data/derived_*/ data/events/ data/labels/ data/features/
  src/data_prep.py    # UTC/DST alignment, gap masks, returns, session, USD proxy
  src/labeling.py     # ATR, triple barrier, CUSUM, uniqueness weights
  src/validation.py   # purged walk-forward, CPCV, PSR/DSR
  src/costs.py        # assumed session spread schedule, slippage, swap (§12)
  src/models/         # baseline_lgbm.py, baseline_logistic.py, kronos_extract.py
  src/evaluate.py     # expectancy, profit factor, calibration, USD cap simulator
  configs/experiment.yaml # pairs, barriers, embargo, assumed spreads, seeds



Guardrails
• Single-command reproducibility: runs driven by configs/experiment.yaml with locked seeds (proposed
  42), pinned versions, logged metrics/artifacts. GPU nondeterminism documented; seed variance
  reported.
• Caching: Kronos and FFD/GARCH outputs cached to Parquet; cache-invalidation rules stated
  (improvement 48).
• Tests before training: zero-leakage, UTC alignment, cost sanity (net PnL strictly below gross), §6
  hygiene gates, label-engine property tests.
• Budgets from a benchmark: ingestion, labelling, training and Kronos extraction benchmarked on a
  fixed slice, then extrapolated; trial caps recorded.
• Live parity: shadow bars built through the backtest code path, clocks synchronised, fills reconciled
  within pre-defined divergence limits before size increases.

Build order (merged)
   1. Audit iyeni's three CSVs first (coverage vs trading calendar, duplicates, invalid OHLC, flat bars,
      tick_count distribution, era density; §6), freeze splits only after it passes, then build the point-in-
      time single-series store, quality gates and session calendar. Files stay local/gitignored; manifest
      with hashes committed.
   2. Assumed-spread replay (latency, gap-through, shortfall, breakeven cost) and the event/label
      engine with ambiguity handling and uniqueness weights.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                               66 / 123
15A. Kill, pause and promotion gates: numeric, pre-registered

Feature milestones are replaced by gates. The primary endpoint freezes before tuning: net expectancy per
executed trade after costs at 2x spread on purged out-of-fold data, reported with expectancy per
opportunity (11A). Accuracy is diagnostic only; secondary metrics cannot rescue a failed primary endpoint.

- Numeric gates before seeing out-of-fold results: minimum executed trades and coverage pooled, per
  pair and per fold; maximum drawdown; calibration error limit; DSR threshold (diagnostic if the trial ledger
  is incomplete, 11A); hyperparameter and experiment budget per fold; and a futility stop after a fixed
  number of folds. Each gate states pass, pause and kill rules, required artifact, owner, timebox and
  definition of done (5A).
- Kill or pause automatically if the lower confidence bound for expectancy at 2x costs is at or below zero,
  Model 1 fails to beat trend-pullback alone after costs, coverage is too low to judge, calibration breaches
  its band, or gains concentrate in one fold, pair, session or handful of trades. A low-coverage fold is
  inconclusive, not retuned (9B).
- Staging: Model 1 passes its gate before Kronos or Model 2 promotion work; challengers evaluate on
  fewer pre-chosen folds; Model 2 promotes only on nested out-of-fold gain net of costs with multi-seed
  stability and Model-1-only and equal-weight ablations (22A). If Gate 3 or 4 fails, diagnose Model 1 -
  complexity is not a rescue (5A). Broker execution (§23) promotes only through its own ladder: practice
  drills after Model 1 and Model 2 activation gates, shadow fill reconciliation against the cost simulator, and
  zero-tolerance vetoes (duplicate order, unprotected trade, unresolved mismatch) that override any
  backtest result; the live host stays blocked in config until Gates 0-6 and shadow bid/ask validation pass.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                             67 / 123
16A. Reproducibility, testing and registries

Honor-system sealing and separate research/live implementations leak during iteration. This page makes
the honest path the only path the code allows.

- One config file is the single source of truth for pairs, ATR, barriers, horizon, spreads, seeds, thresholds
  and the Model 2 grid; parameter tables elsewhere reference it. A lockfile pins Python, LightGBM, the
  neural framework and CUDA where used. An append-only run log (JSONL, CSV or SQLite) records run
  identifier, git commit and dirty flag, config hash, data hashes, fold manifest, seed handling, thread counts,
  LightGBM deterministic settings, operating system, hardware, Kronos weights hash, Model 2 device, fold
  metrics, cost multiplier, calibration method, threshold source and artifact paths. Every table, chart,
  prediction file and report carries run identifier, fold id and config hash; reports regenerate from saved
  predictions with one command; GPU nondeterminism is stated, not papered over - seed 42 alone is not
  reproducibility, and a result without this tuple is not reportable.
- One shared code path generates features, labels, purged out-of-fold predictions and live signals.
  Machine-readable committed fold files give train/purge/embargo/test/holdout dates per pair; every row
  stores fold id, label end, prediction and threshold source; automated pass/fail checks for 2x-cost survival,
  calibration and abstention are emitted by the reporting stage. The sealed holdout lives outside the
  training path behind an explicit unlock flag and frozen config hash, every access logged with date and
  reason; calibration or threshold fitting on holdout rows is refused by code; post-holdout tuning is a new
  model version that burns the holdout.
- Golden fixture and property tests: a small synthetic M1 fixture with hand-checked labels and fills
  covering Wilder ATR seeding/warm-up, signal timing, first touch and same-bar ordering from the M1 path,
  48-trading-hour expiry, weekend/holiday gaps, gap-through-stop and buy-limit fills, session spread,
  slippage and doubled costs, rollover charge, sizing rounding and one position per pair; leakage tests
  prove features use only bars available at decision time, future bars cannot change past features, labels
  or fills, and purge removes overlapping labels. CI runs lint and these tests on the tiny fixture only; one-
  command smoke test and one-command rebuild of features, labels, fold assignments and purged
  predictions with row-count checks at each stage. No feature store, orchestrator, DVC/MLflow server,
  microservices or distributed training before Model 1 is proven; fail-loud abstention on schema drift, stale/
  missing bars and artifact mismatch is the operations rule.
- Decision and assumption registries: accepted decisions, labels, ATR/barrier definitions, spread
  schedule, splits and seed 42 freeze in the versioned config. Decisions reopen only on a shown flaw with
  evidence, in a dated log with impact and rerun requirements; any change after viewing fold results is a
  new experiment rerunning all affected folds. Every assumption (price type, spreads, tick-count limits,
  calendar) lists owner, validation method, expiry/validation date and consequence if wrong. One decision
  log, one risk table, one checklist, one parked backlog; superseded text is deleted, not appended.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                             68 / 123
16B. Build order, scope freeze, shadow, kill rule (round 2)

Build order is strictly sequential. First one vertical slice only: EUR/USD, 1H, one pre-2025 fold, from
data audit through frozen §7A events, triple-barrier labels, point-in-time features, LightGBM, equal-
coverage baseline, assumed costs at 1x and 2x, ledger entry and deterministic report, reproducible by one
command from one versioned config. Then expand the same code to three pairs and all 9 folds. Until Model
1 passes its out-of-sample gate at 2x costs on all 9 folds, write no code for Model 2, its 50 formulas,
Kronos, the 4H challenger, portfolio optimisation or live execution; those sections are design-only backlog.
Each later expansion is a separate ledger entry. If the gate fails, stop and record the fix-or-abandon
decision before adding scope. The Model 2 grid question is thereby non-blocking.

- Scope freeze and kill rule: from Gate 0 until the Model 1 promotion decision, no Model 2, Kronos, 4H
  challenger, new pair, timeframe, feature family, label variant or plan revision may be built, tuned,
  designed or evaluated. Any exception needs a dated ledger entry naming reason, trial cost, days
  required, equal-build-cost scope deleted to pay for it, and gate delayed; without it the work is out of
  scope and its results inadmissible. If Model 1 fails any promotion gate, the project stops: no rescue by
  threshold retuning, rule/fold/cost/pair changes, Model 2, Kronos, or reopening the sealed 2025 holdout.
  Restarting requires a new written hypothesis, new trial budget and fresh untouched evaluation period,
  recorded before any new result is seen. Model 2 and Kronos are automatically cancelled if Model 1 does
  not pass. From the first fold result, nothing is added unless one item of equal build cost is deleted and
  logged (replace-not-add). Every open decision carries owner, date and pre-agreed default; if the date
  passes, the default applies automatically. The decision record is one page maximum: gate verdicts,
  scope changes, kill/restart only.
- Reproducibility freeze: pin Python/library versions in a lockfile, train single-threaded with seed 42 -
  seed alone is not reproducibility. Every run auto-writes a manifest, never hand-edited: config hash, code
  commit, data file hashes, row counts, first/last timestamps, package versions, LightGBM thread count,
  seed, spread-calibration snapshot date. Present-day CSVs are mutable, so each fold uses a hashed
  data snapshot named in its ledger entry; rerun from clean checkout plus snapshot must reproduce audit
  manifest, event table, labels, ledger entry and baseline metrics byte-identically except timestamps.
- Gate discipline: each gate names one input artefact, one output artefact, one numeric pass threshold
  and one stop action; no gate may require a later gate’s artefact. Each gate ends with a tagged commit
  and one documented command reproducing its report. Gate 0 blocks tuning and fold access, not
  synthetic-data build/tests, so the existing scaffold and label engine may proceed. All results before the
  audit manifest and spread calibration are frozen are labelled exploratory and cannot support a gate pass.
- Shadow bid/ask: start passive OANDA bid/ask logging on day one, in parallel with the audit - it is
  calendar-bound and cannot be compressed later; the read-only logger is the sole exception to the scope
  freeze. Shadow is a deployment veto only: it cannot change thresholds, features, labels or any
  parameter, especially after the 2025 holdout opens. It passes only after at least 60 trading days and at
  least 30 shadow signals, realised spread cost no worse than the assumed schedule at the same session
  times, and executable net R positive across rollover, Friday close, Sunday reopen and high-impact
  release windows separately, including financing - not only calm hours. If measured median total cost per
  pair/session exceeds assumed, stop before capital. Any recalibration using measured costs is a new trial
  requiring a fresh forward shadow period; the opened 2025 holdout must not be reused. If the 60-day/30-
  signal minima are not accepted, shadow is observation only, not a gate (§21B).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                          69 / 123
16C. EUR/USD vertical slice: governing logic (reference
implementation)

Decision. The first build step (§16B: one EUR/USD 1H vertical slice before any expansion) follows the
exact pipeline below. A reference implementation exists ( slice.py , standard library only - no pandas, no
network, no credentials; 19/19 offline synthetic tests passing); it has not yet been run on iyeni's real CSV.
Its output is plumbing and baseline evidence only: it cannot pass a gate, and its in-sample numbers are
never quoted as edge.

Pipeline, in order
- Load: local EUR_USD_M1_2010_to_present.csv (mid, price: "M" ; volume = tick count), sorted, exact
  duplicate timestamps dropped keeping the first. Missing minute = no bar, never forward-filled. The CSV
  stays local and gitignored; only the small report.json travels.
- Resample: M1 to 1H/4H/daily on the NY 17:00 anchor (DST-aware). A 1H bar is eligible at >=80%
  minute coverage plus a bar in the final 5 minutes; ineligible bars are counted and excluded, not
  repaired. Indicators run over eligible bars in sequence.
- Indicators: EMA50/EMA200 (SMA-seeded, warmup = unavailable, not zero), Wilder ATR(14) and
  RSI(14), on completed eligible bars only - nothing at decision time uses a bar that has not closed.
- Trend: last completed 4H and daily bars; close vs EMA50 and 6-bar EMA50 slope must agree within
  each timeframe, and both timeframes must agree with each other (§7A.1).
- Events: the frozen §7A trend-pullback state machine exactly as specified - pullback to within 0.25xATR
  of 1H EMA200, RSI dip below 45 long (mirrored 55 short), trigger through the prior bar's high/low within 6
  bars, invalidation/expiry per §7A.2, 4-bar cooldown after each event. The slice implements the frozen
  rule; it does not tune it.

Outcome-blind counts come before labels
Event counts and attrition by gate (trend, pullback, RSI, trigger, cooldown) are computed and reported
before any label exists. This is the Gate 0B input (§7B): if events are too few or too clustered, the plan
says stop or pool - never loosen the frozen rule to manufacture supply. The report's data block (M1 bars;
resampled/eligible/ineligible 1H bars) is the Gate 0 view of the same run.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                           70 / 123
16C (continued). Labels, baseline ladder, report, caveats

Triple-barrier labels (research labels, §7A.4)
- Entry at the next present M1 open after the trigger hour; barriers +2xATR target / -1xATR stop, 48
  trading-hour timeout counted in eligible 1H bars, so weekends pause the clock.
- Assumed half-spread charged against the trader on entry and on exit (default EUR/USD 0.8 pips,
  updated once §12C calibration lands); 2x costs subtract one extra full spread. One cost identity,
  charged once (§12B).
- Ambiguous same-minute double touch scores -1R (stop-first); a gap through a barrier fills at the first
  tradable price beyond it, never the barrier price. Events the data runs out on are censored and counted
  separately, never silently dropped or scored as timeouts.

Baseline ladder on identical events
Rule-alone at 1x and 2x assumed costs, always-long and always-short on the same events, and no-trade -
the §9B equal-coverage discipline in miniature. The rule only matters if it beats these out-of-fold; in this
slice the ladder proves the plumbing computes honest comparisons, nothing more.

Report artefact

 Block                              Contents                                           Feeds

  data                              M1 bars; resampled / eligible / ineligible 1H      Gate 0 view

  outcome_blind                     Event counts, attrition by gate, pre-label         Gate 0B (§7B)

  labels                            Labelled vs censored counts                        Label freeze

  baselines                         Rule vs always-long/short/no-trade at 1x/2x        §9B ladder


One command, one versioned config, deterministic report.json (§16B reproducibility freeze applies:
config/data hashes and versions recorded with the run). Fold structure, the 9-fold calendar and Gate 0B
minima sit on top of these counts - the slice supplies the counts, the gates judge them. Expansion order is
unchanged: EUR/USD slice first, then the same code to three pairs and all folds; no Model 2, Kronos, 4H or
broker build before Model 1's out-of-sample gate (§16B scope freeze). Research labels only - not
executable outcomes, not investment advice.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            71 / 123
   3. Baseline ladder — no-trade, no-change, momentum, mean-reversion, logistic — on identical
      events, folds and costs; hurdle locked.
   4. LightGBM meta-label champion with calibration and abstention gate; portfolio risk layer and PSR/
      DSR reporting.
   5. Paper-trading control system on a real bid/ask feed: reconciliation of observed vs assumed
      spreads/fills, circuit breakers, kill switch, fault-injection drills. No capital before this validates §12.
   6. Kronos challenger ablation under the §10 gate; macro-gate ablation; only then new sleeves or
      universe expansion.
The original four-week roadmap (MVP pipeline; baselines and hurdle lock; advanced-math upgrades;
Kronos test) remains a reasonable pacing guide inside this order, provided Week 3 additions each earn
their place by ablation and Week 4 is understood as a challenger test, not a coronation.

17-18. Panel debates and fifty improvements: consolidated (round 3)

The original §17 ten-panel debate summaries and §18 fifty numbered improvements (7 pages) are deleted
in round 3 as superseded history. Their governing content was absorbed into the operative sections
(§§5-16C), the Model 2 chapter (§22), the broker chapter (§23) and the revision logs (Appendices B-D);
where an older cross-reference cites an improvement number, it is a historical pointer, not a live
requirement, and §2D governs any conflict. The full deleted text remains in the pre-round-3 source and git
history.

- What survives as live requirements: selective abstention with one pooled decision rule, identical-event
  baseline ladder, assumed-spread costs stressed to the 2x endpoint, purged walk-forward folds with a
  sealed 2025 holdout, numeric portfolio caps with deterministic admission, practice-only broker execution
  behind gates and shadow validation, and Kronos/Model 2/4H as dormant branches that must earn
  activation after Gate 6.
- What does not survive: CPCV/PBO as requirements, per-pair models or thresholds, coverage gates,
  duplicate cost deductions and sensitivity tables, m-star, and any parallel build track outside the EUR/USD
  slice then pooled Model 1.
This consolidation is the round-3 bloat cut: the plan's active path is now the slice, pooled Model 1, gates, shadow, and
only then dormant-branch activation.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                      72 / 123
19. Research addendum and sources

External sources checked 18 December 2026. Where a source is a vendor/commercial audit or a single
study, its numbers are context to verify on this project’s own data, not settled facts.

Kronos specifics
• Two-stage tokenizer + decoder Transformer; pre-trained on 12B+ K-lines from 45+ exchanges. "+93%" is
  relative RankIC improvement, not directional accuracy.
• Checkpoints: mini 4.1M/2,048 context, small 24.7M/512, base 102.3M/512; large weights not public. Pin
  tokenizer and checkpoint together.
• Required inputs are OHLC plus timestamps; volume/amount optional — omit for spot FX by default.
  Sampling parameters (T, top_p, sample_count) belong in the trial registry.
• Upstream fine-tuning/backtest code is a demonstration excluding portfolio optimisation, costs, slippage
  and market impact; do not inherit its numbers.

Labelling, uniqueness and validation
• Overlapping labels share future returns; in one multi-market replication mean average uniqueness for FX
  was about 0.41 (effective N ≈ 41% of raw labels) — a planning prior only; compute the project’s own
  number.
• Uniqueness corrections shrank the in-sample/out-of-sample gap and stabilised importances but did not
  improve out-of-sample discrimination; ablate weighting/sequential bootstrap and judge on calibration and
  expectancy too.
• DSR needs observed Sharpe, track-record length, skewness, kurtosis, effective independent trials and
  variance of trial Sharpes, and yields MinTRL; cluster correlated trial series for effective trials. DSR/PBO
  do not fix look-ahead, feed bias or unrealistic costs.

Intraday FX predictability and costs
• A 2026 intraday direction study (40 assets, 10 FX pairs, 1-minute, walk-forward) reframed the target as
  "will the move exceed transaction cost?", optimised precision over recall, and still found only a limited
  subset profitable after costs; FX was harder than stocks. Transferable: an auxiliary cost-exceedance
  label or precision-at-coverage metric, and flagging any optimum at the edge of the searched grid as
  boundary-limited.
• Classic intraday FX research agrees: technical-rule predictability at zero cost can vanish at realistic
  costs. Breakeven transaction cost per trade is a headline number.
• Scheduled macro announcements drive intraday FX volatility/volume and explain much apparent time-of-
  day seasonality; surprise adjustment is largely complete within minutes while volatility stays elevated.
  Hence the §8 calendar layer and announcement cohort.

Data-source notes for iyeni's files and validation samples
• Training data is iyeni's local single-series CSVs (§6); no external download is on the critical path. OANDA
  price "BA" candles from the same v20 API are the first-choice bid/ask validation sample for checking the
  assumed spread schedule; Dukascopy/HistData are demoted to optional cross-checks. If used:
  Dukascopy can intermittently return an empty result for a valid window and its terms restrict automated
  bulk copying/database building, so keep any extract small, retry empty windows, and reconcile against
  the expected-minute calendar.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                           73 / 123
• Weekend gaps are material: one audit of about 1.9M EUR/USD 1-minute bars (2021–2026) reported
  median weekend gap 5.4 pips, about 31% of weekends over 10 pips, 99th percentile above 127 pips.
  Measure the same distribution in iyeni's files back to 2010 during the audit; use in gap-through stress
  tests.
• The source volume column is tick count, not traded size; schema name is tick_count and it is an activity
  feature only.

Uncertainty and foundation-model auditing
• Standard conformal prediction assumes exchangeability, which autocorrelated regime-shifting FX
  violates; use weighted/adaptive variants, monitor rolling conditional coverage, and describe intervals as
  empirically calibrated.
• Pretraining contamination is an active research problem with incomplete corpus documentation; a small
  membership gap on one verifiable benchmark does not clear Kronos on FX. Keep improvement 29 and
  rely on ablation, not zero-shot claims.

Sources
• Kronos documentation and model zoo: https://pypi.org/project/kronos-model-arch/
• Sample uniqueness replication: https://daru.finance/research-review/lopez-de-prado/sample-uniqueness-
  and-bootstrapping
• Intraday ML transaction-cost study summary: https://scienmag.com/machine-learning-meets-reality-why-
  most-intraday-trading-strategies-die-at-the-brokers-fee/
• Dempster et al., intraday FX at realistic costs: https://www.jbs.cam.ac.uk/wp-content/uploads/2020/08/
  wp0030-1.pdf
• Dukascopy failure mode and weekend-gap audit: https://fxabsolute.com/best-free-forex-data-sources
• Federal Reserve IFDP, macro releases and FX: https://www.federalreserve.gov/pubs/ifdp/2004/823/
  ifdp823.htm
• Deflated Sharpe summary: https://www.convexpi.ai/papers/348d22a1-2e7c-4673-a5e3-bc290044c49b
• Weighted conformal time-series prediction: https://arxiv.org/html/2405.16828v3/
• Pretraining contamination audit: https://arxiv.org/abs/2611.35071
• Kronos EUR/USD H1 evidence (§10): https://www.mql5.com/en/articles/24221

20. Small details and proposed defaults

These are the details that otherwise get decided silently by whoever writes the first script. Every value
below is a proposed default awaiting explicit confirmation, frozen for the first experiment so results are
interpretable. Changing any of them after seeing test results counts as a trial and enters the registry.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                         74 / 123
 Setting                 Proposed default                                     Note

 Primary decision        1H                                                   One challenger only (15m or 4H), pre-registered
 timeframe

 Bar anchor              New York 17:00 rollover day                          Do not mix anchors

 ATR                     ATR(14), Wilder, decision timeframe                  Warm-up excluded from events

 Training data           iyeni's 3 local M1 CSVs, 2010–present,               Local + gitignored; hashed manifest in repo;
                         single OHLC                                          audit before splits freeze

 Price type              Confirmed mid (OANDA price "M")                      Resolved 2026-12-24 (item 18); calibrate
                                                                              spreads via OANDA price "BA" (item 19)

 Calibrated spread       EUR 1.4 / GBP 1.8 / AUD 1.3 pips liquid,             Shadow trading must still validate fills;
                         raise-only frozen 2026-12-24 (§0D, §12)              acceptance at 2×, breakeven multiple reported

 Derived-bar             1H bar event-eligible at coverage ≥ 0.8, fresh       Missing minute = no bar; never forward-fill prices
 coverage gate           final 5 min

 Barriers                +2.0×ATR / −1.0×ATR                                  Anchored to assumed-spread-adjusted entry

 Vertical barrier        48 trading hours                                     Report timeout rate; revisit via sensitivity surface
                                                                              only

 CUSUM threshold         h = 1.0× trailing daily σ equivalent                 On decision-timeframe log returns; tuning
                                                                              counts as trial

 Event cooldown          Minimum 4 decision bars per pair                     Prevents near-duplicate clusters

 Entry latency           First present 1-minute open within 5 min,            0/1/5-minute scenarios are sensitivities;
                         chase ≤ 0.25xATR (§7A.4)                             otherwise expires unentered

 Primary metric          Net expectancy in R after conservative costs         Secondary: calibration, coverage, drawdown,
                                                                              DSR

 Minimum evidence        Pre-set minimum effective trades per fold/           Below it: "inconclusive", not zero
                         holdout

 Random seed             42 everywhere, logged per run                        GPU nondeterminism documented

 Risk per trade          Fixed fractional % of equity + net USD cap           No Kelly until calibration proven out-of-sample
 (simulation)

 Weekend holding         Explicit yes/no per configuration                    If yes: gap and swap stress mandatory


Definitions and conventions still to write down
• Primary signal / event side: RESOLVED — frozen trend-pullback pseudocode, §7A.1-7A.8 (amended
  and re-frozen 2026-12-24); alternatives are counted-trial variants.
• Label encoding: +1 target, −1 stop, 0 timeout, plus realised net R for every class.
• R definition: 1R = initial stop distance in account currency at entry including assumed spread charged;
  state pip value, contract size, account currency and conversion source/time.
• Order types assumed: market/marketable-limit entry after latency, stop-market exit, limit target exit,
  market timeout exit; no price improvement or partial-fill assumption without broker evidence.
• Commission and financing: per-lot commission, minimum ticket, swap long/short, triple-swap day,
  margin/leverage limits for the venue and jurisdiction.
• BER and BP: undefined; excluded until formulas exist (§2).
• USD proxy weights: exact formula published; equal-weighted sign-adjusted log returns proposed, DXY-
  style weights a trial-counted variant.
Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                 75 / 123
• Session boundaries and calendar source: local open/close, holiday source, half-day treatment.
• Economic calendar source: provider, timezone, revision policy; scheduled time known in advance,
  surprise only after release, revisions never backfilled.

Hygiene, evaluation and operations details
• Feature lag table, missing-feature policy, fold-local clipping, no SMOTE by default (§8).
• Kronos future timestamps generated on the trading calendar, not naive increments; batching padding/
  truncation explicit and flagged; library versions and hardware pinned.
• Statistical power check before training: effective trades needed to distinguish minimum worthwhile
  expectancy from zero at observed R variance.
• Error analysis on the final configuration: worst losses by session, announcement window, assumed-
  spread state and regime; losses concentrated in rollover/news/weekend gaps are execution-model
  failures.
• Assumptions register and decision log: every assumption with an owner and the evidence that would
  change it; every decision with date, alternatives rejected and reason.
• Secrets in a secrets manager or environment variables, never in repo or documents; paper/demo keys
  separate from live keys, trade-only and least-privilege.
• Kill switches with numbers: daily loss, drawdown, spread spike, feed staleness, clock drift — each with
  threshold and reset authority.
• Retraining on a fixed pre-decided cadence; emergency refits after drawdowns prohibited unless the drift
  trigger (improvement 47) fires. Minimum shadow duration and trade count before any live discussion.

21. Open-decisions checklist

Items 6-15 and 19 below are not decided by this document: each needs an explicit choice recorded in the
decision log before the stage that depends on it, and proposed defaults in §20 are starting points, not
answers. Item 1 (training data) and item 17 (Model 2 defaults) were resolved on 2026-12-22, items 2-5 and
16 were resolved for version 1 by the decisions accepted that day (§2A, §21A), item 4 (primary side rule)
was frozen as exact pseudocode in §7A on 2026-12-24 and amended/re-frozen the same day with the 15
fixes (§2B, §7A.1-7A.8), item 18 (source/price type) was resolved 2026-12-24: OANDA v20 practice API,
price "M", confirmed mid; and item 19 (spread calibration) was done 2026-12-24, with Gate 0 PASS WITH
FLAGS and trend-pullback v2 frozen the same day (§0D).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                       76 / 123
 #              Decision                                                                 Needed before

 1              Training data CONFIRMED 2026-12-22: iyeni's three local M1 CSVs          Resolved — audit files, then
 (resolved)     (AUD/EUR/GBP, 2010 to present, single OHLC series, tick-count            freeze splits (§6, §11)
                volume, no bid/ask), used for BOTH models; files local and
                gitignored, hashed manifest in repo; assumed-spread costs per §12

 2              Decision timeframe: confirm 1H, and name the single challenger           Feature/label build
                (15m or 4H) if any

 3              ATR period/estimator and vertical barrier: confirm ATR(14) Wilder        Labelling
                and 48 trading hours

 4              Primary side rule AMENDED AND RE-FROZEN 2026-12-24: exact                Resolved — implement exactly
 (resolved)     trend-pullback contract in §7A.1-7A.8 after the 50-agent review (15      as §7A.1-7A.8; golden vectors +
                fixes, §2B/§7A.8); side s from 4H/daily trend agreement, short           blind event-supply report before
                mirrored (RSI 55); unspecified case = no trade; changing any             fold 1
                parameter after seeing fold results counts as a trial

 5              BER and BP: supply formal definitions, or confirm permanent              Feature freeze
                exclusion

 6              USD proxy formula and weights; session boundaries and holiday            Feature freeze
                calendar source

 7              Economic calendar provider and point-in-time/revision policy             Calendar features

 8              Kronos route: embeddings, sampled-forecast features, or both;            Challenger spike
                checkpoint/tokenizer pinned

 9              Confirm the three-point Kronos gate (§10) as the promotion rule          Challenger evaluation

 10 (done)      Exact split boundaries from the audit of iyeni's files; holdout freeze   DONE 2026-12-24 (§0D): Gate 0
                and access log                                                           PASS WITH FLAGS, splits
                                                                                         frozen (9 folds + sealed 2025
                                                                                         holdout); access log still to
                                                                                         maintain




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                         77 / 123
 #              Decision                                                                      Needed before

 11             Minimum effective trades per fold/holdout and minimum worthwhile              Power check
                expectancy

 12             Broker/venue, account currency, commission, swap, leverage and                Cost model, paper trading
                jurisdiction constraints

 13             Weekend holding yes/no; drawdown halt and other kill-switch                   Risk layer
                numbers

 14             Entry mechanics default: marketable-limit cap/expiry; passive-limit           Replay/paper trading
                shadow test design

 15             Shadow duration, minimum shadow signals, and fill-divergence                  Paper trading
                limits before live discussion

 16             Confirm proposed defaults as a set (seed 42, cooldown, latency,               First experiment
                CUSUM h) or amend in registry

 18             Data source and price type CONFIRMED 2026-12-24 from iyeni's                  Resolved — half-spread
 (resolved)     demo.ipynb: OANDA v20 practice API via oandapyV20                             reconstruction stands; calibrate
                InstrumentsCandles, granularity M1, price "M", mid OHLC; volume               spread magnitude via price
                = OANDA tick count; timestamps UTC bar-open                                   "BA" (item 19)

 19 (done)      Calibrate assumed spread schedule (§12) against observed                      DONE 2026-12-24 (§0D):
                spreads                                                                       2,146,254 BA candles, raise-only
                                                                                              schedule frozen (EUR 1.4 / GBP
                                                                                              1.8 / AUD 1.3 pips liquid); broker
                                                                                              shadow validation before capital
                                                                                              remains

 17             Model 2 (§22): CONFIRMED 2026-12-22 (delegated choice) —                      Resolved — Model 2 registry
 (resolved)     grid a {0, 0.1, 0.25, 0.5, 0.75, 1.0}, b {1, 1.5, 2, 2.5, 3}, c {0.5, 0.75,   freeze uses these values
                1, 1.25}, b/c >= 1.33 plus abstain, baseline (0, 2, 1) included;
                pooled sigma / U clip 0.7-1.4 x ATR(14); 4h limit expiry, 48h
                timeout from signal; fill-probability hurdle 0.15; f_risk cap 0.005;
                Stage A/B/C training as specified (§22.9)


     The file audit has passed with flags, splits are frozen and spreads are calibrated (§0D); the honest
     status is still a research specification with no earned performance claim — evidence so far covers
     data, costs and event supply only. That is the correct starting point — the plan is designed so that the
     first real numbers, whatever they say, can be believed.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                 78 / 123
21A. Evidence gate checklist: blocking versus parked

This page replaces prose checklists as the enforceable list. Each blocking item is yes or no with a linked
artifact; no artifact, no pass; unchecked blocking items bar capital. Section 21 remains the open-decisions
record, updated as follows: items 2-5 and 16 are resolved for version 1 by the decisions accepted 22
December 2026 (2A) — item 4 frozen in §7A on 2026-12-24 and amended/re-frozen with 15 fixes (§2B) —
item 1 and item 17 were already confirmed, item 18 was resolved 2026-12-24 (OANDA price "M",
confirmed mid), and the remaining items (6-15, 19) still need explicit choices before the stage that depends
on them.

 Blocking item                                                                          Artifact

 Amended trend-pullback contract implemented exactly as §7A.1-7A.8 (re-frozen           Config hash + golden-vector
 2026-12-24); two implementations identical on golden vectors                           report (7A.7, 16A)

 Outcome-blind event-count/attrition report meets minimum effective events per fold —   Blind report, no returns
 diagnostic done on v1/v2 (§0D); Gate 0B PASS — 593 clusters (§0E)                      viewed (7A.6)

 Audit manifest signed; splits frozen from it — DONE 2026-12-24, PASS WITH FLAGS        Manifest + fold manifest (6A,
 (§0D)                                                                                  11A)

 Leakage tests: features use only closed bars; future bars change nothing past          CI test report (16A)

 Purge/embargo proof covering 48h horizon + longest lookback                            Fold assertions (11A)

 Label edge cases: timeouts, barrier ties, gap-throughs                                 Golden fixture (16A)

 Golden-candle resampling tests (DST, Sunday, Friday, gaps)                             CI test report (6A)

 Cost ledger versioned and hashed into runs                                             Ledger + run log (12A, 16A)

 Calibration, coverage and risk-coverage report                                         Fold report (9B)

 2x-cost survival table with breakeven multiple                                         Cost-stress table (12A)

 Seed, config hash, data hash logged per run                                            Run log (16A)

 Holdout access log showing untouched status                                            Access log (11A)

 Deterministic rerun from clean checkout regenerates results                            Rebuild log (16A)


- Parked, not version 1: dashboard, live broker integration, broad feature expansion, formula exposition
  beyond the registry, weekly checklists and generic risk-register expansion. Parked items live in one
  backlog and enter only through a gate (5A).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                        79 / 123
21B. Round-2 checklist: blocking, parked, decisions for iyeni

Round 2 supersedes checklist items 15 and 19 timing: shadow minima are now 60 trading days / 30 signals
with stressed-window pass (§16B), and spread calibration is the bounded pre-2025 raise-only sample
before label freeze plus forward shadow (§6B), not a shadow-only step before capital. Items 2, 3, 5, 16
remain resolved as recorded in §21/§21A; item 17 (Model 2 confirmed defaults) stands but is parked
(§22B).

 Blocking item (yes/no, artifact or no pass)                                               Artifact

 Gate 0 canonical tables + audit verdict PASS/PASS_WITH_FLAGS; splits frozen (§6B,         Dataset version + Gate 0
 §24.1) — DONE 2026-12-24: PASS WITH FLAGS, AUD flat 5.6% (§0D)                            table in ledger

 Bounded 2019-2024 BA calibration published per §12C logic, schedule frozen raise-only     Dates, counts,
 (§6B) — DONE 2026-12-24, 2,146,254 candles (§0D)                                          percentiles, hash

 Gate 0B blind cluster count >= 360 pooled or STOP (§7B, §24.2) — DONE — Gate 0B           Blind counts, no returns
 PASS, 593 clusters vs 360 floor (§0E)                                                     viewed

 Vertical slice EUR/USD 1H one fold, one command, per §16C logic (§16B)                    Tagged commit +
                                                                                           deterministic report

 Three-outcome Model 1, one threshold, uncensored reporting (§9C)                          Fold report with capacity
                                                                                           rejections

 Primary endpoint + m-star >= 2, fragile cells reported (§11B, §12B)                       Scorecard + cost frontier

 Admission/caps/drawdown/gap rules identical everywhere (§13B)                             Cap-rejection log

 RUN_LEDGER.csv (schema §24.3) + one-page scorecard sole authority (§11B)                  Ledger + scorecard

 2025 sealed, 2026 excluded, access logged (§6B)                                           Seal record

 Passive BA logger running from day one (§16B)                                             Logger output


Decisions for iyeni (tensions, §2C) — resolved in §0B, CONFIRMED 2026-12-24
(delegated)
- 4H challenger: keep dormant (panels: delete; confirmed decision: keep; §0B delegated confirmation).
  Zero build until after Gate 6; deleting stays free, activating is a counted trial.
- Model 2 geometry: confirmed §22 grid parked; overlay v1 = frozen -1/+2 ATR geometry only (§0B
  delegated confirmation). The proposed tighter grid (0.8-1.2 ATR, reward/risk >=1.8) is not adopted;
  activating any grid is a new strategy/trial family, needed before Model 2 training, not Model 1.
- News blackout -30/+15 kept (not panels' -30/+30); shadow minima 60 trading days / 30 signals as a
  gate; predeclared blanks filled (§0B delegated confirmation): trial budget 20, minimum taken ≥200
  pooled, Gate 6 decision within 10 trading days (silence = kill), iyeni seal holder; three-outcome Model 1;
  caps inside the endpoint.
Scope enforced mechanically per §24.4 (violation = counted trial). Parked until Model 1 promotion: 4H, Kronos, Model
2 build/tuning, broker-layer build and practice order drills (§23; design only, passive bid/ask logger excepted), live
execution, dashboard. Broker checklist items and the practice verify list are in §23.9. Parked detail (§10, §22) is
interface/appendix material with no gate criteria in force until activation as a counted trial.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                       80 / 123
22. Model 2: neural volatility weighting and bounded order
placement

This chapter adds a second model, Model 2, whose job is execution geometry, not direction. Model 1 (the
calibrated LightGBM meta-labelling system in §9) still decides whether a trend-pullback candidate exists,
which side it is on, and whether its calibrated probability clears the frozen threshold. Model 2 is a small
neural network that reads recent candle data, Model 1's prediction, and all 50 volatility methods
catalogued for this project, assigns learned weights across those 50 entries, converts the weighted volatility
into one bounded trading unit, and then chooses — from a small, pre-registered grid — a passive buy-limit
(or sell-limit) entry offset, a take-profit distance and a stop distance, or abstains. It is trained on the same
historical data as Model 1 — iyeni's three local 1-minute single-series CSVs from 2010 (§6), with no bid/ask
columns — but as a separate model with its own training protocol, its own validation, and its own kill
criteria. Nothing in this chapter changes Model 1's labels, side rule, or frozen +2.0×ATR / −1.0×ATR
baseline geometry, which remains the control Model 2 must beat.

22.1 Honest verdict: a constrained overlay, not a profit maximiser

   Vetoed: a network trained end-to-end to maximise realised backtest profit, with free weights over 50
   near-duplicate volatility formulas and in-sample Model 1 predictions as inputs. Fills and first barrier
   touches are non-differentiable and path-dependent, the 50 formulas are highly collinear, and the same
   history would be used to choose the weights and to judge them. That combination is expected to
   memorise fill paths and historical noise, and a profitable in-sample result from it would be evidence of
   overfitting, not of edge. Also vetoed: live capital until the simulator gates in §22.12 pass in nested
   purged walk-forward evaluation and on an untouched holdout, and shadow trading on a real bid/ask
   feed validates the assumed spread schedule and fill behaviour (§12) — the training data contains no
   observed spread or fill, so historical gates alone can never clear live use.

Approved instead: a constrained residual execution overlay. Model 2 may only (i) abstain, or (ii) adjust
entry offset, take-profit and stop within hard bounds around the Model 1 baseline. It may not flip Model 1's
side, trade outside Model 1 candidate events, increase the risk budget, learn position size upward, or emit
raw prices. "Most profit" is therefore pursued in the only defensible form available: maximise predicted
expected net R — after spread, commission, slippage and swap — over a bounded candidate grid, where
every candidate's training label is computed by a hard, non-differentiable 1-minute single-series simulator
with assumed-spread fills (§22.8), and where a lower-confidence-bound selection rule (§22.7) penalises
candidates whose predicted edge is mostly ensemble disagreement. A differentiable soft-fill profit objective
is permitted only as a later, bounded fine-tuning challenger (§22.9, stage C); soft profit is never evidence,
and checkpoint selection is always by the hard simulator.

• Independence, defined. Model 2 is independent of Model 1 in parameters, training loop, checkpoint
  selection and promotion decision. It is not independent of Model 1's information: side and calibrated
  probability are inputs, supplied strictly as purged out-of-fold predictions during training (§22.10).
  Changing entry/barrier geometry invalidates Model 1's probability as a probability for the new trade, so p
  enters Model 2 as a feature, and Model 2's own gate is recalibrated on validation data.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                              81 / 123
• Shadow first, on a real bid/ask feed. Even a clean walk-forward pass earns only shadow trading —
  where observed spreads and fills are finally compared with the assumed schedule — then small-size live
  testing with pre-set drawdown and fill-quality stops (§22.12). This chapter is a research specification; it
  promises no profit and reports no result, because none has been earned yet.

22.2 Decision contract: when Model 2 is allowed to act

   Model 2 defaults — confirmed 2026-12-22 (delegated choice). iyeni delegated this choice to Muse
   ("you pick"), and Muse confirms the defaults as decided: order grid a in {0, 0.1, 0.25, 0.5, 0.75, 1.0}, b
   in {1, 1.5, 2, 2.5, 3}, c in {0.5, 0.75, 1, 1.25}, keeping only b/c >= 1.33, plus abstain, with baseline (0, 2,
   1) included; pooled sigma clip 0.7-1.4 x ATR(14); limit expiry 4 hours, position timeout 48 hours from
   signal; fill-probability hurdle 0.15; f_risk cap 0.005; Stage A/B/C training as specified in §22.9. These
   values are no longer proposed defaults. Changing any of them after seeing test results counts as a trial
   and enters the registry.


 Item                Specification (defaults confirmed 2026-12-22, delegated choice)

 Pairs /             AUD/USD, EUR/USD, GBP/USD. One decision per Model 1 candidate, at the close of a closed 1H
 decision time       bar t, only when Model 1 side s ∈ {−1,+1} and calibrated probability p is at or above its frozen
                     threshold. Train on exactly that deployment-eligible population — not on all bars.

 Action space        Abstain, or one grid action (a, b, c): entry offset a, take-profit multiple b, stop multiple c, all in units of
                     the weighted volatility unit U (§22.6–§22.7). Expiry fixed at 4 hours in version 1 (confirmed
                     2026-12-22); position timeout 48 hours after signal time t (confirmed 2026-12-22), matching the
                     Model 1 barrier horizon.

 Concurrency         One pending or open position per pair; 4-bar cooldown after exit or expiry; portfolio caps on
                     concurrent risk and net USD exposure across the three pairs (§13) bind before any order is placed.

 Risk                Fixed-risk sizing only (§22.7). Risk budget is portfolio policy set outside the network; the network has
                     no size output and no leverage output.


Training on all bars, or on candidates Model 1 would have rejected, is a specification error: it teaches
Model 2 a population it will never see and lets it implicitly re-learn side selection, which is Model 1's job and
a leakage-adjacent source of apparent edge.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                   82 / 123
22.3 All 50 volatility methods: one registry, four roles
All 50 methods from the project volatility catalogue enter Model 2 through a single versioned registry. Each
entry must have, before any training: an exact causal formula, input bars (single-series OHLC resampled
from iyeni's 1-minute files under the §6 sparse-minute rules; confirmed OANDA mid), lookback and warmup
length, availability lag, horizon, and a deterministic conversion to a 1H-equivalent price distance sigma_i
comparable with ATR(14). Return-based sigmas are converted as price × sigma; multi-hour variance
forecasts are reduced to a 1H equivalent before pooling, never pooled raw against 1H estimators. One
train-fold-only median-ratio calibration per entry (median of ATR(14) / converted sigma_i on the training
fold) puts entries on a common scale; it is deterministic preprocessing refit inside every fold, logged in the
registry, and the network cannot learn or adjust it. An entry that cannot be made causal and unit-consistent
is masked out for that event (§22.6), not repaired with future data.

One category correction is essential. Not all 50 entries are volatility estimators: some are feature
constructions, some are sizing or calibration rules, and five are validation protocols. Forcing a QLIKE horse
race or a Kelly fraction into a price distance would be a category error, so every entry receives a learned
weight in the 50-dimensional weight vector, but only entries that yield a genuine sigma_i contribute to the
pooled volatility unit. The rest are used in their correct roles — as auxiliary input features, as constraints, or
as acceptance gates — and their family weights are still reported. All 50 are used; not all 50 are pooled.

 Role                           Meaning                                                  Entries

 S — sigma pool                 Causal sigma_i in 1H price units; enters geometric       1–29, 36, 38, 40, 41–45 (37
                                pooling (§22.6)                                          entries)

 A — auxiliary feature          Enters the network as context features; masked out of    31–35
                                pooling

 C — constraint /               Caps, calibrates or vetoes; never a distance by itself   30, 37, 39
 calibration

 V — validation gate            Judges Model 2; cannot be an input to itself             46–50




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                       83 / 123
 #        Method (family)                                                                         Role

 1        Aggregated Rogers–Satchell, 5m sub-bars (range)                                         S

 2        Yang–Zhang, 1H (range)                                                                  S

 3        EWMA Rogers–Satchell, 1H (range)                                                        S

 4        Intra-hour Garman–Klass, sub-bars (range)                                               S

 5        Session-adjusted EWMA Parkinson (range)                                                 S

 6        Seasonally adjusted EWMA close-to-close (return)                                        S

 7        Sampled realised vol, 5m mid returns (return)                                           S

 8        Directional adverse/favourable semivolatility (return)                                  S*

 9        Bipower variation + jump share (return)                                                 S

 10       Robust MAD volatility (return)                                                          S

 11       Log-HAR on Parkinson realised variance (EWMA/GARCH)                                     S

 12       EWMA of Parkinson variance (EWMA/GARCH)                                                 S

 13       GJR-GARCH(1,1) Student-t, deseasonalised (EWMA/GARCH)                                   S

 14       EWMA of Garman–Klass variance (EWMA/GARCH)                                              S

 15       Seasonally adjusted RiskMetrics EWMA (EWMA/GARCH)                                       S

 16       Subsampled 5m realised variance (realised)                                              S

 17       Bipower variation, jump-robust (realised)                                               S

 18       Two-scale realised variance (realised)                                                  S

 19       Realised semivariance, up/down (realised)                                               S*

 20       Realised Parkinson, 5m sub-bars (realised)                                              S

 21       Winsorised Parkinson sigma (robust)                                                     S

 22       Session-matched quantile true range (robust)                                            S

 23       MAD log-return sigma (robust)                                                           S

 24       Averaged upper-quantile tail scale (robust)                                             S

 25       Trimmed true range (robust)                                                             S


Entries marked S* are directional: sigma_i is the adverse-side semivolatility relative to Model 1 side s
(downside for a long, upside for a short), so the pooled unit prices the excursion that threatens the stop.
The favourable side and jump share (entry 9) are supplied as auxiliary features. Duplicate or near-duplicate
estimators (for example bipower variation at entries 9 and 17, two-scale realised variance at 18 and 41) are
kept deliberately — the weight regularisation in §22.6, not manual deletion, is what prevents duplicates
from capturing the pool — but they are exactly why individual weights are unidentifiable.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            84 / 123
 #       Method (family)                                                           Role

 26      Hour-of-week deseasonalised Parkinson/GK EWMA, 48h aggregation (regime)   S

 27      Two-state regime variance mixture on log vol (regime)                     S

 28      Fast–slow EWMA logistic regime blend (regime)                             S

 29      Deseasonalised 1m realised vol, seasonally rescaled (regime)              S

 30      Capped vol-of-vol uncertainty scaler (regime)                             C

 31      Multi-horizon log Garman–Klass stack + ratios (ML features)               A

 32      Session-matched robust z-score / percentile of log vol (ML features)      A

 33      Realised / bipower / jump / downside decomposition (ML features)          A

 34      Decomposed Yang–Zhang components + gap share (ML features)                A

 35      Barrier-normalised vol geometry + cost ratio (ML features)                A

 36      Session-normalised EWMA Garman–Klass barrier unit (barrier/sizing)        S

 37      Empirical first-passage excursion quantile calibration (barrier/sizing)   C

 38      Session-normalised robust EWMA true-range forecast (barrier/sizing)       S

 39      Cost-adjusted capped fractional Kelly sizing (barrier/sizing)             C

 40      Assumed-spread-floored Yang–Zhang challenger unit (barrier/sizing)        S

 41      Two-scale realised variance, 1m mids (microstructure)                     S

 42      Assumed-spread-adjusted Parkinson (microstructure)                        S

 43      Autocovariance-corrected subsampled 5m RV (microstructure)                S

 44      Assumed-spread-stripped ATR, EWMA (microstructure)                        S

 45      Assumed-spread-censored Garman–Klass (microstructure)                     S

 46      Purged walk-forward QLIKE horse race (validation)                         V

 47      Mincer–Zarnowitz calibration (validation)                                 V

 48      Diebold–Mariano + Model Confidence Set (validation)                       V

 49      Encompassing regression vs ATR (validation)                               V

 50      Downstream purged ablation, fixed labels (validation)                     V




Forex Swing Forecasting ML Project Plan - Updated - research/education only         85 / 123
Microstructure entries 41–45 and spread-aware entries 35/40 use the assumed spread schedule (§12)
wherever their original definitions referenced observed spread or mid reconstruction; they remain valid
volatility estimators on the single series, but no entry may claim microstructure information the files do not
contain, and their family weights are interpreted with that caveat. Role C entries bind as follows: entry 30
caps how far U may move from ATR(14) when volatility-of-volatility is extreme; entry 37 calibrates grid
multipliers on purged past signals only and is frozen before each evaluation fold; entry 39 may only reduce
the fixed risk budget, never increase it, and is not learned. Role V entries are the acceptance machinery of
§22.11–§22.12. Registry completeness is itself a build gate: Model 2 training does not start until all 50
entries have frozen definitions or an explicit mask-out reason recorded.

22.4 Inputs: candle sequence, 50 volatilities, Model 1 context
All inputs use closed bars at or before t only. Bars are resampled from iyeni's single 1-minute series
(confirmed OANDA mid) under the §6 coverage rules, with the assumed spread (§12) carried as its own
feature; tick_count and minute-coverage flags expose sparse or missing minutes instead of hiding them.
Scalers, winsorisation limits and imputation medians are fitted on the current training fold only.

 Input             Dimensions        Contents

 Candle            64 × 12 =         Last 64 closed 1H bars: log return; range/ATR(14); body/range; close location in
 sequence X        768               range; log(assumed spread/ATR(14)); ATR(14) change ratio; hour sin/cos; weekday
                                     sin/cos; minute-coverage fraction; tick_count robust z-score.

 Volatility        50                u_i = clip(log(sigma_i / ATR(14)), −2, 2) for every registry entry with a defined sigma_i;
 vector u                            auxiliary entries 31–35 contribute their headline scalar (stack level, z-score, jump
                                     share, gap share, cost ratio) on the same clipped log-ratio scale where defined.

 Availability      50                m_i = 1 only if entry i is defined, warmed up, causal and (for pooling) role S at t; else
 mask m                              0. Missing is information, not a zero.

 Context c         11                Side s; Model 1 p; logit(p); p minus frozen threshold; trend score; pullback score;
                                     assumed spread/ATR(14); hours to NY 17:00 close; pair one-hot (3).


Total structured input is 879 scalars per candidate event. There is deliberately no raw 1-minute
microstructure encoder in version 1: the 1-minute layer already enters through sub-bar volatility entries,
assumed-spread features and the hard simulator, and a high-capacity sequence encoder over minutes
would add leakage surface and parameters before any evidence that the simpler model works. It is a later
ablation, not the default.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                86 / 123
22.5 Architecture: deliberately small, about 50k parameters

                                                                                                                  Output
 Block                     Specification
                                                                                                                  dim

 Temporal encoder          Dilated causal TCN over X: kernel 3, 32 channels, dilations 1, 2, 4, 8, 16, residual   32
                           connections, dropout 0.15; last-plus-mean pooling, projected

 Volatility encoder        MLP over concatenated (u, m), 100 inputs                                               32

 Context encoder           MLP over c, 11 inputs                                                                  32

 Fusion                    MLP over concatenated 96 → 64 → bottleneck h, dropout 0.15                             32 (h)

 Weight head               Low-rank logits over all 50 entries (§22.6)                                            50
                                                                                                                  weights

 Action head               Q value and fill logit for each of 102 grid actions, plus abstain (§22.7)              103 +
                                                                                                                  102

 Auxiliary heads           Triple-barrier success, MFE in R, MAE in R, log realised 48h volatility                4
 (pretraining)


Parameter budget is roughly 50,000 or fewer, trained as an ensemble of 5–8 seeds per fold (§22.9).
Capacity is a risk variable here, not a virtue: the effective number of independent candidate trades — after
overlapping 48-hour label windows are accounted for — is far smaller than the raw event count, and an
oversized network will spend its capacity memorising which historical paths happened to fill. A GRU
encoder and 128/168-bar sequences were considered and rejected as defaults for version 1; either must
win as a pre-registered inner-fold ablation and still pass the outer-fold kill rules.

22.6 Weight parameterisation over all 50 formulas
Weights are produced by a low-rank, prior-shrunk softmax, not by 50 free parameters per event. Let h be
the 32-dimensional bottleneck. A projection z = W_z h gives a 4-dimensional state; weight logits are

  logits = alpha_pair + 0.5 * tanh(V z / 2)        V is 50 x 4, initialised small
  w_soft = softmax(logits)                          temperature fixed at 1
  w      = 0.8 * w_soft + 0.2 * (m / sum(m))        20% shrinkage to uniform-over-available
  w_pool_i = w_i * m_i / sum_j(w_j * m_j)           renormalise over available role-S entries
  sigma_hat = exp( sum_i w_pool_i * log(sigma_i) ) geometric pooling
  U = clip(sigma_hat, 0.7 * ATR14, 1.4 * ATR14)     bounded trading unit


• Family prior. alpha_pair is a learned 3 × 50 prior-logit table (one row per pair), initialised so each of the
  ten families receives equal total prior weight and entries are equal within family. The tanh term bounds
  how far any single event can move logits from that prior; the 20% uniform shrinkage bounds weight
  collapse. A KL penalty toward the family-equal prior (§22.9) keeps the burden of proof on departures
  from equal weighting.
• Geometric, not arithmetic, pooling. Averaging log sigma makes the pool scale-robust: one estimator
  spiking on a news wick cannot dominate U the way it would in an arithmetic mean, and U inherits a
  multiplicative interpretation relative to ATR(14).
• Hard clip. U may move at most ±40% from ATR(14) in version 1. Volatility weighting therefore adjusts
  order distances; it cannot silently redefine the risk scale, the R denominator, or Model 1's label geometry.
  Widening the clip to 0.5–2.0×ATR is an ablation that must earn its way in, and persistent clipping is a
  veto/kill signal (§22.12), not a detail.



Forex Swing Forecasting ML Project Plan - Updated - research/education only                                            87 / 123
• Collinearity warning — read before interpreting anything. Many of the 50 entries are near-duplicates
  (Parkinson variants, Garman–Klass variants, realised-variance variants). Under collinearity, individual
  w_i are unidentifiable: infinitely many weight vectors give the same sigma_hat, and the one training finds
  is an artefact of initialisation and regularisation. Individual weights must never be reported or
  interpreted as importance. Report only U, family-summed weights (ten numbers), their stability across
  folds and seeds, and the effective number of formulas N_eff = exp(−sum_i w_pool_i log w_pool_i). If
  N_eff is near 1, or family rankings flip across outer folds, fall back to equal weights or ATR-only and treat
  the learned weighting as failed.
Formula dropout (10% of entries masked at random during training, by family blocks as well as individually)
forces the pool to be robust to missing or broken estimators and prevents co-adaptation onto one duplicate
cluster. A compressed challenger using at most 8 family factors (PCA or ridge, fitted inside each training
fold) must be run alongside: if it matches the 50-weight head out-of-fold, prefer it, because it is more stable
and easier to audit.

22.7 Order placement: bounded grid, exact long/short formulas
Version 1 chooses among discrete actions rather than emitting continuous distances, because fills and first
barrier touches are non-differentiable: grid labels are auditable, every candidate can be simulated under
stated assumed-spread rules before training, and the frozen baseline is inside the grid so "do what Model 1
already does" is always available to choose. The grid, frozen before final test, is

  entry offset a in {0, 0.1, 0.25, 0.5, 0.75, 1.0}       (multiples of U)
  take-profit   b in {1.0, 1.5, 2.0, 2.5, 3.0}       (multiples of U)
  stop          c in {0.5, 0.75, 1.0, 1.25}          (multiples of U)
  keep only actions with b / c >= 1.33   -> 102 trade actions + abstain = 103 outputs
  baseline action (a, b, c) = (0, 2, 1) is in the grid


Reference price P0 is the assumed executable quote at signal close, reconstructed from the single series
and the §12 schedule: reference + half-spread for a long (assumed ask), reference − half-spread for a short
(assumed bid), so the assumed spread is never understated by anchoring to the raw confirmed-mid series.
With side s (+1 long, −1 short) and unit U, all orders follow one set of formulas:

  limit entry   L = P0 - s * a * U
  take-profit   TP = L + s * b * U
  stop          SL = L - s * c * U
  long (s=+1): buy-limit below assumed ask, TP above L, SL below L
  short (s=-1): sell-limit above assumed bid, TP below L, SL above L


• If a > 0 the limit must sit at least one tick passive versus the current assumed executable quote; L, TP
  and SL are rounded adversely to assumed broker tick rules (limit away from market, stop away from
  entry), to be replaced by the real venue rules in shadow trading. Entry simulation starts at the next
  present 1-minute bar after t (the plan's latency rule); absent minutes cannot fill anything. TP and SL stay
  anchored to L even if a gap fills better than L.
• Expiry and timeout. An unfilled limit expires after 4 hours; longer expiries (8/12h) were rejected for
  version 1 because a stale limit increasingly fills only when price moves against the original thesis —
  adverse selection — and because the signal itself decays. An open position times out 48 hours after
  signal time t, not after fill, so Model 2 can never extend risk beyond the horizon Model 1 was labelled and
  calibrated on. No order modification after placement in version 1.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                             88 / 123
• Selection with a winner's-curse guard. The action head predicts, for each action, Q = expected
  unconditional net R (unfilled counts as 0, so fill probability is already inside Q and must not be multiplied
  in again) and an auxiliary fill probability used for vetoes and diagnostics. Across the seed ensemble,
  choose the action maximising mean(Q) − 1 × std(Q). Trade only if that lower bound exceeds 0, exceeds
  the baseline action's lower bound by a margin chosen in inner folds, and predicted fill probability is at
  least 0.15 (confirmed 2026-12-22, delegated choice). Otherwise abstain. Maximising 102 noisy Q
  estimates without the disagreement penalty would systematically select the most overestimated action.
• Sizing. units = floor_to_lot(risk_budget / (c × U + expected round-trip cost per unit)), where risk_budget =
  equity × f_risk with f_risk preset by portfolio policy (confirmed cap 0.005, 2026-12-22) and never learned.
  Margin, leverage, per-pair and aggregate USD caps (§13) apply after; if caps bind below minimum lot,
  abstain. The abstention gate is not a size multiplier — Model 1's p already gates the trade, and scaling
  size by a second learned gate would double-count it.

22.8 Single-series simulator with assumed-spread fills: the labels, and the only
historical evidence
For every candidate event and every one of the 102 actions, realised net R is precomputed with a hard 1-
minute simulator over iyeni's single price series before training. These counterfactual labels — what would
have happened under each order geometry on the same historical path, under stated cost assumptions —
are what Model 2 learns from. The word "exact" is deliberately retired: the simulator is exact about its rules,
but its fills are assumed-spread fills, because the data contains no bid, no ask and no queue. Rules are
conservative wherever 1-minute OHLC cannot prove what happened inside the minute:

• Fill. A long limit L fills only if a later present 1-minute bar trades through it on the assumed ask side —
  series low + assumed half-spread for that minute's session at or below L — by a trade-through margin
  of max(1 tick, 0.25 × assumed spread) in the main specification. That margin is the adverse-selection
  haircut: a single series cannot prove queue position, so marginal touches are assumed not to fill, and
  touch-fill results are a sensitivity only. Shorts mirror on series high − half-spread reaching L plus the
  margin. Absent minutes fill nothing. Unfilled = 0R, and unfilled winners are charged to the policy through
  Q, which is how adverse selection enters the objective honestly.
• Exit. After fill, a long take-profit triggers when (high − assumed half-spread) reaches TP and is filled
  conservatively at TP; a long stop triggers when (low − assumed half-spread) reaches SL. Shorts mirror
  with + half-spread. If TP and SL are both touched in the same minute, the stop is assumed first. Gap-
  through-stop exits at the first present bar's price adjusted by assumed half-spread and stop slippage,
  never at SL. Timeout exits at t+48h at the first present bar, adjusted by assumed half-spread (long:
  minus; short: plus).
• Costs inside R. Net R = (signed exit − signed entry − commission − slippage − swap, all in price units) /
  (c × U), where entry/exit already carry the assumed half-spread for their session (§12) and it is not
  double-counted. PnL per ATR is tracked alongside PnL in R so that shrinking the stop multiple c cannot
  game the objective by inflating R while shrinking absolute profit. Every label set is stored at 1× and 2×
  the assumed schedule, and the breakeven cost multiple is reported with every result.
• Adverse-selection reporting. Filled versus unfilled counterfactual outcomes, and post-fill adverse move
  for limit entries versus market entries, are reported every fold. A high fill rate with worse post-fill drift is a
  failure, not a success: passive limits systematically fill on the trades that keep going against you and
  miss the ones that run away — and on single-series data the trade-through haircut, not optimism, is what
  stands in for the missing queue.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                  89 / 123
22.9 Training: supervised first, bounded profit fine-tuning last
Stage A — supervised pretraining. Auxiliary heads predict triple-barrier success (binary cross-entropy),
maximum favourable excursion in R, maximum adverse excursion in R, and log realised 48-hour volatility
(Huber losses). This stabilises the candle encoder and volatility weighting on well-posed targets before any
profit-shaped objective touches the network. Stage B — supervised counterfactual action scoring (the
primary model). The action head is trained on the simulator labels of §22.8:

  Loss_B = Huber(Q_hat - clip(R_net, -2, 3))          per action, simulator labels
         + 0.25 * BCE(fill_hat, filled)
         + 0.05 * KL(w_pool || family-equal prior)
         + 0.10 * sum_i relu(w_pool_i - 0.20)^2       no single formula dominates
         + deviation penalty toward baseline action (0, 2, 1)
         + weight decay


Model selection within Stage B uses a risk-adjusted validation score — mean net R minus 0.5 × CVaR95 of
loss, subject to pre-set fill-rate, turnover and drawdown caps — evaluated by the hard simulator, never by
training loss. Confirmed defaults (2026-12-22, delegated choice): AdamW, pretrain learning rate 0.001,
Stage B 0.0002–0.001 by inner-fold choice, batch 128 candidate events, gradient clip 1.0, weight decay
0.001, formula dropout 0.10, inverse-concurrency sample weights so overlapping 48-hour labels do not
overweight clustered signals, and assumed-spread/latency jitter augmentation (schedule multiplier jittered
0.75×–2× so the network cannot overfit one cost assumption). An ensemble of 5–8 seeds per fold is
mandatory; best-seed and best-fold selection are prohibited.

Stage C — bounded differentiable profit fine-tuning (challenger only). A continuous relaxation may be
fine-tuned at low learning rate (0.0002, confirmed 2026-12-22) in which per-minute soft fill and exit hazards
— sigmoid((L − (series_low + assumed half-spread))/k) for a long fill, mirrored hazards for TP/SL, with
temperature k annealed from max(0.02U, 0.25×assumed spread) to max(0.01U, 0.10×assumed spread),
same-minute TP/SL counted as SL, and survival products giving P(fill), P(TP), P(SL), P(timeout) —
produce a differentiable expected net R including costs. Its loss is −mean(PnL_R) + 0.5 ×
CVaR95(−PnL_R) plus the Stage B regularisers and a proximity penalty keeping (a, b, c) near baseline
geometry. Stage C exists because smooth objectives can find geometry the grid misses; it is distrusted
because soft fills are optimistic about queue position and adverse selection. It therefore runs only inside
inner folds, its outputs are projected back onto the bounded grid for evaluation, and it is adopted only if it
beats the Stage B model under the hard simulator in nested walk-forward evaluation. If it does not, it is
discarded and the negative result is archived. Under no circumstances is soft-simulator profit reported as
performance.

22.10 Same history, no leakage: the training protocol
Model 2 trains on the same historical data as Model 1 — iyeni's 2010-onward single-series files. That is
legitimate only under a protocol that prevents the shared history from becoming shared leakage. The failure
mode to design against is specific: Model 1 probabilities computed in-sample are overconfident on exactly
the trades Model 1 memorised, and Model 2 would learn to trust them; scalers or volatility calibrations fitted
on the full sample leak future regime information into every fold; and overlapping 48-hour label windows
leak evaluation outcomes into training events that merely start earlier.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            90 / 123
 Control          Rule

 Model 1          Purged out-of-fold predictions only. Inside each outer training fold, Model 1 is refit and calibrated on
 inputs           inner folds, and its predictions for Model 2 training events are generated out-of-fold. In-sample p is
                  prohibited at every stage.

 Nested           Outer folds are chronological and untouched during tuning. Inner folds select hyperparameters,
 walk-forward     regularisation strengths, abstention margin, early stopping and checkpoint. Everything estimated from
                  data — Model 1, calibration, scalers, registry calibrations, family factors, thresholds — is refit inside
                  each outer training fold.

 Purge and        Remove any training event whose expiry, holding or 48-hour label window overlaps the evaluation
 embargo          window. Minimum embargo 60 hours around evaluation boundaries (covering 4h expiry plus 48h
                  horizon with margin), extended where a registry entry's lookback or label overlap requires longer.

 Sealed           A final chronological holdout stays locked until design, grid, costs, baselines and kill rules are frozen,
 holdout          and is evaluated once. Every trial, seed, fold and hyperparameter tried is logged in the trial registry;
                  unlogged searching invalidates the result.

 Reporting        By outer fold, pair and year: candidates, trades, fill rate, abstention rate, mean and total net R, win
                  rate, average win/loss in R, maximum drawdown in R, turnover, post-fill adverse move, profit
                  concentration in the largest trades, family weight sums and N_eff. Aggregate profit alone is never
                  reported.


22.11 Baselines and ablations Model 2 must beat
All comparisons use identical candidate events, identical simulator and identical assumed costs. Model 2
ships only if it beats the strongest baseline out-of-fold after stressed costs (§22.12), overall and without
relying on one pair or one regime; otherwise the baseline ships and Model 2 remains a research artefact.
Registry entries 46–50 supply the statistical machinery: purged QLIKE ranking of the volatility pool itself,
Mincer–Zarnowitz calibration of U as a variance forecast, Diebold–Mariano / Model Confidence Set
comparisons, encompassing regression against ATR, and the downstream fixed-label ablation.

• No trade, and Model 1 fixed baseline: next-1-minute entry, +2×ATR(14) take-profit, −1×ATR(14) stop,
  48-hour timeout. This is the bar; everything else is commentary.
• Best fixed grid action chosen in inner folds only (no network): if a single frozen (a, b, c) matches Model
  2, the network adds nothing.
• ATR-only network (U = ATR(14), weights disabled) and equal-weight pool (w_i uniform over available
  role-S entries): these isolate whether learned weighting, as opposed to grid choice alone, earns anything.
• Family-factor challenger (at most 8 factors, §22.6) and the Stage C continuous challenger (§22.9),
  each under the same gates.
• Placebos: shuffled Model 1 p, no-Model-1-input, no-volatility-input, and matched random offsets. If
  shuffled p or random offsets perform similarly to the real model, the apparent edge is leakage or noise
  until proven otherwise.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                             91 / 123
22.12 Acceptance gates, vetoes and kill criteria
Cost stress. Primary acceptance is at 2× the assumed spread schedule plus slippage, with 1×/1.5×/3×,
extra-latency sensitivities reported (price type confirmed mid), and the breakeven cost multiple stated.
Passing only at 1× assumed costs is a fail for live use, because the schedule itself is an assumption the
training data cannot verify. The edge must survive trade-through fills with the adverse-selection haircut, not
merely touch fills. All gates in this section are explicitly conditional on assumed costs; clearing them earns
shadow trading on a real bid/ask feed, not capital.

Per-trade vetoes (abstain if any holds): Model 1 p below threshold; lower-bound Q at or below 0 or
below the baseline margin; predicted fill probability below 0.15; assumed spread above 0.15×U (in practice
rollover/news states) or above the training 95th percentile of assumed spread/ATR(14); U pinned at either
clip bound; N_eff below 3 or any family weight above 0.60; seed disagreement spanning more than one
grid step in a majority of seeds; stop distance c×U below 3× round-trip non-spread cost; stale data; pre-
declared rollover or scheduled-news windows; weekend-crossing expiry; exposure or drawdown limit
breached.

   Kill criteria — return to shadow-only or stop if any occurs: outer-fold net expectancy after 2× costs
   at or below the best baseline, or its bootstrap lower confidence bound at or below zero; edge absent in
   at least two of three pairs, or concentrated in one pair, fold, year, regime or handful of trades; fill rate
   below 20% or abstention collapsing; chosen actions piling persistently at grid bounds; family weights
   unstable across folds, N_eff near 1, or equal-weight/ATR-only ablations matching the learned weights;
   Q poorly calibrated against realised outer-fold R; profit vanishing under cost stress, trade-through fills
   or spread-calibration failure; shadow-trading observed spreads/fills breaching tolerance versus the
   assumed schedule; any leakage found (in-sample p, full-sample scaling, unpurged overlap, formula
   lookbacks crossing decision time, holdout reuse). Live kill switch: halt Model 2 and revert to baseline if
   live fill rate, observed spread, slippage, post-fill markout or drawdown exits its validation interval.


22.13 Build order
   1. Registry freeze. Implement all 50 entries with causal definitions, warmups, unit conversions and
      role assignments (§22.3); unit-test causality (no entry changes when future bars are truncated) and
      conversion scale against ATR(14). No registry, no training.
   2. Single-series simulator. Implement §22.8 as a standalone, tested module; verify assumed-spread
      fill/exit/gap/tie rules on synthetic paths and reproduce the Model 1 baseline action's labels exactly
      under the same assumptions.
   3. Counterfactual label store. Precompute net R and fill outcomes for all 102 actions on all Model 1
      candidate events, with purged out-of-fold Model 1 predictions attached (§22.10).
   4. Baselines first. Evaluate no-trade, fixed baseline and best-fixed-grid under nested walk-forward
      before any network is trained; log them in the trial registry.
   5. Stage A + Stage B network. Pretrain, then train the action scorer with seed ensembles; run ATR-
      only, equal-weight, family-factor and placebo ablations in the same folds.
   6. Stage C challenger (optional, inner folds only). Bounded soft-profit fine-tuning, projected to the
      grid, judged by the hard simulator; adopt or archive.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                               92 / 123
   7. Sealed holdout, once. Only after design, grid, assumed costs and kill rules are frozen. Then
      shadow trading on a real bid/ask feed, comparing observed spreads and fills with the assumed
      schedule; live discussion only after shadow gates pass.

22.14 How the three panels were reconciled
Thirty specialists in three panels — neural architecture and objective; order placement and execution
mathematics; validation, overfitting and risk — disagreed on real design choices. The rulings below are the
single specification above; losing variants survive only as named ablations under the same gates.

 Disagreement                      Ruling in this chapter

 Continuous order heads vs         Grid wins for version 1 (auditable simulator labels; baseline inside the grid). Continuous
 discrete grid                     soft-profit training is Stage C challenger only.

 End-to-end profit backprop        Supervised counterfactual labels are primary. Soft-fill profit never selects checkpoints or
 vs supervised labels              counts as evidence.

 Free 50 weights vs                50-entry low-rank softmax with family prior, uniform shrinkage, clip and family-only
 compression                       reporting; ≤8-factor challenger must be beaten.

 Sequence 48 vs 64 vs 96+          64 × 12 causal TCN as capacity-controlled default; alternatives are inner-fold ablations.
 bars; GRU vs TCN

 Series vs assumed-                Assumed ask/bid reference (P0) reconstructed from the single series plus §12 half-
 executable reference price        spread, passive-tick requirement for a > 0; assumed spread never understated (price
                                   type confirmed mid, item 18 resolved).

 Sigma clip 0.5–2.0 vs 0.7–        0.7–1.4 in version 1 (stricter validation bound); widening must be earned out-of-fold.
 1.4 × ATR

 Expiry 4 vs 8 vs 12 hours;        4-hour expiry; 48-hour timeout from signal time, matching Model 1 labels.
 timeout clock

 Gate as size multiplier vs        Abstention only; fixed-risk sizing outside the network; Kelly entry may only reduce risk.
 abstention only

 Embargo length                    60-hour minimum purge/embargo, extended by lookback/label overlap where longer.


Open risks that no architecture resolves: 1-minute single-series OHLC cannot prove intrabar order, queue
position, observed spread or exact limit fills — every historical fill in this chapter is an assumed-spread fill;
broker spread, commission, swap, tick and minimum-size rules must be measured in shadow trading or
historical costs will understate live costs, especially around news and session opens; the assumed spread
magnitude (item 19) could shift every entry and exit by half a spread until calibrated against OANDA price
"BA" candles; candidate count may be too small for 103 outputs, in which case the grid is simplified before
capacity is added; and regime shift can invalidate family weights that were stable for years. The gates in
§22.12, not the network, are the decision mechanism. The defaults in this chapter (grid values, clip bounds,
hurdles, learning rates, f_risk cap) were confirmed on 2026-12-22 as a delegated choice (iyeni: "you pick";
§22.2) and are decided values, not proposed defaults; changing any of them after seeing test results
counts as a trial.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                               93 / 123
22A. Model 2 hardening: stacking, grid honesty, shadow gate

Section 22 stands as confirmed, including all 50 formulas and the delegated defaults. This page adds the
neural panel's protections around it; Model 2 still earns promotion only behind Gate 4 (5A).

- Nested purged stacking: Model 2 trains only on purged out-of-fold Model 1 signals - never in-sample
  meta-labels, trades selected using future barrier outcomes, or sealed 2025 data. Model 1 probabilities,
  calibration, abstention threshold, formula scalers, clipping limits and early stopping fit inside each training
  fold, inner validation reserved for grid/hyperparameters, outer fold untouched, embargo 48 trading hours
  plus maximum lookback, fold/pair/timestamp provenance stored per sample, fold-by-fold reporting with
  seed variance, and a leakage test that fails the build if any feature, normalisation statistic or formula
  weight uses data after signal time. The Model 1/Model 2 pairing freezes for live use, or recalibrates on
  shadow data, because a refit Model 1 has a different score distribution.
- Grid honesty: the confirmed grid is the pre-registered grid - one default cell as control, stated steps, tie-
  breaking, maximum size; the network chooses a cell or abstains, never free continuous prices; take-
  profit/stop measured from actual fill price. Changing barriers changes the payoff distribution, so Model 1's
  calibrated probability no longer estimates success for a new cell: expected value recalibrates per grid cell
  on nested data, and Model 2 results report separately from Model 1 label accuracy. Objective is net R
  after spread, slippage, commission and swap at fixed size, penalised for turnover, unfilled rate and
  drawdown; degenerate cells (tiny stops, extreme take-profit with tiny hit rate, near-zero size) are
  forbidden, cell occupancy is logged, and collapse to one extreme cell is a failure flag. Grid choices are
  penalised by cost sensitivity; optima that win only under touch fills or zero slippage are forbidden. A hard
  floor applies as a veto: stop distance must exceed spread plus slippage plus a noise margin, else
  abstain.
- 50-formula registry as single source of truth: 50 rows giving formula id, exact inputs, timeframe,
  lookback, units, transform to price distance or auxiliary feature, valid range, missing-value/warm-up rule,
  incomplete-candle rule, and bid/ask-assumption flags on single-series data. Families standardise by ATR
  or rank within fold with causal clipping; weights stay bounded and shrunk toward equal family weights
  with group sparsity and weight decay (section 22.6 parameterisation); family weights report with fold/
  seed stability, never individual weights. One small pooled network, pair as categorical, fixed seed set with
  ensembling, parameter count capped by trade count not candle count, no architecture search, no per-
  pair nets, no online reinforcement learning or live exploration. Mandatory ablations - ATR-only, equal
  weighting, family-average linear/gradient-boosting execution, fixed default grid - all net of costs; the
  neural overlay ships only if it beats the best simple baseline by a predeclared margin across outer folds
  at 1x and 2x costs, otherwise the simpler version ships. Formula outputs cache once in float32 keyed by
  data/config hashes, the grid vectorises, and a per-fold runtime/memory/trial/early-stopping/checkpoint
  budget publishes before training.
- Hard risk layer and shadow gate: section 13A caps bind outside the network; forced fallback to Model
  1 default execution when inputs are missing or out of range; minimum signal count per fold/pair before
  Model 2 is scored; portfolio equity with overlapping trades, concurrency, worst cluster loss and capital
  utilisation reported. Before capital, a frozen shadow phase with minimum trade count and preset limits on
  realised fill rate, spread and slippage versus assumed; breaching them disables Model 2, restores fixed
  execution, and bars retraining to chase live drift without a new sealed evaluation.

   Proposed, not adopted: constraining the grid to stop 0.8-1.2xATR with take-profit/stop at least 1.8
   would overturn the confirmed grid (b/c at least 1.33). It is logged in Appendix B (N3) for explicit
   decision before Model 2 training; until then the confirmed grid plus the stop-distance veto above
   govern.



Forex Swing Forecasting ML Project Plan - Updated - research/education only                               94 / 123
22B. Model 2 dormant: overlay v1, families, benchmark gate (round
2)

Model 2 is dormant appendix material - interface definitions only, no gate criteria, tuning, calibration or
ledger entries - until 1H Model 1 passes Gate 3 / its promotion gates. Section 22 detail is parked, not built.
After that, Model 2 may be activated once under the frozen protocol as a counted trial; if Model 1 does not
pass, Model 2 is automatically cancelled (§16B).

- Geometry frozen for v1: Model 2 v1 is an execution overlay only. It may only abstain or scale approved
  position size from 0 to 1.0 within the existing caps. It may not change side, entry, entry timing, stop,
  target, the 48 trading-hour horizon, pair selection or the 1R unit; stop stays -1 ATR(14), target +2
  ATR(14). The delay-entry allowance is deleted. Any variant changing entry/stop/target/horizon - including
  iyeni’s confirmed §22 grid, which is preserved parked and not deleted - is a separate strategy: it must
  replay every candidate bound on the same M1 path for full counterfactual outcomes, never train on the
  single realised Model 1 label, and requires fresh labels, retrained Model 1, recalibrated expected net R,
  new baselines, ledger entries and untouched holdout evidence before comparison. Panels proposed
  deleting grid variants outright; that deletion is iyeni’s decision (§21B).
- 50 formulas by family: inputs enter only as pre-registered formula families, one equal-weighted score
  per family, simplex family weights shrunk toward equal weights and toward ATR(14)-only. Report effective
  parameter count and weights at family level only. Outcome-blind accepted-event count per fold recorded
  before any Model 2 training; below the predeclared minimum, Model 2 stays off for that fold. All 50
  formulas are preserved; individual weights are not identifiable and are not estimated.
- Benchmark gate before any neural stage: a regularized linear/ridge overlay on family scores must
  beat both ATR(14)-only and equal-family overlays at matched coverage, turnover and cost in nested
  folds, including survival at 2x costs (m-star). If it does not beat both, Model 2 is dropped and Model 1
  proceeds alone. Staged neural training (§22.9) is deleted until this gate passes; any later neural variant
  is a separate trial family passing the same equal-coverage gate.
- Arbitration precedes Model 2: §13B admission runs first; Model 2 may only reduce size further, never
  increase size or reopen cap headroom; caps rechecked immediately before placement. Model 2 is
  trained and judged on resulting portfolio net R, not isolated trade R.
- One frozen contract: deterministic function, frozen weights, seed 42, no online learning. Family scores
  at signal time, standardized with training-fold statistics only, frozen formula-input/warmup table. Formulas
  not computable point-in-time from mid M1 are excluded, never imputed. Missing, stale, non-finite or out-
  of-range inputs, invalid outputs, timeouts or version mismatches cause abstention with reason logged.
  Feature list, family definitions, normalization statistics, training stage and code commit recorded in the
  ledger; changing any item is a new trial. Until Model 1 evidence and the benchmark gate pass, Model 2
  is shadow-only and cannot alter orders. Scattered training-stage prose is superseded by this contract.
  How approved geometry - frozen -1/+2 ATR under v1, or grid geometry if that separate strategy is ever
  activated - is sent to OANDA as protected GTD limit/stop orders is specified in §23 (practice-only).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            95 / 123
23. Broker execution: OANDA v20

Decision. When an approved signal produces buy/sell limit geometry, the system talks to the broker the
way iyeni's demo.ipynb already does - oandapyV20 , practice environment, credentials from an untracked
 config - but through a governed execution layer, not a notebook class. The notebook's Mark class is the
seed pattern (client construction, InstrumentsCandles , OpenTrades ); everything that places, sizes,
expires, cancels or reconciles an order is specified here and replaces its market-order path (§23.7).

   Practice-only lock. This section authorises no live trading and no build yet. The broker layer is design-
   only under the §16B scope freeze until Model 1 passes its promotion gates; practice order drills
   additionally require the §22B Model 2 activation gate, and any live host stays blocked in config until
   Gates 0-6 (§15A) and shadow bid/ask validation (§16B) have passed and iyeni explicitly enables it.
   The passive read-only bid/ask logger remains the sole scope-freeze exception.


23.1 Where this sits: geometry in, protected pending order out

 Stage               Owner                                 Output

 Signal + side       §7A rule, Model 1 (§9C)               Eligible opportunity, side, abstain decision

 Geometry            Model 2 (§22, §22B)                   Entry/stop/target geometry, or abstain/scale

 Admission           §13B caps, §23.3 risk gate            Reserved risk, signed units, or rejection with reason

 Order               §23.4 order builder                   One GTD LIMIT/STOP entry, absolute attached stop/target

 Truth               §23.6 reconciler                      Broker-confirmed state; local ledger never overrides it


Reconciliation with §22B (governing). Under Model 2 v1 the overlay may only abstain or scale size
0-1.0; entry, stop (-1xATR) and target (+2xATR) stay frozen, so the limits sent to OANDA are derived from
that frozen geometry. The §22 grid variant, in which Model 2 itself chooses entry offset a, target b and stop
c in ATR units, remains parked as a separate strategy needing its own labels, baselines and holdout
evidence (§21B). The broker layer is therefore geometry-agnostic: it accepts approved absolute prices from
either source and must never silently activate the grid. Abstain at any stage means no order intent is
created at all.

Instruments are AUD_USD , EUR_USD , GBP_USD only. One pending entry per approved signal; no market-
order entry path exists in production code.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                          96 / 123
23.2 Module layout: one job each, one broker wrapper

The notebook pattern is kept where it is sound - oandapyV20.API(environment="practice") , endpoint
request objects, client.request(req) - and split so that no module both decides and sends. Only
 broker_client.py imports oandapyV20 .

 Module                           Responsibility

  config.py                       Loads token/account/environment from environment or untracked secrets file; defaults to
                                  practice; refuses a live host unless the explicit post-gates flag is set; redacts secrets from
                                  logs. No credential in repo, notebook or plan.

  broker_client.py                Sole oandapyV20 wrapper: order create/cancel, pending orders, open trades, account
                                  instruments, pricing, transactions-since-ID. Explicit timeouts, typed errors (reject / auth /
                                  rate-limit / server / timeout). Retries only safe reads and cancels.

  instruments.py                  Caches account-instrument metadata daily: display precision, pip location, trade-units
                                  precision, minimum/maximum size, margin fields (§23.9 verify list).

  geometry.py                     Converts approved geometry + ATR + decision reference into absolute entry/stop/target
                                  with Decimal ; validates ordering, frozen bounds, reward/risk, staleness, trigger side.

  sizing.py /                     Pure pre-trade gate: units from the 0.5% risk budget, cap reservation counting pending
  risk_gate.py                    orders (§23.3). No network.

  order_builder.py                Builds the exact §23.4 payload and nothing else; golden-tested byte-for-byte.

  order_store.py                  SQLite (WAL) append-only journal of intents, transitions, broker IDs, transaction cursor.
                                  Intent committed before any send (§23.5).

  reconciler.py                   Startup and periodic broker-truth reconciliation via transactions-since-ID plus snapshot
                                  diff (§23.6).

  order_manager.py                Coordinates validate - reserve - persist - submit - cancel - reconcile in fixed order; owns
                                  the kill switch.


Polling is the baseline transport. A transaction stream may be added only after its oandapyV20 class and
heartbeat behaviour are verified on the practice account (§23.9); the pricing stream is for watchdog marks
and slippage diagnostics, never fill truth.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                97 / 123
23.3 Geometry, live pricing, sizing and caps

Absolute prices, checked against live bid/ask - never mid alone
Training data is mid ( price: "M" , §6); execution decisions are not. Before any submission the manager
fetches fresh bid/ask pricing and rejects if the quote is stale or crossed, the spread exceeds its session cap
or is large versus stop distance, or the entry is unintentionally marketable: buy limit below ask, sell limit
above bid, buy stop above ask, sell stop below bid. Stop must sit on the loss side of entry and target on the
profit side, strictly ordered after rounding to instrument display precision; risk and reward/risk are then
recomputed from the rounded prices, and any rounding that breaks ordering, minimum distance or the
approved reward/risk floor rejects the intent. The 1.8 reward/risk floor is proposed only, tied to the
undecided Model 2 grid (§21B); under §22B v1 geometry the frozen -1/+2 ATR gives 2.0 by construction.

Sizing: 0.5% risk, signed units, floored
- Risk amount is at most 0.5% of NAV per trade (§13B), scaled down - never up - by any Model 2 v1 size
  factor.
- Units = floor(risk amount / stop distance converted into account currency), floored again to trade-units
  precision; positive for buy, negative for sell; sent as a signed string.
- Respect minimum trade size, maximum order units and margin available. If minimum size would exceed
  0.5% risk, abstain - do not round up into the cap.

Caps count pending orders as reserved risk
From intent approval until broker-confirmed cancel, expiry or close, a pending order reserves its full
planned risk. The §13B caps therefore bind on open trades plus pending plus unresolved (UNKNOWN)
intents: maximum 2 concurrent, 1.0% aggregate, 0.75% same-direction USD exposure - noting long AUD/
EUR/GBP versus USD is short USD. One active intent per instrument by default; a duplicate signal, or a
second same-instrument exposure that could net against the first, rejects unless hedging behaviour is
verified (§23.9). Reserved risk is released only on broker confirmation, never on local clock or a sent cancel
request.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            98 / 123
23.4 The exact order: GTD limit/stop, absolute attached exits

One OrderCreate POST to /v3/accounts/{accountID}/orders per approved intent. Entry is LIMIT
(pullback) or STOP (breakout) per the approved geometry; attached stop-loss and take-profit carry
absolute prices, not distances, so planned R survives any fill offset and the audit prices are the modelled
prices.

  {"order": {
     "type": "LIMIT",                   // or "STOP"
     "instrument": "EUR_USD",
     "units": "12500",                  // signed string; negative = sell
     "price": "1.08420",                // absolute entry, display precision
     "timeInForce": "GTD",
     "gtdTime": "2027-01-06T16:00:00Z",// RFC3339 expiry, see below
     "positionFill": "DEFAULT",         // verify vs hedging mode, 23.9
     "clientExtensions": {"id": "<deterministic intent id>",
                           "tag": "<model version>"},
     "stopLossOnFill":   {"price": "1.07920", "timeInForce": "GTC"},
     "takeProfitOnFill": {"price": "1.09420", "timeInForce": "GTC"}
  }}


- Expiry: gtdTime is the earliest of signal invalidation, 48 trading hours from decision (the §7A horizon),
  and weekend close. No GTC entry ever rests beyond its thesis.
- Client ID: deterministic hash of model version, instrument, decision-bar time, side, order type and
  rounded geometry - the same signal always yields the same ID, which is what makes duplicate
  submission detectable (§23.5).
- Trigger condition is set explicitly only after allowed values and bid/ask trigger semantics are verified on
  practice; until then it is omitted and the broker default documented (§23.9).
- Cancel via OrderCancel (PUT .../orders/{orderSpecifier}/cancel) on expiry, invalidation, abstain flip,
  superseding signal, spread or cap breach, or kill switch. Replacement is cancel, confirm terminal state,
  then a new versioned intent with fresh geometry, spread check and reservation - no reliance on atomic
  replace.
On acknowledgement, store broker order ID and transaction IDs; on fill, store trade ID, actual fill price and
slippage versus intended entry in ATR units, and confirm both attached exits exist at the broker. An open
trade missing protection is critical: repair only through a verified dependent-order endpoint, otherwise close
immediately and halt new trading - the policy is chosen in config before practice trading, never improvised.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                            99 / 123
23.5 Persist before send: idempotency and the lifecycle

Ledger-first rule. The intent - signal ID, deterministic client ID, instrument, side, units, entry/stop/target,
expiry, geometry, ATR and its timestamp, model version, reserved risk, cap snapshot, payload hash - is
committed to SQLite in state INTENT before any network call, then moved to SUBMITTING in a committed
transaction immediately before the POST. Unique constraints on signal ID and client ID make a replayed
signal load the existing intent and reconcile, never create a second order.

 State                                          Entered when                           Leaves on

 INTENT / RISK_REJECTED                         Signal approved / gate rejects with    Gate pass; rejection is terminal
                                                coded reason

 SUBMITTING                                     Committed immediately before           Acknowledgement, definitive reject, or
                                                POST                                   UNKNOWN

 PENDING                                        Broker confirms resting order          Fill, cancel or expiry transaction

 PARTIALLY_FILLED                               Partial fill transaction (defensive;   Full fill, or remainder cancel/expiry
                                                verify, §23.9)

 OPEN                                           Fill confirmed, attached exits         Stop, target, or confirmed close
                                                present

 CANCELLED / EXPIRED /                          Broker transaction confirms            Terminal; reservation released
 REJECTED / CLOSED                              terminal state

 UNKNOWN                                        Timeout, disconnect or ambiguous       Broker evidence only (§23.6)
                                                5xx after send


No blind retry on create. A timeout after OrderCreate means UNKNOWN, never failure: the order may
exist. Resubmission is blocked until reconciliation by client ID, pending orders, open trades and transaction
history proves whether it exists; only proven absence plus a still-valid signal permits a new intent version
linked to the original. A 400-style reject is terminal - store error code/message, no retry. 401/403 halts
trading. 429/5xx on reads and cancels backs off exponentially; on create it follows the UNKNOWN path.
Local time passing gtdTime alone never marks EXPIRED - only the broker's cancel transaction does.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                 100 / 123
23.6 Reconciliation: the broker is the source of truth

Broker state decides existence, fills, units, prices, protection, cancels, expiries and closes. The local ledger
is authoritative only for intent, reserved risk, model provenance and audit. No fill, cancel or close is inferred
from local time, the pricing stream, or a successful HTTP call alone.

Startup and restart recovery
Entries start disabled. Load the ledger and last-transaction-ID watermark; fetch transactions since that ID
and apply them in ID order, deduplicating by transaction ID and advancing the watermark only after each
batch commits; then snapshot pending orders, open trades, open positions and account summary, and diff
against the ledger by client ID, then broker order ID, then trade ID. Entries enable only if the diff is clean,
caps recompute within limits, and no UNKNOWN, orphan or missing intent exists. The same catch-up runs
after any disconnect, stream gap or UNKNOWN.

Steady state, races and mismatches
- Poll pending orders / open trades / transactions-since-ID periodically (30s baseline; faster during
  UNKNOWN resolution). OpenTrades is authoritative per trade; OpenPositions netting is a cross-check
  only, since it hides individual protection.
- Cancel-versus-fill race: broker transaction order decides. Fill first means OPEN and the cancel is
  recorded superseded; cancel first means CANCELLED. Local request timestamps never resolve it.
- Partial fills: filled risk plus remaining pending risk both count; never top up without a fresh signal and
  cap check; cancel a residual only under a pre-registered rule.
- Orphan broker order/trade (no ledger intent): adopt into the ledger, count toward caps immediately, halt
  new entries until classified. Missing broker record for a local PENDING/OPEN: fetch order details and
  history before marking any terminal state. Unit/stop/target mismatch: halt, never silently amend.

Kill switch
Latched in the ledger across restarts, checked before every submit and poll: level 1 halts new entries; level
2 also cancels pending entries; level 3 flattens open trades only under separate explicit manual
confirmation - otherwise open trades keep their attached protection. Automatic halt on drawdown/daily-loss
breaker, repeated rejects or API errors, stale pricing, clock drift, or ledger-versus-broker mismatch.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                              101 / 123
23.7 What the notebook got wrong, and what replaces it

demo.ipynb proved the connection pattern and produced the training data (§6). Its order path is a demo,
and each shortcut maps to a governing replacement:

 Notebook behaviour              Why it fails here                             §23 replacement

 MARKET order, fill-or-kill      Crosses the spread, unbounded slippage,       GTD LIMIT/STOP at approved absolute
                                 ignores entry offset/geometry entirely        price (§23.4)

 Mid candles only                Hides spread and which side triggers; fine    Fresh bid/ask pricing check before submit
 ( price: "M" )                  for training, not execution                   (§23.3)

 Distance stop-loss / take-      Anchors to fill price, drifts from modelled   Absolute stopLossOnFill /
 profit                          stop/target and planned R                     takeProfitOnFill prices

 Fixed units, fixed pip          No relation to NAV, ATR, caps or margin       0.5% risk sizing, floored signed units, cap
 distances                                                                     reservation (§23.3)

 No expiry or cancel path        A stale thesis rests forever                  GTD capped at 48 trading hours; cancel on
                                                                               invalidation (§23.4)

 No client ID, state or          Replay or crash can double-submit;            Deterministic client ID, persist-before-send
 journal                         nothing to reconcile against                  SQLite ledger (§23.5)

  OpenPositions                  Net units hide per-trade stop/target           OpenTrades + transactions-since-ID
 netting as truth                                                              reconciliation (§23.6)

 Unconditional                   Closes without checking attached orders       State-checked close; protection verified
 TradeClose                      or state                                      first (§23.6)

 Credentials beside code         One commit from leaking                       Environment/untracked config, practice
                                                                               default, live blocked (§23.2)


Kept from the notebook: the oandapyV20 client construction, endpoint-object style, complete-candle
filtering, and the price: "BA" variant of its candle call as the spread-calibration and shadow-logging
source (§16B).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                          102 / 123
23.8 Testing ladder, shadow reconciliation, promotion vetoes

 Rung              What runs                                                                       Pass means

 1. Unit           Geometry ordering long/short, Decimal rounding, sign, GTD format,               Deterministic, no network
                   sizing floor and currency conversion, cap arithmetic incl. pending, abstain
                   produces no POST, illegal state transitions rejected

 2. Golden /       Byte-exact payloads for buy/sell limit and stop; duplicate intent; 400          Exactly one order per
 fake broker       reject; 401 halt; timeout-then-found and timeout-then-absent; cancel/fill       intent, always
                   race both orders; partial fill then expiry; restart recovery; crash at each
                   lifecycle point

 3. Shadow         Full pipeline against live practice pricing, submissions disabled; would-be     Zero submissions
 dry-run           orders logged                                                                   asserted; geometry sane
                                                                                                   vs bid/ask

 4. Practice       Far-from-market GTD limit at minimum units: confirm PENDING, cancel,            Broker states match
 smoke             confirm CANCELLED, no trade opened; then STOP likewise; short-GTD               ledger exactly
                   expiry

 5. Practice       Minimum-size fills; attached absolute stop/target verified at broker; kill      Zero unresolved
 fills             switch during pending; restart during pending; mismatch drill                   mismatches over the pre-
                                                                                                   registered count

 6. Shadow         Practice/shadow fills reconciled against the §12B cost simulator: fill price,   Simulator not optimistic
 vs simulator      slippage in ATR units, spread paid, realised vs planned R                       beyond tolerance


Promotion vetoes. Any duplicate order, unprotected open trade, unresolved UNKNOWN/orphan/missing
intent, cap breach, live-host config reaching the client while gates are closed, or shadow fills materially
worse than the simulator vetoes promotion regardless of backtest results (§15A). Rungs 4-6 run only after
the §23.1 gates allow practice orders; rung 6 feeds the §16B shadow bid/ask validation that must pass
before capital is even discussed. Pre-register the practice trade count, mismatch tolerance and slippage
tolerance before rung 5 begins - choosing them afterwards is a trial.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                            103 / 123
23.9 Verify on practice first; build order; checklist

Nothing in §23.4 may be assumed from notebook behaviour. Before payload code is written, a verify spike
against the practice account records, in a dated API-notes file: exact oandapyV20 class/parameter names
(pending orders, order details, pricing, account instruments, transactions-since-ID, stream); instrument field
names and precisions; positionFill values versus the account's hedging/netting mode and whether
OPEN_ONLY is required; triggerCondition values and bid/ask trigger semantics; absolute-price support
on attached exits for both LIMIT and STOP; gtdTime format and maximum horizon; clientExtensions
ID length, charset, uniqueness scope and lookup syntax; transaction and reject field names; partial-fill
behaviour; margin-available field; transaction retention window for since-ID catch-up.

Build order (after gates, §23.1)
   1 Verify spike above; recorded practice payloads become fake-broker fixtures.
   2 Config + instruments cache; geometry, sizing, risk gate with unit tests.
   3 Order builder with golden tests; SQLite store and state machine.
   4 Broker client, order manager, reconciler, kill switch; crash/race suite.
   5 Shadow dry-run, practice smoke, practice fills, shadow-vs-simulator (§23.8).

Checklist additions (with §21B)

 Item                                                                         Artifact

 Practice-only lock: live host refused while gates closed                     Config test in CI

 Verify list resolved against practice account                                Dated API-notes file

 Golden payloads + fake-broker race/crash suite green                         Test report

 Shadow dry-run: zero submissions; practice smoke clean                       Ledger + broker diff, zero mismatches

 Shadow fills reconciled vs §12B simulator                                    Slippage/spread report vs tolerance

Design record: 50-agent broker-execution review, 24 December 2026 (five panels: order placement API, lifecycle, risk
and safety, reconciliation and state, testing and shadow). Where panels disagreed - positionFill default, polling interval,
partial-fill handling - this section states the adjudicated default and marks the rest verify-on-practice.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                           104 / 123
24. Evidence logic: turning design into proof

Status: governing. Sections 24.1-24.6 are executable contracts, at the same precedence as §2D for the
matters they cover. They exist because the 2026-12-24 review found three residual problems that more
prose cannot fix: (1) zero earned evidence - no audit manifest, event count or label has run on real data; (2)
layering - 105 pages of amendment history around a much smaller operative plan; (3) solo build scope -
months of work with dormant branches competing for attention. Each subsection therefore states inputs, an
algorithm or schema, a pass/fail rule, and what happens on failure. Nothing here changes a confirmed
decision, a §0B value, the §7A frozen rule, or the §2D endpoint.

 Section            Problem it closes                                            Artefact it produces

 24.1               Audit verdict was described, not decided: which manifest     verdict.json +
                    faults block, which flag, and what exactly freezes.          splits_frozen.json pinned to
                                                                                 SHA-256 hashes

 24.2               Gate 0B counts clusters (§2D) but no clustering algorithm     gate0b_report.json : pooled
                    was specified.                                               clusters vs the confirmed 360 floor

 24.3               One registry was mandated (§2D) with no schema or             RUN_LEDGER.csv schema + one-
                    budget enforcement.                                          page scorecard fields

 24.4               Scope freeze relied on discipline; dormant work had no       Gate-by-gate allowed/forbidden table
                    mechanical check.                                            + unfreeze checklist

 24.5               Evidence steps were ordered (§0C) but verdict ownership      Evidence ladder: producer, verdict
                    was implicit.                                                rule, consequence, in order

 24.6               Layering: a reader cannot tell the operative plan from its   Governing-only reading path (~40
                    history.                                                     pages); the rest labelled record


   Reference implementations already exist and are not re-specified from scratch: the local auditor
   ( workspace/proactivity/local-candle-audit/audit_local_candles.py , runs on iyeni's Mac,
   CSVs never leave it) and the verdict tool ( workspace/proactivity/manifest-verdict/
   manifest_verdict.py ). Section 24.1 freezes their thresholds and reconciles their output with §2D;
   §12C/§16C already govern BA calibration and the vertical slice the same way. Where a tool and this
   section differ, this section governs and the tool is patched before use - never the reverse after data has
   been seen.

Anti-gaming rule for all of §24. Every threshold below is frozen before the artefact it judges exists.
Changing a threshold after viewing the artefact it would judge is prohibited: the change is a counted trial
(§24.3), the viewed artefact becomes non-evidence, and the step re-runs blind where blindness is possible.
This is the same rule §0B applies to the decision sheet, extended to the machinery that enforces it.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                      105 / 123
24.1 Audit-manifest verdict logic (Gate 0)

Inputs. One audit_manifest.json : a list of three entries, one per pair file ( AUD_USD_ , EUR_USD_ ,
 GBP_USD_M1_2010_to_present.csv ), produced locally by audit_local_candles.py . Required fields per
entry: file, bytes, sha256, header, header_matches_expected, rows, bad_rows, first_ts,
last_ts,         rows_per_year,              duplicates,           out_of_order,          invalid_ohlc,       flat_share,
tick_count{mean,max,zero_share,one_share},                                                                   close_range,
gaps{over_1m,over_60m,over_48h,max_gap_minutes,max_gap_ends_at} . A missing field is a FAIL, not
a default: the verdict tool must never guess a value the auditor did not measure.

Pass / flag / fail rules (per pair unless stated)

                                                                                                 FLAG (binds later
 Check                                               FAIL (blocking)
                                                                                                 stages)

 Manifest completeness                               Pair missing or duplicated; unrecognised    Extra unrecognised file
                                                     file presented as a pair                    (ignored, named)

 Header / schema                                      header !=                                  -
                                                     time,open,high,low,close,volume

 Hash pinning                                         sha256 absent; recomputed hash at          -
                                                     freeze time differs from manifest

 Row count                                            rows < 1,000,000 (expected                 -
                                                     ~5.7-6.1M for 2010-present M1)

 Defects: bad_rows, duplicates,                      Any one defect class > 0.1% of rows         Any defect > 0 at or below
 out_of_order, invalid_ohlc                                                                      0.1%: rows quarantined by
 (invalid = not low <= open,close <=                                                             timestamp, count reported
 high , or low <= 0 )                                                                            in every fold report

 Coverage per full year vs ceiling 374,400           Any non-edge year < 30% of ceiling          Year 30-50%: sparse era;
 min (260 weekdays x 1,440)                                                                      with/without pre-2014
                                                                                                 sensitivity becomes
                                                                                                 mandatory

 Range                                                last_ts before 2025-01-01 (no sealed        first_ts after
                                                     holdout exists)                             2010-02-01 (fold-1 fit
                                                                                                 window shrinks; recorded,
                                                                                                 not repaired)

 Flat bars / zero tick_count                         -                                            flat_share > 5% or
                                                                                                  zero_share > 2% :
                                                                                                 filler/stale check; tick
                                                                                                 features barred there

 Gaps                                                -                                            over_48h > 1,200
                                                                                                 (~830 weekend gaps
                                                                                                 expected) or max gap >
                                                                                                 10 days: missing stretch
                                                                                                 dated before freeze

 Cross-pair calendar                                 -                                           Start dates differ: common
                                                                                                 calendar starts at latest.
                                                                                                 End dates differ: holdout
                                                                                                 ends at earliest pair end

Thresholds from manifest_verdict.py , frozen here before any real manifest exists.

Forex Swing Forecasting ML Project Plan - Updated - research/education only                                          106 / 123
24.1 (continued). Verdict, frozen calendar, failure actions

Verdict algorithm

  fails, flags = [], []
  for pair in [AUD_USD, EUR_USD, GBP_USD]: apply table (24.1) -> fails/flags
  if fails: verdict = FAIL             # splits NOT frozen, exit non-zero
  elif flags: verdict = PASS_WITH_FLAGS # freeze, flags copied into registry
  else:       verdict = PASS
  write verdict.json {verdict, fails[], flags[], manifest_sha256,
                      tool_commit, decided_at_utc}   # always, even on FAIL



Output on PASS / PASS_WITH_FLAGS: splits_frozen.json
- Pinned identity: per pair file, sha256, bytes, rows, first_ts, last_ts copied from the
  manifest, plus the manifest's own SHA-256. Any later byte change in a CSV is dataset v2 (§2D): seal and
  all results void, new sealed period required. The freeze script re-hashes the files it can reach and refuses
  to freeze on mismatch; where files are local-only, iyeni re-runs the auditor and the new manifest hash
  must equal the frozen one.
- Calendar: 9 expanding folds, fit/calibrate/test by calendar year (fold i tests in 2015+i), decision-time
  assignment in UTC, with §2D overrides applied on top of the tool's draft calendar: training/feature
  construction ends 2024-12-31; sealed holdout events start 2025-01-01 and end at the earliest pair
   last_ts ; January 2026 rows are label-resolution tail only; rows after the freeze date are quarantined
  unopened. If the tool emits a holdout end beyond January 2026, the governing truncation wins and the
  discrepancy is logged, not silently accepted.
- Boundary rules recorded in the file, not re-decided: purge fit/calibrate events whose 48-trading-hour
  label window overlaps the next block; mirrored, same-timestamp cross-pair and shared
   event_group_id rows stay in one fold; preprocessing fit inside the fit slice only; warm-up feeds
  features, produces no events.
- Flags bind: every FLAG is copied into splits_frozen.json and the run registry (§24.3) with its
  consequence (e.g. mandatory pre-2014 sensitivity). A flag with no recorded consequence blocks the
  freeze.

Failure actions

 Failure                            Action - and what is forbidden

 FAIL: defects / coverage /         Fix or re-download the source data, re-audit from scratch, new manifest. Forbidden:
 range                              patching rows in place, lowering a §24.1 threshold, or freezing splits for the passing
                                    pairs and pooling later (EUR/USD slice may start on its own PASS per §2D; pooled
                                    training may not).

 Hash mismatch after freeze         Stop. Dataset v2 procedure (§2D). Forbidden: re-freezing the same calendar onto new
                                    bytes.

 Manifest never arrives             Gate 0 stays closed; no labels, features or event counts on real data. Design work
                                    only, under §24.4. This is the current state and the plan says so (§0C).




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                           107 / 123
24.2 Gate 0B cluster-counting algorithm

Question. Does the frozen §7A rule generate enough independent opportunities to test? §2D counts
clusters, §0B confirms the floor: >= 360 pooled clusters, decision times in 2010-2024, one floor, pair mix
diagnostic only. Counting is outcome-blind: the input event list contains no label, return, score or fill field,
and the counting script must fail if one is present - blindness enforced by schema, not by promise.

Definitions
- Event: one eligible §7A signal passing pre-model data-quality rules, with fields event_id, pair, side
  (+1 long pair / -1 short pair), decision_time_utc, window_end where window_end =
  decision time + 48 trading hours on the §7A trading calendar (weekends/holidays do not consume the
  window).
- USD direction: all three pairs quote USD per unit of foreign currency, so long pair = short USD.
   usd_dir = -side for AUD/USD, EUR/USD and GBP/USD alike. Same USD direction therefore means
  same pair side across pairs; opposite-side signals never merge, however much they overlap.
- Cluster: a maximal set of same- usd_dir events connected by overlapping half-open windows
  [decision_time, window_end) . Overlap is transitive through the chain: if A overlaps B and B overlaps
  C, all three are one cluster even if A and C are disjoint. Touching at exactly window_end is not overlap.

Algorithm (sweep line, O(n log n))

  events = load() # assert no label/return/score columns
  events = [e for e in events if 2010-01-01 <= e.decision_time < 2025-01-01]
  clusters = []
  for usd_dir in [+1, -1]:
      ev = sort([e for e in events if e.usd_dir == usd_dir],
                by=(decision_time, pair))       # deterministic tie-break
      cur, cur_end = [], None
      for e in ev:
          if cur and e.decision_time < cur_end:   # overlaps running cluster
              cur.append(e); cur_end = max(cur_end, e.window_end)
          else:
              if cur: clusters.append(cur)
              cur, cur_end = [e], e.window_end
      if cur: clusters.append(cur)
  pooled = len(clusters); verdict = PASS if pooled >= 360 else STOP


Worked check: EUR/USD long Mon 10:00 and GBP/USD long Tue 09:00 (windows overlap, both short USD) merge;
an AUD/USD short Tue 12:00 (long USD) starts its own cluster; a EUR/USD long Thu 11:00, after the first cluster's
extended end, starts a new one. Unit tests must cover transitivity, exact-touch non-overlap, weekend-spanning
windows, and opposite-direction non-merge before the real count is run.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                              108 / 123
24.2 (continued). Report format and stop rule

gate0b_report.json - required fields

 Field                                         Content

  verdict, pooled_clusters,                    PASS/STOP, the count, 360. The only pass/fail numbers on the page.
 floor

  raw_events,                                  Diagnostics: supply before de-duplication; mean/median/max cluster size. A
 events_per_cluster                            high raw count with few clusters is concentration, not supply.

  by_pair, by_year,                            Cluster counts (cluster assigned to its first event's pair/year for reporting
 by_usd_dir                                    only). Diagnostics; no per-pair or per-year floor exists (§2D deleted them).

  distinct_entry_weeks,                        Spread of opportunity over time; longest transitive chain. One episode
 max_cluster_span_days                         supplying a large share is reported, not rescued.

  attrition                                    Counts at each §7A stage: armed, triggered, expired, invalidated, data-
                                               quality rejected - so a STOP verdict shows where supply died.

  inputs                                       Dataset manifest SHA-256, §7A rule version, code commit, config hash,
                                               counting-script hash. A count without pinned inputs is not evidence.


Stop rule
- PASS (>= 360): proceed to labels and the slice/baseline order in §24.5. The report is committed to the
  registry before any label is computed; the timestamp order is itself auditable.
- STOP (< 360): Model 1 as specified does not proceed. Permitted responses, in order: (a) report the
  negative supply result and stop; (b) simplify the hypothesis in writing as a new programme with its own
  Gate 0B. Forbidden: loosening §7A parameters, lowering the 360 floor, splitting by pair to find a passing
  subset, extending into 2025, or counting raw events instead of clusters. Each forbidden move after
  viewing the count is exactly the manufacture-of-supply §7B prohibits.
- Boundary events: decision times in late December 2024 whose windows run into 2025 still count
  (counting uses no outcomes), but their labels may only resolve inside the sealed period under §2D rules;
  they are flagged boundary=true in the report so the endpoint denominator can exclude them
  deterministically.

   Why clusters, in one line: three simultaneous long-USD trades are one bet on the dollar, not three
   independent tests. The 360 floor prices that correlation in before any model exists to be flattered by it.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                             109 / 123
24.3 Run registry: schema and trial-budget enforcement

One registry (§2D): RUN_LEDGER.csv , append-only, committed to the repo. Every run that touches real
data - evidence or exploratory - gets a row before it executes. A result with no pre-registered row is non-
evidence by definition, however good it looks. Corrections are new rows referencing the old run_id ; rows
are never edited or deleted.

RUN_LEDGER.csv columns

 Group                                    Columns

 Identity                                  run_id (date + sequence), registered_at_utc, operator, purpose
                                          (one line, written before the run)

 Classification                            run_type : gate / evidence / exploratory / scope_violation; counted_trial
                                          (bool); trial_no (assigned only if counted)

 Pinned inputs                             dataset_manifest_sha256, splits_sha256, rule_version,
                                          code_commit, config_hash, seed (42 unless a counted variant)

 Scope                                     gate (0/0B/2/6/shadow...), pairs, folds, period ; holdout_touched
                                          (bool - true exactly once in the programme's life)

 Outcome                                   status (running/pass/fail/stopped), artefact_path, artefact_sha256,
                                          verdict ; endpoint fields only via the scorecard below


Trial-budget enforcement (budget 20, §0B confirmed)

  def register(run):                      # called by the run wrapper, not by hand
      if run.counted_trial:
          used = count(rows where counted_trial and programme == "model1_v1")
          if used >= 20: refuse("trial budget exhausted - hard stop")
          run.trial_no = used + 1
      append row with status=running      # before any data is read
      # wrapper refuses to start if dataset/splits hashes != frozen values


- What counts as a trial: any change to §7A parameters, features, threshold method, cost schedule, caps
  or fold structure after the relevant results have been viewed; any dormant-branch activation (§24.4); any
  §24 threshold change after viewing its artefact. Re-running identical pinned inputs to reproduce a number
  is not a trial - and must reproduce it exactly, or the discrepancy is itself a gate failure.
- Exploratory runs are unlimited but quarantined: run_type=exploratory , outputs watermarked non-
  evidence, and nothing learned from them may set a parameter in an evidence run without that parameter
  change counting as a trial. The budget's purpose is not to ration curiosity; it is to make selection bias
  countable.

One-page scorecard (per evidence run, sole authority for numbers)
Fields: run_id ; primary endpoint (net R at 2x costs per eligible opportunity, §2D denominator stated);
week-block bootstrap interval; eligible / taken / abstained / cap-blocked / blackout-blocked counts; 1x-cost
endpoint (descriptive); baseline ladder at equal coverage; per-pair/per-fold diagnostics (labelled
diagnostic); concentration check (§7B); flags carried from §24.1 and how each was discharged; verdict vs
the pre-registered gate rule. Any number quoted anywhere else must trace to a scorecard cell.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                     110 / 123
24.4 Scope-freeze enforcement logic

The scope freeze (§2D, §16B) failed as prose if it depends on willpower. This section makes it mechanical:
work is classified by gate, the registry wrapper checks classification, and dormant-branch work requires a
checklist that cannot be completed early because its inputs do not yet exist.

Allowed / forbidden by stage

 Stage                         Allowed                                        Forbidden

 Before Gate 0 PASS            Local audit; passive BA logger; reading/       Labels, features, event counts, any model
                               design; §24 tooling                            code path touching real CSVs

 Gate 0 PASS, before           BA calibration (§12C); outcome-blind §7A       Computing any label/return; threshold or
 0B                            event generation + §24.2 counting              feature selection

 Gate 0B PASS, before          EUR/USD vertical slice only (§16C): one        Other pairs; performance claims; changing
 Gate 2                        pair, 1H, one pre-2025 fold                    thresholds/features/costs from slice output

 Gate 2 PASS, before           Identical code extended to AUD/USD +           4H, Kronos, Model 2, broker build - design
 Gate 6                        GBP/USD; pooled Model 1; baselines;            documents only, no code, no tuning, no data
                               counted trials within budget                   peeks

 Gate 6 promote                Exactly one dormant branch unfreezes,          Parallel unfreezing; live capital before
                               chosen in writing; shadow (§24.5)              shadow gate passes

 Gate 6 kill                   Write-up of the negative result; new           Rescuing Model 1 by activating a dormant
                               programme proposal                             branch on the same data/seal


Unfreeze checklist - all six must be YES, with artefacts, before any Model 2 / Kronos /
4H work
- Gate 6 verdict recorded in the registry as promote, with scorecard hash (§24.3)?
- Sealed-holdout result reported separately and not pooled (§2D)?
- Branch chosen singly and in writing, with its own gate criteria frozen before its first run?
- Activation registered as a counted trial / new trial family with fresh outcome-blind counts where the rule
  differs (4H especially)?
- Model 1 code, config and data hashes frozen as the baseline the branch must beat at equal coverage?
- iyeni's explicit go recorded (dormant branches were kept at iyeni's direction; activating them is likewise
  iyeni's call)?

Violation handling
Work done outside its stage is not deleted and not hidden: it is registered as run_type=scope_violation ,
counts as a trial against the budget, its outputs are non-evidence, and any parameter it influenced must be
re-derived blind or the affected gate re-run. A second violation in the same stage pauses the programme for
a written review. The point is not punishment; it is that unrecorded exploration is indistinguishable from
selection bias, so the registry makes it recorded.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                              111 / 123
24.5 Evidence ladder: artefact, producer, verdict, consequence

Eight artefacts, in strict order. Each rung names who produces it, the rule that judges it, and what its verdict
unlocks or closes. No rung may be skipped, reordered, or judged by a rule written after it exists (§24 anti-
gaming rule). Indicative plan-rating effect is shown because iyeni asked what moves the rating; the gate
consequence is the binding column.

 #    Artefact                                Producer                        Verdict rule              Consequence

 1     audit_manifest.json +                  iyeni (local auditor);          §24.1 table; FAIL         DONE 2026-12-24: PASS
       verdict.json +                         verdict tool                    blocks, flags bind        WITH FLAGS (18.0M
       splits_frozen.json                                                                               rows, 0 faults, AUD flat
                                                                                                        5.6%; splits frozen, §0D).
                                                                                                        Rating 8.8 -> 8.9: data is
                                                                                                        real.

 2     spread_calibration.json                BA calibration (§12C),          Raise-only vs             DONE 2026-12-24:
                                              pre-2025 sampled                assumed schedule;         2,146,254 candles; EUR
                                              months                          p95 warnings              1.4 / GBP 1.8 / AUD 1.3
                                                                              recorded                  pips liquid frozen (§0D).
                                                                                                        No rung may use cheaper
                                                                                                        costs.

 3     gate0b_report.json                     §24.2 counting script,          Pooled clusters >=        DONE — PASS: 593
                                              outcome-blind                   360 (2010-2024)           pooled clusters vs 360
                                                                                                        floor (§0E); programme
                                                                                                        later stopped at the alpha
                                                                                                        gate (§0E).

 4    EUR/USD slice report.json               Vertical slice (§16C),          Golden vectors (§7A.      Gate 2 plumbing. Unlocks
                                              one fold                        7) exact; deterministic   pooled extension only; no
                                                                              rerun; counts             performance claim.
                                                                              reconcile with rung 3

 5    Baseline ladder scorecard               Take-all, equal-                Identical events/folds/   Defines what Model 1
                                              coverage random,                caps/costs; hurdle        must beat. A ladder that
                                              trend-only, logistic            locked before Model 1     already clears costs
                                              (§9B)                           runs                      reframes the programme.

 6    Model 1 alpha-gate scorecard            Pooled three-outcome            Primary endpoint at       Gate 6 promote/kill within
                                              LightGBM (§9C),                 2x costs (§2D) beats      10 trading days; silence =
                                              counted trials <= 20            ladder at equal           kill (§0B). PASS -> 9+.
                                                                              coverage;
                                                                              concentration check
                                                                              (§7B)

 7    Sealed 2025 holdout scorecard           One run, iyeni as seal          Identical endpoint        Confirms or refutes rung 6
                                              holder,                         formula, reported         out-of-sample. Failure
                                               holdout_touched                separately, never         here overrides a fold
                                              flips once                      pooled                    PASS.

 8    Shadow report (60 trading               Live bid/ask feed, no           Observed spreads/fills    Final gate before any
      days / 30 signals)                      capital; broker layer           within tolerance of       capital discussion. Also
                                              practice-only (§23)             §12B simulator;           the first rung that can
                                                                              stressed window           validate Model 2
                                                                              included                  geometry.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                 112 / 123
24.5 (continued). Ladder rules

- Order is evidence. Rung n+1 produced before rung n passes is exploratory by definition (§24.3),
  whatever it shows. The registry timestamps make the order auditable after the fact.
- Negative results are results. A STOP at rung 3, a ladder win at rung 5, or a kill at rung 6 each closes
  the programme honestly and cheaply - which is what the ordering is for. The write-up obligation (§24.4)
  applies equally to negative verdicts.
- Each rung's verdict is recorded before the next rung starts, with artefact hash in the registry.
  Verdicts are never revised in light of later rungs; a later failure supersedes, it does not rewrite.
- Calendar-bound rungs cannot be recovered. The passive BA logger and the shadow window run in
  real time. Starting them late delays rung 8 by exactly the delay; no backtest substitutes.
- Rating honesty. The indicative ratings in the ladder table reward evidence, not effort: the plan reached
  8.8/10 on design alone and 8.9/10 when rung 1 landed (§0D); no further design revision moves it. Only
  rungs 3, 6 and 7 do now.

   Current position on the ladder (2026-12-25, §0E): programme stopped at the alpha gate — see
   §0E final verdict. Historical position was: Gate 0 passed with flags and splits are frozen; spreads
   are calibrated raise-only and wider than assumed; the outcome-blind diagnostic killed the v1 depth cap
   and trend-pullback v2 is frozen with 1,514 raw pooled events. Gate 0B then passed with 593 clusters;
   baselines, Model 1 trials 1–3, generator #2 and shadow Stage A all failed their gates (§0E).


What each rung costs if it fails late
The ladder is ordered by cost-of-discovery. Data faults (rung 1) are minutes to find now and fatal if found
after training. Insufficient supply (rung 3) is a counting script now and a wasted model build later. Cost
realism (rungs 2 and 8) brackets the programme: assumed spreads are raised before labels freeze, then
observed spreads must confirm them before capital. The sealed holdout (rung 7) sits after the alpha gate
so that its single use is spent only on a configuration already worth confirming.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                        113 / 123
24.6 Governing-only reading path: the operative plan

Layering is managed, not denied: this plan is an operative core of about 41 pages wrapped in its own audit
trail. Nothing is deleted - traceability (165 mapped agent edits, confirmed decisions, logged tensions) is
worth keeping - but a builder, reviewer or future iyeni should be able to read only what is in force and miss
nothing binding. That set is:

 Read (in order)         What it binds                                                               Pages

 §0A, §0B, §0C,          Precedence, confirmed decisions, build order, evidence record + v2 freeze   3-7
 §0D

 §2D (both pages)        Endpoint, clusters, admission, costs, seal, scope, dormancy                 16-17

 §6B                     Canonical dataset, Gate 0, calibration, seal                                26-27

 §7A-§7A.6, §7A.7        Frozen signal/label contract + golden test vectors                          29-35, 37

 §7B                     Gate 0B supply, pooled inference, fragility discipline                      36

 §9C                     Model 1 three-outcome decision rule                                         44

 §11B                    Primary endpoint, purge, one ledger                                         49

 §12C (both pages)       BA spread calibration logic, raise-only                                     54-55

 §13B                    Admission, planned risk, drawdown, gaps                                     59

 §15A                    Kill, pause and promotion gates                                             62

 §16B, §16C (both)       Build order/scope freeze; EUR/USD slice logic                               64-66

 §21B                    Blocking checklist (artefact or no pass)                                    75

 §22B, §23.1             Dormancy terms for Model 2; broker layer placement                          90-91

 §24.1-§24.6             Evidence logic: verdict, clusters, registry, scope, ladder                  100-110


Total: 41 pages. If a statement outside this set conflicts with one inside it, the inside statement governs
(§0A precedence); the outside statement is history explaining how the rule arrived.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                  114 / 123
24.6 (continued). What is record, and maintenance rule

Historical / supporting material - read for rationale, never for instruction

 Material                           Why it stays

 §1, §2, §2A-§2C,                   Revision history: 165 agent edits mapped to applied/merged/tension. Proves no
 Appendices B-D                     confirmed decision was silently overturned.

 §3-§5, §5A                         Strategy rationale and ranked stack behind the §2D contract.

 §6, §6A, §7                        Data and labelling prose superseded in detail by §6B/§7A; still the plain-language
                                    explanation.

 §8, §9, §9A-§9B, §10               Feature/model background and Kronos evidence; decision rule is §9C, Kronos
                                    dormant.

 §11, §11A, §12, §12A-§12B          Validation/cost development; endpoint is §11B, cost identity is §2D (m-star deleted).

 §13, §13A, §14, §15, §16,          Risk, mathematics, kill-criteria and engineering background behind §13B/§15A/§16B.
 §16A

 §17-§21A                           Panel record, sources, defaults and earlier checklists; blocking list is §21B.

 §7A.8, §22-§22A, §23.2-            Fix log; Model 2 design (all 50 formulas, dormant); broker design (practice-only);
 §23.9, Appendix A                  amendments/terms/report template.


Maintenance rule
- New governing logic enters as a numbered contract section (like §24) and a row in the §24.6 reading
  path, in the same edit. A governing rule not on the path is a defect.
- Superseded prose is labelled superseded where it stands (§0A map updated in the same edit); it is not
  quietly edited to match, because the discrepancy is the audit trail.
- The reading path is re-counted at every revision. If the operative core grows past ~45 pages, the next
  revision must consolidate (rewrite governing sections, archive the layers they replace) rather than amend
  again. Layering was the right tool while decisions were moving; §0B confirmation means they have
  stopped.
- Page references in §24.6 are to this edition. Any future insertion before §24 must update them in the
  same edit; the contents page and §0A remain the fallback locators.

   Net effect of §24: the plan's three review problems each get machinery instead of commentary -
   evidence has a ladder with verdict rules (§24.1, §24.2, §24.5), scope has a mechanical check (§24.3,
   §24.4), and layering has a named operative core (§24.6). The document is longer; the plan a builder
   must hold in their head is 39 pages, and the next action is unchanged and singular: produce
   audit_manifest.json .




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                              115 / 123
Appendix A. Amendments A-01 to A-08, terms and report template

Congressional amendments from the earlier 30-agent review

 Amendment                           Concrete change                                                               Vote

 A-01 Regime-aware costs             Assumed session-dependent spread schedule (§12) plus slippage/swap            29–
                                     modelling, stressed to breakeven                                              1

 A-02 Causal DST/session             UTC canonical indexing, holiday/gap masks, fold-local normalisation           30–
 alignment                                                                                                         0

 A-03 Abstain/no-trade gate          Meta-filter for low liquidity, spread spikes, high uncertainty                27–
                                                                                                                   3

 A-04 Anti-overfit gate              Purged/embargoed walk-forward, sub-period sign consistency, benchmark-        28–
                                     relative expectancy                                                           2

 A-05 Tokenizer/horizon              Zero-shot/ablated Kronos check before committing GPU hours                    26–
 sanity                                                                                                            4

 A-06 Baseline-first escalation      Simpler baselines logged before Kronos head complexity                        29–
                                                                                                                   1

 A-07 Covariance USD                 Cap net USD delta across the three pairs; scale down as correlations spike    28–
 budget                                                                                                            2

 A-08 Shadow-to-micro rollout        Drift alerts, feed-lag checks, max-drawdown kill switches before live         30–
                                                                                                                   0


A-02, A-01 and A-04 are non-negotiable prerequisites before model training. Amendment A-09 (1-minute
base data, §6) and the fifty improvements (§18) extend this set; where they are stricter, they govern. The
22 December 2026 data revision (§6) supersedes A-09's bid/ask assumption: the base layer is iyeni's
single-series files and costs are assumed, not observed.

Key terms
• Alpha: excess return relative to a benchmark or market beta. Walk-forward: repeatedly train on a past
  window and test on the next unseen window.
• Purging/embargo: removing training samples whose label windows overlap evaluation, plus a stated
  gap after test blocks in CPCV reuse.
• Spread/slippage: bid–ask difference (assumed by schedule in training, §12; observed only in shadow/
  live); expected vs actual fill price difference. Implementation shortfall: arrival-reference to fill-price cost,
  decomposed and labelled assumed in historical work.
• Sharpe/Sortino, maximum drawdown: risk-adjusted return (total vs downside volatility) and largest
  peak-to-trough equity fall.
• Triple barrier: profit, stop and time-expiration barriers; label by first touch. Meta-labelling: primary rule
  chooses side, secondary model filters/sizes.
• Effective sample size: (Σw)²/Σw² over uniqueness weights — the honest denominator for complexity
  claims.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                       116 / 123
Experiment report template
Every experiment report contains: config hash, data snapshot hash, fold table, raw and effective event
counts, class/timeout rates, calibration summary, coverage–risk curve, cost table (1x descriptive, 2x sole
primary endpoint; no m-star), ablation table against the §9 ladder and placebos, trial-registry count, DSR/
MinTRL, and a plain-language verdict against the pre-registered kill criteria. Negative results are archived
in full.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                         117 / 123
Appendix B. Revision log (1 of 2): Strategy, Model 1 ML, Neural
Model 2, Data, Costs

Each of the fifty adjudicated edits, mapped to its disposition. Merged means duplicates across panels were
applied once, in the section named. Partial/tension means the edit conflicted with an accepted or confirmed
decision: the decision was kept and the tension recorded (2A).

 Edit    Change                                                               Disposition

 S1      Freeze executable trend-pullback pseudocode; timeout                 Applied - 7A
         separate

 S2      Equal-coverage baselines; kill rule at 2x costs                      Merged - 9B, 11A, 15A

 S3      Inner-only calibration/threshold on expected net R;                  Applied - 9B
         coverage floors

 S4      Portfolio risk section before validation                             Applied - 13A

 S5      Defer Model 2/Kronos until Model 1 gate passes                       Partial/tension - gated in 5A, 22A; deferral not adopted
                                                                              (2A)

 M1      Nested selection; purge/embargo; inconclusive low-                   Merged - 9B, 11A
         coverage folds

 M2      Freeze signal/labels/execution; loss not capped at 1 ATR             Merged - 7A, 13A

 M3      Feature dictionary; data contract; drop raw tick volume              Merged - 6A, 9A

 M4      Three baselines at equal coverage; expectancy not AUC                Merged - 9B

 M5      Declare pooled model; seed stability; gate challengers               Applied - 9A, 5A

 N1      Trade-through fills; expectancy per signal; worse-fill               Merged - 12A, 22A (tightens 22.8)
         sensitivity

 N2      Nested purged stacking; provenance; pairing freeze                   Applied - 22A

 N3      Small frozen grid; per-cell recalibration; occupancy log             Partial/tension - 22A; tighter envelope proposed, not
                                                                              adopted

 N4      50-row registry; family weights; mandatory ablations                 Merged - 22A (tightens 22.3, 22.6)

 N5      Hard risk layer; shadow gate; manual kill switch                     Merged - 13A, 22A

 D1      Blocking audit gate; signed manifest; research-only if               Applied - 6A
         unproven

 D2      Canonical resampling; 55-bar full hour; no forward-fill              Applied - 6A (reconciled with 0.8 eligibility gate)

 D3      M1 label path; stop-first ties; gap fills; 2x all costs              Merged - 7A, 12A

 D4      Fold freeze; purge by label end; Parquet; run manifest               Merged - 11A, 16A

 D5      Sequence Kronos/Model 2 behind gates; one batch pipeline             Applied - 5A, 6A

 C1      Mid reconstruction; executable-side barriers; spread once            Merged - 7A, 12A

 C2      Next-M1 fills; stop-first; trade-through limits                      Applied - 12A

 C3      Versioned shared cost ledger; era sensitivity                        Applied - 12A

 C4      1x-3x grid; breakeven multiplier/formula; combined stress            Applied - 12A

 C5      Net-EV acceptance; spread/ATR cap; falsifiable shadow                Merged - 9B, 12A
         gate




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                         118 / 123
Appendix B. Revision log (2 of 2): Validation, Risk, Microstructure,
Software, Governance

 Edit    Change                                                          Disposition

 V1      Outer folds evaluation only; no pooled-OOF tuning               Applied - 11A

 V2      Fold manifest; purge/embargo definitions                        Applied - 11A

 V3      Append-only trial ledger; DSR demoted if incomplete             Applied - 11A, 16A

 V4      Sealed holdout freeze; one opening; inconclusive rule           Applied - 11A

 V5      Numeric gates; clustered bootstrap; futility; staging           Merged - 11A, 15A

 R1      Portfolio budget: 2 concurrent, 1.0% / 0.75% caps               Applied - 13A

 R2      Sizing formula; 0.5% cap; ban Kelly/confidence sizing           Applied - 13A (Kelly may only reduce; ban logged)

 R3      Drawdown breakers; kill switches; simulate breakers             Applied - 13A

 R4      Weekend rules; Friday entry ban; gap stress                     Applied - 13A

 R5      Joint portfolio simulation; tail/clustering report              Applied - 13A

 X1      Shared simulator; executable-side triggers; trade-through       Merged - 12A

 X2      Session-bucket spread table; separate stress; swap              Merged - 12A

 X3      Canonical time module; rollover/Sunday entry bans               Merged - 6A, 12A

 X4      News blackout -30/+15; regime-split reporting                   Applied - 12A

 X5      Session features; tick-count percentile; USD cap                Merged - 9A, 13A

 W1      Frozen data contract; Parquet cache; fail loudly                Merged - 6A

 W2      One config; lockfile; append-only run log                       Applied - 16A

 W3      Shared code path; technically sealed holdout                    Merged - 11A, 16A

 W4      Golden M1 fixture; leakage/property tests; CI                   Applied - 16A

 W5      Defer Model 2/Kronos behind flags; compute budget               Partial/tension - 5A, 22A; specs stay binding (2A)

 G1      Scope freeze; Gates 0-6; deferred appendix                      Partial/tension - gates in 5A; appendix move not adopted

 G2      Kill/pause/promotion gates; cut order; timeboxes                Merged - 15A, 5A

 G3      Decision/experiment registry; holdout governance                Applied - 16A, 11A

 G4      Data contract; assumption register with expiry                  Merged - 6A, 16A

 G5      Evidence checklist, blocking vs parked                          Applied - 21A




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                   119 / 123
Appendix C. Revision round 2 log (1 of 2): Strategy, ML, Neural,
Data, Costs

All 50 edits mapped. Applied = in force as proposed. Merged = duplicate/conflicting proposals
consolidated once in the governing section named. Partial - tension = compatible part applied; remainder
conflicts with iyeni’s confirmed decisions and awaits iyeni (§2C, §21B).

 ID      Edit                                                         Status              Where

 S1      Gate 0B blocking event supply, fallback only                 Applied             7B

 S2      Delete parallel 4H, park challengers                         Partial - tension   7B,16B: dormant, not deleted (confirmed)

 S3      Pooled inference, block resampling, concentration rule       Applied             7B,9C

 S4      Deterministic sizing/admission, cap contradiction            Merged              13B resize rule

 S5      Fragility report-only, new trial family if changed           Applied             7B

 ML1     Three-outcome pooled LightGBM, expected net R                Applied             9C

 ML2     Admission ranking, uncensored reporting                      Merged              13B,9C (resize, not full-size-only)

 ML3     Defer 4H/Kronos/Model 2 until Gate 3                         Merged              16B,22B

 ML4     Collapse calibration/abstention/coverage to one rule         Applied             9C

 ML5     Fixed sizing deliberate, scaled sizing = trial               Applied             9C,13B

 N1      Freeze Model 2 geometry, delete grid variants                Partial - tension   22B: v1 overlay; confirmed grid parked

 N2      50 formulas as families, shrinkage, event count              Applied             22B

 N3      Ridge benchmark gate before neural stages                    Applied             22B

 N4      Portfolio arbitration before Model 2                         Merged              13B,22B

 N5      One frozen Model 2 contract, shadow-only                     Applied             22B

 D1      Canonical dataset, eligibility, Gate 0 table                 Applied             6B

 D2      Executable-price barriers, gap outcomes                      Merged              12B

 D3      Bounded BA calibration before label freeze                   Merged              6B raise-only recent floor

 D4      Admission when caps bind, never downsize                     Merged              13B (resize chosen, see 2C)

 D5      Freeze downstream scope, assign 2026                         Merged              6B,16B,22B

 C1      One frozen cost contract/function, financing                 Applied             12B

 C2      Executable fills once, rollover bucket                       Merged              12B

 C3      m-star break-even frontier, gate >=2, fragile cells          Applied             12B

 C4      Historical assumptions vs shadow pass/fail, seal             Merged              6B,12B,16B

 C5      Cap precedence and resizing, 0.25% floor                     Merged              13B




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                     120 / 123
Appendix C. Revision round 2 log (2 of 2): Validation, Risk,
Microstructure, Software, Governance

 ID      Edit                                                          Status              Where

 V1      Sole primary endpoint per eligible opportunity                Applied             11B

 V2      Seal post-2024, assign 2026, freeze calibration               Merged              6B

 V3      Unified purge/embargo, frozen baseline coverage               Applied             11B

 V4      Deterministic admission, gates on traded portfolio            Merged              11B,13B

 V5      One run table, delete CPCV/PBO, defer challengers             Merged              11B,16B

 R1      Deterministic admission, resize, skip rules                   Merged              13B

 R2      Delete redundant aggregate cap                                Partial - tension   13B: kept as assertion (confirmed caps)

 R3      Planned risk and USD direction defined once                   Applied             13B

 R4      Drawdown response 2%/5%/10%                                   Applied             13B

 R5      Gap loss realised, excess reported, entry block               Merged              12B,13B

 MS1     Executable fills, blackouts, weekend, financing               Merged              12B

 MS2     News rule, stressed-window shadow pass                        Partial - tension   12B,16B: -30/+15 kept (confirmed)

 MS3     One owner per cost layer, delete duplicates                   Applied             12B

 MS4     Causal sizing caps, USD sign, skip floor                      Merged              13B (floor 0.25%, not 0.10%)

 MS5     Model 2/Kronos to appendix, delete latency detail             Merged              16B,22B; 12B deletions

 SW1     Vertical slice first, no challenger code pre-gate             Applied             16B

 SW2     Lockfile, single-thread, hashed snapshots, manifest           Applied             16B

 SW3     Gate artefact/threshold/stop, exploratory label               Applied             16B

 SW4     Passive BA logging day one, 60d/30 signals veto               Applied             16B,21B

 SW5     Full-size-only admission, delete aggregate cap                Partial - tension   13B: resize + cap kept (see 2C)

 G1      Scope freeze and kill rule, parked annex                      Merged              16B,22B

 G2      One ledger RUN_LEDGER.csv, one scorecard                      Applied             11B

 G3      Primary endpoint per taken trade, blanks, kill                Merged              11B: per-opportunity endpoint governs

 G4      Seal integrity, 2026 assignment, calibration timing           Merged              6B

 G5      Replace-not-add, defaults with owner/date, delete cap         Partial - tension   16B applied; cap kept (confirmed)


Panels: S Strategy and signal, ML Model 1 ML, N Model 2 neural, D Data, C Costs and execution, V Validation, R Risk
and portfolio, MS Microstructure, SW Software and build order, G Governance. Source record: forex-plan-revision-
round-2.md (100 agents, 2026-12-24). Deletions in force: binary meta-label and win-probability expected R, per-pair
models/thresholds, separate abstention band and coverage gate, CPCV/PBO requirements, model-specific resampling
paths, 0.8/55-minute bar rules, duplicate cost deductions and sensitivity tables, latency/tick diagnostics, Model 2 delay-
entry and pre-gate staged neural training, separate governance artefacts, passive-diagnostic event counts, post hoc
fragility rescue language.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                    121 / 123
Appendix D. Revision round 3 log (1 of 2): Strategy, ML, Neural,
Data, Costs
100 agents, 50 edits, 2026-12-24. Applied = in force in §2D. Merged = substance applied in combined form. Partial -
tension = compatible part applied; the rest conflicts with iyeni's explicit requests or confirmed decisions and is left for
iyeni, not silently overturned.

 ID      Edit                                    Disposition        Where / why
 S1      Delete 4H challenger entirely           Partial -          Kept dormant at iyeni's confirmed decision; no build/trials
                                                 tension            before Gate 6 (§2D)
 S2      Delete Model 2, Kronos, 50              Partial -          Kept dormant; iyeni explicitly requested all-50 weighting (§2D)
         formulas                                tension
 S3      Freeze endpoint denominator pre-        Applied            §2D endpoint; blocked events 0R in N
         selection
 S4      Gate 0B cluster count, one floor        Applied            §2D; per-pair minima deleted
 S5      Caps only from Gate 5, uncapped         Partial -          Caps are part of portfolio endpoint; deterministic admission
         research                                tension            instead (§2D)
 ML1     Regressor replaces 3-outcome            Partial -          Conflicts round-2 contract + Governance retention; iyeni's call
         classifier                              tension
 ML2     One pooled decision rule only           Applied            §2D Model 1 discipline
 ML3     Delete calibration as modelling step    Partial -          No per-pair/threshold search; calibration only to form expected
                                                 tension            R
 ML4     Deterministic admission; delete         Partial -          Admission applied; confirmed caps kept whole
         1.0% cap                                tension
 ML5     Freeze bar; low coverage is a result    Applied            §2D Gate 0B / discipline
 N1      Model 2 dormant and undesigned          Partial -          Design kept, fully dormant, no influence pre-Gate 6
                                                 tension
 N2      Delete Model 2 open decisions/grid      Partial -          Grid parked, not a pending decision (§2D)
                                                 tension
 N3      Single re-entry trigger after Gate 6    Applied            §2D dormant branches
 N4      Fresh pre-registration on revival       Applied            §2D dormant branches
 N5      Ridge first, veto/reduce only overlay   Merged             Ridge comparator first; neural all-50 kept behind it
 D1      Canonical dataset freeze, seal tail     Applied            §2D canonical dataset
 D2      Delete §12C; demote §23 to              Partial -          §12C/§23 kept per iyeni; one-way no-rescue rule applied
         plumbing                                tension
 D3      Delete M2/Kronos/4H specs,              Partial -          As S1/S2: dormant, not deleted
         backlog para                            tension
 D4      One canonical store, deterministic      Applied            §2D canonical dataset
         caches
 D5      Minimum Gate 0; slice starts earlier    Applied            §2D canonical dataset
 C1      One cost identity, half-spread each     Applied            §2D costs
         side
 C2      Delete m-star everywhere                Applied            §2D; supersedes §12B m-star gate/reporting
 C3      Delete §12C recalibration               Partial -          Raise-only, never reprices or rescues a gate
         machinery                               tension
 C4      Report 1x descriptive, 2x endpoint      Applied            §2D costs; template fixed
         only
 C5      Close cost blanks before Gate 0B        Applied            §2D costs




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                   122 / 123
Appendix D. Revision round 3 log (2 of 2): Validation, Risk, Broker,
Software, Governance

 ID      Edit                                                Disposition         Where / why
 V1      Endpoint arithmetic: pooled sums, 1R=0.5%           Applied             §2D endpoint
 V2      Folds strata only; week-cluster uncertainty         Applied             §2D endpoint
 V3      Deterministic allocation rule                       Applied             §2D admission
 V4      One append-only run registry                        Applied             §2D registry
 V5      Delete 4H challenger outright                       Partial - tension   As S1
 R1      Delete cap stack; binary fixed-size rule            Partial - tension   Binary/no-resize applied; confirmed caps kept
 R2      Deterministic admission, no queueing                Applied             §2D admission
 R3      Blocked opportunities score 0R in N                 Applied             §2D endpoint
 R4      No drawdown halt in research/practice               Applied             §2D broker/anti-censoring
 R5      Defer variable sizing; one admission ledger         Applied             §2D admission/broker
 B1      Defer broker layer to a stub                        Partial - tension   §23 kept as design per iyeni; no build pre-Gate 6
 B2      Anti-censoring: no P&L kill switch                  Applied             §2D broker
 B3      Collapse lifecycle to unlock paragraph              Partial - tension   Design kept; build only after unlock amendment
 B4      Shadow BA only cost evidence; no duplicates         Applied             §2D costs/broker
 B5      One predeclared broker unlock blank                 Partial - tension   No further broker work before Gate 6 amendment
 SW1     Hard scope freeze: slice only to Gate 2             Applied             §2D scope freeze
 SW2     Delete dormant branches, one-page appendix          Partial - tension   As S1/S2
 SW3     Slice is plumbing only, no claim                    Applied             §2D scope freeze
 SW4     Single unfreeze ladder                              Merged              Gate 2 pooled extension; rest after Gate 6 verdict
 SW5     Cut active plan to slice + pooled Model 1           Merged              §17/§18 body deleted; one active path (§2D)
 G1      Delete dormant challengers; scope freeze v1         Partial - tension   Freeze applied; deletions are iyeni's call
 G2      Close blank loophole before Gate 0B                 Applied             §2D scope freeze
 G3      Revival expensive, non-contaminating                Applied             §2D dormant branches
 G4      Live broker out of scope; practice only             Applied             §2D broker
 G5      One-page post-Gate 6 backlog, titles only           Partial - tension   Specs kept dormant instead of titles-only

Panels: S Strategy and signal, ML Model 1 ML, N Model 2 neural, D Data, C Costs and execution, V Validation, R Risk
and portfolio, B Broker layer, SW Software and build order, G Governance. Source record: forex-plan-revision-
round-3.md. Deletions in force this round: m-star gate and reporting, per-pair Gate 0B minima, per-taken-trade/per-
pair/per-fold endpoint variants, secondary pass/fail rules, cost-multiplier sensitivity beyond 1x/2x, separately sealed
derived datasets, separate manifest/ledger/scorecard prose, research/practice drawdown halts, variable/partial sizing
before Gate 6, P&L-dependent kill-switch halts in scored windows, and the historical §17/§18 debate/improvements
body. Tensions for iyeni: delete versus keep-dormant for Model 2 + 50 formulas, Kronos and the 4H challenger;
regressor versus three-outcome Model 1; caps inside versus outside the research endpoint; §12C/§23 depth.
Confirmed caps and the frozen §7A rule are unchanged.




Forex Swing Forecasting ML Project Plan - Updated - research/education only                                                   123 / 123
