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
