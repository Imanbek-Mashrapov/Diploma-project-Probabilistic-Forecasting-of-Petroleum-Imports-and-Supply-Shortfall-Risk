"""Content of the paper (latest version, 8 pages; rules v1.1). Rendered by build.py (DOCX/PDF) and build_tex.py (LaTeX).

Markup inside text: *italic*, **bold**, [@key1,key2] = IEEE citation, {tab:x} / {fig:x} / {eq:x} / {sec:x} = cross-reference,
^{...} superscript, _{...} subscript. Numbers come from the project result files (rules v1.1); see
Editorial_and_Scientific_Audit.md before changing any of them.
"""

M = "http://www.w3.org/1998/Math/MathML"


def math(body):
    return f'<math xmlns="{M}"><mrow>{body}</mrow></math>'


def sub(base, s):
    return f"<msub>{base}<mrow>{s}</mrow></msub>"


def mi(x, v=None):
    return f'<mi mathvariant="{v}">{x}</mi>' if v else f"<mi>{x}</mi>"


def mo(x):
    return f"<mo>{x}</mo>"


def mn(x):
    return f"<mn>{x}</mn>"


C = mo(",")
TAU = mi("τ")
EQ_TARGET = math(sub(mi("z"), mi("i") + C + TAU + C + mi("h")) + mo("=") + mi("log", "normal") + mo("(") + mn("1") + mo("+")
                 + sub(mi("y"), mi("i") + C + TAU + mo("+") + mi("h")) + mo(")") + mo("−") + sub(mi("ℓ"), mi("i") + C + TAU))
EQ_PINBALL = math(sub(mi("L"), mi("q")) + mo("(") + mi("y") + C + sub(mi("f"), mi("q")) + mo(")") + mo("=")
                  + mi("max", "normal") + mo("{") + mi("q") + mo("(") + mi("y") + mo("−") + sub(mi("f"), mi("q")) + mo(")") + C
                  + mo("(") + mi("q") + mo("−") + mn("1") + mo(")") + mo("(") + mi("y") + mo("−") + sub(mi("f"), mi("q"))
                  + mo(")") + mo("}"))
EQ_SIGNAL = math(sub(mi("S"), mi("i") + C + mi("t")) + mo("=") + mi("1", "bold") + mo("[") + sub(mi("Q"), mi("i") + C + mi("t"))
                 + mo("/") + sub(mi("B"), mi("i") + C + mi("t")) + mo("&lt;") + mn("0.75") + mo("]"))
EQ_PROB = math(sub(mi("p"), mi("i") + C + TAU) + mo("=") + mi("Pr", "normal") + mo("(") + sub(mi("Q"), mi("i") + C + TAU + mo("+") + mn("3"))
               + mo("&lt;") + mn("0.75") + sub(mi("B"), mi("i") + C + TAU + mo("+") + mn("3")) + mo("|")
               + sub(mi("F", "script"), TAU) + mo(")"))
EQ_MASE = math(mi("MASE", "normal") + mo("=") + f"<mfrac>{mn('1')}{mi('n')}</mfrac>"
               + f"<munderover>{mo('∑')}<mrow>{mi('c')}{mo('=')}{mn('1')}</mrow>{mi('n')}</munderover>"
               + "<mfrac><mrow>" + mo("|") + sub(mi("y"), mi("c")) + mo("−") + sub(mi("f"), mi("c")) + mo("(") + mn("0.5") + mo(")") + mo("|")
               + "</mrow>" + sub(mi("d"), mi("i") + mo("(") + mi("c") + mo(")")) + "</mfrac>")

TITLE = ("Probabilistic Forecasting of Petroleum Imports and Supply-Shortfall Risk in Landlocked Economies: "
         "Evidence from Kyrgyzstan")
AUTHORS = [
    ("Iman Mashrapov", "Department of Applied Mathematics and Informatics, Faculty of Engineering and Informatics, "
     "Ala-Too International University, Bishkek, Kyrgyzstan", "Corresponding author. E-mail: [PLACEHOLDER: e-mail]"),
    ("[PLACEHOLDER: Supervisor name, title]", "Department of Applied Mathematics and Informatics, Faculty of Engineering and "
     "Informatics, Ala-Too International University, Bishkek, Kyrgyzstan", None),
]
KEYWORDS = ("petroleum imports, probabilistic forecasting, import-shortfall signal, landlocked economies, supplier concentration, "
            "conformal prediction, Kyrgyzstan")

ABSTRACT = (
    "Landlocked economies import refined fuel over few routes and from few suppliers, while customs statistics arrive "
    "months late. This study asks whether monthly recorded imports of gasoline and middle distillates, and the probability of "
    "an import-shortfall signal, can be forecast out of sample from public data. The signal is a three-month mean of recorded "
    "imports below 75% of its seasonal baseline; it is not an observed physical shortage. Using UN Comtrade records for 44 "
    "series from 22 landlocked economies, we evaluate nine statistical, gradient-boosting and neural models on 22 series from "
    "13 economies over 43 monthly origins (2023–2026). The design is pseudo-real-time: release dates decide what is visible, "
    "but values are final-vintage. Point accuracy differs little among the better models, and conformal 80% intervals at "
    "three months cover 0.84–0.89 of outcomes. The pre-specified gains from global training, from neural networks in shock "
    "windows and from supplier and shock information were not supported (H1–H3). Forecast-based screening ranked signals "
    "better than the Herfindahl–Hirschman index (PR-AUC 0.190 vs. 0.065; base rate 0.074; H4), but not significantly better "
    "than simple forecasts or within either importer-type stratum. Raw probabilities overstate risk, and recalibrated ones show "
    "no Brier skill. Correcting a unit error in one Bolivian series changes no verdict but reorders point accuracy. The signal "
    "supports a watch-list, not a shortage probability.")

BLOCKS = [
    # ------------------------------------------------------------------ I
    ("h1", "Introduction", "sec:intro"),
    ("p", "A landlocked country receives refined fuel across a neighbouring territory, often from one or two suppliers, so a "
          "refinery outage or an export restriction upstream can change what reaches the border within weeks. Kyrgyzstan relies "
          "on imports of oil products [@iea2022]; its Fuel and Energy Balance puts net import dependency at 0.77 for gasoline and "
          "0.86 for diesel in 2024 [@nsc2026]. Russia is the main supplier [@kunuz2026], historically covering about 95% of "
          "annual needs [@economistkg2026]; it restricted gasoline and diesel exports in September 2023 [@gta2023] and banned "
          "gasoline exports for six months from March 2024, with an exemption for Eurasian Economic Union members "
          "[@enerdata2024], and in July 2026 Kyrgyzstan itself banned fuel exports [@kunuz2026]. These reports describe the "
          "setting; they are not measurements."),
    ("p", "A planner needs to know how much fuel will cross the border in the coming months and how likely it is that the "
          "amount falls well below normal. Customs statistics answer late: for 8 of the 22 countries in our panel the median "
          "publication lag is 200 days or more. Supplier-concentration indices such as the Herfindahl–Hirschman index (HHI) "
          "describe exposure but give no probability of a fall. We therefore forecast monthly recorded imports probabilistically "
          "and derive the probability that imports over the next three months fall below 75% of their seasonal baseline, an "
          "*import-shortfall signal*. Because it is defined on recorded volumes, the signal can also be triggered by falling "
          "demand, stock drawdowns, domestic refining or recording errors; it is not an observed physical shortage."),
    ("p", "We found no study that provides a calibrated, release-lag-aware probabilistic benchmark for monthly physical imports "
          "of refined products in landlocked economies, or that compares forecast-based with concentration-based screening "
          "outside the Korean case of Kwon and Jeong [@kwon2026]. The gap concerns application and evaluation, not method, and "
          "absence from our searches does not prove absence. Four hypotheses were fixed before any model was trained:"),
    ("list", [
        "**H1 (RQ1, pooling):** a model trained across countries reduces the Kyrgyz mean absolute scaled error (MASE) by at "
        "least 5% relative to the best local model at a three-month horizon.",
        "**H2 (RQ2, neural models):** global neural networks do not outperform LightGBM overall, but do in documented shock windows.",
        "**H3 (RQ3, information):** supplier structure and documented shocks reduce pinball loss by at least 3% for series with "
        "high supplier concentration.",
        "**H4 (RQ4, screening):** the forecast-based shortfall probability achieves a higher area under the precision–recall "
        "curve (PR-AUC) than a ranking by the HHI; recall at a 10% alert budget is descriptive.",
    ]),
    ("p", "The contributions are a reproducible route from raw customs records to a release-dated monthly physical target, a "
          "benchmark of nine models under publication lags, and an out-of-sample comparison of forecast-based and "
          "concentration-based screening that extends Kwon and Jeong [@kwon2026] to physical fuel volumes."),

    # ------------------------------------------------------------------ II
    ("h1", "Related Work", "sec:related"),
    ("p", "Petroleum forecasting mostly concerns demand rather than imports: gasoline in Australia [@li2022], diesel in India "
          "[@sharma2024] and oil demand in 30 countries [@zhu2023]; import studies are mostly explanatory or value-based "
          "[@sizza2025,santi2023]. Machine learning has been used to nowcast world trade [@chinn2026] and, with a release "
          "calendar, oil exports [@intarasat2026]. The evidence concerns single countries, annual or value data and point "
          "forecasts; none of the studies reviewed pools landlocked importers."),
    ("p", "Global models trained across series are not more restrictive than local ones in theory [@montero2021] and cope with "
          "many short series [@hewamalage2022], and tree ensembles often beat deep networks on tabular data [@grinsztajn2022], "
          "but pooling gains reverse under strong heterogeneity [@yolusever2026]. Probabilistic forecasts should be calibrated "
          "and sharp [@gneiting2007calib] and scored with proper rules [@gneiting2007scoring]; conformalized quantile regression "
          "[@romano2019] and its time-series extensions [@xu2023,zaffran2022] adjust intervals without distributional "
          "assumptions, and results can change when only data available at the time are used [@stark2002]."),
    ("p", "Energy-security indicators combine supplier shares, supplier risk and vulnerability [@ang2015,gupta2008,wang2018], "
          "with the HHI as their common core [@veselinovic2021]. As a predictor the HHI misses volume falls that leave shares "
          "unchanged and yields a ranking, not a probability. The closest test, by Kwon and Jeong [@kwon2026], found concentration "
          "rankings below the base rate for disruption onsets in Korean imports, while boosted trade-flow indicators captured "
          "about 31% of onsets; that evidence comes from one maritime economy, covers all goods and does not model publication "
          "lags. This study differs in its target (monthly physical imports of refined products), scope (a panel of landlocked "
          "importers), output (a calibrated forecast distribution and a derived signal probability) and timing (only data "
          "released by each origin). The full comparison table is Supplementary Table S15."),

    # ------------------------------------------------------------------ III
    ("h1", "Data and Methodology", "sec:method"),
    ("h2", "Data and Validation"),
    ("p", "The target data are monthly partner-level imports of HS 271011, 271012, 271019 and 271020 from the UN Comtrade API "
          "[@comtrade2026] for 43 candidate landlocked economies, January 2015 to August 2026 (140 months), retrieved on 2 "
          "November 2026; release dates come from Comtrade availability listings ({tab:data}). Fixed coverage rules (at least "
          "120 observed months, no gap longer than six months, data to June 2025 or later, a median of at least 100 tonnes a "
          "month) select 22 evaluation series (11 gasoline, 11 distillates) from 13 economies, Kyrgyzstan among them; adding "
          "training-only series gives 44 series from 22 economies (Supplementary Tables S1–S2). Distillates (HS 271019 plus "
          "271020) are not diesel alone, because six-digit codes do not separate diesel, jet fuel and fuel oil. Mass is net "
          "weight or a kilogram quantity with plausible density; litres and value are never converted into mass, totals sum "
          "partner rows, implausibly low unit values remove the mass (89 series-months), and absent months are never filled. "
          "Kyrgyz gasoline mass agrees with the national energy balance within 3.7% on average since 2018. A review after the "
          "main evaluation found Bolivian distillate net weights for 2019–2021 about 1,000 times too small ({sec:results}-D)."),
    ("table", {
        "id": "tab:data", "title": "Data Sources and Dataset Summary",
        "panels": [
            {"title": "A. Sources and their role", "widths": [6.4, 7.0, 3.6],
             "header": ["Source", "Role", "Coverage"],
             "rows": [
                 ["UN Comtrade monthly partner records [@comtrade2026]", "Targets and supplier shares", "2015-01 to 2026-08"],
                 ["NSC Fuel and Energy Balance [@nsc2026]; NSC import tables", "Volume and value validation (Kyrgyzstan)", "Annual, to 2024"],
                 ["Brent [@eia_brent], exchange rates, consumer prices, geopolitical risk [@caldara2022]", "Features, lagged one or two months", "Monthly, to 2026-09"],
                 ["UN Energy Statistics Database [@unsd_energy]", "Importer type for exploratory strata", "Annual, 2015–2024"],
                 ["Hand-coded event calendar (37 sourced events)", "Shock features and an alternative label", "2015–2026"],
             ]},
            {"title": "B. Monthly recorded imports, kt (observed months only)",
             "widths": [3.0, 2.6, 1.4, 2.0, 1.8, 1.6, 1.6, 1.8, 1.4], "align": "llrrrrrrr",
             "header": ["Scope", "Product", "Series", "Series-months", "Observed", "Missing", "Mean", "Median", "SD"],
             "rows": [
                 ["Evaluation set", "Gasoline", "11", "1,540", "1,506", "2.2%", "41.62", "26.90", "40.12"],
                 ["Evaluation set", "Distillates", "11", "1,540", "1,515", "1.6%", "117.06", "73.07", "117.66"],
                 ["Kyrgyzstan", "Gasoline", "1", "140", "133", "5.0%", "43.48", "42.27", "17.34"],
                 ["Kyrgyzstan", "Distillates", "1", "140", "133", "5.0%", "60.74", "59.49", "25.38"],
             ]},
        ],
        "note": "NSC = National Statistical Committee of the Kyrgyz Republic; kt = thousand tonnes; SD = standard deviation. "
                "Full source list: Supplementary Table S16.",
    }),
    ("h2", "Features, Target and Models"),
    ("p", "All features are computed at each forecast origin from data visible at that origin: own history (18 lags, "
          "same-month values one and two years back, data age, volatility), supplier structure (trailing 12-month HHI, i.e. the "
          "sum of squared supplier shares, largest-supplier and Russian shares), economic and geopolitical indicators, counts of "
          "documented shocks from their announcement date, and calendar terms (Supplementary Table S3). Because series differ "
          "in size by orders of magnitude, the target is measured relative to a series level:"),
    ("eq", EQ_TARGET, "eq:target"),
    ("p", "where *y* is mass in tonnes, *τ* the origin, *h* the horizon in months and *ℓ*_{i,τ} the mean of the last twelve "
          "visible log masses. Some look-ahead remains and is documented: the 12-month HHI window includes an unreleased month "
          "in 26 of the 861 shortfall cases, the two-month consumer-price lag is shorter than the observed delay for 10 of 22 "
          "economies, 9 of the 37 events enter from their start date, and supplier shares and unit values are final-vintage. "
          "{tab:models} lists the nine models (settings in Supplementary Table S4). Hyperparameters are fixed defaults; the MLP "
          "was chosen over the GRU as the H2 candidate on 2021–2022 origins; random forest, XGBoost, TCN, full N-BEATS and the "
          "Temporal Fusion Transformer were not run; LightGBM used one seed and the networks five.", "noindent"),
    ("table", {
        "id": "tab:models", "title": "Forecasting Models",
        "widths": [3.2, 2.0, 6.6, 5.2],
        "header": ["Model", "Scope", "Specification", "Quantiles; role"],
        "rows": [
            ["Naive / seasonal naive / 12-month mean", "Local", "Last value / same month a year earlier / mean of last 12 months", "Past errors of the rule; benchmarks"],
            ["ETS", "Local", "Additive seasonality (period 12), no trend", "400 simulated paths; benchmark"],
            ["SARIMA", "Local", "(0,1,1)(0,1,1)_{12} on log mass", "400 simulated paths; benchmark"],
            ["LightGBM, local [@ke2017]", "Per series", "Quantile objective, one model per quantile", "Learned; H1 reference"],
            ["LightGBM, global", "44 series", "As above, with a country identifier", "Learned; H1–H4"],
            ["MLP, global [@oreshkin2019]", "44 series", "Residual MLP, 64 units, country embedding", "Pinball loss; H2 candidate"],
            ["GRU, global [@cho2014]", "44 series", "GRU over the 18 lags, otherwise as MLP", "Pinball loss; extra benchmark"],
        ],
        "note": "Quantiles 0.025, 0.10, 0.50, 0.90, 0.975 for horizons 1, 3, 6 and the three-month total; learned models are "
                "refitted every three origins.",
    }),
    ("h2", "Probabilistic Forecasts and the Import-Shortfall Signal"),
    ("p", "Learned models minimize the pinball loss for quantile level *q*,"),
    ("eq", EQ_PINBALL, "eq:pinball"),
    ("p", "where *f*_{q} is the forecast quantile. Because learner quantiles are not calibrated by construction, the 80% and 95% "
          "intervals of every model are widened or narrowed by conformalized quantile regression [@romano2019], using the "
          "errors of the previous 24 origins whose outcomes had been released (at least 30), pooled across series. For series "
          "*i* and month *t*, let *Q*_{i,t} be the mean of recorded imports over months *t* − 2 to *t* and *B*_{i,t} the mean "
          "of *Q* in the same months of the previous three years. The signal and its forecast probability are", "noindent"),
    ("eq", EQ_SIGNAL, "eq:signal"),
    ("eq", EQ_PROB, "eq:prob"),
    ("p", "where ℱ_{τ} is the information released by origin *τ*. No classifier is trained on these rare, noisy labels; the "
          "probability is read from the forecast distribution of the three-month mean. Thresholds of 0.70 and 0.80, a "
          "supply-side label and an event-calendar label are alternatives. The H4 benchmark is the trailing 12-month HHI at the "
          "origin. An exploratory Platt recalibration was added after the raw probabilities proved to overstate risk; H4 uses "
          "the raw probability.", "noindent"),
    ("h2", "Evaluation and Statistical Testing"),
    ("p", "Evaluation uses 43 monthly origins from January 2023 to July 2026, after 2021–2022 origins that serve only the "
          "conformal step and the choice of neural candidate; training windows expand from December 2016. An observation is "
          "used at origin *M* only if it was first released by the end of *M*, so a one-month-ahead forecast typically lies "
          "three to four months beyond the last visible month. The design is pseudo-real-time on final-vintage values: public "
          "Comtrade keeps no earlier vintages, so the first-release evaluation promised in the proposal was not possible. Because "
          "volumes differ by orders of magnitude, point accuracy uses the scale-free MASE [@hyndman2006],"),
    ("eq", EQ_MASE, "eq:mase"),
    ("p", "where *d*_{i} is the in-sample mean absolute seasonal difference of series *i*, so 1.0 equals the historical "
          "seasonal-naive error. Probabilistic accuracy uses the pinball loss scaled like MASE and interval coverage; signal "
          "probabilities use PR-AUC [@saito2015], suited to rare events, the Brier score [@brier1950] against a constant "
          "base-rate forecast, and recall at a 10% alert budget. Models are compared on the cases every model produced (738 at "
          "*h* = 3); the shortfall analysis has 861 cases. The four confirmatory tests (H1, the shock half of H2, H3 and H4 on "
          "PR-AUC) are Holm-adjusted [@holm1979]. H1–H3 use the Diebold–Mariano test with the Harvey–Leybourne–Newbold "
          "correction [@diebold1995,harvey1997]; intervals and the H4 *p*-value come from a moving-block bootstrap over origins "
          "(blocks of six, 2,000 resamples). H3 uses the nine evaluation series whose largest supplier held at least 70% of "
          "imports before 2023. Recall, strata, simple-forecast benchmarks, recalibration, ablations and sensitivity analyses "
          "are exploratory. Choosing the best local model as the H1 reference makes H1 conservative; overlapping windows make "
          "errors serially dependent; and the H3 contrast also adds economic and unit-value features.", "noindent"),

    # ------------------------------------------------------------------ IV
    ("h1", "Results", "sec:results"),
    ("h2", "Point Forecast Accuracy"),
    ("p", "The better models differ little ({tab:mase}). Global LightGBM has the lowest MASE at one and three months and for the "
          "three-month total, ETS at six months, and apart from the naive forecast and SARIMA for the three-month total every "
          "model scores between 0.929 and 1.154; the two networks are worse than the 12-month mean at every horizon. Kyrgyzstan "
          "is a small case (30 gasoline and 11 distillate cases at *h* = 3): local LightGBM is best for both products (MASE "
          "0.786 and 0.904) and global LightGBM is worse for gasoline (1.041; Supplementary Table S8). Kyrgyz gasoline imports "
          "averaged 43.48 kt a month, close to the panel mean of 41.62 kt, and distillates rose to 894.4 and 1,080.2 kt in "
          "2024 and 2025, partly because fuel oil sits in the same HS line ({fig:kgz})."),
    ("fig", "fig01_kyrgyz_monthly_imports.png", 12.5,
     "Monthly recorded imports of gasoline and middle distillates in Kyrgyzstan, 2015–2026, in thousand tonnes. Grey bands "
     "mark months that are missing or whose mass was rejected; absent months are gaps, not zeros. The distillates panel "
     "shows HS 271019; for Kyrgyzstan the blends line (271020) adds less than 0.5 kt a year.", "fig:kgz"),
    ("table", {
        "id": "tab:mase", "title": "MASE by Model and Horizon (Evaluation Set, 2023–2026)",
        "widths": [4.4, 2.4, 2.4, 2.4, 3.0], "align": "lcccc",
        "header": ["Model", "h = 1", "h = 3", "h = 6", "3-month total"],
        "rows": [
            ["Naive", "1.200", "1.264", "1.297", "1.416"],
            ["Seasonal naive", "1.136", "1.137", "1.148", "1.075"],
            ["12-month mean", "0.947", "0.989", "1.036", "1.006"],
            ["ETS", "0.964", "0.983", "**0.990**", "1.148"],
            ["SARIMA", "1.007", "1.059", "1.069", "1.335"],
            ["LightGBM, local", "0.974", "0.982", "1.011", "1.009"],
            ["LightGBM, global", "**0.929**", "**0.976**", "1.015", "**0.981**"],
            ["MLP, global", "1.017", "1.064", "1.121", "1.049"],
            ["GRU, global", "1.032", "1.092", "1.154", "1.072"],
        ],
        "note": "Lower is better; 1.0 = historical seasonal-naive error. Common cases: 778, 738, 678, 732. Bold: lowest per "
                "column. Pinball loss, coverage and CRPS: Supplementary Tables S5–S7.",
    }),
    ("h2", "Probabilistic Forecasts"),
    ("p", "The learners' raw 80% intervals are too narrow, covering only 0.37 to 0.67 of outcomes; after the conformal step "
          "every model covers 0.840–0.892 at 80% and 0.966–0.992 at 95% ({fig:covpr}a). Calibration therefore comes from the "
          "conformal step, and the adjusted intervals are conservative. Global LightGBM has the best scaled pinball loss (0.244 "
          "against 0.404 for ETS) and the narrowest 80% interval, and it degrades least in shock windows (MASE +0.090 against "
          "+0.257 for ETS; {tab:prob})."),
    ("table", {
        "id": "tab:prob", "title": "Probabilistic Forecast Evaluation at h = 3 (738 Common Cases)",
        "widths": [3.8, 1.9, 2.1, 2.1, 2.1, 2.1, 2.2], "align": "lcccccc",
        "header": ["Model", "Pinball", "Cov. 80%, raw", "Cov. 80%, conformal", "Cov. 95%, raw", "Cov. 95%, conformal", "Width 80%"],
        "rows": [
            ["Naive", "1.795", "0.791", "0.840", "0.946", "0.991", "23.304"],
            ["Seasonal naive", "2.460", "0.825", "0.875", "0.946", "0.985", "30.984"],
            ["12-month mean", "1.313", "0.805", "0.864", "0.962", "0.992", "19.799"],
            ["ETS", "0.404", "0.862", "0.855", "0.962", "0.966", "7.203"],
            ["SARIMA", "0.472", "0.885", "0.848", "0.959", "0.972", "8.824"],
            ["LightGBM, local", "0.305", "0.371", "0.892", "0.641", "0.981", "5.203"],
            ["LightGBM, global", "**0.244**", "0.672", "0.864", "0.897", "0.978", "**3.925**"],
            ["MLP, global", "0.315", "0.485", "0.864", "0.672", "0.981", "5.301"],
            ["GRU, global", "0.335", "0.489", "0.888", "0.705", "0.986", "5.832"],
        ],
        "note": "Pinball loss and width are scaled like MASE (dimensionless). Cov. = empirical coverage; raw = learner or "
                "model intervals; conformal = after conformal adjustment.",
    }),
    ("fig", "fig7_coverage_pr.png", 16.0,
     "(a) Empirical coverage of the 80% interval at h = 3 before (raw) and after conformal adjustment; dashed line = nominal "
     "0.80. LGBM-L/-G = local/global LightGBM. (b) Precision–recall curves for import-shortfall signals (Q/B < 0.75; 861 cases, "
     "64 positives): forecast probability from global LightGBM and the HHI ranking.", "fig:covpr"),
    ("h2", "Import-Shortfall Detection and Hypothesis Tests"),
    ("p", "Of 861 cases, 64 (7.4%) were signals. The forecast probability ranks them better than concentration: PR-AUC 0.190 "
          "against 0.065 for the HHI, which falls below the base rate of 0.074, and 0.090 for the largest-supplier share "
          "({fig:covpr}b). The top 10% of cases by forecast probability contain 30% of signals, against 8% for the HHI, and the "
          "ordering holds at thresholds of 0.70 and 0.80 ({tab:hyp}). Discrimination is not calibration, however: the raw "
          "probabilities overstate risk about twofold (mean 0.171) and score worse than a constant base-rate forecast on the "
          "Brier score (0.0806 against 0.0688), and recalibration removes the overstatement without adding skill (largest Brier "
          "gain about 0.001)."),
    ("p", "Only H4 is supported ({tab:hyp}). Global LightGBM was 13.8% worse than the best local model for Kyrgyzstan (H1), "
          "with an interval that excludes the required gain but rests on two series. The MLP was worse than LightGBM not only "
          "overall but also in shock windows, so H2 fails on direction (H2). The H3 estimate of +4.5% exceeds the 3% threshold, "
          "but its interval contains zero (one-sided *p* = 0.163, Holm 0.490), and it falls to +0.4% after the Bolivian "
          "correction. H4 is supported on its confirmatory criterion with four exploratory qualifications: simple forecasts rank "
          "signals about as well (every interval includes zero, and ETS ranks slightly better on its 796 cases); the 64 "
          "positives form only 28 episodes in 12 series; within importer-type strata sourced from the UN Energy Statistics "
          "Database [@unsd_energy] the gain over the HHI is not significant (+0.096, CI −0.022 to +0.260, import-dominant; "
          "+0.049, CI −0.011 to +0.281, other); and the gain is not significant for the supply-side label (*p* = 0.113)."),
    ("table", {
        "id": "tab:hyp", "title": "Hypothesis Tests, Shortfall Detection and Robustness",
        "panels": [
            {"title": "A. Pre-specified tests (h = 3)", "widths": [1.0, 6.2, 5.6, 1.5, 2.7],
             "header": ["H", "Comparison and criterion", "Estimate (95% CI)", "p (Holm)", "Verdict"],
             "rows": [
                 ["H1", "Global vs. best local LightGBM, Kyrgyz MASE; gain ≥ 5%", "−13.8% (−26.0% to +1.5%)", "1.000", "Not supported"],
                 ["H2", "MLP vs. global LightGBM, MASE; better in shock windows", "Overall −12.0%; shock −12.1% (111 cases)", "1.000", "Not supported"],
                 ["H3", "Full vs. own-history LightGBM, pinball, nine series; gain ≥ 3%", "+4.5% (−3.0% to +12.4%)", "0.490", "Not supported"],
                 ["H4", "Forecast probability vs. HHI, PR-AUC", "0.190 vs. 0.065; difference +0.125 (+0.058 to +0.271)", "< 0.001", "Supported vs. HHI on PR-AUC only"],
             ]},
            {"title": "B. Detection, calibration and robustness", "widths": [5.4, 4.2, 3.0, 4.4],
             "header": ["Check", "Forecast-based", "Comparator", "Reading"],
             "rows": [
                 ["Q/B < 0.70 / < 0.80, PR-AUC", "0.148 / 0.234", "HHI 0.048 / 0.089", "Same ordering"],
                 ["Raw probability, Brier score", "0.0806", "Base rate 0.0688", "Worse than constant forecast"],
                 ["Recalibrated, Brier (rolling / fixed)", "0.0697 / 0.0688", "Base rate 0.0688", "No Brier skill"],
                 ["Best simple forecasts vs. LightGBM, PR-AUC difference", "+0.025 to +0.040; ETS −0.028", "All CIs include zero", "Not significantly better"],
                 ["Bolivian 2019–2021 masked, models rebuilt", "PR-AUC 0.272 vs. 0.072", "Main 0.190 vs. 0.065", "Verdicts unchanged; ETS best MASE at h = 1, 3, 6; H3 +0.4%"],
             ]},
        ],
        "note": "Effects are relative changes of the first model against the second (positive = better); one-sided p-values, "
                "Holm-adjusted over the four primary tests. Q/B = three-month mean of recorded imports over its seasonal "
                "baseline. Full tests: Supplementary Tables S9–S14.",
    }),
    ("p", "*Robustness.* The Bolivian distillate error (net weights about 1,000 times too small in 2019–2021) passed cleaning "
          "because a high unit value only flags a record. The uncorrected run stays primary, because the rules were fixed before "
          "scoring; a sensitivity analysis, specified and logged before it was run, that masked the 36 months and rebuilt all models left every Holm "
          "verdict unchanged but made ETS the most accurate point forecaster at one to six months (*h* = 3: ETS 0.979, local "
          "LightGBM 0.991, global LightGBM 0.995) and cut the H3 estimate to +0.4% (Supplementary Table S12). Volume labels "
          "fired in 13 of 33 event–series pairs with documented supply events, close to the 12.8 expected by chance; a second snapshot 23 days later revised 0.43% "
          "of months; and ablations moved MASE by only −3.1% to +1.1%, with the information sources showing their value in "
          "the pinball loss (Supplementary Table S11)."),

    # ------------------------------------------------------------------ V
    ("h1", "Discussion", "sec:discussion"),
    ("p", "Public customs data support useful but modest forecasts of monthly fuel imports. The better models stay near the "
          "seasonal-naive error, the point-accuracy ranking changes when one series is corrected, and what is robust is "
          "probabilistic: global LightGBM keeps the best pinball loss after the correction (0.244 against 0.289 for ETS), and "
          "the conformal step, not the learner, delivers coverage. The null results for H1–H3 come from a small, heterogeneous "
          "panel with little co-movement (median correlation of year-on-year gasoline changes 0.04) and few shock cases; they "
          "agree with evidence that pooling gains reverse under heterogeneity [@yolusever2026] and that boosting beats small "
          "networks on tabular data [@grinsztajn2022], but they do not show that pooling, neural networks or supplier "
          "information are useless."),
    ("p", "H4 says something about screening methods, not about machine learning: any volume forecast ranks near-term declines "
          "better than a slowly changing concentration index, in line with Kwon and Jeong [@kwon2026], but this extension to "
          "physical fuel volumes is not a replication, and the effect rests on 28 episodes. The study does not deliver an "
          "operational shortage warning. The probabilities rank cases but are not calibrated, so a stated probability is not a "
          "frequency; and the predicted event is a decline in recorded imports, whose link to physical shortage was weak in the "
          "event check."),
    ("p", "For Kyrgyzstan this matters directly. Domestic production supplied 2% to 5% of gasoline use in 2020–2023 but 23% "
          "in 2024, year-end stocks reached 4.5 months of use in 2022 [@nsc2026], and fuel oil sits in the distillates line, so "
          "a 25% import fall need not mean a shortage. The mid-2026 crisis [@kwan2026] cannot be evaluated, because June and "
          "July 2026 were absent from the customs data at the snapshot. At the October 2026 origin, Kyrgyz gasoline ranks second "
          "of 36 series (raw probability 0.62, recalibrated 0.31): a watch-list item on provisional data, not a shortage "
          "probability. Planners should therefore use the forecasts as a watch-list checked against stocks, domestic output and "
          "border information, and would gain most from faster monthly fuel statistics with fuel oil reported separately and "
          "monthly stock data."),
    ("p", "*Limitations.* The target is a recorded-import signal, not a supply shortfall; values are final-vintage; some "
          "look-ahead remains in the features; series were screened on the full window; importer types are annual and "
          "sensitive to stock changes; the confirmatory tests have low power (28 episodes, two Kyrgyz series, 104 shock cases); "
          "several planned models were not run and none was tuned; recalibration, strata and sensitivity analyses were added "
          "after the primary results; national validation exists only for Kyrgyzstan; and similar unit errors may remain in "
          "training series."),

    # ------------------------------------------------------------------ VI
    ("h1", "Conclusion", "sec:conclusion"),
    ("p", "Using release-dated public customs data for 22 landlocked economies, this study benchmarked nine models for monthly "
          "fuel imports and for an import-shortfall signal. H1–H3 were not supported; H4 was supported against the HHI on "
          "PR-AUC only, and the gain over simple forecasts was not significant. Conformal adjustment gave conservative intervals "
          "(80% coverage 0.84–0.89), raw signal probabilities overstated risk, and recalibration added no Brier skill. The "
          "contribution is one of application and evaluation, including evidence that one unit error can reorder a "
          "point-accuracy ranking. In practice the forecasts support a watch-list of unusual import declines, not a probability "
          "of shortage. Future work should use first-release data, independent evidence of physical shortages and a "
          "non-landlocked comparison group."),
    ("h1n", "Data and Code Availability"),
    ("p", "All data are public; the snapshot holds 878 stored Comtrade responses with retrieval dates and SHA-256 hashes. Code, "
          "configuration and the dated decision log are at [PLACEHOLDER: repository URL]. The Supplementary Material contains "
          "the country selection, feature dictionary, model settings, figures, and all additional, robustness and test tables.",
     "noindent"),
]
