# Appendix

## Appendix A. Full Dataset and Country Selection

The candidate population is 43 economies: the UN list of landlocked developing countries plus European landlocked states with reliable reporting. A series is one country and one product. Series enter the training pool (two groups) or the evaluation set (first group only) by the coverage rules in Section 3.2.

Table A1. Modelled economies and the role of each series (22 economies, 44 series; 22 evaluation series from 13 economies).
| Economy | ISO3 | Gasoline | Middle distillates incl. blends |
|---|---|---|---|
| Andorra | AND | Evaluation | Evaluation |
| Armenia | ARM | Evaluation | Evaluation |
| Azerbaijan | AZE | Evaluation | Training only |
| Bolivia | BOL | Evaluation | Evaluation |
| Czechia | CZE | Training only | Evaluation |
| Hungary | HUN | Evaluation | Training only |
| Kyrgyzstan | KGZ | Evaluation | Evaluation |
| Luxembourg | LUX | Evaluation | Evaluation |
| Moldova | MDA | Evaluation | Evaluation |
| North Macedonia | MKD | Evaluation | Evaluation |
| Paraguay | PRY | Evaluation | Evaluation |
| Serbia | SRB | Training only | Evaluation |
| Switzerland | CHE | Evaluation | Evaluation |
| Burkina Faso | BFA | Training only | Training only |
| Burundi | BDI | Training only | Training only |
| Kazakhstan | KAZ | Training only | Training only |
| Lao PDR | LAO | Training only | Training only |
| Rwanda | RWA | Training only | Training only |
| Slovakia | SVK | Training only | Training only |
| Uzbekistan | UZB | Training only | Training only |
| Zambia | ZMB | Training only | Training only |
| Zimbabwe | ZWE | Training only | Training only |

Candidate economies without a usable monthly series (no modelled series): Afghanistan, Austria, Belarus, Bhutan, Botswana, Central African Republic, Ethiopia, Liechtenstein, Lesotho, Mali, Mongolia, Malawi, Niger, Nepal, San Marino, South Sudan, Eswatini, Chad, Tajikistan, Turkmenistan, Uganda.

Table A2. Counts used in the research design and what each describes.
| Quantity | Value | Refers to |
|---|---|---|
| Candidate economies | 43 | Population screened for data |
| Modelled series (training pool) | 44 | 22 economies x up to two products |
| Evaluation series | 22 | Series from 13 economies meeting the stricter coverage rule |
| Rolling forecast origins | 43 | Monthly, January 2023 to July 2026 |
| Evaluation series x origins with a forecast | 940 | 22 x 43 = 946 less 6 where too few months were visible |
| Observed forecast cases at h = 3 | 867 | Single target month observed; used by H2 and the ablations (Table E3) |
| Shortfall forecast cases | 861 | All three months of the target window observed; used by H4 |
| Positive cases (Q/B < 0.75) | 64 | Base rate 0.074; 28 episodes in 12 series |

## Appendix B. Feature Dictionary

All features are computed per forecast origin from data visible at that origin. Mass features are log values measured relative to the series level (the mean log mass of the last 12 visible months).

Table B1. Features used by the learned models.
| Group | Feature | Definition |
|---|---|---|
| Own history | lag0 ... lag17 | Visible log mass in each of the 18 months up to the origin, minus the level; missing if not visible |
| Own history | last1, last3 | Last visible value and mean of the last three visible values, minus the level |
| Own history | seas12, seas24 | Value of the target month 12 and 24 months earlier, minus the level |
| Own history | since_last, n_vis24 | Months since the last visible value; number of visible months in the last 24 |
| Own history | vol12 | Standard deviation of the last 12 visible log values |
| Temporal | moy_sin, moy_cos | Month of the target month on the unit circle |
| Task | h, is_sum3, is_distillate | Horizon; three-month-total task flag; product flag |
| Supplier | hhi_12m | Herfindahl-Hirschman index of partner shares over a trailing 12 months (at least 6 observed) |
| Supplier | largest_supplier_share, russia_share | Share of the largest partner and of Russia in the same window |
| Unit value | uv_asof | Brent-deflated log unit value of the last visible month minus its median over the previous 12 visible months |
| Economic | brent_log, brent_chg3, brent_chg12 | Log Brent price and its 3- and 12-month changes, lagged one month |
| Economic | fx_chg12, cpi_chg12 | 12-month change of the exchange rate and consumer prices, lagged two months |
| Geopolitical | gpr_global, gpr_rus | Global and Russia geopolitical risk indices, lagged one month |
| Shock | shock_supply_active, shock_supply_recent, shock_demand_active | Counts of documented supply-shortfall events active at, or announced in the two months before, the origin, and of active demand shocks; an event counts only from its announcement date |

## Appendix C. Model Hyperparameters

Table C1. Model specifications and settings (fixed before the test block).
| Model | Specification |
|---|---|
| Naive | Last visible value |
| Seasonal naive | Value of the same calendar month one year earlier |
| 12-month mean | Mean of the last 12 visible months |
| ETS | Exponential smoothing, additive seasonality (period 12), no trend |
| SARIMA | (0,1,1)(0,1,1) with period 12 |
| LightGBM (local and global) | Quantile objective, one model per quantile; 300 trees, learning rate 0.05, 15 leaves, minimum 20 samples per leaf, row and column subsampling 0.8/0.8; seed 0 |
| MLP and GRU (global) | Pinball loss over five quantiles; hidden size 64, country embedding 8, dropout 0.1, 60 epochs, batch 256, learning rate 0.002, weight decay 0.0001; average over seeds 0, 1, 2, 3, 4; the GRU reads the 18 own-history lags as a sequence |
| Common | Quantiles 0.025, 0.1, 0.5, 0.9, 0.975; horizons 1, 3, 6 and the three-month total; global models refitted every 3 origins on the expanding window; first training origin December 2016 |
| Conformal step | Window of the 24 previous origins, at least 30 scores; calibration origins 2021-2022 |
| Shortfall label | Q/B < 0.75 (sensitivity 0.7, 0.8); baseline over 3 previous years |
| Recalibration (post hoc) | Platt scaling on released past outcomes, window 24 origins, at least 10 events |
| Alert budget, H3 set | 10% of forecast cases; largest-supplier share of at least 0.7 before 2023 |

## Appendix D. Additional Forecasting Results

Table D1. MASE / scaled CRPS by model and horizon, cases common to all models (n = 778, 738, 678, 732).
| Model | h = 1 | h = 3 | h = 6 | Three-month total |
|---|---|---|---|---|
| Naive | 1.200 / 1.830 | 1.264 / 2.403 | 1.297 / 1.929 | 1.416 / 2.500 |
| Seasonal naive | 1.136 / 3.294 | 1.137 / 3.041 | 1.148 / 3.688 | 1.075 / 3.066 |
| 12-month mean | 0.947 / 0.987 | 0.989 / 1.878 | 1.036 / 3.739 | 1.006 / 1.941 |
| ETS | 0.964 / 0.756 | 0.983 / 0.872 | 0.990 / 1.139 | 1.148 / 0.965 |
| SARIMA | 1.007 / 0.851 | 1.059 / 0.996 | 1.069 / 1.276 | 1.335 / 1.159 |
| LightGBM, local | 0.974 / 0.699 | 0.982 / 0.733 | 1.011 / 0.761 | 1.009 / 0.764 |
| LightGBM, global | 0.929 / 0.619 | 0.976 / 0.654 | 1.015 / 0.683 | 0.981 / 0.665 |
| MLP, global | 1.017 / 0.730 | 1.064 / 0.780 | 1.121 / 0.844 | 1.049 / 0.789 |
| GRU, global | 1.032 / 0.753 | 1.092 / 0.816 | 1.154 / 0.890 | 1.072 / 0.832 |

Table D2. Coverage of the conformal 80% / 95% intervals by horizon (nominal 0.80 / 0.95).
| Model | h = 1 | h = 3 | h = 6 |
|---|---|---|---|
| Naive | 0.835 / 0.994 | 0.840 / 0.991 | 0.863 / 0.996 |
| Seasonal naive | 0.866 / 0.986 | 0.875 / 0.985 | 0.882 / 0.991 |
| 12-month mean | 0.861 / 0.991 | 0.864 / 0.992 | 0.889 / 0.991 |
| ETS | 0.842 / 0.967 | 0.855 / 0.966 | 0.875 / 0.985 |
| SARIMA | 0.832 / 0.968 | 0.848 / 0.972 | 0.861 / 0.988 |
| LightGBM, local | 0.877 / 0.991 | 0.892 / 0.981 | 0.891 / 0.987 |
| LightGBM, global | 0.856 / 0.970 | 0.864 / 0.978 | 0.879 / 0.984 |
| MLP, global | 0.857 / 0.976 | 0.864 / 0.981 | 0.885 / 0.991 |
| GRU, global | 0.875 / 0.979 | 0.888 / 0.986 | 0.894 / 0.994 |

Table D3. Normal and shock windows at h = 3 (normal n = 634, shock n = 104).
| Model | MASE normal | MASE shock | Pinball normal | Pinball shock |
|---|---|---|---|---|
| Naive | 1.253 | 1.327 | 1.108 | 5.985 |
| Seasonal naive | 1.086 | 1.450 | 1.354 | 9.202 |
| 12-month mean | 0.976 | 1.070 | 0.770 | 4.625 |
| ETS | 0.947 | 1.204 | 0.327 | 0.873 |
| SARIMA | 0.988 | 1.489 | 0.332 | 1.325 |
| LightGBM, local | 0.951 | 1.170 | 0.305 | 0.307 |
| LightGBM, global | 0.963 | 1.053 | 0.243 | 0.249 |
| MLP, global | 1.046 | 1.174 | 0.317 | 0.299 |
| GRU, global | 1.071 | 1.216 | 0.339 | 0.312 |

Table D4. Kyrgyzstan at h = 3: MASE / 80% coverage (gasoline n = 30, distillates n = 11).
| Model | Gasoline | Middle distillates incl. blends |
|---|---|---|
| Naive | 1.594 / 0.633 | 1.438 / 0.818 |
| Seasonal naive | 1.272 / 0.667 | 1.319 / 0.818 |
| 12-month mean | 0.938 / 0.767 | 1.314 / 0.818 |
| ETS | 0.843 / 0.700 | 1.544 / 0.727 |
| SARIMA | 1.010 / 0.700 | 1.219 / 0.818 |
| LightGBM, local | 0.786 / 0.800 | 0.904 / 0.727 |
| LightGBM, global | 1.041 / 0.733 | 0.993 / 0.727 |
| MLP, global | 1.010 / 0.800 | 1.352 / 0.727 |
| GRU, global | 0.907 / 0.867 | 1.219 / 0.727 |

## Appendix E. Sensitivity and Robustness Tests

Table E1. H4 under alternative shortfall labels (forecast probability against HHI).
| Label | Positives / cases | Base rate | PR-AUC forecast | PR-AUC HHI | Recall forecast / HHI | p (one-sided) |
|---|---|---|---|---|---|---|
| Q/B < 0.75 (main) | 64 / 861 | 0.074 | 0.190 | 0.065 | 0.30 / 0.08 | < 0.001 |
| Q/B < 0.70 | 45 / 861 | 0.052 | 0.148 | 0.048 | 0.31 / 0.09 | 0.006 |
| Q/B < 0.80 | 95 / 861 | 0.110 | 0.234 | 0.089 | 0.25 / 0.06 | < 0.001 |
| Supply-side (with unit-value rise) | 34 / 861 | 0.039 | 0.098 | 0.037 | 0.32 / 0.06 | 0.113 |
| Event calendar (not independent) | 126 / 861 | 0.146 | 0.387 | 0.107 | 0.30 / 0.00 | < 0.001 |

Table E2. Raw and recalibrated shortfall probabilities (post hoc; Platt scaling).
| Label | Probability | Mean p | Base rate | Brier | Base-rate Brier | PR-AUC | Recall |
|---|---|---|---|---|---|---|---|
| Q/B < 0.75 (main) | raw | 0.171 | 0.074 | 0.0806 | 0.0688 | 0.190 | 0.30 |
| Q/B < 0.75 (main) | rolling | 0.100 | 0.074 | 0.0697 | 0.0688 | 0.137 | 0.22 |
| Q/B < 0.75 (main) | fixed | 0.140 | 0.074 | 0.0688 | 0.0688 | 0.190 | 0.30 |
| Q/B < 0.70 | raw | 0.136 | 0.052 | 0.0612 | 0.0495 | 0.148 | 0.31 |
| Q/B < 0.70 | rolling | 0.076 | 0.052 | 0.0511 | 0.0495 | 0.106 | 0.22 |
| Q/B < 0.70 | fixed | 0.109 | 0.052 | 0.0504 | 0.0495 | 0.148 | 0.31 |
| Q/B < 0.80 | raw | 0.214 | 0.110 | 0.1104 | 0.0982 | 0.234 | 0.25 |
| Q/B < 0.80 | rolling | 0.134 | 0.110 | 0.0972 | 0.0982 | 0.186 | 0.22 |
| Q/B < 0.80 | fixed | 0.183 | 0.110 | 0.0979 | 0.0982 | 0.234 | 0.25 |

Table E3. Ablations of global LightGBM at h = 3: change relative to the full model (positive = worse; single run, untested). Cases are observed h = 3 forecast cases (867 for the full evaluation set).
| Variant | Cases | MASE change | Pinball change | 80% coverage |
|---|---|---|---|---|
| Training data from 2018 only | 867 | -0.1% | +0.3% | 0.877 |
| No economic and geopolitical features | 867 | -1.4% | +3.6% | 0.879 |
| No shock features | 867 | +1.1% | +2.7% | 0.869 |
| No supplier features | 867 | -2.4% | -0.1% | 0.860 |
| No unit-value feature | 867 | -0.3% | +1.9% | 0.862 |
| Own history only | 867 | -3.1% | +3.7% | 0.886 |
| Strict importers only (scored on strict-importer series) | 540 | -0.3% | +16.5% | 0.935 |
| Training stopped before 2022 | 867 | -2.6% | -2.4% | 0.877 |
| Kyrgyzstan left out of training (scored on Kyrgyz series) | 78 | +2.2% | +3.8% | 0.744 |
| No conformal step (raw intervals) | 867 | +0.0% | -9.1% | 0.675 |
| Local instead of global training | n/a | +0.8% | +24.9% | 0.893 |

Table E4. Sensitivity to the Bolivian distillates unit error.
| Result | Main analysis | Bolivian distillates dropped from evaluation | Bolivian 2019-2021 masked, models rebuilt |
|---|---|---|---|
| Holm p, H1 / H2 / H3 / H4 | 1.0 / 1.0 / 0.49 / < 0.001 | 1.0 / 1.0 / 0.49 / < 0.001 | 1.0 / 1.0 / 1.0 / < 0.001 |
| H1, relative change (95% CI) | -13.8% (-26.0, +1.5) | Identical | -14.1% (-28.9, +5.0) |
| H2, overall (shock windows) | -12.0% (-12.1%) | -10.6% (-10.9%) | -9.9% (-7.1%) |
| H3, relative change (95% CI) | +4.5% (-3.0, +12.4) | Identical | +0.4% (-5.8, +6.0) |
| H4, PR-AUC forecast against HHI | 0.190 against 0.065 | 0.220 against 0.064 | 0.272 against 0.072 |
| H4, recall at 10% budget | 0.30 against 0.08 | 0.32 against 0.07 | 0.37 against 0.06 |
| H4, difference interval | 0.058 to 0.271 | 0.066 to 0.315 | 0.105 to 0.338 |
| Lowest MASE at h = 1 / 3 / 6 / three-month total | LightGBM / LightGBM / ETS / LightGBM | LightGBM / ETS / ETS / LightGBM | ETS / ETS / ETS / LightGBM |

## Appendix F. Detailed Statistical Testing

Each primary test compares per-origin mean losses of two models with the Diebold-Mariano statistic and the Harvey-Leybourne-Newbold small-sample correction for horizon h = 3; p-values are one-sided in the direction of the hypothesis and adjusted by Holm's method over the four primary tests. Confidence intervals of relative changes are two-sided 95% moving-block bootstrap percentile intervals over origins (blocks of six, 2,000 resamples).

Table F1. Primary hypothesis tests (h = 3; n = origins for H1-H3, forecast cases for H4).
| Test | Comparison | Values | Relative change (95% CI) | n | HLN statistic | p one-sided | p Holm |
|---|---|---|---|---|---|---|---|
| H1 | LightGBM global vs LightGBM local (best local), Kyrgyz series, MASE | 0.996 vs 0.875 | -13.8% (-26.0% to +1.5%) | 39 | 1.62 | 0.943 | 1.000 |
| H2 (overall) | MLP global vs LightGBM global, MASE | 1.093 vs 0.976 | -12.0% | 41 | 2.13 | 0.980 | not in Holm set |
| H2 (shock) | MLP global vs LightGBM global, MASE, shock windows | 1.149 vs 1.024 | -12.1% | 36 | 3.47 | 0.999 | 1.000 |
| H3 | LightGBM global vs own-history LightGBM, high-concentration series, pinball | 0.245 vs 0.257 | +4.5% (-3.0% to +12.4%) | 41 | -0.99 | 0.163 | 0.490 |
| H4 | Forecast probability vs HHI, PR-AUC difference (block bootstrap) | 0.190 vs 0.065 | +0.125 (0.058 to 0.271) | 861 | - | < 0.001 | < 0.001 |

Supplementary to H1: global LightGBM against seasonal naive on the Kyrgyz series gives a one-sided p of 0.0039 (not part of the Holm set).

Table F2. Exploratory H4 comparisons (not Holm-adjusted): LightGBM probability against simple forecasts and screens, by stratum.
| Stratum | Benchmark | Cases | Positives | PR-AUC LightGBM | PR-AUC benchmark | Difference (95% CI) | p (one-sided) |
|---|---|---|---|---|---|---|---|
| All | Naive | 861 | 64 | 0.190 | 0.165 | +0.025 (-0.018, +0.137) | 0.096 |
| All | Seasonal naive | 861 | 64 | 0.190 | 0.150 | +0.040 (-0.047, +0.160) | 0.233 |
| All | 12-month mean | 861 | 64 | 0.190 | 0.152 | +0.038 (-0.018, +0.147) | 0.095 |
| All | SARIMA | 861 | 64 | 0.190 | 0.159 | +0.031 (-0.037, +0.174) | 0.192 |
| All | ETS | 796 | 60 | 0.198 | 0.226 | -0.028 (-0.131, +0.111) | 0.705 |
| All | Persistence (last visible Q/B) | 861 | 64 | 0.190 | 0.150 | +0.040 (-0.069, +0.192) | 0.255 |
| All | HHI ranking | 861 | 64 | 0.190 | 0.065 | +0.125 (+0.058, +0.271) | < 0.001 |
| Import-dominant | Naive | 534 | 22 | 0.094 | 0.099 | -0.005 (-0.050, +0.072) | 0.383 |
| Import-dominant | Seasonal naive | 534 | 22 | 0.094 | 0.140 | -0.046 (-0.213, +0.018) | 0.912 |
| Import-dominant | 12-month mean | 534 | 22 | 0.094 | 0.081 | +0.012 (-0.017, +0.067) | 0.149 |
| Import-dominant | SARIMA | 534 | 22 | 0.094 | 0.111 | -0.017 (-0.119, +0.041) | 0.695 |
| Import-dominant | ETS | 491 | 20 | 0.103 | 0.187 | -0.084 (-0.312, +0.025) | 0.939 |
| Import-dominant | Persistence (last visible Q/B) | 534 | 22 | 0.094 | 0.071 | +0.023 (-0.043, +0.103) | 0.244 |
| Import-dominant | HHI ranking | 534 | 22 | 0.094 | 0.066 | +0.028 (-0.052, +0.122) | 0.215 |
| Other | Naive | 327 | 42 | 0.261 | 0.285 | -0.024 (-0.106, +0.164) | 0.561 |
| Other | Seasonal naive | 327 | 42 | 0.261 | 0.171 | +0.090 (-0.011, +0.286) | 0.053 |
| Other | 12-month mean | 327 | 42 | 0.261 | 0.213 | +0.048 (-0.031, +0.224) | 0.163 |
| Other | SARIMA | 327 | 42 | 0.261 | 0.203 | +0.058 (-0.034, +0.282) | 0.150 |
| Other | ETS | 305 | 40 | 0.258 | 0.259 | -0.001 (-0.099, +0.211) | 0.496 |
| Other | Persistence (last visible Q/B) | 327 | 42 | 0.261 | 0.234 | +0.027 (-0.135, +0.282) | 0.352 |
| Other | HHI ranking | 327 | 42 | 0.261 | 0.108 | +0.153 (+0.067, +0.378) | < 0.001 |

