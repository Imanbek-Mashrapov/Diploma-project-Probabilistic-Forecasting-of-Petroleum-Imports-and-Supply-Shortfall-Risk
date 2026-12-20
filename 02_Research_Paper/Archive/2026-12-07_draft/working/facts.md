# Fact sheet for the research paper

Paths are relative to `04_Experiments_and_Data/` (call it `P/`) unless they start with ``. "COMPUTED" = read-only computation by the author of this sheet on existing files (script not saved in the repo). Rules v1.0, snapshot 2026-11-02, dataset v1.0.0 (`P/Datasets/research/VERSION.json`: built 2026-11-02, window 201501-202608). Nothing here was re-run through the pipeline.

---
## A. Data sources and collection

| Source | Used for | Period / frequency | Location (`P/Datasets/raw/`) | Source doc |
|---|---|---|---|---|
| UN Comtrade monthly partner-level (imports, HS 271011/12/19/20, plus 2709, 2710, 2711 context) | Target mass, suppliers, HHI | 2011 to Aug 2026 pulled; analysis window 2015-01 to 2026-08; monthly; 43 candidate reporters | `un_comtrade/2026-11-02/bilateral` (651 files) | `docs/data_sources.md`, `Results/phase2/dataset_inventory.md` |
| UN Comtrade monthly World rows | Audit/tier screening, fallback total (578 series-months) and a check, never added to partner rows | same | `.../world_audit` (204 files) | `Results/phase2/dataset_inventory.md`; `Datasets/research/transformation_log.csv` |
| Comtrade availability listings | Release dates (`first_released`), publication lags | 43 files | `.../availability` | `Results/phase2/dataset_inventory.md` |
| Comtrade annual World, Russian mirror exports, KGZ all-goods | Validation only | annual 2015-2025 (11 files); mirror 2015-2021 (8); KGZ all goods 2023-2026 (4) | `annual_world/`, `mirror_russia/`, `kgz_all_goods/` | same |
| Comtrade reference files | Codes (HS2007-HS2022) | static | `reference/` (7 files) | `docs/data_sources.md` |
| EIA Europe Brent, WTI spot | Indicator (Brent used as feature, lag 1 month) | monthly average, to Sep 2026 | `oil_prices/` | `docs/data_sources.md`; lag from `config/settings.yaml` `modeling.external_lag_months` |
| Caldara-Iacoviello GPR (global, Russia) | Indicator (lag 1 month) | monthly, to Sep 2026 | `gpr/` | same |
| BIS WS_XRU exchange rates | Indicator (lag 2 months) | monthly average, to Sep 2026; 27 of 28 countries | `fx/` | `docs/data_sources.md`; `Results/phase2/research_feasibility_report.md` Q7 |
| IMF CPI all items | Indicator (lag 2 months) | monthly, 40 countries, to 2026; 27 of 28 countries in panel | `macroeconomic/` | same |
| World Bank WDI (GDP, population, industry share, inflation) | Annual covariate, EDA only; excluded from features | annual to 2025 | `macroeconomic/` | `docs/data_sources.md`; `spec.md` rule 6 |
| NSC Kyrgyzstan Fuel and Energy Balance, 2024 edition | Validation, import dependency (KGZ only) | annual, 1999 and 2005-2024 | `energy_balance/` | `docs/data_sources.md` |
| NSC table 4.03.00.12 imports of main commodities | Value validation | annual 1994-2025 | `official_kg/` | same |
| NSC monthly express reports (all goods, no fuel detail) | Vintage check | monthly 2024 to Aug 2026, 20 reports | `official_kg/` | same |

- Not used: EIA API (needs key; public files cover same series), NBKR, JODI (no KGZ/UZB/TKM/MNG data), industrial production, press articles (only as secondary quotes). Source: `docs/data_sources.md`.
- Retrieval date: all 2026-11-02 (energy balance first downloaded 2026-11-01). Source: `docs/data_sources.md`.
- Raw responses, snapshot 2026-11-02: **878** stored (799 with records, 79 stored empty answers), all match SHA-256 hashes. Breakdown 651 + 204 + 8 + 11 + 4 = 878 (COMPUTED sum of `dataset_inventory.md` rows; manifest `Datasets/raw/un_comtrade/2026-11-02/manifest.jsonl` has 878 lines, COMPUTED). Sources: `docs/data_integrity.md`, `Results/engineering/reproducibility_audit.md`.
- Raw manifest SHA-256: `2a5f3478...45844b` (`Datasets/research/VERSION.json`).
- Second snapshot 2026-11-25: validation only (revision measurement, never used to rebuild or retrain). Manifest has 337 records (COMPUTED line count), of which 73 tasks were downloaded twice (concurrent runs; same row counts, only `elapsedTime` differs). Window 201501-202610, HS 271011/12/19/20, flows M. Sources: `config/settings.yaml` `vintage`, `docs/data_integrity.md` A6, `Results/engineering/reproducibility_audit.md`.
- Comtrade access: header `Ocp-Apim-Subscription-Key`; keyed limits 500 calls/day, 12 periods/call (`config/settings.yaml` `comtrade`).
- Caveat: `isReported`, `isAggregate`, `legacyEstimationFlag` undocumented, carried but not relied on (`docs/data_sources.md`). "Partner" probably means origin/seller, not corridor (`research_feasibility_report.md` Q6).

---
## B. Dataset description

**Candidate and tier counts** (`Results/phase2/phase2_facts.json`; COMPUTED check from `Datasets/research/country_product_coverage.csv` gives identical numbers)

| Item | Value |
|---|---|
| Candidate countries | 43 (`config/countries.csv`, per `spec.md`) |
| Countries with any monthly mass | 34 (`phase2_facts.json`) |
| Tier 1 (evaluation) | 22 series (11 gasoline, 11 distillates incl. blends), 13 countries, 3,021 observations |
| Tier 1+2 (training pool) | 44 series (22 + 22), 22 countries, 5,549 observations |
| Tier 3 | 21 per product (descriptive only; reasons in `country_product_coverage.csv`) |
| Tier 1 gasoline | AND, ARM, AZE, BOL, CHE, HUN, KGZ, LUX, MDA, MKD, PRY |
| Tier 1 distillates | AND, ARM, BOL, CHE, CZE, KGZ, LUX, MDA, MKD, PRY, SRB |
| Tier 2 adds | BFA, BDI, KAZ, LAO, RWA, SVK, UZB, ZMB, ZWE (`research_feasibility_report.md` Q2) |
| Series reaching 2026-06 | 12 of 22 gasoline series (`research_feasibility_report.md` Q4) |
| Median release lag >= 200 days | 8 of 22 panel countries (same) |
| KGZ | only Central Asian Tier 1; KAZ, UZB Tier 2; TJK, TKM no monthly data |

**HS codes per target** (`spec.md` section 2; `docs/data_dictionary.md`): gasoline proxy = 271011 + 271012 (`product_group=gasoline`); distillates incl. blends = 271019 + 271020 (`middle_incl_blends`; label "distillates", never "diesel"). For KGZ it equals 271019 alone (blends negligible; `research_feasibility_report.md` Q3). Not targets: LPG (descriptive), crude 2709 (context), heading 2710 (reconciliation only), biodiesel blends alone. HS6 cannot separate diesel/jet/fuel oil.

**Window:** 2015-01 to 2026-08 = 140 months (COMPUTED from parquet; `VERSION.json`).

**Series-months by `data_status`, window 2015-01..2026-08** (COMPUTED from `Datasets/research/petroleum_imports_monthly.parquet`, filtered by `quality_tier` in `country_product_coverage.csv`)

| data_status | Tier 1 (22 series, 3,080 series-months) | Tier 1+2 (44 series, 6,160) |
|---|---|---|
| observed (mass present) | 3,021 (98.1%) | 5,549 (90.1%) |
| outside_reporting_span | 23 (0.75%) | 462 (7.5%) |
| reporting_interruption | 15 (0.49%) | 110 (1.8%) |
| mass_rejected_by_check | 18 (0.58%) | 33 (0.54%) |
| no_record_in_published_month | 2 (0.06%) | 3 (0.05%) |
| value_reported_mass_missing | 1 (0.03%) | 3 (0.05%) |

Missing months are never filled (`docs/missing_data_policy.md`). Transformation counts (`Datasets/research/transformation_log.csv`): partner rows summed 135,970; World-row fallback 578 series-months; mass removed by low unit-value check 89 series-months; kg-quantity used where net weight empty 1,822 rows; kg quantity rejected by density test 3 rows; interpolation 0; zero-fill 0.

**Coverage facts** (`research_feasibility_report.md` Q6): partner rows with mass cover >= 90% of import value in 99.4% of 6,505 series-months; only 81 of 6,505 have unallocated partner share >10%. The 6,505 figure was NOT recomputed here (population of the 6,505 not stated in the file).

**Kyrgyz validation** (`Results/phase2/kyrgyz_validation.md`, `research_feasibility_report.md` Q5)
- KGZ: 133 of 140 months observed for each product (COMPUTED; 3 rejected + 4 interruptions per product).
- Gasoline mass vs NSC energy balance: mean abs difference 3.7% from 2018 (complete years 2018, 2020-2024); 4.5% over complete years 2015, 2018, 2020-2024 (7 years). Ratios: 2018 1.02, 2019 0.81 (10 months only), 2020 0.89, 2021 1.01, 2022 0.95, 2023 0.98, 2024 1.01. 2016-2017 ratios 0.72 / 0.82 (2017: 1.08 with labelled litre estimate).
- Gasoline value vs NSC table: within 5% in 2022-2024 (0.95, 1.00, 0.99); 2025 ratio 0.78.
- Gasoline exports vs balance 2024: 77.6 vs 76.4 kt. Partner rows vs World: no month differs by more than 5% in value.
- Russian mirror/Comtrade KGZ: 0.93-1.02 in 2018 and 2021; 0.33-0.37 in 2016-2017 (unexplained).
- Recent KGZ values are first-release; later national figures about 9% higher (all goods, median) (`unresolved_issues.md` item 1).

---
## C. Preprocessing / ETL rules (exact thresholds)

Sources: `config/settings.yaml`, `docs/methodology.md`, `docs/missing_data_policy.md`, `spec.md` section 3.

| Rule | Value |
|---|---|
| Mass | net weight if > 0; else qty/altQty only if unit is kg; litres and value never converted to `import_mass_t` |
| Density test (kg/L) on kg-quantity fallback | gasoline 0.68-0.80; LPG 0.48-0.62; others 0.60-1.05 (`docs/methodology.md`; code does not test netWgt, `Results/phase2_5/statistical_review.md`: the BOL x1000 unit error passes) |
| Unit-value plausible band (USD/t) | gasoline 150-4000; middle_heavy 150-6000; middle_incl_blends 150-6000; lpg 100-4000; crude 80-2500; biodiesel_blend 100-8000; waste_oil 10-8000; total_2710 150-6000 |
| Brent-deflated unit value vs centred 13-month median | low 0.5 (mass removed, record kept), high 2.0 (flag only); `min_value_share_with_mass` 0.5 |
| Outlier flag | robust z > 4.0 on log mass (flag, not removal) |
| Partner vs World tolerance | 0.05 |
| Totals | sum of partner rows; World row = check or labelled fallback (`total_source`), never added |
| HS | 2710 never summed with its six-digit lines; crude never combined with refined |
| Imputation | none; no zero-fill; annual not spread to months |
| Tier rules in settings | Tier 1: min_months 120, min_mass_share 0.95, max_gap_months 6; Tier 2: min_months 60, min_mass_share 0.80; min tonnes/month 100; max exports/imports 0.5; max blend share 0.2 (`screening`) |
| As-of visibility | value visible at origin M only if `first_released` <= end of M (`Models/panel.py` `origin_end`; `Models/features.py`) |
| External lags (months) | Brent 1; GPR 1; Russia GPR 1; FX 2; CPI 2 (`modeling.external_lag_months`) |
| Features excluded | `uv_relative`, `flag_uv_low`, `flag_mass_outlier`, volume estimate, publication-lag summaries, WDI, KGZ balance, provisional importer type (`research_decisions.md` Phase 2.5 ruling) |

WARNING (inconsistency): the tier rule actually used by the modelling is `ETL/research/coverage.py` `RULES` (t1_months 120, coverage >= 85%, max gap 6, last month >= 202506, min supplier months 84, t2_months 84, exports/imports < 0.5), read via `country_product_coverage.csv` -> `Models/panel.py series_table`. The `screening` block in `settings.yaml` (mass_share 0.95, Tier 2 60 months) is NOT what built the tiers. The 2026-11-25 ruling (D3) names `coverage.RULES` as authoritative (`research_decisions.md`). Cite the code values.

---
## D. EDA highlights (`Results/phase2/eda_report.md`, `Results/phase2/tables/`)

**Kyrgyz annual import mass, kt** (`eda_report.md` section 1; "distillates" column = HS 271019 / `middle_heavy`, identical to `middle_incl_blends` for KGZ)

| Year | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (6 mo) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gasoline | 566.2 | 381.3 | 384.3 | 642.2 | 392.1 | 488.3 | 623.7 | 546.6 | 486.6 | 529.6 | 505.7 | 235.8 |
| Gasoline months observed | 12 | 11 | 10 | 12 | 10 | 12 | 12 | 12 | 12 | 12 | 12 | 6 |
| Distillates | 621.8 | 552.7 | 736.3 | 816.8 | 502.0 | 599.8 | 667.6 | 552.1 | 585.0 | 894.4 | 1,080.2 | 468.3 |

Years with fewer than 12 months are partial sums, not comparable. YoY gasoline change between adjacent full years: -12% to +28%.

**Segments (PELT change points, min segment 6 months; `tables/kyrgyz_segments.csv`)**: gasoline 2015-01 (16 mo, 46.4 kt), 2016-06 (6, 20.6), 2016-12 (99, 42.2), 2025-07 (12, 29.0); distillates (`middle_heavy`) 2015-01 (89, 52.4), 2022-11 (6, 25.3), 2023-05 (11, 55.1), 2024-04 (27, 80.9). Breaks detected across panel by year: 2015 7, 2016 25, 2017 15, 2018 8, 2019 17, 2020 25, 2021 21, 2022 23, 2023 16, 2024 8, 2025 7, 2026 3. The July 2025 gasoline shift coincides with Russian restrictions and with first-release data, so its size is uncertain.

**Seasonality** (`tables/seasonality_kruskal.csv`, `tables/stl_strength.csv`)
- KGZ gasoline Kruskal-Wallis H = 33.9, p = 0.0004 (text: p < 0.001); highest December (1.36 of annual mean), lowest September (0.66).
- KGZ distillates (271019): H = 11.2, p = 0.42; no clear seasonality.
- STL (longest gap-free run) KGZ gasoline: seasonal strength 0.35, trend 0.09. KGZ distillates: seasonal 0.59, trend 0.63 (`stl_strength.csv`; not quoted in `eda_report.md`).
- Panel (44 series) median seasonal strength 0.22, median trend strength 0.49 (`eda_report.md`; COMPUTED median of `stl_strength.csv` gives 0.220 / 0.490, n=44).

**Volatility / dependence** (`eda_report.md` section 4)
- KGZ gasoline robust sd of monthly log change 0.39, rank 14 of 22, panel median 0.32.
- Median lag-12 autocorrelation of log mass 0.20.
- Median pairwise correlation of YoY gasoline changes 0.04 (KGZ 0.01).
- Concentration: KGZ gasoline median 12-month HHI 0.89 (`supplier_concentration_summary.csv`: 0.894); panel median 0.53 (equals the median over the 22 gasoline series Tier 1+2, COMPUTED 0.533; the median over all 44 series is 0.460).

**External indicators** (`eda_report.md` section 7; YoY log changes, 44 series): median rho Brent 0.13 (lag 0), exchange rate -0.06, global GPR 0.07, inflation 0.02, Russia GPR 0.07. 155 of 862 tests pass Benjamini-Hochberg 5% (overlapping windows make p-values too small); KGZ 0 of 40 pass (max rho 0.23); GDP 0 of 39 series with p < 0.05.

**Shortfall labels recomputed** (`eda_report.md` section 8): gasoline 11 episodes (27 flagged months, 112 evaluable) clean data; distillates 7 episodes (22 flagged, 112 evaluable) clean vs proposal 8.

---
## E. Descriptive statistics (paper section 4.1)

**Filter (COMPUTED).** Rows of `Datasets/research/petroleum_imports_monthly.parquet` with `month` in 2015-01..2026-08 (140 months), merged on (`iso3`, `product_group`) with `Datasets/research/country_product_coverage.csv` rows where `quality_tier == "Tier 1"` (evaluation set; this is the tier source `Models/panel.py series_table` reads; tier built by `ETL/research/coverage.py` RULES) and `product_group` in {gasoline, middle_incl_blends}. Statistics on `import_mass_t` / 1000 (kt), observed months only (non-missing mass), pooled over series-months, sample SD (ddof=1). Share missing = 1 - observed / (series x 140). Missing months are not imputed. Pooled stats are dominated by large importers; they are not per-series averages.

| Scope | Product | Series | Series-months | Observed | Share missing | Mean kt | Median kt | SD kt | Min kt | Max kt |
|---|---|---|---|---|---|---|---|---|---|---|
| Tier 1 | gasoline | 11 | 1,540 | 1,506 | 2.2% | 41.62 | 26.90 | 40.12 | 0.00001 (0.01 t) | 206.53 |
| Tier 1 | distillates incl. blends | 11 | 1,540 | 1,515 | 1.6% | 117.06 | 73.07 | 117.66 | 0.002 | 603.18 |
| Tier 1+2 (training pool) | gasoline | 22 | 3,080 | 2,770 | 10.1% | 36.15 | 23.13 | 35.72 | 0.00001 | 206.53 |
| Tier 1+2 (training pool) | distillates incl. blends | 22 | 3,080 | 2,779 | 9.8% | 94.98 | 69.01 | 95.93 | 0.002 | 603.18 |
| KGZ only | gasoline | 1 | 140 | 133 | 5.0% | 43.48 | 42.27 | 17.34 | 7.93 | 92.09 |
| KGZ only | distillates incl. blends | 1 | 140 | 133 | 5.0% | 60.74 | 59.49 | 25.38 | 16.72 | 194.43 |

Observed totals check: 1,506 + 1,515 = 3,021 (matches Tier 1 count in `phase2_facts.json`); 2,770 + 2,779 = 5,549 (matches).
Note: the minimum of 0.01 t (Tier 1 gasoline) is a near-zero reported value kept as observed; it is not a zero fill.
Note: KGZ distillate mean here (60.7 kt) differs from the segment means in section D because those are by PELT segment.

---
## F. Supplier concentration (section 4.6)

**HHI across the 22 Tier 1 series** (COMPUTED from `Results/phase2/tables/supplier_concentration_summary.csv`, column `hhi_12m_median` = median over time of trailing 12-month HHI per series; summary spans each series' full available supplier months, e.g. KGZ 168 months, which exceeds the 140-month window: unexplained, see inconsistencies)

| Statistic | All 22 | Gasoline (11) | Distillates (11) |
|---|---|---|---|
| Median | 0.514 | 0.578 | 0.406 |
| Mean | 0.485 | n/a | n/a |
| Min / max | 0.196 / 0.945 | 0.196 / 0.945 | 0.212 / 0.698 |
| 10% / 25% / 75% / 90% | 0.213 / 0.306 / 0.629 / 0.715 | n/a | n/a |
| Series with median 12m HHI >= 0.25 | 17 of 22 | n/a | n/a |

Largest-supplier share (`largest_share` column, Tier 1): median 0.669, range 0.378-0.997 (gasoline median 0.738; distillates 0.590). Russia is the top supplier in Tier 1 for ARM and KGZ (gasoline), ARM and KGZ (distillates), AZE gasoline (Russia share 0.387); Tier 2: KAZ 0.94 / 0.85, UZB 0.74 / 0.68 (summary csv `russia_share`).

**Kyrgyzstan by year** (COMPUTED from `petroleum_imports_monthly.parquet` columns `hhi_12m`, `largest_supplier_share`, `russia_share`; mean of months with non-missing values in that year; top supplier is Russia in every year for both products)

| Year | Gas n | Gas HHI12m mean (min-max) | Gas top-supplier share | Gas Russia share | Dist n | Dist HHI12m mean (min-max) | Dist top-supplier share | Dist Russia share |
|---|---|---|---|---|---|---|---|---|
| 2015 | 9 | 0.986 (0.972-1.000) | 0.989 | 0.989 | 9 | 0.686 (0.609-0.820) | 0.740 | 0.740 |
| 2016 | 12 | 0.948 (0.935-0.969) | 0.970 | 0.970 | 12 | 0.580 (0.491-0.666) | 0.660 | 0.550 |
| 2017 | 12 | 0.931 (0.924-0.940) | 0.963 | 0.805 | 12 | 0.567 (0.488-0.725) | 0.824 | 0.824 |
| 2018 | 12 | 0.836 (0.679-0.921) | 0.818 | 0.818 | 12 | 0.699 (0.655-0.715) | 0.795 | 0.795 |
| 2019 | 10 | 0.648 (0.603-0.729) | 0.842 | 0.842 | 10 | 0.619 (0.589-0.666) | 0.755 | 0.740 |
| 2020 | 12 | 0.719 (0.625-0.810) | 0.776 | 0.734 | 12 | 0.698 (0.633-0.742) | 0.830 | 0.830 |
| 2021 | 12 | 0.768 (0.645-0.908) | 0.954 | 0.954 | 12 | 0.804 (0.720-0.886) | 0.927 | 0.927 |
| 2022 | 12 | 0.924 (0.916-0.935) | 0.964 | 0.964 | 12 | 0.904 (0.887-0.913) | 0.930 | 0.930 |
| 2023 | 12 | 0.845 (0.792-0.926) | 0.876 | 0.876 | 12 | 0.813 (0.743-0.878) | 0.853 | 0.853 |
| 2024 | 12 | 0.849 (0.797-0.872) | 0.913 | 0.913 | 12 | 0.698 (0.634-0.760) | 0.784 | 0.784 |
| 2025 | 12 | 0.812 (0.737-0.875) | 0.892 | 0.892 | 12 | 0.563 (0.521-0.621) | 0.655 | 0.655 |
| 2026 (to Aug) | 6 | 0.758 (0.725-0.823) | 0.893 | 0.893 | 6 | 0.504 (0.486-0.514) | 0.620 | 0.620 |

KGZ overall median 12m HHI: gasoline 0.894, distillates 0.698; median largest share 0.960 / 0.858; 4 gasoline suppliers vs 18 distillate suppliers; top-3 share 1.000 / 0.989 (summary csv). Gasoline HHI is high in most years, so it has little variation to use as a predictor (`eda_report.md` section 6).

**High-dependence series (top-supplier share >= 0.70 before 2023).**
- Quoted from `Results/phase3/results.md` (H3 definition: largest supplier >= 0.70, median before 2023): **17 series**: ARM:gasoline, AZE:gasoline, CHE:gasoline, KAZ:middle_incl_blends, KGZ:gasoline, KGZ:middle_incl_blends, LAO:gasoline, LAO:middle_incl_blends, LUX:middle_incl_blends, MDA:gasoline, MKD:gasoline, MKD:middle_incl_blends, RWA:gasoline, ZMB:gasoline, ZMB:middle_incl_blends, ZWE:gasoline, ZWE:middle_incl_blends.
- COMPUTED independently (median monthly `largest_supplier_share`, 2015-01..2022-12, the 44 series): also 17 series, but a different membership (11 Tier 1 + 6 Tier 2; includes KAZ:gasoline, LUX:gasoline, MDA:middle_incl_blends, excludes RWA and ZMB). See inconsistencies. Use the `results.md` list for H3.

**H4 facts** (`Results/phase3/results.md`, `flag_75`, 861 Tier 1 cases, 64 positives, base rate 0.074): PR-AUC forecast 0.190, HHI ranking 0.065, top-supplier share 0.090; recall at 10% alert budget 0.30 forecast vs 0.08 HHI; p < 0.001 (Holm < 0.001). HHI PR-AUC is below the base rate (0.065 < 0.074). Difference CI vs HHI +0.058 to +0.271 (`tables/h4_exploratory_benchmarks.csv`, HHI row; `research_decisions.md`).

---
## G. Modelling setup (`config/settings.yaml` `modeling`; `docs/decision_log.md`; `Models/`)

| Item | Value |
|---|---|
| Rules version | 1.0, frozen 2026-11-24 (provisional, supervisor sign-off pending) |
| Products | gasoline; distillates (`middle_incl_blends`) |
| Training pool / evaluation | Tier 1+2 (44 series) / Tier 1 (22 series) |
| First origin producing training examples | 2016-12 |
| Calibration origins | 2021-01 to 2022-12 (conformal step and tuning only) |
| Test origins | 2023-01 to 2026-07 = 43 monthly origins (`results.md`); forecasts.parquet holds 70 origins 2021-01 to 2026-10 (COMPUTED); the 2026-10 origin is a live forecast |
| Horizons | h = 1, 3, 6 months; sum3 = total of months 1-3 |
| Quantiles | 0.025, 0.10, 0.50, 0.90, 0.975 |
| Conformal | window 24 origins, min 30 scores |
| Shortfall | threshold 0.75 (sensitivity 0.70, 0.80), baseline = same 3 calendar months of previous 3 years |
| Recalibration | Platt, window 24, min events 10 (post hoc, added 2026-11-25) |
| Refit | learned global models refitted every 3 origins |
| Seeds | [0,1,2,3,4]; neural models average 5 seeds; LightGBM uses `random_state = 0` only (`Models/learners.py LightGBMQuantile`, default seed 0; no 5-seed loop found) |
| Own-history window | 18 lags; level = mean of last 12 visible log1p masses (min 6) |
| Targets | `log1p(mass) - level` |
| LightGBM | 300 trees, lr 0.05, 15 leaves, min_child_samples 20 (10 for local), subsample 0.8, colsample 0.8; objective quantile; country as categorical (global only); `n_jobs=1` |
| Neural | hidden 64, country embedding 8, dropout 0.1, 60 epochs, batch 256, lr 0.002, weight decay 1e-4; residual MLP (N-BEATS-style blocks) and GRU over lags with visibility mask |
| Tuning | none; fixed defaults, same budget for all learned models |
| Alert budget | 10% of series-origins |
| Monitor | model `lgbm_global`; amber 0.20, red 0.40 on shortfall probability |
| Hardware / runtime | Full backtest 15-30 minutes on 12 cores (`docs/reproducibility.md`); about 25 minutes (project specification); PyTorch 2.15.0+cpu, no CUDA (`Results/engineering/status_report.md`). Exact machine spec NOT AVAILABLE in repo |
| Reproduction | features + evaluate re-run reproduces tracked results bit-for-bit (17 artifacts, max diff 0); learned models not re-fitted in the check (`docs/reproducibility.md`) |

**Models run (9):** Naive, seasonal naive, 12-month mean (rule-based local, empirical-residual quantiles); ETS (latest unbroken run of >= 36 months); SARIMA(0,1,1)(0,1,1)12 on log mass; LightGBM local; LightGBM global; MLP global; GRU global (`docs/decision_log.md` "Models (deviations)").
**Models NOT run vs proposal:** random forest, XGBoost, TCN, full N-BEATS, Temporal Fusion Transformer (graph attention was optional). Source: `Results/phase3/results.md` "Limits", `docs/decision_log.md`.

**Features** (`Models/features.py`):
- Own history: `lag0..lag17`, `last1`, `last3`, `seas12`, `seas24`, `since_last`, `n_vis24`, `vol12`, `moy_sin`, `moy_cos`, `h`, `is_sum3`, `is_distillate`.
- Supplier (value at last visible month): `hhi_12m`, `largest_supplier_share`, `russia_share`.
- External: `brent_log`, `brent_chg3`, `brent_chg12`, `gpr_global`, `gpr_rus`, `fx_chg12`, `cpi_chg12`.
- Shock calendar counts (visible from announcement date): `shock_supply_active`, `shock_supply_recent`, `shock_demand_active`.
- Unit value: `uv_asof` (Brent-deflated, relative to last-12 median).
- Country id categorical (global LightGBM; embedding in neural).
- Disclosure: lag/level/supplier features use final-vintage values with release-date masking (pseudo-real-time); `hhi_12m`, `uv_asof`, `cpi_chg12`, `shock_*` flagged for reconstruction in v1.1 (`research_decisions.md`).

**Ablations run** (`Models/backtest.py variants()`; LightGBM global, h = 3; one change at a time; positive change = worse than full model; `Results/phase3/tables/ablation.csv`)

| Variant | What changes | Cases | MASE change | Pinball change | cover80 |
|---|---|---|---|---|---|
| abl_from_2018 | training targets from 2018-01 | 867 | -0.1% | +0.3% | 0.877 |
| abl_no_external | drop external indicators | 867 | -1.4% | +3.6% | 0.879 |
| abl_no_shock | drop shock-calendar features | 867 | +1.1% | +2.7% | 0.869 |
| abl_no_supplier | drop supplier features | 867 | -2.4% | -0.1% | 0.860 |
| abl_no_uv | drop lagged unit value | 867 | -0.3% | +1.9% | 0.862 |
| abl_own_history | own history only (no supplier/external/shock/uv) | 867 | -3.1% | +3.7% | 0.886 |
| abl_strict_importers | train on provisional strict importers only (scored on them) | 540 | -0.3% | +16.5% | 0.935 |
| abl_train_to_2021 | training frozen at 2021-12 | 867 | -2.6% | -2.4% | 0.877 |
| abl_without_kgz | leave KGZ out of training (scored on KGZ) | 78 | +2.2% | +3.8% | 0.744 |
| abl_no_conformal | raw vs conformal intervals | 867 | 0.0% | -9.1% | 0.675 |
| abl_local_training | local LightGBM vs global | n/a (blank in csv) | +0.8% | +24.9% | 0.893 |

Not run from spec list: COVID-excluded run, Bai-Perron robustness, shortfall-threshold / baseline-window / lag robustness beyond thresholds 0.70/0.80, Tree SHAP (not found in `results.md`; NOT VERIFIED whether computed elsewhere).

---
## H. Results to quote (all from `Results/phase3/results.md` unless stated)

**Hypotheses** (Holm over 4 tests; one-sided p)

| Hypothesis | Test | Result | p raw | p Holm | Verdict |
|---|---|---|---|---|---|
| H1 global cuts KGZ MASE >= 5% vs best local, h=3 | LightGBM global vs local | -13.8% (95% CI -26.0% to +1.5%) | 0.943 | 1.000 | not supported |
| H2 neural not better overall, better in shocks | MLP global vs LightGBM global, h=3 | overall -12.0% (p=0.980); shock -12.1% on 111 cases | 0.999 | 1.000 | not supported |
| H3 supplier + shock cut pinball >= 3% (high dependence) | LightGBM global vs own-history | +4.5% (95% CI -3.0% to +12.4%) | 0.163 | 0.490 | not supported |
| H4 forecast probability beats HHI | PR-AUC, recall at 10% budget | PR-AUC 0.190 vs 0.065 (base rate 0.074); recall 0.30 vs 0.08 | <0.001 | <0.001 | supported |

Shock-window cases at h=3: 104 (all models share) vs 111 (MLP-LightGBM pair) (`research_decisions.md` clarifies; `results.md` text says 104).

**MASE (cases every model forecast)**

| model | m1 | m3 | m6 | sum3 |
|---|---|---|---|---|
| Naive | 1.200 | 1.264 | 1.297 | 1.416 |
| Seasonal naive | 1.136 | 1.137 | 1.148 | 1.075 |
| 12-month mean | 0.947 | 0.989 | 1.036 | 1.006 |
| ETS | 0.964 | 0.983 | 0.990 | 1.148 |
| SARIMA | 1.007 | 1.059 | 1.069 | 1.335 |
| LightGBM, local | 0.974 | 0.982 | 1.011 | 1.009 |
| LightGBM, global | 0.929 | 0.976 | 1.015 | 0.981 |
| MLP, global | 1.017 | 1.064 | 1.121 | 1.049 |
| GRU, global | 1.032 | 1.092 | 1.154 | 1.072 |

n cases at h=3: 738 (h=1: 778; h=6: 678; sum3: 732). All models within about 0.93-1.15; none beats seasonal-naive scale by a wide margin.

**Probabilistic, h = 3** (pinball and width scaled like MASE; cover80/95 after conformal)

| model | pinball | cover80_raw | cover80 | cover95_raw | cover95 | width80 |
|---|---|---|---|---|---|---|
| Naive | 1.795 | 0.791 | 0.840 | 0.946 | 0.991 | 23.304 |
| Seasonal naive | 2.460 | 0.825 | 0.875 | 0.946 | 0.985 | 30.984 |
| 12-month mean | 1.313 | 0.805 | 0.864 | 0.962 | 0.992 | 19.799 |
| ETS | 0.404 | 0.862 | 0.855 | 0.962 | 0.966 | 7.203 |
| SARIMA | 0.472 | 0.885 | 0.848 | 0.959 | 0.972 | 8.824 |
| LightGBM, local | 0.305 | 0.371 | 0.892 | 0.641 | 0.981 | 5.203 |
| LightGBM, global | 0.244 | 0.672 | 0.864 | 0.897 | 0.978 | 3.925 |
| MLP, global | 0.315 | 0.485 | 0.864 | 0.672 | 0.981 | 5.301 |
| GRU, global | 0.335 | 0.489 | 0.888 | 0.705 | 0.986 | 5.832 |

CRPS (h=3, approximation from 5 quantiles, ranks only; `results.md` further scores): ETS 0.872, SARIMA 0.996, LightGBM local 0.733, LightGBM global 0.654, MLP 0.780, GRU 0.816, naive 2.403, seasonal naive 3.041, mean12 1.878. Pooled h=3: MAE_t LightGBM global 19,063 t, WAPE 0.202.
Quantile crossing after conformal: at most 0.0015 of rows for any model (`results.md`, abl_no_shock 0.0015; LightGBM global 0.0004). Learner-level crossing n/a.

**Normal vs shock windows, h = 3 (MASE)**

| model | normal | shock |
|---|---|---|
| Naive | 1.253 | 1.327 |
| Seasonal naive | 1.086 | 1.450 |
| 12-month mean | 0.976 | 1.070 |
| ETS | 0.947 | 1.204 |
| SARIMA | 0.988 | 1.489 |
| LightGBM, local | 0.951 | 1.170 |
| LightGBM, global | 0.963 | 1.053 |
| MLP, global | 1.046 | 1.174 |
| GRU, global | 1.071 | 1.216 |

**Shortfall (H4 and sensitivity)**

| Label | Positives / cases | PR-AUC forecast | PR-AUC HHI | PR-AUC top-supplier share | Brier | Recall forecast | Recall HHI | p |
|---|---|---|---|---|---|---|---|---|
| flag_75 | 64 / 861 | 0.190 | 0.065 | 0.090 | 0.081 | 0.30 | 0.08 | <0.001 |
| flag_70 | 45 / 861 | 0.148 | 0.048 | 0.066 | 0.061 | 0.31 | 0.09 | 0.006 |
| flag_80 | 95 / 861 | 0.234 | 0.089 | 0.106 | 0.110 | 0.25 | 0.06 | <0.001 |
| supply_side | 34 / 861 | 0.098 | 0.037 | 0.055 | 0.068 | 0.32 | 0.06 | 0.113 |
| shock (event calendar) | 126 / 861 | 0.387 | 0.107 | 0.129 | 0.109 | 0.30 | 0.00 | <0.001 |

Do not quote the `shock` row as external validation: the same calendar feeds `shock_*` features (circular; `research_decisions.md` S2).

**Recalibration (post hoc, 2026-11-25, not part of H1-H4)**

| Label | Probability | Mean p | Base rate | Brier | Base-rate Brier | PR-AUC | Recall |
|---|---|---|---|---|---|---|---|
| flag_75 | raw | 0.171 | 0.074 | 0.0806 | 0.0688 | 0.190 | 0.30 |
| flag_75 | rolling | 0.100 | 0.074 | 0.0697 | 0.0688 | 0.137 | 0.22 |
| flag_75 | fixed | 0.140 | 0.074 | 0.0688 | 0.0688 | 0.190 | 0.30 |
| flag_70 | raw / rolling / fixed | 0.136 / 0.076 / 0.109 | 0.052 | 0.0612 / 0.0511 / 0.0504 | 0.0495 | 0.148 / 0.106 / 0.148 | 0.31 / 0.22 / 0.31 |
| flag_80 | raw / rolling / fixed | 0.214 / 0.134 / 0.183 | 0.110 | 0.1104 / 0.0972 / 0.0979 | 0.0982 | 0.234 / 0.186 / 0.234 | 0.25 / 0.22 / 0.25 |

Largest Brier gain over base rate about 0.001; the probability ranks but is not a reliable level. The monitor shows the rolling recalibrated value.

**Ablation table:** see section G (same numbers as `results.md`).

**H4 exploratory benchmarks, all Tier 1** (`Results/phase3/tables/h4_exploratory_benchmarks.csv`, `results.md` R1; exploratory, not Holm-adjusted)

| Benchmark | Cases | Pos. | PR-AUC LightGBM | PR-AUC bench | Diff (95% CI) | p | Recall@10% LGBM / bench |
|---|---|---|---|---|---|---|---|
| Naive | 861 | 64 | 0.190 | 0.165 | +0.025 (-0.018, +0.137) | 0.096 | 0.30 / 0.23 |
| Seasonal naive | 861 | 64 | 0.190 | 0.150 | +0.040 (-0.047, +0.160) | 0.233 | 0.30 / 0.28 |
| 12-month mean | 861 | 64 | 0.190 | 0.152 | +0.038 (-0.018, +0.147) | 0.095 | 0.30 / 0.23 |
| SARIMA | 861 | 64 | 0.190 | 0.159 | +0.031 (-0.037, +0.174) | 0.192 | 0.30 / 0.25 |
| ETS | 796 | 60 | 0.198 | 0.226 | -0.028 (-0.131, +0.111) | 0.705 | 0.28 / 0.35 |
| Persistence (last visible Q/B) | 861 | 64 | 0.190 | 0.150 | +0.040 (-0.069, +0.192) | 0.255 | 0.30 / 0.22 |
| HHI ranking | 861 | 64 | 0.190 | 0.065 | +0.125 (+0.058, +0.271) | <0.001 | 0.30 / 0.08 |

**Strata** (`h4_exploratory_strata.csv`, `results.md` R2; split by provisional, unsourced importer type): all 22 series / 861 cases / 64 pos / base 0.074 / 12 series with a positive / 28 episodes; import-dominant 14 series / 534 / 22 / 0.041 / 6 / 12 episodes; other 8 / 327 / 42 / 0.128 / 6 / 16. HHI vs LightGBM PR-AUC: import-dominant 0.094 vs 0.066 (diff +0.028, CI -0.052 to +0.122, p 0.215); other 0.261 vs 0.108 (diff +0.153, CI +0.067 to +0.378, p <0.001). Other benchmark rows in strata are mixed in sign and all intervals include zero except HHI in "other". Positives cluster (episodes, not positives, show effective sample).

**BOL sensitivity** (`Results/phase3/sensitivity/{bol_drop_eval,bol_excl_2019_21}/results.md`; `research_decisions.md` "BOL sensitivity: gate condition (a)1", 2026-11-27). BOL distillates had a x1000 unit error that passes the density test.

| | v1.0 | Variant B (BOL distillates dropped from evaluation) | Variant A (BOL 2019-21 masked, full rebuild) |
|---|---|---|---|
| Holm H1 / H2 / H3 / H4 | 1.0 / 1.0 / 0.49 / <0.001 | identical | 1.0 / 1.0 / 1.0 / <0.001 |
| H1 relative (CI) | -13.8% (-26.0, +1.5) | identical | -14.1% (-28.9, +5.0) |
| H2 overall (shock) | -12.0% (-12.1%, 111 cases) | -10.6% (-10.9%, 86 cases) | -9.9% (-7.1%, 111 cases) |
| H3 relative (CI) | +4.5% (-3.0, +12.4) | identical | +0.4% (-5.8, +6.0) |
| H4 PR-AUC model vs HHI | 0.190 vs 0.065 | 0.220 vs 0.064 (base 0.073; recall 0.32 vs 0.07; 60/820 positives) | 0.272 vs 0.072 (base 0.091; recall 0.37 vs 0.06; 78 positives) |
| H4 diff CI | 0.058 to 0.271 | 0.066 to 0.315 | 0.105 to 0.338 |
| Best MASE m1 / m3 / m6 / sum3 | LGBM-g / LGBM-g / ETS / LGBM-g | LGBM-g / ETS / ETS / LGBM-g | ETS / ETS / ETS / LGBM-g |

Variant A MASE h=3: ETS 0.979, LightGBM global 0.995, LightGBM local 0.991 (`bol_excl_2019_21/results.md`). Variant B MASE h=3: ETS 0.985, LightGBM global 0.995, LightGBM local 0.992. Reading: no Holm verdict or H4 sign changed; the "global LightGBM has lowest MASE" claim is NOT robust (ETS best once corrected); H3's +4.5% shrinks to +0.4%; H4 vs HHI robust. Escalation to NO-GO for v1.0 not triggered. A v1.1 corrected rerun is required for the article (supervisor recommendation, decision D1 pending). Variant B H2 shock-case count in `results.md` is 86 (Variant B text says 79 shock cases at h=3).

**Vintage comparison** (`Results/phase3/vintage_comparison.md`, `tables/vintage_comparison_summary.csv`): snapshots 2026-11-02 vs 2026-11-25 (23 days apart), 44 target series, window 201501-202610, partner-row masses before unit-value cleaning.
- Months in both 5,536; added 38 (all carry mass); dropped 0.
- Mass changed in 24 months (0.43%); value changed 24. Median |revision| among changed 1.22%; P90 among changed 16.05%; P90 over all common months 0.00%.
- Kyrgyzstan: 272 common months, 4 added, 0 changed (both products, from 2025-01 also 0 changed).
- The other 42 series: 5,264 months in both, 34 added, 24 changed.
- This is a lower bound on lifetime revisions; later national KGZ figures about 9% higher than first-release Comtrade (all goods). All v1.0 results use snapshot 2026-11-02.

**Kyrgyz forecast at latest origin** (COMPUTED from `Datasets/modeling/forecasts.parquet`, model `lgbm_global`, origin 2026-10-01, task `sum3` = months 2026-11..2027-01, `target_month` field shows 2027-01-01 as end)
- Gasoline: raw shortfall probability (threshold 0.75) 0.624, recalibrated (rolling Platt) 0.307; thresholds 0.70 / 0.80 recalibrated: 0.207 / 0.395. Conformal sum3 quantiles (tonnes): P10 23,119; P50 35,050; P90 56,860 (columns `q100_t`, `q500_t`, `q900_t`).
- Distillates: raw 0.203, recalibrated 0.110; sum3 P10 58,827, P50 94,331, P90 143,754 t.
- Earlier origin 2026-07 (target 2026-08..2026-10): gasoline raw 0.070 / recalibrated 0.037; distillates raw 0.097 / 0.048.
- Caveat: the monitor's 0.62 / 0.31 are these values (rounded). Latest observed KGZ months are provisional and Jun-Jul 2026 are absent for KGZ (`research_feasibility_report.md` Q8). Recalibrated probability has no Brier skill over base rate.

**KGZ accuracy, h=3 and sum3, MASE** (`Results/phase3/tables/accuracy_kyrgyzstan.csv`; n gasoline 30 / 29 cases; distillates 11 / 10 cases)

| product, task | ETS | SARIMA | LGBM local | LGBM global | MLP | GRU | mean12 | naive | snaive |
|---|---|---|---|---|---|---|---|---|---|
| gasoline m3 | 0.843 | 1.010 | 0.786 | 1.041 | 1.010 | 0.907 | 0.938 | 1.594 | 1.272 |
| gasoline sum3 | 0.905 | 1.204 | 1.048 | 1.389 | 1.114 | 1.129 | 1.226 | 2.048 | 1.176 |
| distillates m3 | 1.544 | 1.219 | 0.904 | 0.993 | 1.352 | 1.219 | 1.314 | 1.438 | 1.319 |
| distillates sum3 | 2.216 | 1.460 | 1.042 | 0.921 | 1.131 | 0.905 | 1.369 | 1.106 | 1.418 |

Small samples (10-30 overlapping cases). Global LightGBM is worse than local for KGZ gasoline at m3 (1.041 vs 0.786), consistent with H1 not supported.

**Event-label check** (`Results/phase2/event_validation.md`): 37 sourced events touch 22 panel countries; supply events with data 33 event-series pairs; label fired in 13 (39%). Label episodes 171: 17 with a supply event, 24 with a demand shock, 130 with no documented event. Months passing the supply-side unit-value check: 51% in supply-event episodes vs 59% in others. Conclusion in file: labels are a weak proxy, not ground truth. KGZ_2025_SUPPLY_STRESS: gasoline label fired (3 of 5 months, min ratio 0.44), distillates no_label; KGZ_2023_QUOTA no_label; KGZ_2026_SUPPLY_CRISIS no_data (Jun-Aug 2026 absent).

**Kyrgyz import dependency** (`Results/phase2/tables/kyrgyz_import_dependency.csv`, NSC energy balance 2024 edition; KGZ only; `domestic_production_share` = production / domestic use; stock cover in months)

| Fuel | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gasoline domestic production share | 0.155 | 0.243 | 0.334 | 0.257 | 0.175 | 0.023 | 0.032 | 0.040 | 0.050 | 0.230 |
| Gasoline stock cover (months) | 1.4 | 0.6 | 0.7 | 1.1 | 1.4 | 1.8 | 2.6 | 4.5 | 2.0 | 2.5 |
| Gasoline net import dependency | 0.861 | 0.712 | 0.668 | 0.763 | 0.812 | 1.006 | 1.046 | 1.087 | 0.799 | 0.770 |
| Diesel domestic production share | 0.098 | 0.234 | 0.142 | 0.101 | 0.134 | 0.098 | 0.153 | 0.190 | 0.232 | 0.214 |
| Diesel stock cover (months) | 1.3 | 0.8 | 0.8 | 1.2 | 0.6 | 2.1 | 2.0 | 1.6 | 3.0 | 3.1 |
| Diesel net import dependency | 0.953 | 0.721 | 0.870 | 0.940 | 0.809 | 0.995 | 0.863 | 0.785 | 0.835 | 0.859 |

Fuel oil imports in the balance: 0.2 kt (2021), 0.4 (2022), 4.8 (2023), **176.3 kt (2024)**; fuel oil domestic production share 0.999 (2021) to 0.486 (2024); net exports in 2021-2023 (dependency negative). Fuel oil is inside HS 271019, so the 2024-25 rise in KGZ "distillates" (894 and 1,080 kt) is partly fuel oil: `mid_to_diesel_plus_fuel_oil` ratio 1.09 (2024) (`kyrgyz_validation.md`). Dependency 2024: gasoline 0.77, diesel 0.86 (`research_feasibility_report.md` Q6). Dependency over 1 means stock build or measurement difference (net imports exceed domestic use). Stock cover = year-end stock / domestic use x 12 as computed in the csv. Balance has no 2025 edition yet.

---
## I. Figures

`Figures/phase2/` (regenerated by `run.py phase2`)

| File | Shows | Paper section |
|---|---|---|
| fig01_kyrgyz_monthly_imports.png | Kyrgyz monthly gasoline and distillate mass, 2015-2026 | Data/EDA, 4.1 |
| fig02_kyrgyz_annual_imports.png | Annual totals (table in section D) | EDA |
| fig03_kyrgyz_seasonality.png | Month-of-year profile, KGZ gasoline vs distillates | EDA seasonality |
| fig04_kyrgyz_gasoline_stl.png | STL decomposition of KGZ gasoline | EDA seasonality |
| fig05_kyrgyz_structural_breaks.png | PELT change points KGZ | EDA structural breaks |
| fig06_country_scale_and_volatility.png | Per-capita scale vs volatility by country | EDA panel |
| fig07_supplier_concentration_by_country.png | 12m HHI distribution by country (0.25 reference line) | 4.6 concentration |
| fig08_kyrgyz_supplier_concentration.png | KGZ trailing HHI and supplier shares over time | 4.6 |
| fig09_coverage_heatmap.png | Country-product-month coverage and status | Data description |
| fig10_external_correlations.png | Correlations with Brent, FX, GPR, CPI | EDA external |
| fig11_kyrgyz_reconciliation.png | Comtrade vs NSC energy balance | Data validation |
| fig12_kyrgyz_vintage_and_dependency.png | Vintage check and import dependency | Validation, 4.x dependency |

`Figures/phase3/` (regenerated by `run.py evaluate`)

| File | Shows | Paper section |
|---|---|---|
| fig01_mase_by_model.png | MASE by model and horizon | Results, point accuracy (H1, H2) |
| fig02_coverage.png | Interval coverage by model vs nominal | Results, calibration |
| fig03_shortfall_pr.png | Precision-recall curves, forecast vs HHI | Results, H4 |
| fig04_kgz_forecasts.png | KGZ forecasts with intervals vs actuals | Results, Kyrgyz case |
| fig05_ablation.png | Ablation changes in MASE / pinball | Results, H3 and ablations |
| fig06_shortfall_reliability.png | Reliability diagram of shortfall probability | Results, calibration of risk |
| fig07_pit_h3.png | PIT histograms h=3 | Results, calibration |
| sensitivity/bol_drop_eval/, sensitivity/bol_excl_2019_21/ | Same figure set for the BOL sensitivities | Robustness |

`Figures/eda_notebook/` (18 files from `notebooks/01_eda.ipynb`, e.g. eda18_publication_lag.png, eda12_scale_vs_volatility.png, eda14_cross_country_correlation.png) are an alternative EDA set; figure descriptions above for phase2/phase3 come from the file names and the surrounding captions in `eda_report.md` and `results.md`, not from viewing the images.

---
## Inconsistencies and gaps found

1. Tier source: `settings.yaml` `screening` (mass_share 0.95, Tier 2 60 months) is not what builds the tiers; `coverage.RULES` is (see C).
2. High-dependence series (H3): `results.md` list and an independent recomputation (median largest share before 2023 over the 44 series) both give 17 but with different members (RWA, ZMB, CHE:gasoline listed in results; KAZ:gasoline, LUX:gasoline, MDA:distillates in recomputation). Definition used by the code was not traced.
3. `supplier_concentration_summary.csv` uses more months than the 140-month window (KGZ 168), so its medians may include pre-2015 months; the EDA "median 0.89" matches it.
4. "Panel median HHI 0.53" in `eda_report.md` is the gasoline-only median (0.533); the all-series median is 0.460.
5. Shock-case counts: 104 (results.md text) vs 111 (H2 row) vs 86 / 93 / 79 in BOL variants (`bol_excl_2019_21` text says 93; Variant B 79 in text and 86 in H2 row).
6. LightGBM uses a single seed (0); `spec.md` requires at least 5 seeds for every learned model.
7. Spec says 25 minutes for the backtest; `docs/reproducibility.md` says 15-30 minutes on 12 cores.
8. KGZ distillate accuracy has only 11 / 10 cases vs 30 / 29 for gasoline in `accuracy_kyrgyzstan.csv`; reason not checked (NOT VERIFIED).
9. Phase 2 headline 0.62 / 0.31 for the Kyrgyz gasoline signal is not stated in any report file; it was reproduced from `forecasts.parquet` (0.624 / 0.307), not from a document.
10. NOT AVAILABLE: exact hardware model beyond "12 cores"; per-model runtimes; Tree SHAP results; robustness runs (COVID exclusion, Bai-Perron, with/without 2015-2017 results, leave-one-country-out beyond KGZ); the basis of the 6,505 series-month population.
