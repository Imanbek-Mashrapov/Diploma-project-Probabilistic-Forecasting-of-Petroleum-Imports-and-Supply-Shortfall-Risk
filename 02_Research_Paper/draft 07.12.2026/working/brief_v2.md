# Brief v2: revision of the research paper for the pre-defence (30-35 pages, AIU template)

## Inputs
- `working/paper.md`: current paper (v1). All numbers in it were checked against the sources; reuse them.
- `working/appendix.md`: Appendices A-F, generated from the result files. DO NOT rewrite or renumber it; refer to its tables
  (Table A1 ... Table F2) from the main text instead of repeating them.
- `working/facts.md`, `working/review.md` (all review items were applied in v1; keep them applied), `working/brief.md`
  (citation rules, style rules and content rules still apply).
- Evidence: `04_Experiments_and_Data/Results/phase3/results.md`, `results.json`, `tables/*.csv`, `sensitivity/*`;
  `04_Experiments_and_Data/docs/decision_log.md` (entry 2026-11-27 on the Bolivian unit error).

## Output
`working/paper_v2.md`, same Markdown conventions as brief.md (front matter blocks, `# N Title` for chapters, `## N.M` sections,
`Table N.` caption lines above tables, `![Figure N. Caption](path)` figures, `$$ ... $$` equations, APA 7 author-year),
with one change: the level-1 heading for chapters is `# 1 Introduction`, `# 2 Related Work`, ... exactly as listed below.
Do NOT include the appendix; the builder appends appendix.md after Chapter 6. End with `# Data and Code Availability` and `# References`.

## Length (hard limit; the page budget depends on it)
12 pt, 1.5 line spacing gives about 330 words per page. Main text (Chapters 1-6, excluding tables, captions, equations, references):
**5,300-5,800 words**. Abstract 180-220 words. Chapter budgets: 1 = 650; 2 = 800 (+ comparison table); 3 = 1,600; 4 = 1,250 (+ 5 tables, 4 figures);
5 = 950; 6 = 450. Remove repetition: each fact is stated once, in its home section; later sections refer back.

## Structure (exact headings)
Front matter: `# <title>` (unchanged title), `## Authors and Affiliations` (keep placeholders), `## Abstract`, `## Keywords` (5-7),
`## List of Abbreviations` (only abbreviations used in the text; compact).
- `# 1 Introduction`: 1.1 Research Background; 1.2 Problem Statement; 1.3 Research Gap; 1.4 Research Objectives and Questions; 1.5 Research Contributions.
- `# 2 Related Work`: 2.1 Petroleum Import and Time-Series Forecasting; 2.2 Probabilistic Forecasting and Global vs Local Models;
  2.3 Energy Security, Supplier Concentration and Early-Warning Systems; 2.4 Comparative Analysis and Research Gap (keep the comparison table, trimmed to the most relevant 7-8 rows).
- `# 3 Data and Methodology`: 3.1 Data Sources and Dataset; 3.2 Data Processing and Validation; 3.3 Exploratory Data Analysis; 3.4 Feature Engineering;
  3.5 Forecasting Models; 3.6 Probabilistic Forecasting Framework; 3.7 Supply-Shortfall Risk Framework; 3.8 Evaluation Design and Statistical Testing.
- `# 4 Results`: 4.1 Descriptive Statistics; 4.2 Forecasting Performance; 4.3 Probabilistic Forecast Evaluation; 4.4 Shortfall Risk Detection and Hypothesis Testing; 4.5 Robustness and Sensitivity Analysis.
- `# 5 Discussion`: 5.1 Interpretation of Main Findings; 5.2 Comparison with Previous Studies; 5.3 Practical Implications for Kyrgyzstan and Other Landlocked Economies; 5.4 Limitations.
- `# 6 Conclusion`: 6.1 Main Findings (answer RQ1-RQ4 directly, one short paragraph each or one compact paragraph); 6.2 Scientific Contributions; 6.3 Policy Recommendations; 6.4 Future Research Directions.

## Figures (exactly these, numbered in this order)
1. `![Figure 1. Research framework: from data acquisition to hypothesis testing.](02_Research_Paper/draft 07.12.2026/working/figures/fig_framework.png)` in 1.4 or at the start of Chapter 3 (your choice; refer to it).
2. `![Figure 2. Data processing and validation workflow.](02_Research_Paper/draft 07.12.2026/working/figures/fig_workflow.png)` in 3.2.
3. Monthly import dynamics: `04_Experiments_and_Data/Figures/phase2/fig01_kyrgyz_monthly_imports.png` (4.1).
4. Forecasting model performance: `04_Experiments_and_Data/Figures/phase3/fig01_mase_by_model.png` (4.2).
5. Prediction interval evaluation: `04_Experiments_and_Data/Figures/phase3/fig02_coverage.png` (4.3).
6. Shortfall detection, forecast-based screening vs HHI: `04_Experiments_and_Data/Figures/phase3/fig03_shortfall_pr.png` (4.4).

## Tables in the main text
Chapter 2: comparison of studies. Chapter 3: data sources and their purpose (validation architecture table, see C6); feature categories (compact,
5 rows: historical, supplier, economic, geopolitical and shock, temporal; full dictionary is Table B1).
Chapter 4, exactly five: (a) Dataset Overview; (b) Forecasting Performance Comparison (MASE at h = 1, 3, 6 and three-month total, all nine models);
(c) Probabilistic Forecast Evaluation (h = 3: pinball, raw and conformal 80%/95% coverage, 80% width); (d) Hypothesis Testing Results (H1-H4:
comparison, estimate with CI, Holm p, verdict); (e) Shortfall Detection and Robustness (main label vs HHI with recall, alternative thresholds,
recalibrated Brier vs base-rate Brier, and the Bolivian variants' key verdict lines). Everything else goes to the appendix by reference.

## Mandatory scientific corrections (C1-C8)
- C1 H4: state H4 so that the PR-AUC difference is the confirmatory (formal) criterion and recall at the 10% alert budget is a supplementary
  descriptive measure. Say once, transparently, in 1.4 or 3.8: "As pre-specified, H4 named both PR-AUC and recall; the formal test was implemented
  on the PR-AUC difference, so PR-AUC is the confirmatory criterion and recall is reported descriptively. This clarifies the operationalisation and does
  not change the verdict." Apply consistently in 1.4, 3.8, 4.4, 6.1. Never write that recall was statistically confirmed.
- C2 Discrimination vs calibration: keep them separate everywhere. Forecast-based screening discriminates better than HHI (PR-AUC); raw probabilities
  overstate risk; recalibrated probabilities show no Brier skill over the base rate. Use "forecast-based shortfall screening"; never "calibrated
  shortfall probabilities". Interval calibration (coverage) is a different property and can be described as conservative (over-coverage).
- C3 Labels: the target is an import-shortfall signal built from recorded import volumes (Q/B < 0.75). Not stocks, retail availability, physical supply
  disruption or consumption. Define it once in 3.7, recall briefly in the abstract, 4.4 and 5.4.
- C4 Bolivian unit error (3.2 short mention; 4.5 main treatment; Table E5 detail): about 1,000-fold too small net weights for Bolivian middle distillates,
  January 2019 to December 2021 (median monthly mass 128-201 t against 67-136 kt in other years; unit value about 420-620 thousand USD per tonne);
  found in an independent review of unit values after the main evaluation; it passed cleaning because the density check applies only to the
  kilogram-quantity fallback and a high unit value only flags a record. Original data retained in the main protocol because the protocol and
  cleaning rules were fixed before the test block was scored, and changing them after seeing results would be a data-dependent revision; the correction
  is a sensitivity analysis specified and logged before it was run. Two variants: (B) Bolivian distillates dropped from the evaluation, no retraining;
  (A) the 36 affected months masked as missing and all models rebuilt. Unchanged: every Holm verdict and the sign of H4 (stronger after correction).
  Sensitive: the point-accuracy ranking (ETS lowest MASE at h = 1, 3, 6 after masking), the H3 estimate (+4.5% to +0.4%), the exploratory comparisons with simple forecasts. Bolivia is an evaluation economy for both products (Table A1).
- C5 Rolling origin (3.8): 43 monthly origins from January 2023 to July 2026: the test block starts in January 2023 as fixed in the approved protocol,
  after the 2021-2022 origins used only for the conformal step and for choosing the neural candidate; it ends in July 2026 because August 2026 was the latest
  month released at the snapshot (cases without an observed outcome drop out). Training windows expand from the first origin (December 2016); global
  models refit every 3 origins. Time order cannot be shuffled: random splits would let future months train models that forecast the past and would
  break serial dependence. Visibility: a value is used at origin M only if its first-release date is on or before the end of M; with publication lags
  a one-month-ahead forecast typically lies three to four months beyond the last visible observation. Pseudo-real-time with release-lag emulation on
  final-vintage values; public Comtrade does not expose earlier vintages (limitation).
- C6 Counts (use exactly; see Table A2): 43 candidate economies; 44 modelled series from 22 economies (training pool); 22 evaluation series from 13
  economies; 43 rolling origins; 861 shortfall forecast cases (evaluation series x origins with observed three-month outcome); 64 positive cases
  (base rate 0.074), forming 28 episodes in 12 series. Accuracy tables use cases common to all models (778 at h = 1, 738 at h = 3, 678 at h = 6, 732 for the three-month total). Never let two of these be confused.
- C7 Validation architecture table (3.1), with these rows: UN Comtrade monthly partner records = primary monthly physical import data (all series);
  NSC Fuel and Energy Balance = annual physical-volume validation, Kyrgyzstan only (mean absolute difference 3.7% over complete years since 2018);
  NSC import tables and monthly express reports = import value validation, Kyrgyzstan only; mirror trade statistics (Russian exports to the candidates,
  2015-2021) and annual World rows = record reconciliation; EIA Brent, BIS exchange rates, IMF consumer prices, GPR = explanatory variables;
  World Bank indicators = descriptive only; event calendar (37 sourced events) = shock features and an alternative label. State plainly that no other
  country has independent physical-volume validation.
- C8 Testing (3.8 + 5.4): primary (confirmatory, Holm over four tests) = H1, H2 shock half, H3, H4 (PR-AUC). Exploratory = recall, strata, simple-forecast
  benchmarks, recalibration, ablations, sensitivities. HLN-corrected Diebold-Mariano on per-origin mean losses for H1-H3; moving-block bootstrap over
  origins (blocks of six, 2,000 resamples) for intervals and the H4 difference. Point out: (i) H1's reference is the best local model chosen on the Kyrgyz
  test cases (local LightGBM), a selection that favours the reference and makes H1 conservative; (ii) overlapping three-month windows make errors and
  labels serially dependent: the HLN correction and the block bootstrap address this only in part, and the 64 positives form only 28 episodes, so the
  effective sample for H4 is small; (iii) H3's contrast also adds economic and unit-value features, so it bounds the joint supplier-and-shock contribution.
  Do not change the protocol.

## Other content rules
- All verdicts unchanged: H1, H2, H3 not supported; H4 supported against HHI on PR-AUC, with its qualifications (HHI below base rate in the pooled sample but above it in the import-dominant stratum, no significant gain over simple forecasts, no gain on import-dominant series, probabilities not calibrated).
- Never claim prediction of physical shortages; never call final-vintage data real-time; keep negative results as prominent as the positive one.
- 3.4: compact feature-category table + one paragraph; refer to Table B1. 3.5: the nine models and their roles (local/global, statistical/boosting/neural); hyperparameters to Table C1; state deviations once (RF, XGBoost, TCN, N-BEATS, TFT not run; LightGBM single seed while networks average five seeds).
- Keep these equations (renumber 1..n): target relative to level; MASE; pinball loss; conformal adjustment; Q/B label; shortfall probability; HHI.
- Kyrgyz October 2026 origin: one sentence in 5.3 (2nd of 36 series, raw 0.62, recalibrated 0.31; outside the evaluated test block; watch-list only).
- Placeholders stay as `[Supervisor name, title]`, `[e-mail]`, `[REPOSITORY URL]` (do not invent personal data).
- Every in-text citation must appear in References and every reference must be cited; drop references no longer cited. Keep preprints marked "[Preprint]" and working papers "[Working paper]".
- Style: as brief.md (plain, specific, varied sentences; no stock phrases; no em dashes; no internal project jargon; no mention of how the text was produced).
