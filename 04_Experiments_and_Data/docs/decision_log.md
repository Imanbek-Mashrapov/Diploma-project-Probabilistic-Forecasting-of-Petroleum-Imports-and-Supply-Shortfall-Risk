# Decision log

Every change to cleaning rules, thresholds, targets, evaluation or model settings gets a dated entry with its reason.
Settings live in `config/settings.yaml`; this file records why they are what they are.

## 2026-11-24: rules v1.0 frozen for Phase 3

**Status:** frozen provisionally. The supervisor has not yet reviewed the cleaning rules and tier thresholds (open issue 3 in
`Results/phase2/unresolved_issues.md`). Any change after that review gets a new entry and a new `modeling.rules_version`,
and all Phase 3 stages are rerun.

### Data and cleaning (unchanged from Phase 2)
- Cleaning, unit-value checks and tier rules are exactly those in `docs/methodology.md` and the `screening` and `quality`
  blocks of `config/settings.yaml`, dataset version 1.0.0, snapshot 2026-11-02.
- Targets: gasoline proxy (`gasoline`, HS 271011+271012) and distillates (`middle_incl_blends`, HS 271019+271020).
- Series: the 44 Tier 1 and Tier 2 series from `Datasets/research/country_product_coverage.csv` train the global models;
  the 22 Tier 1 series are evaluated.

### As-of rule
- An observation is visible at origin month M only if its `first_released` is on or before the last day of M.
  Every target row has a release date, so the median-lag fallback in the proposal was never needed.
- `first_released` comes from the current record. For months that were revised, it is the release date of the revision,
  so the rule is conservative (it can hide data that existed earlier in another form, never the reverse). The values
  themselves are the latest vintage, so revision effects are not yet measured; this needs a second snapshot.
- External indicators are shifted by release delays: Brent, GPR and Russia GPR 1 month; exchange rates and CPI 2 months.
- Shock events enter features only from `announced_date` (or `start_date` when no announcement date exists), and only
  while known to be active at the origin. The exposure share used to decide which countries an "EXPOSED" event touches
  is computed from the 12 months before the event, some of which may not have been released at announcement. The effect
  is limited to which series get a shock feature, not its timing.
- The published `uv_relative` uses a centred 13-month median, which looks into the future. It is never a feature. The
  model uses `uv_asof`: the latest visible Brent-deflated unit value against the median of the last 12 visible months.

### Targets and tasks
- Targets are `log1p(mass) − level`, where the level is the mean log mass of the last 12 visible months (at least 6).
  A series is skipped at an origin if its last visible month is more than 36 months old.
- Horizons count from the origin month: months 1, 3 and 6 after it, plus the mean of months 1-3 (`sum3`). Because of
  publication lag, a horizon-1 forecast is usually 3-4 months past the last visible observation. This is the honest,
  real-time definition.
- Shortfall probability uses the `sum3` forecast and the as-of baseline (same three calendar months over the previous three
  years, visible data only). Realised labels use the final data, as in `ETL/research/events.py`.

### Evaluation
- Origins 2021-01 to 2022-12 feed only the conformal step and the choice between neural candidates.
- Evaluated origins: 2023-01 to the last origin with released targets.
- Learned global models are refitted every 3 origins; between refits the older model is reused.
- Pre-specified comparisons: H1 uses LightGBM global against the best local model *chosen on the test block*, which favours
  the local side and makes H1 harder to support. H2 uses the neural model with the lower calibration-period MASE.
  H3 uses series whose largest-supplier share had a median ≥0.70 before 2023.
- Shortfall labels are weak (Phase 2: 39% of documented supply events triggered a label, and 130 of 171 label
  episodes have no documented event). H4 is therefore reported for the volume label (primary), thresholds 0.70 and 0.80,
  the supply-side label, and an event-calendar label.

### Models (deviations from the proposal)
- Run: naive, seasonal naive, 12-month mean, ETS (latest unbroken run of at least 36 months), SARIMA(0,1,1)(0,1,1)12 on log
  mass (handles gaps), LightGBM local and global, residual MLP (N-BEATS-style block stack) and GRU, both with a country
  embedding and averaged over 5 seeds.
- Not run in v1.0: random forest, XGBoost, TCN, the full N-BEATS and the Temporal Fusion Transformer. LightGBM covers the
  boosted-tree arm. The proposal allowed the TFT to be dropped. This is a scope decision to report as a limitation.
- Hyperparameters are fixed defaults (`modeling.lightgbm`, `modeling.neural`), not tuned. The same budget applies to every
  learned model.

## 2026-11-25: post-hoc recalibration of shortfall probabilities

**Why:** the v1.0 evaluation showed that the shortfall probabilities rank cases well (H4) but overstate risk about
twofold. The Brier score (0.081) was worse than a constant base-rate forecast (0.069).

**What:** Platt scaling (`modeling.recalibration`): logistic regression of the realised label on logit(p), fitted per
model and threshold on the previous 24 origins whose outcome had been released by the origin, pooled across all 44
series, and refitted every origin ("rolling"). It needs at least 10 shortfalls and 10 non-shortfalls, otherwise the value
is left missing. A sensitivity variant fits the map once at the first test origin (January 2023) and keeps it ("fixed").

**Status:** an extension decided *after* seeing test results. It is not part of the pre-specified hypotheses: H4 is
still tested on the raw probability, and the recalibrated rows are reported as exploratory. Isotonic regression was
not tried, to avoid choosing among methods on the test block.

**Result (2026-11-25 run):** mean probability 0.171 (raw), 0.100 (rolling) and 0.140 (fixed), against a base rate of 0.074.
The Brier score is 0.0806, 0.0697 and 0.0688, against a base-rate Brier of 0.0688. The overstatement is removed, but the level
has no skill beyond the base rate. The rolling map is monotone within each origin, so each month's ranking is unchanged; refitting
changes the scale between origins and lowers the pooled PR-AUC (0.190 to 0.137). The fixed map keeps the PR-AUC at 0.190.

**Monitor:** shows the rolling recalibrated probability, which is calibrated in level and has the same within-month
ranking. The raw value is kept as `p_shortfall_raw`.

## 2026-11-25: exploratory H4 benchmarks and strata (R1, R2) and a second raw vintage (R3)

**Why:** the supervisor review found that every forecast beats the HHI ranking, so H4 alone does not show that the model adds
skill; that imports are the dominant source of supply only for some series; and that v1.0 uses the latest vintage, not first
releases. The student approved R1-R3 on 2026-11-25 (`.claude/research_decisions.md`).

**What (reporting additions only; `rules_version` stays 1.0, H1-H4 and `results.json` are byte-identical to before):**
- R1 (`Models/h4_extra.py`): on the H4 cases (Tier 1, sum3, flag_75) the LightGBM (global) probability is compared with the
  shortfall probabilities of naive, seasonal naive, 12-month mean, SARIMA and ETS, and with a persistence rule (score = last visible
  3-month Q/B at the origin, lower = riskier; `features.persistence_ratio`, built from months released by the end of the origin
  month, baseline by the `baseline_asof` rule). Each comparison uses the cases both scores cover and the H4 moving-block bootstrap
  (blocks of 6 origins, 2000 resamples, seed 0). Exploratory: not Holm-adjusted, not primary tests.
- R2: the same comparison, and H4 against HHI, split by the provisional importer type (`strict_importer` = import-dominant; producer and
  refiner = other). The type is hand-assigned and unsourced (`Results/phase2/unresolved_issues.md` item 4). The repository holds a supply
  balance only for Kyrgyzstan (`Datasets/raw/energy_balance`), so no net-import ratio was built for other series. Episode counts and positives are reported per stratum.
- R3: `run.py vintage_pull` took a second raw snapshot `2026-11-25` (settings `vintage`: the 22 reporters of the modelling panel, HS 271011,
  271012, 271019, 271020, imports only, 2015-01 to 2026-10, keyed API). `snapshot_id` stays `2026-11-02`; `Datasets/research/`, `Datasets/analytical/`,
  `Datasets/processed/` and all model outputs were not rebuilt. `run.py vintage` compares the two raw snapshots (`Results/phase3/vintage_comparison.md`).
  The comparison rebuilds partner-sum masses with the row-level mass rule but without the Phase 2 unit-value cleaning.

**Status:** reporting and data-vintage additions decided after the test results were seen; none changes a forecast, label, tier rule or
evaluation protocol. Output: section "Exploratory: H4 benchmarks and strata (R1, R2)" in `Results/phase3/results.md`,
`tables/h4_exploratory_*.csv`, `tables/vintage_comparison_*.csv`.

## 2026-11-27: BOL distillates sensitivity (Phase 2.5 gate, condition a1); `rules_version` stays 1.0

**Why:** supervisor finding PR-03 and the Phase 2.5 gate ruling (2026-11-25). Bolivian distillates (`BOL:middle_incl_blends`, Tier 1,
evaluated) carry a unit-scale break in 2019-01..2021-12 (median monthly mass 128-201 t against 67-136 kt in other years; unit value
about 420-620 kUSD/t). The gate requires a sensitivity before v1.0 can stay primary for the pre-defence. These are exploratory
sensitivities: they do not change the v1.0 rules, labels, tiers or protocol, and v1.0 outputs are not touched. Written before any
sensitivity run, so that the specification is blind to the outcome.

**Mask (pre-specified, one series only):** `BOL:middle_incl_blends`, target months 2019-01 to 2021-12 inclusive (36 calendar months, 34 of
them observed in v1.0). Gasoline (`BOL:gasoline`) and BDI, KAZ, AZE are not masked. Definitions live in `settings.yaml` under
`modeling.sensitivities`.

**Variant B (`bol_drop_eval`): drop BOL distillates from the evaluation set.** Uses the existing v1.0 forecast archive and feature store; nothing is
retrained. The series stays in training and in the conformal and recalibration steps exactly as in v1.0; only its `evaluation` flag is set to
False, so it leaves every evaluated table, H1-H4, the exploratory R1/R2 rows and the neural-model selection. Outputs: `Datasets/modeling/sensitivity/bol_drop_eval/forecasts.parquet`,
`Results/phase3/sensitivity/bol_drop_eval/`.

**Variant A (`bol_excl_2019_21`): exclude the masked months from the data.** In the modelling panel the masked months are treated as missing:
`import_mass_t` = NaN and `available_on` = NaT (and so no unit value); nothing is imputed, rescaled or filled, and months already missing stay missing.
Then the feature store is rebuilt and the backtest rerun for ALL models (global models train on the masked panel; tiers, series list, origins and settings are
unchanged), the conformal step, labels and evaluation are rerun on it. The realised labels and shock cells are derived from the masked panel. Outputs:
`Datasets/modeling/sensitivity/bol_excl_2019_21/{features,forecasts_raw,forecasts}.parquet`, `Results/phase3/sensitivity/bol_excl_2019_21/`.

**Reported for each variant against v1.0:** H1-H4 estimates, one-sided p-values and Holm-adjusted p-values with verdicts; the R1 benchmark rows (sign, CI);
the Tier-1 MASE table at m1, m3, m6 and sum3 with the model rank order; and whether any verdict or the H4 sign changes.

**Escalation rule (from the gate):** if either variant changes any Holm verdict or the H4 sign, v1.0 stops being primary (NO-GO for v1.0).

**Pre-check of the other BOL product (data only, no model output):** `BOL:gasoline` shows no break in 2019-2021 (median monthly mass 20-72 kt, median unit
value 540-690 USD/t, 35 of 36 months observed). It is therefore not masked.

**Outcome (recorded 2026-11-30, after both runs):** no Holm verdict and no H4 sign changed, so **v1.0 stays primary** for the pre-defence.

| | v1.0 | B `bol_drop_eval` | A `bol_excl_2019_21` |
|---|---|---|---|
| H1 (Kyrgyz MASE h=3, global vs local) | -13.8%, not supported | -13.8%, not supported | -14.1%, not supported |
| H2 (MLP vs LightGBM, MASE h=3) | -12.0%, not supported | -10.6%, not supported | -9.9%, not supported |
| H3 (pinball, high-dependence series) | +4.5%, not supported | +4.5%, not supported | +0.4%, not supported |
| H4 PR-AUC vs HHI (base rate) | 0.190 vs 0.065 (0.074), supported | 0.220 vs 0.064 (0.073), supported | 0.272 vs 0.072 (0.091), supported |

R1 exploratory rows (all series, PR-AUC difference LightGBM minus benchmark): HHI stays positive with a CI above zero in all three. Two
rows move in A only, both exploratory and outside the escalation rule: against `mean12` the sign turns negative (+0.038 to -0.010, CI
includes zero in both), and against SARIMA the CI moves above zero (+0.031 to +0.077, lower bound -0.037 to +0.015). A has more positive
labels (78 against 64) because masking the 2019-2021 months changes the BOL seasonal baseline. Thesis and article text must not
describe the H4 result as beating the naive or statistical benchmarks: it beats the HHI ranking only.

## 2026-12-13: sourced importer type from the UN Energy Statistics Database (open issue 4); `rules_version` 1.1

**Why:** open issue 4 in `Results/phase2/unresolved_issues.md` and spec section 4: the provisional importer types in
`config/countries.csv` were set by hand, and the strict-importer ablation and the R2 strata depend on them.

**Source:** UN Energy Statistics Database (UNSD), UNdata dataset EDATA, annual thousand tonnes. The SDMX API
(data.un.org/WS) returned server errors, so the server-rendered record pages were stored unmodified in
`Datasets/raw/unsd_energy/2026-12-13/` with a JSONL manifest (`run.py importer_type`, `ETL/ingestion/unsd_energy_client.py`).

**Rule (settings `importer_type`, written before the pages were downloaded):** net import share = (imports - exports) /
supply of motor gasoline plus gas/diesel oil over 2015-2024; `strict_importer` if at least 0.90; otherwise `producer` if mean
crude production is at least 100 kt a year, else `refiner`; fewer than 5 years: `unclassified`. The only fix after the
download was a data one: UNdata codes Switzerland 757, not 756.

**Result:** 18 of 22 panel countries agree (`Results/phase2/importer_type_unsd.md`). For the `strict_importer` flag, which is
the only part used downstream, two countries change:
- KGZ: share 0.854 (domestic refining from 2014; matches the NSC balance) -> not strict;
- PRY: share 0.898, just under the bar; no domestic production, and imports / (imports + production) = 1.000 -> strict under
  the sensitivity measure. Borderline.
HUN and SRB move from refiner to producer only because of the coarse crude bar; this split is descriptive.

**Adopted (student decision, 2026-12-13; supervisor review pending with the other v1 rules):** `config/countries.csv`
now holds the UNSD type for every candidate with UNSD data (new column `importer_type_source`); LIE and SMR, which UNSD does
not report separately, keep the hand-assigned type. The column keeps its name `importer_type_provisional`. Changes:
KGZ strict -> producer, PRY strict -> refiner (both in the panel), SSD producer -> strict, AUT, BLR, HUN, SRB refiner -> producer.
`modeling.rules_version` is 1.1. Rerun offline: `process`, `reports`, `phase2`, `features`, `backtest --only abl_strict_importers`,
`evaluate`.

**Effect (v1.1 against v1.0):**
- Research datasets and the feature store: identical (only `importer_type_provisional` changes in `Results/series_eligibility.csv`).
- Every forecast except `abl_strict_importers`: identical. H1-H4, primary tables and the monitor: unchanged (differences of
  1e-17 come from row order).
- `abl_strict_importers` (now 10 import-dominant series instead of 14, evaluated on 390 cases instead of 540): MASE change
  -0.3% -> +2.8%, pinball change +16.5% -> +18.5%, 80% coverage 0.935 -> 0.954. Training on strict importers alone still does
  not help them.
- R2 strata: import-dominant 10 series, 386 cases, 12 positives (was 14, 534, 22); other 12 series, 475 cases, 52 positives
  (was 8, 327, 42). With 12 positives the import-dominant stratum is too small for firm conclusions. It remains exploratory.
- `forecasts_raw.parquet` now carries the `crossed_raw` diagnostic for `abl_strict_importers` (the v1.0 archive predates it),
  so `quantile_crossing.csv` reports 0.20 instead of n/a and `shortfall_cases.csv` has an extra, mostly empty column.

## 2026-12-19: exploratory robustness for the article revision (E1-E3, E5, E6); `rules_version` stays 1.1

**Why:** reviewer comments C8, C12, C17, C20, C23, C27, C34-C36 on the article draft of 14.12.2026, and the audit in
`02_Research_Paper/Revision_2026-12-19/`. The student approved E1, E2, E3, E5 and E6 on 2026-12-19.

**Status:** all of this is exploratory and was designed after the v1.1 test results were known. Nothing here changes a rule, label, tier,
forecast or test of v1.1, and no v1.1 file is overwritten. The E1, E2, E3 and E5 definitions below were written before any of those runs.
The E6 statistics had already been computed once by the audit scripts, so for E6 this entry documents, it does not pre-specify.

**E1 `uv_symmetric`: symmetric unit-value rule.** The frozen rule removes the mass when the unit value is too low and only flags it when too
high. Here every observed month with `flag_uv_high` (above the product band, or above 2.0 times the centred 13-month median) is also
treated as missing, in all 44 series. Data-only pre-check: 151 of 5,549 observed months, 68 of them in the 22 evaluation series (BOL distillates
36, AZE gasoline 15); 87 of the 151 are above the absolute band. Of the 64 flagged by the relative rule alone, 27 fall in April 2020, when the
Brent deflator collapsed while customs prices did not: these are probably good masses that the rule removes wrongly, so E1 is a stress test and
not a proposed new rule. Features, backtest (all models), conformal step, labels and evaluation are rerun; the series list and tiers are held fixed.
The trailing HHI of neighbouring months is not recomputed (as in `bol_excl_2019_21`).

**E1b `uv_symmetric_tiers`:** under E1 two evaluation series would no longer meet Tier 1 (AZE gasoline 115 months, BOL distillates 102; the bar is
120). E1b reuses the E1 forecasts and drops these two from evaluation.

**E2a `aze_drop_eval`:** AZE gasoline leaves the evaluation set (v1.1 forecasts, nothing retrained). **E2b `aze_mask`:** AZE gasoline months that are
flagged high or below 100 t (the existing `min_series_tonnes_per_month` screening value) are treated as missing (18 months, all before 2021) and
the models are rebuilt. Some of these small months have small values too and may be real; the run shows sensitivity, it does not correct data. E2b runs
the models H1-H4 need (naive family, ETS, SARIMA, LightGBM global and local, MLP, own-history); the GRU and the other ablations are not run.

**E3 `lgbm_seeds`:** global, local and own-history LightGBM with seeds 1-4 in addition to seed 0, same features and refits. Each seed is
evaluated like v1.1 with matched seeds on both sides of H1 and H3; the mean of the five seeds' quantiles is added because the networks are
also averaged over five seeds. Reported: H1-H4 estimates per seed, range, and the average.

**E5 probability construction:** p is recomputed from the stored v1.1 quantiles, conformal and raw, with (a) the v1.1 rule (linear inside, normal tails),
(b) linear interpolation on the normal-score scale with the outer slope continued, (c) monotone cubic (PCHIP) inside with normal tails, (d) linear inside with
logistic tails, (e) no extrapolation (p held at 0.025 or 0.975 beyond the outer quantiles). Reported: PR-AUC, Brier, mean p, recall at 10%.

**E6 robustness tables** (`run.py robustness`, `Models/robustness.py`, written to `Results/phase3/robustness/`): H4 by block length 1/3/6/12, by series
and by series x origin block; leave-one-series-out; panel pooling test; coverage by series; pinball by quantile level; Kyrgyz accuracy without
ETS in the common set; case-set sensitivity; event-label check against same-length windows.

**Reading rule (fixed before the runs):** all outcomes are reported, whichever way they go. v1.1 stays the pre-specified primary result. If any variant
changes a Holm verdict or the sign of the H4 difference, the article states it next to the primary result and the supervisor decides on the rules.

**Outcome (runs of 2026-12-19; `Results/phase3/robustness/sensitivity_comparison.csv`, `Results/phase3/sensitivity/lgbm_seeds/seed_variability.csv`):**
no run changes a Holm verdict at 5% or the sign of the H4 difference; H1-H3 stay unsupported everywhere. Rules stay v1.1.
- E1: H1 -20.5%, H2 shock -5.0% (GRU selected), H3 -0.4%, H4 PR-AUC 0.262 vs 0.073 on 79 positives (14 of the 15 extra ones in BOL distillates). E1b: 0.144 vs
  0.057 on 42 positives, Holm p 0.016.
- E2a: H4 0.137 vs 0.056 on 45 positives, Holm p 0.046; at the 0.70 threshold the one-sided p is 0.24. E2b: 0.202 vs 0.065, same 64 positives.
- E3: seeds 0-4 give H1 -10.3% to -16.4%, H2 shock -6.6% to -12.1%, H3 +1.4% to +4.5%, PR-AUC 0.176 to 0.207 (five-seed mean 0.191); h = 3 MASE of the
  global model 0.972 to 0.996.
- E5: interpolation and tail rules change PR-AUC by at most 0.015 and never reach the base-rate Brier in v1.1.
- E6: H4 holds for every block length; resampling whole series gives CI -0.003 to +0.298 (one-sided p 0.029), series x blocks -0.031 to +0.407 (0.058).
- Consequences for the text: "lowest error at h = 3" for global LightGBM is not robust (ETS is lower in E1, E1b, E2a and both Bolivian variants, and the seed spread is larger
  than the gap to ETS and the 12-month mean); its pinball advantage over ETS is +38.8% in v1.1 but +9.0% without AZE gasoline and BOL distillates and +3.2% (not
  significant) in E1.
- Correction after the first run: `robustness.py` required all nine models, so the `aze_mask` tables with a common case set were empty (no GRU in that run). It now uses the
  models a run contains; the tables were rebuilt. v1.1 and E1 tables are unaffected.
- v1.1 is unchanged: 148 tests pass and `run.py reproduce` passes (19 of 19 artifacts). `reproduce --only lgbm_global,abl_own_history` refits both models with identical quantiles
  (22,528 rows, maximum difference 0) but reports FAIL, because the v1.0 archive lacks the `crossed_raw` diagnostic for them (see 2026-12-13) and the rows of
  `shortfall_cases.csv` come in another order. No result differs.
- Article wording (no rule change): new title without "supply-shortfall risk"; HS 271019/20 is called "diesel/fuel oil" instead of "middle distillates"; H2 is worded for default settings. The
  research questions, hypotheses and thresholds are unchanged. The article now discloses that the untuned pilot (targets 2024-09 to 2026-08) preceded the hypotheses.

## 2026-12-20: corrected data, available-case comparison and exporter records (E7-E9); `rules_version` stays 1.1

**Why:** the reviewer's five remaining comments (C14, C22, C37, C40, C42) on the revision of 2026-12-19. The student asked for them on 2026-12-20.
**Status:** exploratory, designed after all earlier results were known. No v1.1 file, rule, label or forecast changes. Written before the runs.

**Finding that makes a correction possible.** In the Bolivian HS 271019 rows of 2019-2021 the two quantity fields are swapped at the source. `netWgt` (labelled kg) holds cubic metres and `altQty`
(labelled m3) holds kilograms: `altQty / netWgt` has a median of 837-850 kg per m3, which is diesel, for rows with 95% of the value. With `altQty` as kg the monthly unit value is USD 534-906 per tonne in 35 of 36 months
(2,360 in May 2020, a month of 1.3 kt); multiplying `netWgt` by 1,000, as the article described the error so far, gives an erratic USD 215-1,436. In 2015-2018 and from 2022 the fields are in their normal places.
Azerbaijani gasoline has no second quantity for the implausible months, so it cannot be corrected, only masked.

**E7 `bol_corrected`:** the Bolivian HS 271019 mass of 2019-01 to 2021-12 is taken from `altQty` / 1000 for every partner row. Monthly totals, unit values and supplier shares (including the trailing HHI) are recomputed from these rows.
Nothing is filled; the two months whose mass the low unit-value rule had removed become observed again. **`data_corrected`:** `bol_corrected` plus the Azerbaijani mask of E2b. Features, models, conformal step, labels and evaluation are
rebuilt. `data_corrected` runs all nine models and the own-history model; `bol_corrected` leaves out the GRU and the other ablations, as E2b did.

**E7 amended on 2026-12-20, before any E7 run.** Checking the years after 2021 showed that the problem is wider than HS 271019 in 2019-2021:
- Gasoline (HS 271012) has the same misplaced field in 2019-2021: `netWgt` is mostly 0, `qty` is a Comtrade estimate at one fixed unit value per year, and `altQty` read as kg gives USD 533-1,069 per tonne.
- From January 2022 every Bolivian net weight of both products is estimated by Comtrade from the value (`isNetWgtEstimated`, one unit value per year: USD 1,870-2,074 per tonne of HS 271019, about twice the level of
  other importers). Bolivia reported a gross weight in kg for the same rows; it gives USD 875-1,679 per tonne of HS 271019. Fuel is shipped in bulk, so gross and net weight are nearly equal (ratio 1.00 at the median where a
  reporter gives both). The v1.1 masses of both Bolivian evaluation series are therefore value-based estimates during the whole test block.
- `bol_corrected` now covers both series: `altQty` as kg for 2019-01 to 2021-12, `grossWgt` for 2022-01 to 2026-08. Correcting only 2019-2021 would have created an artificial level break. 2018 is unchanged: part of the
  gasoline weights is estimated and only a volume is reported next to it.
- `problem_drop_eval` is added for contrast (no refit): the three problem series (Azerbaijani gasoline, both Bolivian series) leave the evaluation of v1.1.

**E8 available cases (C22), no refits:** (a) every model on all cases it forecast; (b) each model against global LightGBM on the cases both have; (c) gaps of ETS and local LightGBM filled with the 12-month mean forecast, so that all models
have all cases; (d) errors of the always-available models on common against dropped cases. The common-case table stays primary.

**E9 `mirror_kgz` (C40):** a new raw pull into its own snapshot `2026-12-20`: exports to Kyrgyzstan reported by every Comtrade reporter (HS 271011, 271012, 271019, 271020, monthly, 2015-01 to 2026-11) and the Kyrgyz imports of 2025-2026.
Reported: the last month of each exporter, the ratio of exporter to Kyrgyz records by year and, if any exporter covers June-September 2026, those months. The analysis snapshot stays 2026-11-02; months released since then are
described but not used for any forecast, label or test.

**Reading rule (fixed before the runs):** all outcomes are reported. v1.1 stays primary. If a corrected run changes a Holm verdict or the sign of the H4 difference, the article says so next to the primary result.

**Outcome (runs of 2026-12-20).** Rules stay v1.1.
- **One Holm verdict changes, under exclusion.** `problem_drop_eval` (three problem series left out): H4 0.145 vs 0.057 on 35 positives, difference CI -0.012 to +0.257, one-sided p 0.057, Holm 0.228: not supported. The article says so in the abstract,
  Section IV-E and the conclusion. The supervisor should see this.
- **Correction keeps all verdicts.** `data_corrected`: H1 -14.8%, H2 shock +3.0% (p 0.64; pinball -11.6%), H3 -1.2%, H4 0.179 vs 0.066 on 65 positives, Holm < 0.001, series-cluster CI -0.001 to +0.254. `bol_corrected`: H1 -12.8%, H2 shock -11.4%, H3 +2.0%, H4 0.200
  vs 0.066. Global LightGBM against ETS at h = 3: MASE 0.964 vs 0.972, pinball +12.3% (CI +7.5% to +18.1%). Masking (`bol_excl_2019_21`, 78 positives) had inflated PR-AUC to 0.272; with the correct masses there are 65 positives.
- **E8:** the model with the lowest MASE is the same on common, own and completed case sets at every horizon; at h = 3 only ETS and local LightGBM swap ranks.
- **E9:** Russia's last month on Comtrade is 2021-12; since 2022 an exporter record exists for 0-5% of recorded Kyrgyz gasoline and 3-37% of diesel/fuel oil. Kyrgyzstan has published 2026-06, 2026-07 and 2026-09 since the analysis snapshot. The label fires for gasoline windows ending June to
  September 2026 (ratio 0.51-0.69); the stored forecasts gave 0.43, 0.35, 0.32 and 0.02 three months earlier.
- The statement in the article of 2026-12-19 that Kazakh export records were not used, and the description of the Bolivian error as a factor of 1,000, were wrong and are corrected.
- Two dead source links in `config/shock_events.csv` were replaced (NewsDay: archived copy; Kpler: English page). No event, date or role changed.
- Decision for the supervisor: a future rules version should read the Bolivian mass from the right fields and reject Comtrade-estimated net weights (`isNetWgtEstimated`) for evaluation series.
