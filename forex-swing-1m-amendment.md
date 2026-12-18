# Amendment A-09 — 1-Minute Base Data from Approximately 2014

## Decision

Use 1-minute candles as the **storage, labeling, and execution-cost base layer** for AUD/USD, EUR/USD, and GBP/USD from approximately 2014 to late 2026. Do **not** feed raw 1-minute sequences directly into Kronos, and do not train the swing model on every 1-minute bar.

Assuming a five-day, 24-hour trading week, the theoretical maximum is roughly **4.8–4.9 million 1-minute bars per pair** over approximately 2014 to late 2026. The audited total after holidays, illiquid periods, and feed gaps will be lower and provider-dependent; **4.3–4.6 million bars per pair** (about **13–14 million rows across the three pairs**) is a planning estimate only. State the exact start/end dates and let the data audit establish the count.

## Why

1. **Barrier resolution:** One-minute data resolves most first-touch ordering for the +2.0×ATR / −1.0×ATR triple barrier that would otherwise be ambiguous inside 1H/4H candles.
2. **Execution realism:** Session-, volatility-, and rollover-dependent spread and slippage curves can be estimated at the timescale at which costs actually change.
3. **Event supply:** CUSUM or another event filter can select swing candidates from a much larger history without forcing the model to learn from every redundant minute.

## Non-negotiable qualifications

- **Rows are not independent samples.** Overlapping triple-barrier labels, shared USD exposure across the three pairs, and a limited number of macro regimes mean that the effective sample size is far below 13 million. Purging, embargoing, sample-uniqueness weighting, and sub-period consistency checks remain mandatory.
- **Mid-price OHLC is not enough for execution claims.** Prefer separate bid and ask 1-minute candles. If only a single OHLC series is available, it may be used for labeling, but spread and slippage must be modeled separately, and the results must not be described as executable fills.
- **One-minute data does not remove all intra-bar ambiguity.** If both barriers are touched within the same 1-minute candle, mark the event as ambiguous and either exclude it, assign the conservative outcome, or resolve it with tick data. Report how often this occurs.
- **ATR stays on the swing timeframe.** Compute ATR from completed bars on the chosen decision timeframe (for example, 1H or 4H), not from 1-minute bars. Treat Yang–Zhang volatility as optional until its daily/open-gap assumptions are explicitly adapted to 24-hour FX bars and it passes an ablation. The 1-minute series determines when barriers were touched; it does not redefine the size of a swing.
- **The vertical barrier uses trading time.** Define expiration in trading hours or bars, and state explicitly how weekends, holidays, and feed gaps are handled.

## Data architecture

Store immutable raw data and derived layers separately, partitioned by pair and year:

```text
data/raw_1m/pair=EURUSD/year=2014/*.parquet
data/raw_1m/pair=EURUSD/year=2015/*.parquet
...
data/derived_15m/
data/derived_1h/
data/derived_4h/
data/events/                  # CUSUM/event timestamps
data/labels/                  # triple-barrier outcomes and touch times
data/features/                # decision-time features only
data/kronos_features/         # cached embeddings or forecast features, by checkpoint/version
```

Minimum 1-minute schema:

```text
timestamp_utc          # bar open time, explicitly documented
pair
bid_open, bid_high, bid_low, bid_close
ask_open, ask_high, ask_low, ask_close
tick_volume            # if supplied; do not treat as traded volume
source                 # provider/broker/feed identifier
quality_flags          # stale, zero-range, gap, holiday, rollover, suspect spike
```

If the source supplies only one OHLC series, store it as `open/high/low/close`, record whether it represents bid, ask, or mid prices, and add a separate spread model. Never silently mix feeds or timestamp conventions.

Derived 15m/1H/4H bars must be built only from completed 1-minute bars. A decision made at time `t` may use only bars that had fully closed by `t`.

## Labeling rule

For each event at decision time `t`:

1. Compute ATR from completed decision-timeframe bars available at `t`.
2. Anchor barriers to the executable entry price (see improvement 2 below), not to an undefined `close_t`. For a long-side label, set the profit barrier at `entry + 2.0 × ATR` and the stop barrier at `entry − 1.0 × ATR`. For a short-side label, mirror them: profit at `entry − 2.0 × ATR` and stop at `entry + 1.0 × ATR`.
3. Scan subsequent **1-minute** bars until the first barrier touch or the vertical expiration.
4. Record `label`, `touch_time_utc`, `holding_trading_minutes`, `holding_clock_minutes`, `exit_reason`, and `ambiguous_same_minute`.
5. Apply execution costs consistently. If bid/ask prices are used for entry and exit, the spread is already reflected in those prices and must not be deducted again; add only slippage, commission, and financing/rollover where applicable. If a single price series is used, apply the modeled spread and slippage at entry and exit using the cost curve for that pair, session, volatility regime, and rollover state.
6. Compute concurrency and average sample uniqueness from the actual label start and end times, and pass uniqueness as `sample_weight`.

The implementation must avoid a naive event-by-event Python scan over millions of bars. Use Numba, vectorized chunking, or an equivalent first-touch algorithm, and unit-test it against a slow reference implementation on a small slice.

## Learning inputs

- **Tabular baseline/head:** Event-level features from completed 15m/1H/4H bars, the cross-pair USD proxy, BER/BP (once formally defined), cyclical session features, volatility regime, and cost-state features known at decision time.
- **Kronos:** Use resampled candles, not raw 1-minute history. Context length is checkpoint-specific (for example, Kronos-mini supports 2,048 candles, while Kronos-small/base support 512; verify against the pinned checkpoint). At a 512-candle context, 15m bars cover about 5.3 trading days, 1H bars about 21.3 trading days, and 4H bars about 85.3 trading days, where a trading day is 24 hours; because weekends are absent from the sequence, 512 4H bars span roughly 17 calendar weeks. Choose the timeframe whose context matches the swing horizon, then run the A-05 zero-shot/ablation sanity check before extracting embeddings at scale.
- **Embedding availability check:** Before committing to “frozen Kronos embeddings,” verify that the chosen Kronos checkpoint and code path actually expose hidden states. If they do not, use sampled forecast paths or quantiles as features, or fork the model code deliberately. Do not assume that an embedding API exists.

## Validation changes

- Define walk-forward folds by event decision time.
- Purge any training label whose outcome window overlaps the validation or test window.
- Purging is mandatory: drop any training sample whose label window overlaps validation/test. In addition, state the embargo explicitly: in walk-forward evaluation, any gap between training end and test start is a pre-registered conservatism of stated length; in CPCV-style fold reuse, embargo training samples immediately after each test block for at least the maximum label horizon in trading time.
- Report results by pair, year, session, and volatility regime; a pooled average alone is not sufficient.
- Report the event count, ambiguous-label rate, average uniqueness, turnover, cost in R-multiples, net expectancy, profit factor, Sharpe/Sortino ratios, Brier score, log-loss, pinball loss, PSR, and DSR, with the number of trials logged.
- Keep a final untouched holdout period. Do not use it for feature, threshold, timeframe, or checkpoint selection.

## Data-hygiene tests

Add these to the existing leakage and cost tests:

1. Timestamps are monotonic, unique per pair and source, and explicitly stored in UTC.
2. The bar timestamp convention (open time versus close time) is documented and tested.
3. Weekend, holiday, DST, and rollover gaps are masked rather than forward-filled as tradable bars.
4. Zero-range, stale, duplicated, and suspect-spike candles are flagged, with counts reported by pair and year.
5. Bid prices do not exceed the corresponding ask prices; negative or implausible spreads are quarantined.
6. Resampled OHLC values reconcile with the underlying 1-minute bars within a stated floating-point tolerance.
7. Shifting future 1-minute bars does not change any feature, event, ATR value, or cost estimate available at decision time.
8. Same-minute double-barrier touches are counted and handled according to the documented rule.

## Revised build order

1. **Data audit first:** Confirm the provider, bid/ask availability, timestamp convention, timezone/DST handling, gaps, and exact row counts from 2014 onward.
2. **One-minute store and resampling:** Build partitioned Parquet files, quality flags, and causal 15m/1H/4H derivatives.
3. **Event and label engine:** Implement CUSUM/event sampling, decision-timeframe ATR, 1-minute-resolved first-touch labels, ambiguity handling, and uniqueness weights.
4. **Costs:** Build session-, volatility-, and rollover-dependent spread and slippage curves, with a conservative fallback if bid/ask history is unavailable.
5. **Baselines:** Establish a LightGBM/logistic-regression classification hurdle on event features using purged walk-forward validation. Use Ridge only for an explicitly defined regression target, not as an undefined classification baseline.
6. **Kronos check:** Verify embedding or forecast-feature extraction on a small slice, choose the resampled timeframe based on horizon and context length, run the A-05 ablation, and then cache the resulting features.
7. **Head and risk layer:** Add the calibrated LightGBM/linear head, abstention gate, Ledoit–Wolf USD variance cap, and PSR/DSR reporting.
8. **Shadow rollout:** Add drift, feed-lag, spread-spike, and drawdown kill switches before any live capital is used.

## Open decisions before implementation

- Which data provider will be used, and whether true bid/ask 1-minute history is available back to approximately 2014.
- The decision timeframe: 15m, 1H, or 4H.
- The ATR period and timeframe.
- The vertical barrier length, expressed in trading hours.
- The long/short labeling convention.
- Formal definitions and formulas for BER and BP.
- Whether Kronos will supply hidden-state embeddings, sampled forecast features, or both.

## Fifty improvements from the three-agent debate

Three reviewers — quantitative/statistical rigor, data engineering/execution realism, and ML/Kronos feasibility — debated this amendment. Their disagreements were adjudicated as follows: tick data is used selectively (ambiguity, spreads, execution validation), not as the default modeling input; advanced methods (CPCV, GARCH, fractional differentiation, entropy, meta-labeling, fine-tuning) are deferred behind phase gates rather than added upfront; tradability filters and conservative ambiguous-label handling are adopted, with filtered and unfiltered cohorts both reported so the selection effect stays visible; and pre-registration/trial logging are treated as mandatory, because they are cheap and prevent the most common failure mode. The fifty resulting improvements are:

### Estimand, labeling, and execution

1. **Define the estimand and no-edge base rate.** The primary estimand is P(profit barrier first | event, side, features at decision time), with stop-first and timeout as competing outcomes. Under a driftless random walk with +2×ATR / −1×ATR barriers and no timeout, profit-first probability is 1/(1+2) = 33.3%, not 50%; report every model against that base rate and the empirical timeout-adjusted base rate.
2. **Use executable-side barrier logic.** A long enters at ask and exits on bid (profit tested against bid high, stop against bid low); a short enters at bid and exits on ask (profit against ask low, stop against ask high). Anchor barriers to the executable entry price and state the convention everywhere `close_t` was previously ambiguous.
3. **Specify entry timing and latency.** A signal from a bar closing at `t` fills no earlier than the first tradable quote after `t` plus a stated latency assumption (for example, next 1-minute open). Test 0-, 1-, and 5-minute latency scenarios, including missed/rejected fills; never assume the signal close is a fill price.
4. **Add a gap-through-barrier fill rule.** If price gaps through a stop or target, fill at the first subsequently available executable price, not the barrier price. Flag weekend, holiday, news, and feed-outage gap-throughs separately.
5. **Treat timeout as an outcome with a payoff.** Close timeouts at the first tradable price after expiration and record realized net R. Report the full decomposition: P(target), P(stop), P(timeout), and mean net R within each class. Never drop timeouts or score them as zero.
6. **One event, one label.** Each event contributes one labeled observation with a pre-assigned side, or the task is explicitly three-class/competing-risk. If mirrored long/short rows are ever generated, they share an `event_group_id`, stay in the same fold, and are never counted as independent samples.
7. **Fully specify CUSUM and the event budget.** Define the input series (default: completed decision-timeframe log returns, not raw 1-minute returns), threshold `h` in volatility units, reset rule, cooldown/minimum separation, causal side assignment, maximum concurrent labels, and target events per pair per year. Report event counts and class balance by pair, year, and session before training; tuning `h` counts as a trial.
8. **Make ATR and horizon coherent.** Specify the ATR estimator (Wilder vs. simple mean), period, warm-up, weekend-gap handling, and price vs. log space. Justify +2/−1 multipliers jointly with vertical barrier `T` and report the timeout rate; if timeouts dominate, barriers are too wide for the horizon, or vice versa.
9. **Add a decision-time tradability mask.** An event is tradable only if the quote is fresh, spread is below a pre-registered cap relative to stop distance/ATR, tick activity is sufficient, and it is outside excluded rollover/holiday windows — using only information available at decision time. Log rejected events with reasons and report filtered and unfiltered cohorts.
10. **Handle ambiguous touches conservatively in the primary result.** Same-minute double-barrier touches are assigned the conservative outcome in the headline result, or excluded only with best-case/worst-case sensitivity bounds alongside. Report ambiguity rate by pair, year, session, volatility regime, and rollover/news state.

### Validation and statistical rigor

11. **Compute effective sample size and cross-pair concurrency.** Report raw events, sum of uniqueness weights, effective sample size `(Σw)² / Σw²`, and distinct weeks/months/regimes spanned, per fold and overall. Compute concurrency across all three pairs jointly (shared USD factor), normalize weights within each training fold, state how uniqueness interacts with class weights and calibration, and justify model complexity against effective, not raw, sample size.
12. **Write the exact walk-forward protocol.** Pre-specify expanding vs. rolling window, fold length, refit cadence, purge rule, and embargo direction/length. All preprocessing — normalization, BER/BP statistics, fractional-differentiation `d`, GARCH parameters, embedding PCA, calibration, cost curves — is fit inside each training fold only. Hyperparameter search uses nested purged validation within training data, never the test fold.
13. **Use CPCV/PBO once, as a diagnostic.** Run combinatorial purged cross-validation once on the frozen final configuration to estimate the out-of-sample performance distribution and probability of backtest overfitting. It complements walk-forward plus untouched holdout and is never used for model selection.
14. **Keep a complete trial registry for deflated inference.** Log every evaluated configuration — timeframe, ATR period, multipliers, `T`, CUSUM threshold, feature set, model, hyperparameters, Kronos checkpoint, abstention threshold — including abandoned ones. Compute DSR from the variance of trial Sharpe ratios with an effective-trials adjustment; pre-register the primary configuration and metric before touching the holdout.
15. **Add a calibration protocol.** Calibrate probabilities (Platt, isotonic, or temperature scaling, chosen by event count) on a purged validation slice disjoint from training and test. Report multiclass log-loss, Brier score with reliability/resolution decomposition, and reliability by probability decile, pair, and regime, plus recalibration cadence and a calibration-drift alert.
16. **Choose abstention by expected net R, with coverage–risk reporting.** Select the trade/no-trade threshold on validation data using calibrated probabilities, class-conditional payoffs, and cost state — not a fixed 0.5. Report the coverage–risk curve, threshold stability across folds, and a minimum-trades floor below which expectancy/Sharpe/profit factor are flagged unreliable.
17. **Evaluate a strict baseline ladder on identical events and folds.** In order: unconditional barrier base rates; momentum and mean-reversion rules; regularized logistic regression; LightGBM tabular; Kronos-only; tabular + Kronos. Same events, labels, folds, costs, and abstention rules for every rung.
18. **Require null models and placebo tests.** Include always-long/always-short rules, random-entry placebos with matched holding-time/cost distribution, label-shuffle/block-permutation tests, and a shuffled-Kronos placebo. Kronos is retained only if tabular + Kronos beats both tabular-only and the shuffled placebo, with a confidence interval on the difference.
19. **Use dependence-aware uncertainty intervals.** Confidence intervals for net expectancy, profit factor, and Sharpe come from a stationary/block bootstrap over calendar time (block length at least the maximum label horizon) or week-clustered robust standard errors. Flag profit factor as unstable when the loss count is small.
20. **Simulate at portfolio level.** Report results with explicit rules for simultaneous positions, no pyramiding unless specified, maximum concurrent trades, net USD delta cap, margin use, and capital allocation. Compute Sharpe/Sortino/drawdown on the time-indexed equity curve with stated annualization, never on pooled event R-multiples.
21. **Fix regimes ex ante and run era stress slices.** Define volatility/trend regimes from training-fold quantiles or decision-time rules, never full-sample quantiles. Report performance by regime with event counts, plus pre-declared stress slices (for example, 2015 CHF-shock spillovers, 2016 Brexit referendum, 2020 COVID volatility, 2022 rate-shock USD trend) and a leave-one-era-out check.
22. **Stress costs and report the breakeven multiple.** Report net expectancy at 1.5×, 2×, and 3× spread/slippage, under stressed rollover spreads, and the breakeven cost multiple where expectancy reaches zero. A result that dies at 1.5× costs is not robust.

### Features, Kronos, and modeling scope

23. **Audit every feature point-in-time; ban undefined BER/BP from the MVP.** Each feature needs a formula, inputs, units, lookback, availability lag, missing-data rule, and normalization scope. BER and BP stay excluded until formally defined, then must pass leakage tests and an ablation to remain.
24. **Cap and freeze the v1 tabular feature set.** Roughly 30–50 features: multi-horizon log returns, ATR percentage, realized/range volatility, candle body/range position, distance from moving averages, session encodings, cross-pair returns/USD proxy, spread/cost state, and regime indicators. Exclude raw price levels; fit any scaling inside the training fold.
25. **Specify cross-pair synchronization and the USD proxy.** Publish the proxy formula and weights, require all inputs from bars completed by decision time, join with point-in-time/as-of logic and a maximum staleness limit, and mark cross-pair features unavailable rather than forward-filling a stale pair indefinitely.
26. **Add local-session and rollover features.** Supplement UTC cyclical encodings with minutes since/to London, New York, Tokyo, and Sydney boundaries in local time, DST-mismatch flags, and minutes to/from rollover, since UTC hour alone changes meaning across DST transitions.
27. **Time-box a Kronos feasibility spike and pin the checkpoint.** On one pair/timeframe, verify checkpoint access, input requirements, runtime, determinism, and whether hidden states are extractable without forking; choose exactly one primary route (embeddings, sampled-forecast features, or tokenizer codes) and record rejected routes. Pin model, tokenizer, revision/hash, repository commit, license, parameter count, and maximum context.
28. **Specify the Kronos FX input contract.** State bid/ask/mid OHLC, handling of missing volume/amount, timestamp fields, and causal normalization window. Do not feed broker tick counts as if they were exchange traded volume; run a sensitivity check for volume omitted vs. tick-volume supplied, and do not pool tick volume across providers/eras without normalization or ablation.
29. **Address Kronos pretraining contamination.** Document pretraining sources and cutoff if available. If overlap with the FX evaluation period cannot be ruled out, label historical Kronos results potentially contaminated, emphasize post-cutoff/untouched-holdout performance, and do not compare Kronos vs. tabular as if both had identical information histories.
30. **Tie Kronos forecasts to the label and quantify sampling error.** If sampled paths are used, set forecast length from the vertical barrier/decision timeframe and derive label-relevant features: fraction of paths hitting +2×ATR before −1×ATR, timeout frequency, terminal-return and excursion quantiles, and path dispersion. Pre-register sample count, temperature, top-p, and seed policy; report Monte Carlo standard error and runtime per 1,000 events.
31. **Cap embedding dimensionality before the head.** Specify pooling, reduce with PCA or a regularized projection fit only on each training fold, and cap the Kronos block at a pre-set size (for example, 32–64 features) for the first head. Report embedding dimension, storage per event, and head feature count relative to effective sample size.
32. **Defer quantile regression to Phase 2 with a defined target.** State exactly what the 10/50/90 quantiles predict, enforce non-crossing outputs, and score pinball loss plus empirical/conditional coverage and interval width against unconditional and volatility-scaled baselines. If conformal wrapping is used, use a time-series-aware variant and state its assumptions.

### Data engineering and execution realism

33. **Maintain a provenance and licensing manifest.** For each raw batch record provider, feed/product, broker/liquidity source if known, download date, native timezone, price type, symbol mapping, precision, licence/retention constraints, row count, timestamp range, and SHA-256 checksum. Preserve original downloads unchanged before Parquet conversion.
34. **Define a canonical FX trading calendar.** Specify the trading week/day, 17:00 New York rollover boundary, Sunday open, Friday close, holidays, and illiquid periods. Generate an expected-minute calendar per pair and classify every missing minute as weekend, holiday/illiquidity, provider gap, DST artefact, or unexplained.
35. **Pin timestamp/interval semantics and audit source-timezone conversion.** Store half-open intervals `[bar_start_utc, bar_end_utc)` plus `available_at_utc`; document open- vs. close-time stamping; record native timezone/DST rule (UTC, fixed EST, broker EET/EEST) and test conversion around March and October/November DST changes, including duplicated/missing local hours.
36. **Store only measurable spread fields.** Do not derive minute spread from bid/ask OHLC extremes, which need not be simultaneous. Where quote/tick data exists, store open/close and ideally min/max/time-weighted spread; otherwise label close-to-close spread an approximation. Likewise, bid≤ask invariants apply to matched fields/closes, with separate plausibility checks for highs/lows.
37. **Fit cost curves point-in-time.** Estimate spread, slippage, and regime cost curves only from data before each fold (or a trailing window ending before it). Never fit costs on the full 2014–2026 sample and apply them retrospectively.
38. **Model slippage asymmetrically.** Separate stop-market slippage, target/limit fills, market exits, and gap-throughs; do not assume symmetric slippage or price improvement without broker evidence. Report breakeven additional slippage in pips and R-multiples, with slippage as a state-conditional distribution, not a constant.
39. **Handle historical rollover/swap honestly.** Record long/short swap by pair and date where available, including triple-swap day and rollover boundary. If unavailable, run bounded sensitivity scenarios instead of applying current swap rates to the whole history.
40. **Detect stale/synthetic bars and quarantine bad ticks.** Flag repeated OHLC, zero tick volume/range, and unchanged quotes, distinguishing inactivity from provider forward-filling, and state whether stale bars can trigger events, update features, or touch barriers. Quarantine crossed/locked quotes, inverted OHLC, reverting spikes, and implausible spreads with reason codes; report results with and without suspect bars, never delete silently.
41. **Validate against an independent/execution-venue feed.** For an overlapping period, compare close differences, spread distributions, missing minutes, session patterns, and triple-barrier label agreement against a second provider or intended broker. Reserve final validation for the execution-venue feed where feasible; if tick data is available for a subset, use it to estimate ambiguous-label error.
42. **Specify resampling anchor and completeness.** State the 15m/1H/4H anchor (UTC midnight, New York 17:00, or other), require minimum constituent-minute coverage, and store `constituent_minutes`, `expected_minutes`, first/last source timestamps, and `is_complete`. Generate only the primary timeframe plus at most one pre-registered challenger for the MVP.
43. **Turn hygiene checks into pass/fail data-quality gates.** Gate on completeness vs. expected calendar, duplicate rate, crossed-quote rate, stale-bar rate, unexplained-gap length, spread quantiles, OHLC invariant failures, and ambiguous-label rate, by pair/year/session. A failed gate quarantines the partition and blocks downstream training until reviewed.
44. **Version schema, datasets, and corrections; ingest idempotently.** Carry `schema_version`, `dataset_version`, `source_snapshot_id`, and transformation-code version; use explicit Arrow types (for example, `timestamp[us, tz=UTC]`), documented null semantics, and a published `quality_flags` code table. Ingest idempotently on `(pair, source, timestamp_utc)`, write partitions atomically behind a manifest, and preserve corrected/superseded records as new versioned snapshots with changelogs rather than overwriting history. Specify target file/row-group size, sort order, and compression instead of partitioning by habit.

### Delivery, governance, and scope control

45. **Specify label-engine correctness, performance, and price tolerance.** Chunk by pair/time with an overlap halo at least the maximum label horizon, use deterministic parallelism, benchmark events/second and memory, and property-test against brute force on random slices covering equality touches, gaps, expiration boundaries, stale bars, and ambiguous minutes. Store integer micro-units or define a touch tolerance from quoted precision; record pip/point size and four- vs. five-decimal pricing.
46. **Pre-declare a sensitivity surface and limit the experiment matrix.** Evaluate a small grid over ATR multipliers, `T`, and decision timeframe (one primary plus at most one challenger), report the full net-expectancy surface with intervals, prefer parameter plateaus over isolated peaks, and enter every grid point, timeframe, and checkpoint choice in the trial registry.
47. **Pre-specify non-stationarity and adaptation rules.** Compare expanding vs. rolling training and optional recency weighting as pre-declared, trial-counted variants. Define drift monitors (feature distribution, calibration error, realized vs. predicted barrier rates) and exact retraining/recalibration triggers; prohibit ad hoc refits after drawdowns unless pre-specified.
48. **Set compute, storage, and tuning budgets from a benchmark.** Benchmark ingestion, labeling, tabular training, and Kronos extraction on a fixed slice, then extrapolate to all pairs/years. Record Parquet and Kronos-feature sizes, CPU/GPU hours, memory ceiling, cache-invalidation rules, maximum rerun time, per-family hyperparameter trial caps, search spaces, and inner time-split procedure.
49. **Freeze MVP scope; defer the advanced stack behind gates.** MVP is one primary timeframe, a one-pair smoke test before three pairs, tabular baselines, one Kronos route, purged walk-forward validation, and conservative costs. Qlib integration, ZakOth LSTM baselines, GARCH, fractional differentiation, entropy features, meta-labeling, and Kronos fine-tuning/LoRA wait until the relevant phase gate passes and each addition earns its place by ablation.
50. **Adopt kill criteria, pre-registration, reproducibility, and live-parity checks.** Before final evaluation, freeze data hash, code/config versions, seeds, primary metric/configuration, and holdout period with an access log; archive negative results in full. Stop Kronos work if tabular + Kronos does not beat tabular-only by the pre-set minimum effect after costs across a majority of folds, and shelve the strategy rather than adding complexity if baselines cannot beat base-rate/momentum/mean-reversion references net of conservative costs. In shadow mode, build bars through the same code path as the backtest, synchronize clocks, log quote/order timestamps, reconcile simulated vs. broker/demo fills, and predefine acceptable divergence before increasing size. This remains research/education; no profitable outcome is promised or implied.

## Research addendum — external sources checked 2026-12-18

The following points come from papers, project documentation, and data-source audits found online. They supplement the fifty improvements above; where a source is a vendor/commercial audit or a single study, treat its numbers as context to verify on this project's own data, not as settled facts.

### Kronos specifics to pin down

- Kronos is a two-stage system: a tokenizer quantizes OHLCV/amount K-lines into hierarchical discrete tokens (Binary Spherical Quantization), and a decoder-only Transformer forecasts those tokens autoregressively. It was pre-trained on over 12 billion K-line records from 45+ exchanges. The widely quoted "+93%" figure is a relative RankIC improvement over general time-series foundation models, **not** 93% directional accuracy; the document must never cite it as accuracy.
- Published checkpoints: Kronos-mini (4.1M parameters, 2,048 context, Kronos-Tokenizer-2k), Kronos-small (24.7M, 512 context), Kronos-base (102.3M, 512 context), all with Kronos-Tokenizer-base except mini; Kronos-large (499.2M) weights are not publicly available. Tokenizer and checkpoint must be pinned together.
- The predictor's required inputs are `open/high/low/close` plus historical and future timestamps; `volume` and `amount` are optional. For spot FX, the default should therefore be to omit volume/amount or supply tick activity only as a sensitivity variant, since there is no centralized traded volume.
- Probabilistic forecasting is controlled by sampling parameters (`T`, `top_p`, `sample_count`); these belong in the experiment registry with Monte Carlo error reporting (see improvement 30).
- The upstream fine-tuning/backtest pipeline is explicitly a demonstration, not a production trading system, and excludes portfolio optimization, transaction costs, slippage, and market impact. This project must supply those layers itself and must not inherit demo backtest numbers as evidence.

### Labeling, uniqueness, and validation evidence

- Overlapping triple-barrier labels share future returns, so effective sample size is the sum of average uniqueness, far below row count. In one multi-market replication (crypto, equity ETFs, FX majors; ~20,000 bars each), mean average uniqueness for FX was about 0.41, i.e. effective N ≈ 41% of raw labels. Use this only as a planning prior; compute the project's own number.
- The same replication found uniqueness corrections (sequential bootstrap / weighting) shrank the in-sample-to-out-of-sample overfit gap and stabilized feature importances, but did **not** improve out-of-sample discrimination (naive bagging won log-loss). Therefore treat uniqueness weighting and sequential bootstrap as variants to ablate, not as guaranteed improvements, and judge them on calibration/expectancy as well as discrimination.
- Deflated Sharpe needs five inputs — observed Sharpe, track-record length, skewness, kurtosis, number of effectively independent trials, and variance of trial Sharpes — and also yields a minimum track record length for significance. Report MinTRL alongside DSR; if the available history is shorter than MinTRL for the claimed Sharpe, say so plainly. Cluster correlated trial return series to estimate effective trials rather than guessing.
- DSR/PBO correct for selection bias and non-normality only. They do not fix look-ahead, feed bias, or unrealistic costs, so they sit downstream of the data/execution gates, not instead of them.

### Intraday FX predictability and costs

- A 2026 study of Decision Tree/Random Forest/XGBoost intraday direction models across 40 assets (including 10 FX pairs, 1-minute data, 2022–2023, walk-forward, Bayesian tuning) reframed the target as "will the move exceed transaction cost?" over 1–30 minute horizons, optimized an F-beta score with beta = 0.10 (precision over recall), and still found only a limited subset profitable after realistic costs; FX was harder than stocks, exotics weakest, and the best horizon sat at the edge of the tested grid. Two transferable ideas: (a) add an auxiliary cost-exceedance label or precision-at-coverage metric so the model is rewarded for moves that clear costs, and (b) if the chosen horizon/timeframe sits at the edge of the searched grid, extend the grid or flag the result as boundary-limited rather than optimal.
- Classic intraday FX research reaches the same warning from the other direction: technical-rule predictability that looks strong at zero transaction cost can disappear entirely at realistic costs and trading hours. Report breakeven transaction cost per trade (improvement 22) as a headline number, not a footnote.
- Scheduled macroeconomic announcements are first-order drivers of intraday FX volatility and volume; announcement timing explains much of the apparent time-of-day/day-of-week volatility seasonality, and price adjustment to the surprise component is largely complete within minutes while volatility/volume stay elevated longer. Add a point-in-time economic-calendar layer: minutes to/from CPI, NFP, FOMC, ECB, BoE, and RBA events as decision-time features; surprise values only after release; and a separate announcement-window cohort (or abstention rule) in evaluation, since barrier touches and spreads in those windows are not comparable to quiet periods.

### Data-source failure modes

- Dukascopy is a candidate free source of tick-level bid/ask history (reported back to roughly 2003), but delivery can intermittently return an **empty result for a valid window**. If a pipeline caches that empty answer, it permanently bakes multi-day holes into history. Ingestion must retry empty windows, never cache emptiness as truth, chunk requests small, raise timeouts, and reconcile row counts against the expected-minute calendar (improvements 34 and 43) before accepting a partition.
- Weekend gaps are a material execution risk, not a curiosity: one audit of ~1.9M EUR/USD 1-minute bars (2021–2026) reported a median weekend gap of 5.4 pips, about 31% of weekends gapping over 10 pips, and a 99th percentile above 127 pips. Verify on this project's pairs/period, and use the resulting distribution in gap-through-stop stress tests (improvements 4 and 22) and in any decision to hold positions over weekends.
- Tick "volume" from FX feeds is a count of quote updates/prints, not traded size. Rename it `tick_count` in schemas and features so nobody later treats it as money volume.

### Uncertainty and foundation-model auditing

- Standard conformal prediction assumes exchangeability, which autocorrelated, regime-shifting FX data violates; coverage can degrade sharply under distribution shift, and weighted/adaptive variants only partially repair it. If conformal intervals are used (improvement 32), use a time-series-aware weighted/adaptive method, monitor rolling and conditional coverage by pair/regime/session, and describe intervals as empirically calibrated, not guaranteed.
- Pretraining contamination in time-series foundation models is an active research problem: evaluation series may appear in pretraining corpora directly or as near-duplicates under rescaling/rewindowing, and corpus documentation is often incomplete. One audit on a verifiable benchmark found the membership-associated performance gap small, but that does not clear Kronos on FX. Keep improvement 29: document corpus/cutoff as far as possible, emphasize post-cutoff or untouched holdout results, and rely on the tabular-vs-Kronos ablation rather than zero-shot claims.

### Sources

- Kronos project documentation and model zoo (tokenizer, checkpoints, context lengths, optional volume/amount, sampling parameters, fine-tuning disclaimer): https://pypi.org/project/kronos-model-arch/
- Sample uniqueness and sequential bootstrap replication, including FX effective-N and discrimination results: https://daru.finance/research-review/lopez-de-prado/sample-uniqueness-and-bootstrapping
- Intraday ML transaction-cost study summary (cost-exceedance target, F-beta precision focus, FX difficulty): https://scienmag.com/machine-learning-meets-reality-why-most-intraday-trading-strategies-die-at-the-brokers-fee/
- Computational learning for intraday FX at realistic transaction costs (Dempster et al.): https://www.jbs.cam.ac.uk/wp-content/uploads/2020/08/wp0030-1.pdf
- Dukascopy empty-window failure mode, gap audit, and weekend-gap distribution: https://fxabsolute.com/best-free-forex-data-sources
- High-frequency effects of U.S. macro releases on FX prices/volume (Federal Reserve IFDP): https://www.federalreserve.gov/pubs/ifdp/2004/823/ifdp823.htm
- Deflated Sharpe Ratio summary (inputs, MinTRL, scope limits): https://www.convexpi.ai/papers/348d22a1-2e7c-4673-a5e3-bc290044c49b
- Kernel-based optimally weighted conformal time-series prediction (non-exchangeability, weighted coverage): https://arxiv.org/html/2405.16828v3/
- Pretraining contamination in time-series foundation models (audit design and small membership gap on one benchmark): https://arxiv.org/abs/2611.35071

## Train / validation / test split specification

Do **not** use a random or shuffled split, and do not split by row count. Split chronologically by event decision time, because overlapping triple-barrier labels, shared USD exposure across pairs, and regime persistence make random folds leak.

### Recommended structure

- **Warm-up:** Exclude the initial period needed for the longest feature lookback, ATR, CUSUM state, and Kronos context. Warm-up data may feed features but produces no training events.
- **Development period (about 85% of calendar time):** Expanding-window walk-forward evaluation. Each fold fits on the past, calibrates/selects thresholds on a later validation slice, and tests on the next unseen block.
- **Final holdout (about 15% of calendar time):** The most recent period, untouched until the configuration, primary metric, and kill criteria are frozen. It is used once for final reporting, never for feature, timeframe, checkpoint, threshold, or hyperparameter selection. If Kronos pretraining cutoff is known, prefer a holdout after that cutoff; if it is unknown, label holdout results as potentially contaminated for Kronos comparisons.
- **Calibration slice:** Inside each fold, reserve the most recent 6–12 months before the test block for probability calibration and abstention-threshold selection. Those events are excluded from model fitting for that fold. If events are sparse, lengthen the slice rather than calibrating on a handful of trades.
- **Test blocks:** 12 months by default. Use 6-month blocks only if each block still contains enough effective events/trades to estimate expectancy and calibration; otherwise fewer, longer folds beat many noisy ones.

### Illustrative calendar for 2014 to late 2026

| Stage | Fit (train) | Calibrate / select threshold | Test |
|---|---|---|---|
| Fold 1 | 2014–2018 | 2019 | 2020 |
| Fold 2 | 2014–2019 | 2020 | 2021 |
| Fold 3 | 2014–2020 | 2021 | 2022 |
| Fold 4 | 2014–2021 | 2022 | 2023 |
| Fold 5 | 2014–2022 | 2023 | 2024 |
| Final holdout | 2014–2023 | 2024 | 2025–late 2026 |

Exact boundaries must be set from the audited data start/end dates and event counts, then frozen in the experiment registry. In later folds, earlier test years may enter training because they are in the past relative to the new test block; model selection across folds is still counted in the trial registry and deflated inference.

### Leakage rules at every boundary

1. Assign each event to a fold by decision time, then **purge** any training/calibration event whose label outcome window overlaps the next validation/test block. A training label must end before the evaluation block begins.
2. Keep mirrored long/short rows, same-timestamp cross-pair events, and any `event_group_id` members in the same fold.
3. Fit all preprocessing inside the training part of each fold: normalization, BER/BP statistics, fractional-differentiation order, GARCH parameters, embedding PCA/projection, feature selection, cost curves, and regime quantiles.
4. Tune hyperparameters with nested purged time splits inside training data only. The calibration slice selects calibration/abstention; the test block selects nothing.
5. In CPCV-style fold reuse, embargo training samples immediately after each test block for at least the maximum label horizon in trading time. In pure walk-forward, any extra gap between training end and test start is a pre-registered conservatism, not a substitute for purging.
6. Report, for every fold and the holdout: calendar span, raw events, effective sample size, class/timeout rates, trades after abstention, and net expectancy with dependence-aware intervals. A fold with too few effective trades is reported as inconclusive, not averaged away silently.

### Expanding vs. rolling window

Default to expanding training windows for statistical power. As one pre-declared, trial-counted variant, compare a rolling window (for example, the most recent 6 years) to test whether older regimes hurt under non-stationarity. Do not search many window lengths and report only the best; that search belongs in the trial registry and DSR calculation.

## Small details, defaults, and missing specifications

The items below are the kind of detail that otherwise gets decided silently by whoever writes the first script. Defaults are starting points to confirm or change explicitly in the experiment registry — changing any of them after seeing test results counts as a trial.

### Default configuration to confirm

| Setting | Default | Note |
|---|---|---|
| Primary decision timeframe | 1H | One challenger only (15m or 4H), pre-registered |
| Bar anchor | New York 17:00 rollover day | State anchor for 1H/4H resampling; do not mix anchors |
| ATR | ATR(14), Wilder smoothing, decision timeframe | Warm-up excluded from events |
| Barriers | +2.0×ATR target / −1.0×ATR stop | Anchored to executable entry price |
| Vertical barrier | 48 trading hours | Report timeout rate; revisit only via sensitivity surface |
| CUSUM threshold | `h = 1.0 ×` trailing daily σ equivalent, on decision-timeframe log returns | Tune only inside training folds; count as trial |
| Event cooldown | Minimum 4 decision bars between events per pair | Prevents near-duplicate clusters |
| Primary metric | Net expectancy in R after conservative costs | Secondary: calibration (log-loss/Brier), coverage, drawdown, DSR |
| Minimum evidence | Pre-set minimum effective trades per fold/holdout | Below it, result is "inconclusive," not zero |
| Random seed | 42 everywhere, logged per run | GPU nondeterminism documented if exact reruns differ |
| Risk per trade (simulation) | Fixed fractional, stated % of equity, with net USD delta cap | No Kelly sizing until calibration is proven out-of-sample |
| Weekend holding | Explicit yes/no per configuration | If yes, gap-through and swap stress tests are mandatory |

### Definitions and conventions still to write down

- **Primary signal / event side:** What assigns long vs. short before labeling — CUSUM direction, a momentum/mean-reversion rule, or a three-class model? Meta-labeling only makes sense once the primary side rule exists.
- **Label encoding:** `+1` target first, `−1` stop first, `0` timeout, plus realized net R for every class. Store both; classification metrics use the label, expectancy uses realized R.
- **R definition:** 1R = initial stop distance in price terms converted to account currency at entry, including the spread actually paid. State pip value, contract size, account currency, and conversion rate source/time for AUD/USD and GBP/USD P&L.
- **Order types assumed:** Market entry after latency, stop-market exit, limit target exit, market timeout exit. If limit target fills assume price improvement or partial fills, that needs broker evidence; default is no improvement.
- **Commission and financing:** Per-lot commission, minimum ticket charge, swap long/short, triple-swap day, and margin/leverage limits for the intended venue and jurisdiction. Retail leverage caps differ by country and change the feasible position size.
- **BER and BP:** Still undefined. Until formulas exist, they are excluded (improvement 23). When defined, each needs units, lookback, lag, and a one-line economic interpretation.
- **USD proxy weights:** Publish the exact formula. Equal-weighted average of the three pairs' log returns (sign-adjusted) is a defensible default; DXY-style weights are a different, trial-counted variant.
- **Session boundaries:** London/New York/Tokyo/Sydney open-close in local time, holiday calendar source, and how half-days (for example, Christmas Eve, New Year's Eve) are treated in the expected-minute calendar.
- **Economic calendar source:** Provider, timezone, revision policy (actuals get revised), and point-in-time rule: scheduled time known in advance, surprise known only after release, revised values never backfilled into history.

### Data and feature hygiene details

- **Missing-feature policy:** No silent forward-fill across gaps. Each feature declares: maximum staleness, imputation (none/median-from-training-fold/flag-only), and whether a missing value blocks the event.
- **Outlier clipping:** Winsorization/clipping thresholds fit on training fold only, stored with the model, and applied identically in shadow/live.
- **Class imbalance:** Report target/stop/timeout rates per fold. Default is no oversampling/SMOTE on overlapping time-series events; class weights, if used, interact with uniqueness weights and calibration as specified in improvement 11.
- **Feature lag table:** One row per feature with lookback, availability lag, and the exact bar it becomes usable. The future-shift leakage test runs against this table.
- **Kronos future timestamps:** When sampling forecast paths, generate future timestamps on the trading calendar (skipping weekends/holidays), not naive calendar increments, and record how the model handles the compressed-time gap.
- **Kronos batching:** Batch prediction requires identical history/prediction lengths; padding/truncation rules for events near data start or gaps must be explicit, and padded events flagged.
- **Determinism:** Pin library versions (Python, Polars/Pandas, LightGBM, PyTorch), record GPU/CPU model, and accept that GPU sampling may not be bit-reproducible — report seed variance instead of pretending exactness.

### Evaluation and reporting details

- **Statistical power check:** Before training, estimate how many effective trades are needed to distinguish the minimum worthwhile expectancy from zero at the observed R variance. If the design cannot reach it, widen events/horizon or downgrade claims in advance.
- **Error analysis:** For the final configuration, inspect worst losses and false positives by session, announcement window, spread state, and regime. Look specifically for losses concentrated in rollover/news/weekend gaps — those are execution-model failures, not signal failures.
- **Report template:** Every experiment report contains: config hash, data snapshot, fold table, event/effective counts, class rates, calibration plot data, coverage–risk curve, cost-stress table, ablation table, trial-registry count, and a plain-language verdict against the pre-registered kill criteria.
- **Assumptions register:** One page listing every assumption (feed = executable quotes, swap = scenario bounds, latency = next minute, etc.), who owns it, and what evidence would change it.
- **Decision log:** Date, decision, alternatives rejected, and reason — especially for timeframe, provider, Kronos route, and any change after seeing validation results.

### Operations, safety, and governance details

- **Secrets and API keys:** Broker/data credentials live in a secrets manager or environment variables, never in the repo, notebooks, or this document. Paper/demo keys separate from live keys.
- **Kill switches with numbers:** Maximum daily loss, maximum drawdown from peak, spread-spike halt, feed-staleness halt (no new bar for X minutes), and clock-drift halt — each with a stated threshold and who/what can reset it.
- **Retraining cadence:** Fixed schedule (for example, monthly refit on expanding window with recalibration) decided in advance. Emergency refits after drawdowns are prohibited unless the drift trigger in improvement 47 fires.
- **Shadow duration:** Minimum shadow/paper period and minimum shadow trade count before any live discussion, with fill reconciliation divergence limits from improvement 50.
- **Backups and retention:** Raw downloads and manifests backed up separately from derived data; derived data is reproducible from raw + code + config, and that claim is tested by rebuilding one partition from scratch.
- **Licensing check:** Data-provider terms for storage, derived works, and redistribution; Kronos/model licences; and any restriction on using broker demo data for research. Record conclusions in the provenance manifest.
- **Legal/tax note:** This is a research project, not investment advice. Live trading, if ever considered, needs its own review of jurisdiction, leverage rules, tax treatment, and broker terms — none of which this plan decides.
- **Ownership and timeline:** Named owner for data, labeling/validation, Kronos spike, and reporting; a dated milestone per phase gate; and a budget line for data, compute, and storage so "free" sources' engineering time is visible.
