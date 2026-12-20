# Numerical consistency report (draft 14.12.2026 → revision)

Every quantitative statement of the reviewed PDF was checked against stored results or recomputed from the forecast
archive (`audit_outputs/check*.log`, scripts in `audit_scripts/`). Status: **OK** = reproduced; **FIX** = wrong or
ambiguous, corrected value given; **UNVERIFIED** = source not found or needs a new run.

## A. Discrepancies that must be corrected

| # | Location (PDF) | Paper says | Verified value | Source / reason | Comment |
|---|---|---|---|---|---|
| N1 | §V Limitations | "104 shock cases" for H2 | **111** (H2 pair, MLP vs global LightGBM) | `results.json` H2 `cases` | 104 = all-nine-model common set (Table S7). C38 |
| N2 | §IV-B | Shock-window MASE change, global LightGBM "+0.090" | **+0.089** (1.0527 − 0.9634) | `accuracy_by_shock_window.csv` | ETS +0.257 OK. Also cite Table S7, not Table IV. C26 |
| N3 | §III-B | HHI window holds unreleased month "in 26 of the 861 shortfall cases" | **24 of 861** H4 cases (KGZ 18); or 26 of 962 Tier-1 series-origins | `check10.log`; `phase2_5/statistical_review.md` PR-06 | Denominator mixed |
| N4 | §III-A | Low unit values removed mass in "89 series-months" | **33** in the 44 modelled series; **18** in the 22 evaluation series | `check10.log` | 89 includes the non-target `middle_heavy` group and non-panel reporters |
| N5 | §IV-A, Table S8 | Kyrgyz distillates "11 cases at h = 3", local LightGBM 0.904 | **39** cases for every model except ETS; local LightGBM **0.859**, global 0.889 | `check6.log` | ETS (unbroken-run rule) cut the common set. Gasoline on 39 cases: local 0.892, global 1.103 (paper 0.786 / 1.041 on 30). C24 |
| N6 | §V | Kyrgyz gasoline "ranks second of 36 series" | **second of 42** series with a forecast at origin 2026-10 (raw 0.624, recalibrated 0.307) | `forecasts.parquet`, `check8.log` | Probabilities OK. C39 |
| N7 | §IV-C, Table V-B | "Best simple forecasts vs. LightGBM … +0.025 to +0.040; ETS −0.028" | Values OK but they are **LightGBM − benchmark** (positive = LightGBM better); ETS on **796** cases | `h4_exploratory_benchmarks.csv` | Relabel row; state ETS case count. C33 |
| N8 | §IV-C | Strata gains over HHI "not significant" | One-sided p = **0.0445** in both strata (two-sided 95% CI includes 0) | `h4_exploratory_strata.csv` | Inference convention inconsistent with H4 (one-sided p). Fix wording |
| N9 | §IV-D Robustness | "ablations moved MASE by only −3.1% to +1.1%" | −3.1% to **+2.8%** including strict-importer (+2.8%, 390 cases) and without-KGZ (+2.2%, 78 cases) arms | `ablation.csv` | The quoted range silently omits two arms evaluated on other case sets |
| N10 | §III-A | Tier rules: "at least 120 observed months, no gap > 6, data to June 2025, median ≥ 100 t" | Plus: ≥ 85% coverage, ≥ 84 supplier months, exports < 0.5 × imports, no classification flag | `ETL/research/coverage.py` `RULES` | Incomplete; rules hard-coded, not in `settings.yaml` |
| N11 | §I | Russia "historically covering about 95% of annual needs [4]" | Comtrade partner data: median monthly Russian share 2018–2026 **0.93** (gasoline), **0.85** (distillates; 0.65 in 2025) | `check9.log` | Replace news source. C6 |
| N12 | §IV-A | Distillates "rose to 894.4 and 1,080.2 kt in 2024 and 2025" | Values OK; units are **kt a year** | `kyrgyz_validation.md` | C25 |
| N13 | §IV-D | Masking Bolivia: "PR-AUC 0.272 vs 0.072" presented next to main 0.190 | OK, but on a **different label set**: positives 78 (base rate 0.091) vs 64 (0.074) | sensitivity `results.json` | Must be stated; compare lifts (3.00 vs 2.55). C36 |
| N14 | §IV-B | ETS pinball "0.404" vs global LightGBM 0.244 as evidence of probabilistic superiority | OK as computed, but ETS mean is inflated by BOL distillates; 0.291 without BOL | `check2.log` | Qualify. C30, C37 |
| N15 | Abstract, §V | Raw probabilities "overstate risk about twofold (mean 0.171)" | OK; but with raw (non-conformal) quantiles the mean is 0.102 | `check5.log` | Overstatement is mainly a product of conformal widening; state it |
| N16 | §III-D | "Models are compared on the cases every model produced (738 at h = 3)" | OK; 129 of 867 cases dropped (ETS 65, local LightGBM 70) | `check4.log` | Add reason. C22 |
| N17 | §I | Hypotheses fixed "before any model was trained" | **Wrong**: an untuned pilot with targets 2024-09 to 2026-08 came first | `Pilot_Evidence/`, proposal Appendix B | Found during the rewrite; disclosed in Section III-E |
| N18 | §V | Domestic production "2% to 5% of gasoline use", "23% in 2024" | Values are shares of **production plus imports** (2.3–5.0%; 23.0%) | `kyrgyz_import_dependency.csv` | Wording corrected |
| N19 | Fig. 1 | Band "Russian gasoline export ban, Oct–Dec 2025" | The ban runs from August 2025; October–December 2025 is the Kyrgyz supply stress | `config/shock_events.csv` | C28 |
| N20 | Ref. [30] | Brent, daily series | The study uses the **monthly** series `RBRTEm` | `ETL/ingestion/oil_price_client.py` | C46 |

## B. Verified statements (no change)

| Statement | Value | Source |
|---|---|---|
| Table III, all 36 cells | Reproduced to 3 dp | `check1.log` |
| Table IV, all 54 cells | Reproduced to 3 dp | `check1.log` |
| Table I-B (series-months, observed, missing, mean, median, SD; panel and Kyrgyz rows) | Reproduced | `check10.log` |
| 22 evaluation series / 13 economies; 44 training series / 22 economies | OK | `series_table`, coverage |
| 43 origins, 2023-01 to 2026-07 | OK | `results.json` meta |
| H1 −13.8% (CI −26.0% to +1.5%), Holm 1.000, best local = local LightGBM, 39 origins | OK | `results.json` |
| H2 overall −12.0%, shock −12.1%, Holm 1.000; MLP chosen on 2021–2022 origins | OK | `results.json` |
| H3 +4.5% (CI −3.0% to +12.4%), p 0.163, Holm 0.490, nine series; +0.4% after BOL masking | OK | `results.json`, sensitivity |
| H4 PR-AUC 0.190 vs 0.065, diff +0.125 (CI +0.058 to +0.271), p < 0.001; base rate 0.074; 64 of 861 | OK | `results.json` |
| Largest-supplier share PR-AUC 0.090; recall@10% 0.30 vs 0.08 | OK (0.0896; 0.297, 0.078) | `results.json` |
| Thresholds 0.70 / 0.80: 0.148 / 0.234 vs HHI 0.048 / 0.089 | OK | `results.json` |
| Brier raw 0.0806 vs base 0.0688; recalibrated rolling 0.0697, fixed 0.0688; mean p 0.171 | OK | `results.json` recalibration |
| Supply-side label p = 0.113 | OK | `results.json` |
| 28 episodes in 12 series | OK | `h4_exploratory_strata.csv` |
| Strata estimates +0.096 (CI −0.022 to +0.260) and +0.049 (CI −0.011 to +0.281) | OK (see N8 for the wording) | `h4_exploratory_strata.csv` |
| Bolivian sensitivity: h = 3 MASE ETS 0.979, local LightGBM 0.991, global 0.995; Holm verdicts unchanged | OK | sensitivity `accuracy.csv`, `results.json` |
| Global LightGBM pinball after correction 0.244; ETS 0.289 (C37) | OK: 0.2443 on 717 cases vs 0.2440 on 738 — equal at 3 dp by coincidence, not copied | sensitivity `accuracy.csv` |
| Event check: 13 of 33 pairs; 12.8 by chance (Phase 2.5 reference) | OK; exact matched-window reference **12.5**, P(X ≥ 13) = 0.50 | `check7.log` |
| Second snapshot revised 0.43% of months (24 of 5,536) | OK | `vintage_comparison.md` |
| 8 of 22 economies with median lag ≥ 200 days | OK (LAO, BDI, ZMB, KAZ, ZWE, AND, BFA, RWA) | `check12.log` |
| Kyrgyz gasoline vs energy balance within 3.7% from 2018 | OK | `kyrgyz_validation.md` |
| 9 of 37 events enter from start date | OK | `config/shock_events.csv` |
| Median correlation of YoY gasoline changes 0.04 | OK | `Results/phase2/eda_report.md` |
| Raw 80% coverage of learners 0.37–0.67; conformal 0.840–0.892 (80%), 0.966–0.992 (95%) | OK | Table IV |
| 878 stored Comtrade responses | OK (spec) | `run.py verify_data` |

## C. Open at the audit, verified during the rewrite

| Statement | Status |
|---|---|
| "two-month consumer-price lag is shorter than the observed delay for 10 of 22 economies" | **OK** — `Results/phase2_5/statistical_review.md`, PR-07 |
| Kyrgyz domestic production 2–5% of gasoline use 2020–2023, 23% in 2024; stocks 4.5 months in 2022 [2] | **OK** with corrected wording (N18); stored file `teb2024.xlsx`, sheet 9; 199.1 kt / (531.6 / 12) = 4.5 months |
| IEA/NSC net import dependency 0.77 / 0.86 (2024) [2] | **OK** — (522.1 − 76.4) / 579.2 = 0.77; (646.1 − 4.4) / 746.7 = 0.86 |
| All bibliographic details (C42–C46) | **Checked** — `../reference_check.md` |

## D. New numbers produced by the audit (exploratory; to be labelled as such)

| Analysis | Result |
|---|---|
| H4, series-cluster bootstrap | diff CI −0.003 to +0.298, one-sided p = 0.029 (`h4_resampling.csv`; `check5.py` with other random draws: −0.007 to +0.306, 0.031) |
| H4, two-way series × origin-block bootstrap | CI −0.031 to +0.407, p = 0.058 (`check5.py`: −0.045 to +0.424, 0.064) |
| H4, block length 1 / 3 / 12 | CIs +0.072–0.210 / +0.057–0.258 / +0.064–0.275; p < 0.001 |
| H4, leave-one-series-out | PR-AUC 0.137 (drop AZE gasoline) to 0.220 (drop BOL distillates); HHI 0.052–0.082 |
| Probability from raw quantiles | mean 0.102, Brier 0.0728, PR-AUC 0.208 |
| Cut point in Gaussian tail | 87 of 861 cases (10.1%) |
| Event check, exact chance | 12.5 expected, P(X ≥ 13) = 0.50; with one shared window per event 12.9 and 0.56 |
| Panel pooling (global vs local LightGBM, h = 3) | MASE +0.8% (CI −3.4% to +6.7%, p 0.39); pinball +19.9% (CI +13.0% to +25.0%) |
| Per-series 80% coverage, global LightGBM, h = 3 | all 867 cases: 0.71–1.00 (`coverage_by_series.csv`); 738 common cases: 0.67–1.00; KGZ gasoline 0.72, distillates 0.90 (39 cases) |
| Pinball gain over ETS without AZE gasoline and BOL distillates | +9.0% (CI +2.9% to +15.0%) instead of +38.8% |
| Runs E1, E1b, E2a, E2b | `sensitivity_comparison.csv`; summary in `methodology_audit.md` §12 |
| Conformal narrowing share (h = 3) | ETS 55%, SARIMA 55%, naive family 35–37%, learners 0% |
| Pre-2023 selection (released by 2022-12-31) | 23 series pass; 19 of current 22 kept |
| High-unit-value months kept (evaluation series) | 68 (BOL distillates 36, AZE gasoline 15); 4 more flagged months have no mass |
| Kyrgyz publication lag (median 2021+) | 67.5 days; panel median 85.5 |
| Pinball, snaive share from AZE gasoline + BOL distillates | 88% of total |
