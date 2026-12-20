"""Supplementary material (rules v1.1): S1-S6 = former Appendices A-F of draft 13.12.2026/main.tex, numbers unchanged; S7 = material moved out of the main paper.
Same markup as content_main.py. Tables S1-S16 and figures S1-S3 in order of appearance."""

TITLE = "Supplementary Material"
SUBTITLE = ("Probabilistic Forecasting of Petroleum Imports and Supply-Shortfall Risk in Landlocked Economies: "
            "Evidence from Kyrgyzstan")

MODELS = ["Naive", "Seasonal naive", "12-month mean", "ETS", "SARIMA", "LightGBM, local", "LightGBM, global", "MLP, global",
          "GRU, global"]

BLOCKS = [
    ("p", "This document accompanies the main paper. It holds the full country selection, the feature dictionary, the model "
          "settings, additional forecasting results, the robustness tests and the detailed statistical tests. Section, table and "
          "equation references without the prefix S point to the main paper. All results come from the v1.1 run of the project "
          "pipeline (rules v1.1, Comtrade snapshot of 2 November 2026).", "noindent"),

    ("h1", "Dataset and Country Selection", None),
    ("p", "The candidate population is 43 economies: the UN list of landlocked developing countries plus European landlocked "
          "states with reliable reporting. A series is one country and one product. Series enter the training pool or the "
          "evaluation set by the coverage rules in Section III-A. Candidate economies without a usable monthly series are "
          "Afghanistan, Austria, Belarus, Bhutan, Botswana, Central African Republic, Chad, Eswatini, Ethiopia, Lesotho, "
          "Liechtenstein, Malawi, Mali, Mongolia, Nepal, Niger, San Marino, South Sudan, Tajikistan, Turkmenistan and Uganda."),
    ("table", {
        "id": "S1", "title": "Modelled Economies and Role of Each Series (22 Economies, 44 Series; 22 Evaluation Series from 13 Economies)",
        "widths": [5.0, 2.0, 4.5, 4.5], "header": ["Economy", "ISO3", "Gasoline", "Middle distillates incl. blends"],
        "rows": [
            ["Andorra", "AND", "Evaluation", "Evaluation"], ["Armenia", "ARM", "Evaluation", "Evaluation"],
            ["Azerbaijan", "AZE", "Evaluation", "Training only"], ["Bolivia", "BOL", "Evaluation", "Evaluation"],
            ["Czechia", "CZE", "Training only", "Evaluation"], ["Hungary", "HUN", "Evaluation", "Training only"],
            ["Kyrgyzstan", "KGZ", "Evaluation", "Evaluation"], ["Luxembourg", "LUX", "Evaluation", "Evaluation"],
            ["Moldova", "MDA", "Evaluation", "Evaluation"], ["North Macedonia", "MKD", "Evaluation", "Evaluation"],
            ["Paraguay", "PRY", "Evaluation", "Evaluation"], ["Serbia", "SRB", "Training only", "Evaluation"],
            ["Switzerland", "CHE", "Evaluation", "Evaluation"], ["Burkina Faso", "BFA", "Training only", "Training only"],
            ["Burundi", "BDI", "Training only", "Training only"], ["Kazakhstan", "KAZ", "Training only", "Training only"],
            ["Lao PDR", "LAO", "Training only", "Training only"], ["Rwanda", "RWA", "Training only", "Training only"],
            ["Slovakia", "SVK", "Training only", "Training only"], ["Uzbekistan", "UZB", "Training only", "Training only"],
            ["Zambia", "ZMB", "Training only", "Training only"], ["Zimbabwe", "ZWE", "Training only", "Training only"],
        ],
    }),
    ("table", {
        "id": "S2", "title": "Counts Used in the Research Design",
        "widths": [6.0, 1.8, 9.0], "align": "lrl", "header": ["Quantity", "Value", "Refers to"],
        "rows": [
            ["Candidate economies", "43", "Population screened for data"],
            ["Modelled series (training pool)", "44", "22 economies × up to two products"],
            ["Evaluation series", "22", "Series from 13 economies meeting the stricter coverage rule"],
            ["Rolling forecast origins", "43", "Monthly, January 2023 to July 2026"],
            ["Evaluation series × origins with a forecast", "940", "22 × 43 = 946 less 6 where too few months were visible"],
            ["Observed forecast cases at h = 3", "867", "Single target month observed; used by H2 and the ablations"],
            ["Shortfall forecast cases", "861", "All three months of the target window observed; used by H4"],
            ["Positive cases (Q/B < 0.75)", "64", "Base rate 0.074; 28 episodes in 12 series"],
        ],
    }),

    ("h1", "Feature Dictionary", None),
    ("p", "All features are computed per forecast origin from data visible at that origin. Mass features are log values "
          "measured relative to the series level (the mean log mass of the last 12 visible months)."),
    ("table", {
        "id": "S3", "title": "Features Used by the Learned Models",
        "widths": [2.6, 5.4, 9.0], "header": ["Group", "Feature", "Definition"],
        "rows": [
            ["Own history", "lag0 … lag17", "Visible log mass in each of the 18 months up to the origin, minus the level; missing if not visible"],
            ["Own history", "last1, last3", "Last visible value and mean of the last three visible values, minus the level"],
            ["Own history", "seas12, seas24", "Value of the target month 12 and 24 months earlier, minus the level"],
            ["Own history", "since_last, n_vis24", "Months since the last visible value; number of visible months in the last 24"],
            ["Own history", "vol12", "Standard deviation of the last 12 visible log values"],
            ["Temporal", "moy_sin, moy_cos", "Month of the target month on the unit circle"],
            ["Task", "h, is_sum3, is_distillate", "Horizon; three-month-total task flag; product flag"],
            ["Supplier", "hhi_12m", "HHI of partner shares over a trailing 12 months (at least 6 observed)"],
            ["Supplier", "largest_supplier_share, russia_share", "Share of the largest partner and of Russia in the same window"],
            ["Unit value", "uv_asof", "Brent-deflated log unit value of the last visible month minus its median over the previous 12 visible months"],
            ["Economic", "brent_log, brent_chg3, brent_chg12", "Log Brent price and its 3- and 12-month changes, lagged one month"],
            ["Economic", "fx_chg12, cpi_chg12", "12-month change of the exchange rate and consumer prices, lagged two months"],
            ["Geopolitical", "gpr_global, gpr_rus", "Global and Russia geopolitical risk indices, lagged one month"],
            ["Shock", "shock_supply_active, shock_supply_recent, shock_demand_active", "Counts of documented supply-shortfall events active at, or announced in the two months before, the origin, and of active demand shocks; an event counts only from its announcement date"],
        ],
    }),

    ("h1", "Model Specifications", None),
    ("table", {
        "id": "S4", "title": "Model Specifications and Settings (Fixed Before the Test Block)",
        "widths": [4.2, 12.8], "header": ["Model", "Specification"],
        "rows": [
            ["Naive", "Last visible value"],
            ["Seasonal naive", "Value of the same calendar month one year earlier"],
            ["12-month mean", "Mean of the last 12 visible months"],
            ["ETS", "Exponential smoothing, additive seasonality (period 12), no trend"],
            ["SARIMA", "(0,1,1)(0,1,1) with period 12"],
            ["LightGBM (local and global)", "Quantile objective, one model per quantile; 300 trees, learning rate 0.05, 15 leaves, minimum 20 samples per leaf, row and column subsampling 0.8/0.8; seed 0"],
            ["MLP and GRU (global)", "Pinball loss over five quantiles; hidden size 64, country embedding 8, dropout 0.1, 60 epochs, batch 256, learning rate 0.002, weight decay 0.0001; average over seeds 0–4; the GRU reads the 18 own-history lags as a sequence"],
            ["Common", "Quantiles 0.025, 0.1, 0.5, 0.9, 0.975; horizons 1, 3, 6 and the three-month total; global models refitted every 3 origins on the expanding window; first training origin December 2016"],
            ["Conformal step", "Window of the 24 previous origins, at least 30 scores; calibration origins 2021–2022"],
            ["Shortfall label", "Q/B < 0.75 (sensitivity 0.70, 0.80); baseline over 3 previous years"],
            ["Recalibration (post hoc)", "Platt scaling on released past outcomes, window 24 origins, at least 10 events"],
            ["Alert budget, H3 set", "10% of forecast cases; largest-supplier share of at least 0.70 before 2023"],
        ],
    }),

    ("h1", "Additional Forecasting Results", None),
    ("table", {
        "id": "S5", "title": "MASE / Scaled CRPS by Model and Horizon (Common Cases: 778, 738, 678, 732)",
        "widths": [4.0, 3.2, 3.2, 3.2, 3.4], "align": "lcccc", "header": ["Model", "h = 1", "h = 3", "h = 6", "3-month total"],
        "rows": [
            ["Naive", "1.200 / 1.830", "1.264 / 2.403", "1.297 / 1.929", "1.416 / 2.500"],
            ["Seasonal naive", "1.136 / 3.294", "1.137 / 3.041", "1.148 / 3.688", "1.075 / 3.066"],
            ["12-month mean", "0.947 / 0.987", "0.989 / 1.878", "1.036 / 3.739", "1.006 / 1.941"],
            ["ETS", "0.964 / 0.756", "0.983 / 0.872", "0.990 / 1.139", "1.148 / 0.965"],
            ["SARIMA", "1.007 / 0.851", "1.059 / 0.996", "1.069 / 1.276", "1.335 / 1.159"],
            ["LightGBM, local", "0.974 / 0.699", "0.982 / 0.733", "1.011 / 0.761", "1.009 / 0.764"],
            ["LightGBM, global", "0.929 / 0.619", "0.976 / 0.654", "1.015 / 0.683", "0.981 / 0.665"],
            ["MLP, global", "1.017 / 0.730", "1.064 / 0.780", "1.121 / 0.844", "1.049 / 0.789"],
            ["GRU, global", "1.032 / 0.753", "1.092 / 0.816", "1.154 / 0.890", "1.072 / 0.832"],
        ],
        "note": "CRPS is approximated from the five stored quantiles and scaled like MASE; it runs below the exact CRPS, so it ranks "
                "models and is not read for its level.",
    }),
    ("table", {
        "id": "S6", "title": "Coverage of Conformal 80% / 95% Intervals by Horizon (Nominal 0.80 / 0.95)",
        "widths": [4.6, 4.0, 4.0, 4.0], "align": "lccc", "header": ["Model", "h = 1", "h = 3", "h = 6"],
        "rows": [
            ["Naive", "0.835 / 0.994", "0.840 / 0.991", "0.863 / 0.996"],
            ["Seasonal naive", "0.866 / 0.986", "0.875 / 0.985", "0.882 / 0.991"],
            ["12-month mean", "0.861 / 0.991", "0.864 / 0.992", "0.889 / 0.991"],
            ["ETS", "0.842 / 0.967", "0.855 / 0.966", "0.875 / 0.985"],
            ["SARIMA", "0.832 / 0.968", "0.848 / 0.972", "0.861 / 0.988"],
            ["LightGBM, local", "0.877 / 0.991", "0.892 / 0.981", "0.891 / 0.987"],
            ["LightGBM, global", "0.856 / 0.970", "0.864 / 0.978", "0.879 / 0.984"],
            ["MLP, global", "0.857 / 0.976", "0.864 / 0.981", "0.885 / 0.991"],
            ["GRU, global", "0.875 / 0.979", "0.888 / 0.986", "0.894 / 0.994"],
        ],
    }),
    ("table", {
        "id": "S7", "title": "Normal and Shock Windows at h = 3 (Normal n = 634, Shock n = 104)",
        "widths": [4.6, 3.0, 3.0, 3.0, 3.0], "align": "lcccc",
        "header": ["Model", "MASE normal", "MASE shock", "Pinball normal", "Pinball shock"],
        "rows": [
            ["Naive", "1.253", "1.327", "1.108", "5.985"], ["Seasonal naive", "1.086", "1.450", "1.354", "9.202"],
            ["12-month mean", "0.976", "1.070", "0.770", "4.625"], ["ETS", "0.947", "1.204", "0.327", "0.873"],
            ["SARIMA", "0.988", "1.489", "0.332", "1.325"], ["LightGBM, local", "0.951", "1.170", "0.305", "0.307"],
            ["LightGBM, global", "0.963", "1.053", "0.243", "0.249"], ["MLP, global", "1.046", "1.174", "0.317", "0.299"],
            ["GRU, global", "1.071", "1.216", "0.339", "0.312"],
        ],
    }),
    ("table", {
        "id": "S8", "title": "Kyrgyzstan at h = 3: MASE / 80% Coverage (Gasoline n = 30, Distillates n = 11)",
        "widths": [4.6, 4.0, 5.0], "align": "lcc", "header": ["Model", "Gasoline", "Middle distillates incl. blends"],
        "rows": [
            ["Naive", "1.594 / 0.633", "1.438 / 0.818"], ["Seasonal naive", "1.272 / 0.667", "1.319 / 0.818"],
            ["12-month mean", "0.938 / 0.767", "1.314 / 0.818"], ["ETS", "0.843 / 0.700", "1.544 / 0.727"],
            ["SARIMA", "1.010 / 0.700", "1.219 / 0.818"], ["LightGBM, local", "0.786 / 0.800", "0.904 / 0.727"],
            ["LightGBM, global", "1.041 / 0.733", "0.993 / 0.727"], ["MLP, global", "1.010 / 0.800", "1.352 / 0.727"],
            ["GRU, global", "0.907 / 0.867", "1.219 / 0.727"],
        ],
    }),

    ("h1", "Sensitivity and Robustness Tests", None),
    ("table", {
        "id": "S9", "title": "H4 under Alternative Shortfall Labels (Forecast Probability vs. HHI)",
        "widths": [4.4, 2.2, 1.6, 2.0, 1.8, 2.6, 2.0], "align": "lcccccc",
        "header": ["Label", "Positives / cases", "Base rate", "PR-AUC forecast", "PR-AUC HHI", "Recall forecast / HHI", "p (one-sided)"],
        "rows": [
            ["Q/B < 0.75 (main)", "64 / 861", "0.074", "0.190", "0.065", "0.30 / 0.08", "< 0.001"],
            ["Q/B < 0.70", "45 / 861", "0.052", "0.148", "0.048", "0.31 / 0.09", "0.006"],
            ["Q/B < 0.80", "95 / 861", "0.110", "0.234", "0.089", "0.25 / 0.06", "< 0.001"],
            ["Supply-side (with unit-value rise)", "34 / 861", "0.039", "0.098", "0.037", "0.32 / 0.06", "0.113"],
            ["Event calendar (not independent)", "126 / 861", "0.146", "0.387", "0.107", "0.30 / 0.00", "< 0.001"],
        ],
    }),
    ("table", {
        "id": "S10", "title": "Raw and Recalibrated Shortfall Probabilities (Post Hoc; Platt Scaling)",
        "widths": [3.2, 2.2, 1.7, 1.7, 1.7, 2.4, 1.8, 1.6], "align": "llcccccc",
        "header": ["Label", "Probability", "Mean p", "Base rate", "Brier", "Base-rate Brier", "PR-AUC", "Recall"],
        "rows": [
            ["Q/B < 0.75 (main)", "raw", "0.171", "0.074", "0.0806", "0.0688", "0.190", "0.30"],
            ["Q/B < 0.75 (main)", "rolling", "0.100", "0.074", "0.0697", "0.0688", "0.137", "0.22"],
            ["Q/B < 0.75 (main)", "fixed", "0.140", "0.074", "0.0688", "0.0688", "0.190", "0.30"],
            ["Q/B < 0.70", "raw", "0.136", "0.052", "0.0612", "0.0495", "0.148", "0.31"],
            ["Q/B < 0.70", "rolling", "0.076", "0.052", "0.0511", "0.0495", "0.106", "0.22"],
            ["Q/B < 0.70", "fixed", "0.109", "0.052", "0.0504", "0.0495", "0.148", "0.31"],
            ["Q/B < 0.80", "raw", "0.214", "0.110", "0.1104", "0.0982", "0.234", "0.25"],
            ["Q/B < 0.80", "rolling", "0.134", "0.110", "0.0972", "0.0982", "0.186", "0.22"],
            ["Q/B < 0.80", "fixed", "0.183", "0.110", "0.0979", "0.0982", "0.234", "0.25"],
        ],
    }),
    ("table", {
        "id": "S11", "title": "Ablations of Global LightGBM at h = 3: Change Relative to the Full Model (Positive = Worse; Single Untested Runs)",
        "widths": [7.4, 1.8, 2.4, 2.4, 2.4], "align": "lcccc",
        "header": ["Variant", "Cases", "MASE change", "Pinball change", "80% coverage"],
        "rows": [
            ["Training data from 2018 only", "867", "−0.1%", "+0.3%", "0.877"],
            ["No economic and geopolitical features", "867", "−1.4%", "+3.6%", "0.879"],
            ["No shock features", "867", "+1.1%", "+2.7%", "0.869"],
            ["No supplier features", "867", "−2.4%", "−0.1%", "0.860"],
            ["No unit-value feature", "867", "−0.3%", "+1.9%", "0.862"],
            ["Own history only", "867", "−3.1%", "+3.7%", "0.886"],
            ["Strict importers only (a)", "390", "+2.8%", "+18.5%", "0.954"],
            ["Training stopped before 2022", "867", "−2.6%", "−2.4%", "0.877"],
            ["Kyrgyzstan left out of training (b)", "78", "+2.2%", "+3.8%", "0.744"],
            ["No conformal step (raw intervals)", "867", "+0.0%", "−9.1%", "0.675"],
            ["Local instead of global training", "n/a", "+0.8%", "+24.9%", "0.893"],
        ],
        "note": "(a) Trained and scored on the 10 import-dominant series (UNSD-sourced importer types, rules v1.1). "
                "(b) Scored on Kyrgyz series.",
    }),
    ("table", {
        "id": "S12", "title": "Sensitivity to the Bolivian Distillates Unit Error",
        "widths": [4.6, 4.0, 4.2, 4.2],
        "header": ["Result", "Main analysis", "(B) Bolivian distillates dropped from evaluation", "(A) Bolivian 2019–2021 masked, models rebuilt"],
        "rows": [
            ["Holm p, H1 / H2 / H3 / H4", "1.0 / 1.0 / 0.49 / < 0.001", "1.0 / 1.0 / 0.49 / < 0.001", "1.0 / 1.0 / 1.0 / < 0.001"],
            ["H1, relative change (95% CI)", "−13.8% (−26.0, +1.5)", "Identical", "−14.1% (−28.9, +5.0)"],
            ["H2, overall (shock windows)", "−12.0% (−12.1%)", "−10.6% (−10.9%)", "−9.9% (−7.1%)"],
            ["H3, relative change (95% CI)", "+4.5% (−3.0, +12.4)", "Identical", "+0.4% (−5.8, +6.0)"],
            ["H4, PR-AUC forecast vs. HHI", "0.190 vs. 0.065", "0.220 vs. 0.064", "0.272 vs. 0.072"],
            ["H4, recall at 10% budget", "0.30 vs. 0.08", "0.32 vs. 0.07", "0.37 vs. 0.06"],
            ["H4, difference interval", "0.058 to 0.271", "0.066 to 0.315", "0.105 to 0.338"],
            ["Lowest MASE at h = 1 / 3 / 6 / 3-month total", "LightGBM / LightGBM / ETS / LightGBM", "LightGBM / ETS / ETS / LightGBM", "ETS / ETS / ETS / LightGBM"],
        ],
    }),

    ("h1", "Detailed Statistical Testing", None),
    ("p", "Each primary test compares per-origin mean losses of two models with the Diebold–Mariano statistic and the HLN "
          "small-sample correction at h = 3. The p-values are one-sided in the direction of the hypothesis and Holm-adjusted over "
          "the four primary tests. Confidence intervals of relative changes are two-sided 95% moving-block bootstrap percentile "
          "intervals over origins (blocks of six, 2,000 resamples). As a supplement to H1, global LightGBM against the seasonal "
          "naive on the Kyrgyz series gives a one-sided p of 0.0039 (not part of the Holm set)."),
    ("table", {
        "id": "S13", "title": "Primary Hypothesis Tests (h = 3; n = Origins for H1–H3, Forecast Cases for H4)",
        "widths": [1.8, 4.6, 2.2, 3.2, 0.9, 1.3, 1.5, 1.7], "align": "llllcccc",
        "header": ["Test", "Comparison", "Values", "Relative change (95% CI)", "n", "HLN stat.", "p one-sided", "p Holm"],
        "rows": [
            ["H1", "Global vs. local LightGBM (best local), Kyrgyz series, MASE", "0.996 vs. 0.875", "−13.8% (−26.0% to +1.5%)", "39", "1.62", "0.943", "1.000"],
            ["H2 (overall)", "MLP vs. global LightGBM, MASE", "1.093 vs. 0.976", "−12.0%", "41", "2.13", "0.980", "not in Holm set"],
            ["H2 (shock)", "MLP vs. global LightGBM, MASE, shock windows", "1.149 vs. 1.024", "−12.1%", "36", "3.47", "0.999", "1.000"],
            ["H3", "Global vs. own-history LightGBM, high-concentration series, pinball", "0.245 vs. 0.257", "+4.5% (−3.0% to +12.4%)", "41", "−0.99", "0.163", "0.490"],
            ["H4", "Forecast probability vs. HHI, PR-AUC difference (block bootstrap)", "0.190 vs. 0.065", "+0.125 (0.058 to 0.271)", "861", "–", "< 0.001", "< 0.001"],
        ],
    }),
    ("table", {
        "id": "S14", "title": "Exploratory H4 Comparisons (Not Holm-Adjusted): LightGBM Probability vs. Simple Forecasts and Screens, by Importer-Type Stratum (Rules v1.1)",
        "widths": [2.2, 2.6, 1.2, 1.9, 2.0, 2.1, 3.9, 1.4], "align": "llcccccc",
        "header": ["Stratum", "Benchmark", "Cases", "Positives", "PR-AUC LightGBM", "PR-AUC benchmark", "Difference (95% CI)", "p (one-sided)"],
        "rows": [
            ["All", "Naive", "861", "64", "0.190", "0.165", "+0.025 (−0.018, +0.137)", "0.096"],
            ["All", "Seasonal naive", "861", "64", "0.190", "0.150", "+0.040 (−0.047, +0.160)", "0.233"],
            ["All", "12-month mean", "861", "64", "0.190", "0.152", "+0.038 (−0.018, +0.147)", "0.095"],
            ["All", "SARIMA", "861", "64", "0.190", "0.159", "+0.031 (−0.037, +0.174)", "0.192"],
            ["All", "ETS", "796", "60", "0.198", "0.226", "−0.028 (−0.131, +0.111)", "0.705"],
            ["All", "Persistence (last visible Q/B)", "861", "64", "0.190", "0.150", "+0.040 (−0.069, +0.192)", "0.255"],
            ["All", "HHI ranking", "861", "64", "0.190", "0.065", "+0.125 (+0.058, +0.271)", "< 0.001"],
            ["Import-dominant", "Naive", "386", "12", "0.137", "0.086", "+0.050 (−0.073, +0.224)", "0.151"],
            ["Import-dominant", "Seasonal naive", "386", "12", "0.137", "0.234", "−0.097 (−0.434, +0.090)", "0.727"],
            ["Import-dominant", "12-month mean", "386", "12", "0.137", "0.068", "+0.068 (+0.033, +0.195)", "< 0.001"],
            ["Import-dominant", "SARIMA", "386", "12", "0.137", "0.226", "−0.090 (−0.260, +0.067)", "0.800"],
            ["Import-dominant", "ETS", "380", "12", "0.137", "0.356", "−0.219 (−0.535, +0.015)", "0.968"],
            ["Import-dominant", "Persistence (last visible Q/B)", "386", "12", "0.137", "0.097", "+0.040 (−0.027, +0.193)", "0.102"],
            ["Import-dominant", "HHI ranking", "386", "12", "0.137", "0.041", "+0.096 (−0.022, +0.260)", "0.044"],
            ["Other", "Naive", "475", "52", "0.208", "0.212", "−0.003 (−0.053, +0.172)", "0.371"],
            ["Other", "Seasonal naive", "475", "52", "0.208", "0.164", "+0.045 (−0.026, +0.198)", "0.158"],
            ["Other", "12-month mean", "475", "52", "0.208", "0.181", "+0.027 (−0.034, +0.177)", "0.196"],
            ["Other", "SARIMA", "475", "52", "0.208", "0.168", "+0.040 (−0.028, +0.236)", "0.160"],
            ["Other", "ETS", "416", "48", "0.219", "0.236", "−0.016 (−0.098, +0.175)", "0.603"],
            ["Other", "Persistence (last visible Q/B)", "475", "52", "0.208", "0.181", "+0.028 (−0.101, +0.246)", "0.328"],
            ["Other", "HHI ranking", "475", "52", "0.208", "0.160", "+0.049 (−0.011, +0.281)", "0.044"],
        ],
        "note": "Import-dominant = net imports of motor gasoline and gas/diesel oil at least 0.90 of supply over 2015–2024 in the "
                "UN Energy Statistics Database.",
    }),

    ("h1", "Additional Figures and Tables", None),
    ("p", "This section holds the literature comparison, the full list of data sources and three figures that support the "
          "main paper. Studies are cited by author and year; full details are in the reference list of the main paper, except "
          "where a table note gives them."),
    ("table", {
        "id": "S15", "title": "Comparison of the Most Relevant Studies",
        "widths": [3.2, 3.8, 3.4, 1.9, 2.1, 2.6],
        "header": ["Study", "Setting and target", "Method", "Probabilistic output", "Release lags", "Relevance"],
        "rows": [
            ["Zhu (2023)", "30 countries, annual oil demand", "Statistical models, SVR", "No", "No", "Pooled, but demand and annual"],
            ["Sharma et al. (2024)", "India, monthly diesel demand", "ARIMA-type, neural networks", "No", "No", "Monthly fuel demand, not imports"],
            ["Sizza et al. (2025)", "Tanzania, petroleum import demand", "Distributed-lag, error-correction", "No", "No", "Import determinants, explanatory"],
            ["Kwon and Jeong (2026)", "Korea, monthly product imports, disruption onset", "Gradient boosting vs. concentration", "Rankings, precision–recall", "Not modelled", "Nearest prior study for H4"],
            ["Intarasat et al. (2026)", "Norway, Thailand, oil exports", "Deep network", "No", "Yes (preprint)", "Release-calendar masking"],
            ["Chinn et al. (2026)", "World trade, monthly", "Machine-learning nowcasting", "No", "Real-time (from abstract)", "Real-time ML for trade"],
            ["Yolusever (2026)", "Cross-country annual panels", "Pooled and shrunk models", "No", "No", "Pooling gain reverses with heterogeneity"],
            ["Khan and Wyrwa (2025)", "Europe, hourly renewable shortfall", "Boosting plus classifier", "Yes (alarm)", "No", "Probabilistic warning template"],
        ],
        "note": "SVR = support vector regression; ML = machine learning. Khan and Wyrwa (2025), not cited in the main paper: "
                "A. Khan and A. Wyrwa, “An early warning system for renewable energy supply shortfalls in Europe using "
                "integrated machine learning and spatiotemporal energy data,” in 2025 14th International Conference on "
                "Renewable Energy Research and Applications (ICRERA), 2025, pp. 1344–1350, doi: 10.1109/ICRERA66237.2025.11283745.",
    }),
    ("table", {
        "id": "S16", "title": "Data Sources and Their Role (Full List)",
        "widths": [5.8, 7.4, 3.8],
        "header": ["Source", "Role in the study", "Coverage"],
        "rows": [
            ["UN Comtrade monthly partner records", "Primary physical import data: targets and supplier shares", "All series, 2015-01 to 2026-08"],
            ["NSC Fuel and Energy Balance", "Annual physical-volume validation; mean absolute difference 3.7% for gasoline over complete years since 2018", "Kyrgyzstan only, to 2024"],
            ["NSC import tables and monthly express reports", "Import-value validation", "Kyrgyzstan only"],
            ["Mirror statistics (Russian exports to the candidates, 2015–2021); annual World rows", "Record reconciliation", "Candidate economies"],
            ["EIA Brent price, BIS exchange rates, IMF consumer prices, geopolitical risk index", "Explanatory variables, lagged one or two months", "Monthly, to 2026-09"],
            ["World Development Indicators", "Descriptive only", "Annual, to 2025"],
            ["UN Energy Statistics Database", "Importer type for exploratory strata (net import share)", "Annual, 2015–2024"],
            ["Hand-coded event calendar (37 sourced events)", "Shock features and an alternative label", "2015–2026"],
        ],
    }),
    ("fig", "fig_framework.png", 8.0, "Research framework, from data acquisition to hypothesis testing.", "S1"),
    ("fig", "fig_workflow.png", 13.0, "Data processing and validation workflow, from raw Comtrade responses to the modelling dataset.", "S2"),
    ("fig", "fig4_mase.png", 14.0, "MASE by model and horizon in the evaluation set (dimensionless); the dashed line at 1.0 is "
                                   "the historical seasonal-naive error.", "S3"),
]
