# Methodology audit (revision of draft 14.12.2026)

Date: 2026-12-19. Scope: statistical and computational audit requested by reviewer comments C1–C46.
Data snapshot 2026-11-02, rules v1.1. **No model was refitted for this audit**: every number below was recomputed
from the stored archive `04_Experiments_and_Data/Datasets/modeling/forecasts_raw.parquet` and `features.parquet`
with the project's own functions (`Models/calibrate.py`, `Models/evaluate.py`, `Models/metrics.py`).
Exception: Section 12 reports the exploratory runs E1–E3, which did refit models.
Scripts: `audit_scripts/` (run `bash audit_scripts/run_all.sh <tmpdir>`); logs: `audit_outputs/check*.log`.

Status labels: **OK** = implementation correct and reproduced; **ISSUE** = must change text or code;
**EXPERIMENT** = needs a new (exploratory) run; **LIMIT** = cannot be fixed with available data.

---

## 1. Reproduction of the stored results

| Item | Result |
|---|---|
| Conformal step, scoring, Table III (MASE, 4 tasks × 9 models) | Reproduced exactly (`check1.log`) |
| Table IV (pinball, coverage raw/conformal, width, 738 cases) | Reproduced exactly |
| Shortfall probabilities in `forecasts.parquet` vs recomputation | Max abs difference 0.0 over 49,440 rows (`check8.log`) |
| H1–H4 estimates, CIs, Holm values in `results.json` | Match the paper (except items in `numerical_consistency_report.md`) |

The pipeline is deterministic given the archive. LightGBM uses one seed (`random_state=0`), so refits are needed to
measure seed variance (E3, Section 12).

---

## 2. Target, back-transformation and scaling (C15) — OK, text must be explicit

- Target: `z = log1p(y_{τ+h}) − ℓ_τ`, with `ℓ_τ` = mean of `log1p(y)` over the last 12 **visible** months (≥ 6 required;
  series skipped if the last visible month is > 36 months old). `Models/features.py` lines `level = v[tail].mean()`.
- For the three-month task (`sum3`) the target is `log1p(mean of months τ+1..τ+3) − ℓ_τ`.
- Back-transformation: tonnes = `expm1(q + ℓ)` applied to each quantile. Because `expm1` is monotone, a quantile of
  `z` maps exactly to the same quantile of mass; no bias correction is needed for quantiles (it would be for a mean).
- MASE scale `d_i`: in-sample mean |y_t − y_{t−12}| of the **visible** months at the origin (≥ 6 pairs);
  sum3 uses the same on the rolling 3-month mean. Scale is recomputed at every origin (as-of).

## 3. Pinball loss (C30) — formula OK; reported means dominated by two series

**Implemented formula** (`metrics.scaled_pinball`, `evaluate.score`):

    pinball_c = (1/5) Σ_{q∈{.025,.1,.5,.9,.975}} max{ q (y_c − f_c,q), (q−1)(y_c − f_c,q) } / d_i(c)

with `f` the **conformal** quantiles in tonnes (Table IV column "Pinball"); `pinball_raw` uses the raw quantiles.
Averaging is over the five levels (not a CRPS integral) and then over cases. Normalisation is by the same `d_i` as MASE.

Why naive / seasonal-naive pinball (1.795 / 2.460) exceeds their MASE (1.264 / 1.137):
per-level decomposition at h = 3 (conformal, 738 common cases, `check2.log`):

| Model | L(.025) | L(.10) | L(.50) | L(.90) | L(.975) | Mean |
|---|---|---|---|---|---|---|
| Seasonal naive | 0.079 | 0.211 | 0.569 | **2.988** | **8.453** | 2.460 |
| Naive | 0.077 | 0.223 | 0.632 | 2.220 | 5.823 | 1.795 |
| 12-month mean | 0.078 | 0.192 | 0.495 | 1.875 | 3.927 | 1.313 |
| ETS | 0.060 | 0.188 | 0.492 | 0.634 | 0.647 | 0.404 |
| LightGBM, global | 0.067 | 0.187 | 0.488 | 0.305 | 0.172 | 0.244 |

The excess sits in the **upper** quantiles. Two series produce 88% of the seasonal-naive total:
AZE gasoline (pinball 22.1) and BOL distillates (20.5); all other series are 0.2–0.5.
Mechanism: naive-family quantiles are `point + empirical quantiles of past log residuals` (`baselines.empirical_quantiles`,
expanding window). AZE gasoline has months of 0.0–0.3 t before 2019 and BOL distillates has the 2019–2021 ×1,000
unit error, so log residuals of ±7–10 enter the pool; after `expm1` the upper quantile is hundreds of times the level
(80% width up to 1,641 MASE units for one AZE case). Conformal adjustment (additive in log space) widens further.
Medians are ordinary (median pinball: snaive 0.288, ETS 0.197, LightGBM 0.201).

**Verdict:** no coding error. The mean pinball and mean width of local benchmarks are not informative summaries.
**Required changes:** (i) report per-level losses and medians; (ii) report pinball/width with and without AZE gasoline and
BOL distillates; (iii) state that pinball comparisons of LightGBM against local benchmarks are inflated by these two series;
(iv) treat AZE gasoline as a data-quality case (Section 9).

Without the two series (h = 3, 663 common cases, `Results/phase3/robustness/pinball_by_level.csv`), mean conformal pinball falls from
2.460 to 0.327 (seasonal naive), 1.795 to 0.347 (naive), 1.313 to 0.291 (12-month mean), 0.404 to 0.261 (ETS), while global LightGBM
stays at 0.245. The gain of global LightGBM over ETS on their own common cases falls from +38.8% to +9.0% (CI +2.9% to +15.0%,
`panel_pooling.csv`). The quantile advantage is real but much smaller than the draft suggests.

## 4. Shortfall probability (C20) — reproducible; choices must be disclosed and tested

**Computation** (`calibrate.shortfall_probability`, `calibrate.cdf`):
1. Take the five **conformal** quantiles of the `sum3` task for the origin (log1p scale minus level).
2. Cut point `c = log1p(0.75 · B^asof) − ℓ`, where `B^asof` = mean over the previous three years of the
   same 3-month window, built from months **visible at the origin** (`features._baseline(vm, …)`).
3. `p = F(c)`: piecewise-linear CDF between (q, level) pairs; below q.025 / above q.975 a Gaussian tail with
   σ = (q.5 − q.025)/1.96 (resp. (q.975 − q.5)/1.96) anchored at the outer quantile.

Where the cut falls (H4 cases, `check5.log`): q.1–q.5: 387; q.025–q.1: 352; **below q.025 (Gaussian tail): 87 (10.1%)**;
q.5–q.9: 35. So interpolation drives ~90% of cases and the tail model ~10%.

**Raw vs conformal quantiles** (exploratory, same 861 cases):

| Input quantiles | Mean p | Brier | PR-AUC |
|---|---|---|---|
| Conformal (primary, as pre-specified) | 0.171 | 0.0806 | 0.190 |
| Raw learner quantiles | 0.102 | 0.0728 | 0.208 |
| Constant base rate | 0.074 | 0.0688 | — |

The "twofold overstatement" is largely produced by the conformal widening of the lower tail; raw quantiles are
closer to the base rate but still have no Brier skill. This must be stated.

**Alternative interpolation and tails (E5, done, `probability_construction.csv`).** Five ways of reading p from the quantiles give almost the same
result: conformal quantiles PR-AUC 0.190–0.193, Brier 0.078–0.081, mean p 0.156–0.173; raw quantiles PR-AUC 0.205–0.220, Brier 0.072–0.073,
mean p 0.096–0.112. No variant reaches the base-rate Brier of 0.0688. The choice of interpolation or tail does not drive any conclusion; the
conformal widening does.

**Look-ahead in the baseline (B.4): none.** `B^asof` uses visible months only; labels use the final-data baseline.
They differ by > 1% in 39 of 861 cases (4.5%).

## 5. Conformal step (C19, C27, C31, B.6–B.8)

- Scores: `s = max(q_lo − y, y − q_hi)` in target units for the forecasts of the **same model and task** at the
  previous 24 origins whose targets were released by the origin, **pooled across all 44 series**;
  "at least 30" = 30 such scores (otherwise the raw interval is kept and flagged). Correction `Q̂ = ⌈(n+1)(1−α)⌉/n`
  empirical quantile, added symmetrically to both bounds (Romano et al. 2019). Origins 2021–2022 only feed this step.
- **Narrowing is by design**: signed scores give `Q̂ < 0` when raw intervals over-cover. Share of h = 3 forecasts
  where the 80% interval is narrowed: ETS 55%, SARIMA 55%, naive family 35–37%, learners 0% (`check6.log`).
  ETS raw 80% coverage 0.862 → 0.855 is therefore expected.
- **Exchangeability across heterogeneous series** is not guaranteed. Per-series 80% coverage of global LightGBM at
  h = 3 (common cases) ranges 0.67 (SRB distillates) – 1.00 (MKD distillates); 1 of 20 series < 0.70, 3 > 0.95.
  Kyrgyzstan: gasoline 0.72, distillates 0.90 (all 39 cases). By product: gasoline 0.850, distillates 0.880.
  Pooled coverage 0.864 hides this spread → report per-series coverage (Supplement) and name it a limitation.
  On all 867 cases (no common-case filter, `coverage_by_series.csv`, the table to print) the range is 0.71 (SRB distillates) to 1.00 (MKD distillates).
- Adaptive conformal (Zaffran et al. 2022) per series is a possible **EXPERIMENT** (exploratory, cheap: uses the
  stored raw quantiles), not required for the revision.

## 6. Hypothesis tests

### H1 (C8) — confirmatory result stands; add exploratory panel evidence
- Confirmatory: Kyrgyz series, h = 3, 39 origins, global vs best local (local LightGBM chosen on the test block):
  −13.8% (CI −26.0% to +1.5%), p = 0.943. Reproduced.
- **Exploratory panel comparison (new, no refit)** on 22 evaluation series, h = 3 (`check11.log`):
  global vs local LightGBM: MASE +0.8% (CI −3.4% to +6.7%, p = 0.39, 797 cases); pinball +19.9% (CI +13.0% to +25.0%).
  So pooling does not improve point accuracy at panel level either, but improves the quantiles.
- **Pre-specification evidence:** H1–H4 with the 5% and 3% thresholds are in the proposal source
  (`01_Proposal/Proposal_Sources/content.py`, commit `6302713`, 2026-11-23 23:12). The rules-freeze commit `de1caf2`
  (2026-11-25 06:19:59) precedes the modelling commits (`4542086`, `c560ead`, 06:20:00) by one second: these were
  committed together, so git supports that the hypotheses predate the modelling commits but **not** that the v1.0
  details were frozen before any scoring. State it exactly this way.

### H2 (C17, C38) — default configurations only
- Neural settings are fixed defaults (`modeling.neural`: hidden 64, embedding 8, dropout 0.1, 60 epochs, lr 0.002,
  weight decay 1e-4, batch 256), 5 seeds averaged; LightGBM fixed defaults, 1 seed. No tuning.
- Shock-window cases: **111** for the H2 pair (MLP vs global LightGBM, 867 common cases); **104** for the all-nine-model
  common set (Table S7). Both are correct for their sets; the Limitations sentence (104) must say 111 for H2.
- LightGBM seeds 1–4 were run (E3, Section 12). The networks were **not** tuned (E4 not run), so H2 must be worded as a
  statement about "the evaluated default configurations".

### H3 — verified
Nine evaluation series with median largest-supplier share ≥ 0.70 before 2023 (ARM, AZE, CHE, KGZ, MDA, MKD gasoline;
KGZ, LUX, MKD distillates); the list in `results.json` holds 17 series because it includes Tier 2, which `h3()` then
filters out. +4.5% (CI −3.0% to +12.4%), p = 0.163, Holm 0.490; +0.4% after the Bolivian masking. The contrast changes
supplier, shock, external and unit-value features together (stated in the paper).

### H4 (C23, C33, C34, C36) — significant against the HHI under origin resampling only

| Resampling scheme (2,000 draws) | 95% CI of PR-AUC difference | One-sided p |
|---|---|---|
| Moving blocks of origins, length 1 | +0.072 to +0.210 | < 0.001 |
| … length 3 | +0.057 to +0.258 | < 0.001 |
| … length 6 (primary) | +0.058 to +0.271 | < 0.001 |
| … length 12 | +0.064 to +0.275 | < 0.001 |
| **Series-cluster bootstrap** (22 series) | **−0.003 to +0.298** | 0.029 |
| **Two-way: series × 6-origin blocks** | **−0.031 to +0.407** | 0.058 |

Source: `Results/phase3/robustness/h4_resampling.csv`. The audit script `check5.py` gave −0.007 to +0.306 (p 0.031) and −0.045 to +0.424 (p 0.064)
for the last two rows: same estimator, other random draws. The article quotes the pipeline file.

- The block length does not matter; **clustering by series does**. With 12 series carrying all 64 positives
  (28 episodes) and AZE gasoline alone 19 positives, the confirmatory p-value depends on treating origins, not series,
  as the independent unit. Report this as an exploratory robustness check and soften "supported" to "supported under
  the pre-specified origin bootstrap; not robust to series clustering".
- Leave-one-series-out PR-AUC (model / HHI): drop AZE gasoline 0.137 / 0.056; drop HUN gasoline 0.155 / 0.063;
  any other series 0.186–0.220. The ordering holds in every case.
- **Inference convention inconsistency:** strata gains over the HHI have one-sided p = 0.0445 (both strata) but the
  paper calls them "not significant" from the two-sided 95% CI. Use one rule throughout (one-sided p for directional
  claims, with the matching 90% two-sided interval, or two-sided throughout) and fix the text.
- Simple benchmarks (C33): Table V-B reports **LightGBM − benchmark** (positive = LightGBM better): naive +0.025,
  snaive +0.040, mean12 +0.038, SARIMA +0.031, persistence +0.040, ETS −0.028 (ETS better; 796 cases because ETS
  lacks 65). The row label "simple forecasts vs. LightGBM" inverts the order → relabel.
- Bolivian masking (C36): masking changes the **labels**, not only the forecasts. The error depressed 2019–2021 masses,
  which entered the seasonal baseline of 2022–2024 targets; with them masked, positives rise 64 → 78 and the base
  rate 0.074 → 0.091. PR-AUC 0.190 → 0.272 is therefore on a different label set; lift over base rate 2.55 → 3.00.
  Dropping the series from evaluation instead (variant B): 0.220 vs HHI 0.064 on 820 cases.

### Multiple testing
Holm over four primary p-values (H1, H2-shock, H3, H4) is implemented correctly (`metrics.holm`).

## 7. Point accuracy and common-case filter (C22, C24, C26)
- Cases dropped by the common filter: ETS needs an unbroken run of ≥ 36 visible months (65 of 867 h = 3 cases missing),
  local LightGBM needs ≥ 40 training rows (70 missing) → 738 common cases.
- Ranking robustness: on 797 cases without ETS and on 867 cases without ETS and local LightGBM, global LightGBM
  remains lowest at h = 1, 3 and the 3-month total (`check12.log`). The filter does not favour it.
- **Kyrgyz distillates (C24):** all models except ETS have 39 h = 3 cases; ETS has 11 because the series has gaps
  that break the 36-month unbroken run, and the nine-model common filter cut the Kyrgyz table to 11.
  Recomputed on 39 cases without ETS (MASE, h = 3): gasoline — local LightGBM 0.892, mean12 0.999, global LightGBM
  1.103; distillates — local LightGBM 0.859, global LightGBM 0.889, SARIMA 0.971. ETS reported separately (30 / 11 cases).
- Shock windows (C26): Table IV has no shock column; the degradation numbers come from Table S7
  (`accuracy_by_shock_window.csv`, 104 shock / 634 normal cases): global LightGBM +0.089 (paper: +0.090), ETS +0.257.

## 8. Event-based validation (C35) — the label is not distinguishable from chance

Reproduced: 37 events, 33 supply-event × series pairs with data, label fired in 13.
New exact chance reference: for each pair, the share of all same-length windows in the same series (with ≥ 1
evaluable month) that contain a flagged month; sum = **12.5 expected**; Poisson-binomial **P(X ≥ 13) = 0.50**
(`check7.log`; the Phase 2.5 review's rougher reference gave 12.8). One event often hits several series at once; with one shared random window
per event the expected count is 12.9 and the probability 0.56 (`event_label_check.csv`). Kyrgyzstan: 1 of 6 evaluable pairs
(gasoline, Oct 2025–Feb 2026); the 2023 quota and 2017 border events left no label; the mid-2026 crisis has no data.
Episodes: 171, of which 17 overlap a documented supply event and 130 none.
Note also that the forecast probability ranks the **event-calendar label** better than the HHI (PR-AUC 0.387 vs 0.107,
base rate 0.146) but shock counts are model features, so this is partly circular and must not be read as validation.

## 9. Data pipeline (C9–C12, C14)
- **Country list (C9):** `config/countries.csv`, 43 rows = UN LLDC list + European landlocked states; exclusions and
  reasons in `Datasets/research/country_product_coverage.csv` (reason_or_limits) → Table S1.
- **Tier rules are hard-coded** in `ETL/research/coverage.py` (`RULES`), not read from `settings.yaml`
  (whose `screening.tier1.min_mass_share: 0.95` is unused). Actual Tier 1 rule: ≥ 120 observed months, ≥ 85% coverage
  of 2015-01–2026-08, longest gap ≤ 6, last month ≥ 2025-06, ≥ 84 supplier months, median ≥ 100 t, exports < 0.5 ×
  imports, no classification flag. The paper lists only four of these. Rerunning the rule on the data reproduces the
  22 series exactly. (Engineering fix: move `RULES` to config; no result change.)
- **Pre-2023 selection (C10):** same rules scaled to 2015-01–2022-12 (≥ 82 months, ≥ 85%, gap ≤ 6, last ≥ 2021-10,
  ≥ 58 supplier months) using only values released by 2022-12-31: **23 series pass; 19 of the current 22 are kept**
  (AND gasoline, AND distillates, SRB distillates drop; BFA and RWA gasoline and distillates enter).
  Without the release filter: 30 pass (21 of 22 kept). Selection on the full window is therefore a real, moderate source
  of look-ahead (3 of 22 series).
- **Unit-value cleaning (C12):** bands USD 150–4,000/t (gasoline), 150–6,000/t (distillates); Brent-deflated value vs
  centred 13-month median, low 0.5 / high 2.0; low removes mass, high only flags. In the 22 evaluation series:
  18 months removed (low), **68 months flagged high and kept — 36 in BOL distillates and 15 in AZE gasoline** (72 carry the flag, but 4 of them have no mass anyway), i.e. the two
  series that dominate the pinball anomaly and (AZE) the H4 positives. A symmetric rule would have caught the Bolivian
  error. The symmetric-rule sensitivity (E1: the 68 months and 83 more in Tier 2 series masked, full rebuild) is done: Section 12.
- "89 series-months" in the paper = gasoline 25 + middle_heavy 33 + distillates 31 across **all** reporters, including the
  non-target `middle_heavy` group. Correct figures: 33 in the 44 modelled series, 18 in the 22 evaluation series.
- **Event calendar (C14):** coded by the first author alone from English/Russian press and official sources;
  rules in `docs/shock_events.md`; 9 of 37 events lack an announcement date and enter from their start date; no second
  coder. Provide the full table with sources in the supplement.
- **Remaining look-ahead (B/D):** (1) HHI 12-month window contains an unreleased month in **24 of 861** H4 cases (KGZ 18)
  — the paper's "26 of 861" mixes the 26-of-962 series-origin count; (2) CPI/FX lag of 2 months shorter than the observed
  delay for some economies (claim "10 of 22" not re-verified here); (3) 9 events from start date; (4) supplier shares,
  unit values and masses are final vintage (a second snapshot 23 days later revised 24 of 5,536 months, 0.43%);
  (5) tier selection on the full window (above); (6) event-exposure share uses the 12 months before the event.
- **AZE gasoline (new):** 14 of the 15 high-unit-value flags fall in 2015–2018 and the recorded mass is implausibly small for the value
  (2016-01: 0.27 t for USD 807,303; 2018-10: 749 t for USD 17.2 million, about USD 22,900/t). The mass of these months is therefore
  understated at the source, as in the Bolivian case; the 15th flag is April 2020 (Brent-deflator artefact). The 19 positives of this series
  are not caused by those months: labels start in 2023 and their three-year baseline starts in 2020, and masking the
  months (E2b) leaves the 64 positives unchanged. The series matters for H4 because its imports are volatile. Results: Section 12.

## 10. Kyrgyz facts for the Introduction (C6, C7, C11, C13, C25)
- Russian share from Comtrade partner data (median of monthly shares, 2018–2026): gasoline 0.93, distillates 0.85;
  distillates fell to 0.65 (2025) and 0.63 (2026 to date) as other suppliers entered. Replace the news citation [4].
- Kyrgyz publication lag (median, 2021+): **67.5 days** (panel median 85.5; 8 of 22 economies ≥ 200 days: LAO 825,
  BDI 674, ZMB 562, KAZ 492, ZWE 437, AND 349, BFA 280, RWA 216). Kyrgyzstan is a relatively fast reporter: the
  motivation must say the lag problem is panel-wide and that for Kyrgyzstan a 1-month-ahead forecast is still ~3 months
  past the last visible month.
- Distillates vs national balance (C13): Comtrade HS 271019(+20) / (NSC diesel + fuel oil) = 0.85–1.45 by year;
  mean absolute deviation from 1 is about 17% over complete years 2018–2024 (16% including the
  incomplete years 2019 and 2022; gasoline: 3.7%). HS 271019 also holds kerosene/jet fuel and
  lubricants.
- Fuel oil (C11): NSC fuel-oil imports were 0.2–4.8 kt a year in 2021–2023 and 176.3 kt in 2024, so about 55% of the
  2023→2024 rise in the distillate line (585.0 → 894.4 kt; fuel oil +171.5 of +309.4 kt) is fuel oil. Distillate annual totals: 894.4 kt (2024),
  1,080.2 kt (2025) — **kt a year**, ≈ 75–90 kt a month.

## 11. What cannot be fixed with available data (LIMIT)
First-release vintages (Comtrade keeps none); physical shortage, stock and retail-availability data (no monthly
official series found); Russian mirror data after 2021; product split of HS 271019 into diesel / jet / fuel oil;
the mid-2026 Kyrgyz crisis months (absent at the snapshot). A Kazakh mirror check (KAZ exports to KGZ) is feasible
with a new Comtrade pull but would cover a minor supplier.

## 12. Results of the exploratory runs (2026-12-19)

Specification and reading rule: `04_Experiments_and_Data/docs/decision_log.md`, entry 2026-12-19 (written before E1, E2, E3 and E5). v1.1 stays the
primary result. One row per run: `Results/phase3/robustness/sensitivity_comparison.csv`; full reports in `Results/phase3/sensitivity/<name>/`.

| Run | H1 (global vs local) | H2, shock | H3 (95% CI) | H4: PR-AUC model / HHI | Positives / cases | H4 diff 95% CI | H4 Holm p |
|---|---|---|---|---|---|---|---|
| **v1.1 (primary)** | −13.8% | −12.1% | +4.5% (−3.0 to +12.4) | 0.190 / 0.065 | 64 / 861 | +0.058 to +0.271 | < 0.001 |
| E1 symmetric unit-value rule | −20.5% | −5.0% | −0.4% (−5.2 to +5.0) | 0.262 / 0.073 | 79 / 858 | +0.106 to +0.325 | < 0.001 |
| E1b = E1 without AZE gasoline and BOL distillates | −20.5% | −0.3% | −0.3% (−4.9 to +5.3) | 0.144 / 0.057 | 42 / 776 | +0.021 to +0.158 | 0.016 |
| E2a AZE gasoline out of evaluation | −13.8% | −11.2% | +2.7% (−2.4 to +7.8) | 0.137 / 0.056 | 45 / 820 | +0.009 to +0.207 | 0.046 |
| E2b AZE gasoline months masked, models rebuilt | −13.0% | −13.2% | +3.0% (−2.9 to +9.4) | 0.202 / 0.065 | 64 / 861 | +0.069 to +0.238 | < 0.001 |

H1–H3 keep Holm p ≥ 0.49 in every run. No verdict at the 5% level changes, but four statements of the draft do not survive unqualified:

1. **H4 is weaker without AZE gasoline.** Holm p rises to 0.046, and at the 0.70 threshold the advantage over the HHI is no longer significant
   (one-sided p 0.24 in E2a, 0.14 in E1b; 0.006 in v1.1). Together with the series-cluster bootstrap this means: the ranking signal is present in
   most subsets, its statistical strength depends on a few series.
2. **"Global LightGBM has the lowest error at h = 3" is not robust.** ETS has the lowest MASE on the common cases in E1 (1.005 vs 1.015),
   E1b (0.991 vs 1.018), E2a (0.961 vs 0.966) and both Bolivian variants. The differences are small; the fair statement is that ETS, the
   12-month mean, local LightGBM and global LightGBM are practically tied in point accuracy.
3. **The quantile advantage over ETS disappears after symmetric cleaning**: pinball +38.8% in v1.1, +3.2% (CI −1.8% to +9.0%) in E1,
   +0.6% in E1 without the two tail series. The advantage over local LightGBM stays (+13.7%, CI +8.9% to +19.4%).
4. **H3's small positive estimate disappears** (+4.5% → −0.4%), as it did in the Bolivian masking (+0.4%).

Other points:
- **LightGBM seeds (E3, `Results/phase3/sensitivity/lgbm_seeds/seed_variability.csv`).** Seed 0 reproduces v1.1 exactly. Over seeds 0–4 (and their mean):
  H1 −10.3% to −16.4% (−14.1%); H2 shock −6.6% to −12.1% (−10.2%); H3 +1.4% to +4.5% (+3.6%); H4 PR-AUC 0.176 to 0.207 (0.191) vs HHI 0.065, Holm p < 0.001 for every
  seed. No verdict depends on the seed. Seed 0 is at the favourable end for H3 (0.0452, highest 0.0455). The h = 3 MASE of global LightGBM is 0.972 to 0.996 on 867
  cases, so the seed spread (0.024) exceeds its lead over the 12-month mean (0.976 vs 0.996) and ETS.
- E1 adds 15 positives: 14 in BOL distillates (4 → 18) and 1 in PRY gasoline. As in the Bolivian run, the labels change, so the PR-AUC values of E1 and
  v1.1 must not be compared directly; lift over the base rate is 2.84 (E1) vs 2.55 (v1.1).
- In E1 the H4 difference also holds under series clustering (CI +0.036 to +0.318, p 0.007) and two-way resampling (CI +0.009 to +0.461, p 0.018).
  This must not replace the v1.1 result: E1 was designed after the results were known and removes 27 April-2020 months that are probably correct.
- In E1 the GRU instead of the MLP is selected on the 2021–2022 origins. It still loses to global LightGBM (overall MASE −5.6%).
- Brier skill: v1.1 has none at the 0.75 threshold in any construction (Section 4). In E1 the raw-quantile and recalibrated
  probabilities fall slightly below the base-rate Brier (0.079–0.080 raw and 0.080–0.082 recalibrated vs 0.084). This is one exploratory variant on another label
  set; it does not support a calibration claim.
