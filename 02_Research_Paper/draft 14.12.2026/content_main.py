"""Content of the single-column paper (draft 14.12.2026). Source: draft 13.12.2026/main.tex (rules v1.1).

Markup inside text: *italic*, **bold**, [@key1,key2] = IEEE citation, {tab:x} / {fig:x} / {eq:x} / {sec:x} = cross-reference,
^{...} superscript, _{...} subscript. Numbers are copied from the source; do not edit them here without re-checking the
result files listed in the audit.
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
EQ_HHI = math(sub(mi("HHI", "normal"), mi("i") + C + mi("t")) + mo("=") + f"<munder>{mo('∑')}{mi('k')}</munder>"
              + f"<msubsup>{mi('s')}<mrow>{mi('k')}{C}{mi('i')}{C}{mi('t')}</mrow>{mn('2')}</msubsup>")
EQ_TARGET = math(sub(mi("z"), mi("i") + C + TAU + C + mi("h")) + mo("=") + mi("log", "normal") + mo("(") + mn("1") + mo("+")
                 + sub(mi("y"), mi("i") + C + TAU + mo("+") + mi("h")) + mo(")") + mo("−") + sub(mi("ℓ"), mi("i") + C + TAU))
EQ_PINBALL = math(sub(mi("L"), mi("q")) + mo("(") + mi("y") + C + sub(mi("f"), mi("q")) + mo(")") + mo("=")
                  + mi("max", "normal") + mo("{") + mi("q") + mo("(") + mi("y") + mo("−") + sub(mi("f"), mi("q")) + mo(")") + C
                  + mo("(") + mi("q") + mo("−") + mn("1") + mo(")") + mo("(") + mi("y") + mo("−") + sub(mi("f"), mi("q"))
                  + mo(")") + mo("}"))
EQ_SCORE = math(mi("s") + mo("=") + mi("max", "normal") + mo("{") + sub(mi("f"), mi("lo", "normal")) + mo("−") + mi("z") + C
                + mi("z") + mo("−") + sub(mi("f"), mi("hi", "normal")) + mo("}"))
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
KEYWORDS = ("petroleum imports, probabilistic forecasting, import-shortfall signal, landlocked economies, supplier concentration, "
            "conformal prediction, Kyrgyzstan")

BLOCKS = [
    # ------------------------------------------------------------------ I
    ("h1", "Introduction", "sec:intro"),
    ("p", "A landlocked country receives refined fuel across a neighbouring territory, often from one or two suppliers, so a "
          "refinery outage or an export restriction upstream can change what reaches the border within weeks. Kyrgyzstan is a "
          "clear case. It relies on imports of oil products [@iea2022], and its Fuel and Energy Balance puts net import "
          "dependency at 0.77 for gasoline and 0.86 for diesel in 2024 [@nsc2026]. Press reports describe Russia as the main "
          "supplier [@kunuz2026], historically covering about 95% of annual needs [@economistkg2026]. Russia banned gasoline "
          "and diesel exports from 21 September 2023 [@gta2023] and announced a six-month gasoline ban from March 2024 that "
          "exempted Eurasian Economic Union members, Kyrgyzstan among them [@enerdata2024]. In July 2026 Kyrgyzstan itself "
          "banned fuel exports to prevent shortages [@kunuz2026]. These reports describe the setting; they are not measurements."),
    ("p", "A planner in such a country needs two numbers: how much fuel will cross the border in the coming months, and how "
          "likely it is that the amount falls well below normal. Neither is readily available. Customs statistics describe the "
          "past and appear after a lag that differs by country; for 8 of the 22 countries in our panel the median lag is 200 "
          "days or more. Supplier-concentration indices such as the Herfindahl–Hirschman index (HHI) describe structural exposure "
          "but give no probability of a fall, and fuel-demand models answer a different question. What is needed is a "
          "calibrated probabilistic forecast of monthly recorded imports and, derived from it, the probability that imports over "
          "the next three months fall below a stated share of their seasonal baseline. We call this event an *import-shortfall "
          "signal*. Because it is defined on recorded volumes, it can also be triggered by falling demand, stock drawdowns, "
          "domestic refining or recording errors; it is not an observed physical shortage."),
    ("p", "We found no study that provides a calibrated, release-lag-aware probabilistic benchmark for monthly physical imports "
          "of refined products in landlocked economies, or that compares forecast-based with concentration-based screening "
          "outside the Korean case of Kwon and Jeong [@kwon2026]. The gap concerns application and evaluation, not method, and "
          "absence from our searches does not prove absence from the literature."),
    ("p", "The study therefore asks whether monthly imports of refined petroleum in landlocked economies, and the risk of an "
          "import-shortfall signal, can be forecast out of sample with calibrated uncertainty using only information public on "
          "each forecast date ({fig:framework}). Four research questions structure the evaluation; each hypothesis was fixed "
          "before any model was trained:"),
    ("list", [
        "**RQ1.** Does training one model across countries improve forecasts for Kyrgyzstan against local models? **H1:** global "
        "models reduce the Kyrgyz mean absolute scaled error (MASE) by at least 5% relative to the best local model at a "
        "three-month horizon.",
        "**RQ2.** Do global neural models outperform gradient boosting, in normal and in shock periods? **H2:** they do not "
        "outperform LightGBM overall, but do in documented shock windows.",
        "**RQ3.** Do supplier structure and documented shocks add predictive value beyond a series' own history? **H3:** adding "
        "them reduces pinball loss by at least 3% for series with high supplier concentration.",
        "**RQ4.** Can forecast-based screening warn of import shortfalls better than screening by supplier concentration? "
        "**H4:** the forecast-based shortfall probability achieves a higher area under the precision–recall curve (PR-AUC) than "
        "a ranking by the HHI; recall at a fixed 10% alert budget is a supplementary descriptive measure.",
    ]),
    ("p", "The study makes three contributions: (i) a reproducible route from raw customs records to a release-dated monthly "
          "physical target; (ii) a benchmark of nine models for point accuracy, interval coverage and probabilistic loss under "
          "publication lags; and (iii) an out-of-sample comparison of forecast-based and concentration-based screening that "
          "extends Kwon and Jeong [@kwon2026] to physical fuel volumes. A sensitivity analysis also shows how a single unit "
          "error can reorder a point-accuracy ranking."),
    ("fig", "fig_framework.png", 7.2, "Research framework, from data acquisition to hypothesis testing.", "fig:framework"),

    # ------------------------------------------------------------------ II
    ("h1", "Related Work", "sec:related"),
    ("h2", "Petroleum Import and Time-Series Forecasting"),
    ("p", "Petroleum forecasting concerns demand far more often than imports: gasoline demand in Australia [@li2022], diesel "
          "demand in India [@sharma2024] and annual oil demand in 30 countries [@zhu2023]. Studies of imports are mostly "
          "explanatory or value-based [@sizza2025,santi2023]. Closer to the present design, machine-learning regression "
          "outperformed tree-based and traditional methods in nowcasting world trade [@chinn2026], and a release-calendar-aware "
          "network nowcasts oil exports of Norway and Thailand [@intarasat2026]. The evidence concentrates on single countries, "
          "annual or value data, point forecasts and demand; none of the studies reviewed pools landlocked importers."),
    ("h2", "Probabilistic Forecasting and Global versus Local Models"),
    ("p", "Whether to train one model across many series or one per series is a long-standing question. A global model is not "
          "more restrictive than a local one in theory [@montero2021]; simulations suggest that global models cope with many "
          "short series and that gradient boosting can match recurrent networks at lower cost [@hewamalage2022]; and tree "
          "ensembles often beat deep networks on tabular data [@grinsztajn2022]. The benefit depends on how similar the series "
          "are: on short cross-country annual panels, pooling reduced error by 15% to 28%, but the gain reversed under strong "
          "heterogeneity [@yolusever2026]. A probabilistic forecast should be calibrated and sharp [@gneiting2007calib] and "
          "scored with strictly proper rules [@gneiting2007scoring]. Conformalized quantile regression adjusts quantiles without "
          "distributional assumptions [@romano2019], with extensions for time series, where exchangeability fails "
          "[@xu2023,zaffran2022]. Evaluation should respect time order and use scaled errors [@tashman2000,bergmeir2018,"
          "hyndman2006], and results can change when only data available at the time are used [@stark2002,agyekum2026]. None "
          "of this work concerns monthly refined-fuel imports."),
    ("h2", "Energy Security, Supplier Concentration and Early Warning"),
    ("p", "Energy security has many definitions and indicators [@ang2015]. Import-focused measures combine supplier shares, "
          "supplier risk and vulnerability, as in an oil vulnerability index [@gupta2008] and an early-warning system for oil "
          "security in China [@wang2018]. The HHI of supplier shares is their common core; it has been applied, for example, to "
          "oil and oil derivatives in landlocked Serbia [@veselinovic2021]. As a predictor, however, the HHI only describes the "
          "origin mix: it misses volume falls that leave shares unchanged and yields a ranking, not a probability. Research on "
          "landlocked countries centres on trade costs and transit [@wto2021,athukorala2023], energy-security work on Central "
          "Asia is mostly descriptive [@akhmetov2015], and geopolitical risk indices [@caldara2022] do not capture disruption "
          "that starts in suppliers' refineries or export policy."),
    ("p", "The closest early-warning study is by Kwon and Jeong [@kwon2026], who test out of sample whether import concentration "
          "or dynamic trade-flow indicators better anticipate supply disruptions in Korean product-level imports. Concentration "
          "rankings fell below the base rate for disruption onsets, while boosted rankings of trade-flow indicators captured "
          "about 31% of onsets with a median lead of nine months. That evidence comes from one maritime economy, covers all "
          "goods rather than fuel, and does not model publication lags. Probabilistic warnings that combine boosted forecasts "
          "with a classifier have also been built for renewable-energy shortfalls in Europe [@khan2025]."),
    ("h2", "Research Gap and Positioning of This Study"),
    ("p", "{tab:lit} compares the closest studies. Petroleum-import forecasting is single-country, annual or value-based and "
          "point-only, and the one out-of-sample concentration test concerns a maritime, non-fuel setting. This study differs "
          "on four dimensions: its target is monthly physical imports of refined products; its scope is a panel of landlocked "
          "importers; its output is a calibrated forecast distribution and a derived signal probability; and every forecast uses "
          "only data released by its origin. The methods themselves are existing ones."),
    ("table", {
        "id": "tab:lit", "title": "Comparison of the Most Relevant Studies",
        "widths": [3.0, 3.9, 3.4, 1.9, 2.1, 2.7],
        "header": ["Study", "Setting and target", "Method", "Probabilistic output", "Release lags", "Relevance"],
        "rows": [
            ["Zhu [@zhu2023]", "30 countries, annual oil demand", "Statistical models, SVR", "No", "No", "Pooled, but demand and annual"],
            ["Sharma et al. [@sharma2024]", "India, monthly diesel demand", "ARIMA-type, neural networks", "No", "No", "Monthly fuel demand, not imports"],
            ["Sizza et al. [@sizza2025]", "Tanzania, petroleum import demand", "Distributed-lag, error-correction", "No", "No", "Import determinants, explanatory"],
            ["Kwon and Jeong [@kwon2026]", "Korea, monthly product imports, disruption onset", "Gradient boosting vs. concentration", "Rankings, precision–recall", "Not modelled", "Nearest prior study for H4"],
            ["Intarasat et al. [@intarasat2026]", "Norway, Thailand, oil exports", "Deep network", "No", "Yes (preprint)", "Release-calendar masking"],
            ["Chinn et al. [@chinn2026]", "World trade, monthly", "Machine-learning nowcasting", "No", "Real-time (from abstract)", "Real-time ML for trade"],
            ["Yolusever [@yolusever2026]", "Cross-country annual panels", "Pooled and shrunk models", "No", "No", "Pooling gain reverses with heterogeneity"],
            ["Khan and Wyrwa [@khan2025]", "Europe, hourly renewable shortfall", "Boosting plus classifier", "Yes (alarm)", "No", "Probabilistic warning template"],
        ],
        "note": "SVR = support vector regression; ML = machine learning.",
    }),

    # ------------------------------------------------------------------ III
    ("h1", "Data and Methodology", "sec:method"),
    ("h2", "Data Sources and Dataset Construction"),
    ("p", "The study needs a monthly, physically measured target that can be replayed as it was known on each date. The target "
          "data are monthly partner-level imports of HS 271011, 271012, 271019 and 271020 from the UN Comtrade API "
          "[@comtrade2026] for 43 candidate landlocked economies, January 2015 to August 2026 (140 months), retrieved on 2 "
          "November 2026; a second snapshot, taken on 25 November, served only to measure revisions. Release dates come from "
          "Comtrade availability listings, which give the date on which each reporter-month was first published. Panel A of "
          "{tab:data} lists every source and its role; only Kyrgyzstan has independent validation of physical volumes. Panel B "
          "summarizes the resulting evaluation data."),
    ("table", {
        "id": "tab:data", "title": "Data Sources and Dataset Summary",
        "panels": [
            {"title": "A. Sources and their role", "widths": [5.6, 7.6, 3.8],
             "header": ["Source", "Role in the study", "Coverage"],
             "rows": [
                 ["UN Comtrade monthly partner records [@comtrade2026]", "Primary physical import data: targets and supplier shares", "All series, 2015-01 to 2026-08"],
                 ["NSC Fuel and Energy Balance [@nsc2026]", "Annual physical-volume validation; mean absolute difference 3.7% for gasoline over complete years since 2018", "Kyrgyzstan only, to 2024"],
                 ["NSC import tables and monthly express reports", "Import-value validation", "Kyrgyzstan only"],
                 ["Mirror statistics (Russian exports to the candidates, 2015–2021); annual World rows", "Record reconciliation", "Candidate economies"],
                 ["EIA Brent price [@eia_brent], BIS exchange rates, IMF consumer prices, geopolitical risk index [@caldara2022]", "Explanatory variables, lagged one or two months", "Monthly, to 2026-09"],
                 ["World Development Indicators [@worldbank_wdi]", "Descriptive only", "Annual, to 2025"],
                 ["UN Energy Statistics Database [@unsd_energy]", "Importer type for exploratory strata (net import share)", "Annual, 2015–2024"],
                 ["Hand-coded event calendar (37 sourced events)", "Shock features and an alternative label", "2015–2026"],
             ]},
            {"title": "B. Monthly recorded imports, January 2015 to August 2026 (thousand tonnes, observed months only)",
             "widths": [2.6, 2.4, 1.3, 1.9, 1.7, 1.6, 1.6, 1.8, 1.6],
             "header": ["Scope", "Product", "Series", "Series-months", "Observed", "Missing", "Mean", "Median", "SD"],
             "align": "lrrrrrrrr",
             "rows": [
                 ["Evaluation set", "Gasoline", "11", "1,540", "1,506", "2.2%", "41.62", "26.90", "40.12"],
                 ["Evaluation set", "Distillates", "11", "1,540", "1,515", "1.6%", "117.06", "73.07", "117.66"],
                 ["Kyrgyzstan", "Gasoline", "1", "140", "133", "5.0%", "43.48", "42.27", "17.34"],
                 ["Kyrgyzstan", "Distillates", "1", "140", "133", "5.0%", "60.74", "59.49", "25.38"],
             ]},
        ],
        "note": "NSC = National Statistical Committee of the Kyrgyz Republic; EIA = U.S. Energy Information Administration; "
                "BIS = Bank for International Settlements; IMF = International Monetary Fund. Distillates = middle distillates "
                "including blends (HS 271019 + 271020). Panel B statistics are pooled over series-months, so large importers "
                "dominate them; SD = standard deviation.",
    }),
    ("h2", "Data Processing and Validation"),
    ("p", "Fixed coverage rules decide which series enter the study: at least 120 observed months (85% of the 140-month "
          "window), no gap longer than six months, data to June 2025 or later, and a median of at least 100 tonnes a month. "
          "The 22 evaluation series (11 gasoline, 11 distillates) come from 13 economies, including Kyrgyzstan, the only Central "
          "Asian economy with enough data; adding training-only series gives 44 series from 22 economies (Supplementary Tables "
          "S1–S2). Gasoline is HS 271011 plus 271012. Distillates (271019 plus 271020) are labelled “middle distillates "
          "including blends” rather than diesel, because six-digit codes do not separate diesel, jet fuel and fuel oil; "
          "for Kyrgyzstan the line includes fuel oil."),
    ("p", "The cleaning rules ({fig:workflow}) were fixed before modelling. Mass is net weight, or a kilogram quantity with a "
          "plausible implied density; litres and value are never converted into mass, and totals are sums of partner rows. A "
          "Brent-deflated unit value below 0.5 times its centred 13-month median removes the mass (89 target series-months across "
          "all candidate series), whereas an implausibly high unit value only raises a flag. Absent months are never filled. "
          "Import value for Kyrgyz gasoline agrees with the national table within 5% in 2022–2024. An independent review of unit "
          "values after the main evaluation found a blind spot in these checks: Bolivian middle-distillate net weights for "
          "January 2019 to December 2021 are about 1,000 times too small ({sec:results}-E)."),
    ("h2", "Exploratory Data Analysis"),
    ("p", "Exploratory analysis indicates how much a pooled model can borrow across series. Seasonality is uneven: Kyrgyz "
          "gasoline is seasonal (Kruskal–Wallis *H* = 33.9, *p* < 0.001), whereas Kyrgyz distillates are not (*H* = 11.2, "
          "*p* = 0.42). Series are volatile and barely co-move: the robust standard deviation of the monthly log change is 0.39 "
          "for Kyrgyz gasoline against a panel median of 0.32, and the median pairwise correlation of year-on-year gasoline "
          "changes is 0.04. Structural breaks occur in every year of the window, and external indicators are only weakly related "
          "to import changes (median correlations at most 0.13 in absolute value). Little shared movement limits what pooling "
          "can borrow."),
    ("fig", "fig_workflow.png", 12.5, "Data processing and validation workflow, from raw Comtrade responses to the modelling dataset.", "fig:workflow"),
    ("h2", "Feature Engineering"),
    ("p", "All features are computed at each forecast origin from data visible at that origin. They fall into five groups: "
          "historical (18 monthly lags, the last visible value and the mean of the last three, same-month values one and two "
          "years back, data age and volatility); supplier (trailing 12-month HHI, largest-supplier share and Russia's share); "
          "economic (log Brent and its 3- and 12-month changes, 12-month changes of the exchange rate and consumer prices, and a "
          "lagged unit value); geopolitical and shock (global and Russian geopolitical risk, and counts of active or recent supply "
          "shocks and active demand shocks from each event's announcement date); and temporal (sine and cosine of the month, "
          "horizon and product indicators). Supplementary Table S3 gives the full dictionary. Supplier concentration enters as "
          "the trailing 12-month HHI,"),
    ("eq", EQ_HHI, "eq:hhi"),
    ("p", "where *s*_{k,i,t} is supplier *k*'s share of the mass imported by series *i* over the twelve months to *t*. Because "
          "the series differ in size by orders of magnitude, targets are measured relative to a series level, so that one model "
          "can serve all of them:", "noindent"),
    ("eq", EQ_TARGET, "eq:target"),
    ("p", "where *y* is mass in tonnes, *τ* the forecast origin, *h* the horizon in months and *ℓ*_{i,τ} the mean of the last "
          "twelve visible log masses.", "noindent"),
    ("p", "Some look-ahead remains, and we document it. The 12-month HHI window includes a month not yet released at the "
          "origin in 26 of the 861 shortfall cases (3.0%; 20 of them Kyrgyz), whereas the largest-supplier and Russian shares are "
          "single-month values of the last visible month. The fixed two-month consumer-price lag is shorter than the publication "
          "delay observed at the snapshot for 10 of 22 economies (Andorra has no monthly index). Nine of the 37 events lack an "
          "announcement date and enter the information set from their start date. The unit-value feature uses visible months "
          "only, but the low-unit-value cleaning rule uses a centred median; it removed 31 months in the modelled series, none in "
          "an evaluation series during the test block. Supplier shares and unit values are final-vintage."),
    ("h2", "Forecasting Models"),
    ("p", "The model set spans increasing complexity, so that any gain from a learned model can be measured against simple rules "
          "({tab:models}). Five models are local: three naive rules, exponential smoothing (ETS) and a seasonal ARIMA (SARIMA). "
          "Four are learned: LightGBM [@ke2017] with the quantile objective, trained either per series (local) or across the "
          "training pool (global), and two global networks, a residual multilayer perceptron (MLP) in the style of N-BEATS "
          "[@oreshkin2019] and a gated recurrent unit (GRU) network [@cho2014]. Hyperparameters are fixed defaults without "
          "tuning (Supplementary Table S4). The MLP was chosen over the GRU as the neural candidate for H2 on the 2021–2022 "
          "calibration origins, so the confirmatory H2 test compares the MLP with global LightGBM; the GRU is an additional "
          "benchmark only. Random forest, XGBoost, a temporal convolutional network, the full N-BEATS and the Temporal Fusion "
          "Transformer were not run, so conclusions about neural models concern these two networks only. LightGBM was run with "
          "a single seed, whereas the networks average five."),
    ("table", {
        "id": "tab:models", "title": "Forecasting Models",
        "widths": [3.0, 2.0, 6.6, 5.4],
        "header": ["Model", "Training scope", "Specification", "Source of quantiles; role"],
        "rows": [
            ["Naive", "Local", "Last visible value", "Past errors of the same rule; benchmark"],
            ["Seasonal naive", "Local", "Same calendar month one year earlier", "Past errors of the same rule; MASE scale"],
            ["12-month mean", "Local", "Mean of the last 12 visible months", "Past errors of the same rule; benchmark"],
            ["ETS", "Local", "Exponential smoothing, additive seasonality (period 12), no trend", "400 simulated paths; benchmark"],
            ["SARIMA", "Local", "(0,1,1)(0,1,1) with period 12 on log mass", "400 simulated paths; benchmark"],
            ["LightGBM, local", "Per series", "Quantile objective, one model per quantile", "Learned quantiles; H1 reference"],
            ["LightGBM, global", "44 series", "As above, with a country identifier", "Learned quantiles; H1–H4"],
            ["MLP, global", "44 series", "Residual MLP, 64 hidden units, country embedding, five seeds", "Pinball loss; H2 candidate"],
            ["GRU, global", "44 series", "GRU over the 18 own-history lags, otherwise as MLP", "Pinball loss; additional benchmark"],
        ],
        "note": "All models output the quantiles 0.025, 0.10, 0.50, 0.90 and 0.975 for horizons of 1, 3 and 6 months and for "
                "the three-month total. Learned models are refitted every three origins. Full settings: Supplementary Table S4.",
    }),
    ("h2", "Probabilistic Forecasting Framework"),
    ("p", "A planner needs a range rather than a single number, so every model outputs five quantiles. Learned models minimize "
          "the pinball loss for quantile level *q*,"),
    ("eq", EQ_PINBALL, "eq:pinball"),
    ("p", "where *y* is the outcome and *f*_{q} the forecast quantile. Learner quantiles are not calibrated by construction, so "
          "intervals are adjusted by conformalized quantile regression [@romano2019], separately for each model and task and "
          "pooled across series. At origin *τ* the conformity scores", "noindent"),
    ("eq", EQ_SCORE, "eq:score"),
    ("p", "are computed for forecasts from the previous 24 origins whose targets had been released (at least 30 scores), "
          "where *f*_{lo} and *f*_{hi} are the interval bounds and *z* the outcome on the scale of {eq:target}. The 80% and 95% "
          "intervals are shifted by the empirical conformal quantile of these scores, and the quantiles are then sorted to "
          "remove crossings. A rolling window replaces the exchangeability assumption, as in conformal methods for time series "
          "[@xu2023,zaffran2022].", "noindent"),
    ("h2", "Import-Shortfall Signal Definition"),
    ("p", "The outcome of interest is a short-run fall in recorded imports, built from import volumes only, not from stocks, "
          "retail availability, physical supply disruption or consumption. For series *i* and month *t*, let *Q*_{i,t} be the "
          "mean of recorded imports over months *t* − 2 to *t* and *B*_{i,t} a seasonal baseline, the mean of *Q* over the same "
          "three calendar months of the previous three years (missing years skipped). The signal is"),
    ("eq", EQ_SIGNAL, "eq:signal"),
    ("p", "The same rule fires when demand falls, stocks are drawn down, domestic refining replaces imports or a record is "
          "wrong. Thresholds of 0.70 and 0.80, a supply-side label that also requires a rising Brent-deflated unit value, and an "
          "event label based on documented supply-shortfall events serve as alternatives; the volume rule at 0.75 is primary. No "
          "classifier is trained on these rare and noisy labels. The shortfall probability is instead read from the forecast "
          "distribution of the three-month mean:", "noindent"),
    ("eq", EQ_PROB, "eq:prob"),
    ("p", "where ℱ_{τ} is the information released by origin *τ* and *B*_{i,τ+3} the baseline of months *τ* + 1 to *τ* + 3 "
          "computed from data visible at *τ*. The benchmark for H4 is the trailing 12-month HHI at the origin, with the "
          "largest-supplier share as a second benchmark. An exploratory Platt recalibration (rolling and fixed variants) was "
          "added after the raw probabilities proved to overstate risk; it is reported outside H1–H4, and H4 uses the raw "
          "probability.", "noindent"),
    ("h2", "Rolling-Origin Evaluation and Statistical Testing"),
    ("p", "Evaluation uses 43 monthly rolling origins from January 2023 to July 2026. The test block starts in January 2023, as "
          "fixed in the approved protocol, after the 2021–2022 origins that serve only the conformal step and the choice of "
          "neural candidate; it ends in July 2026 because August 2026 was the latest month released at the snapshot. Training "
          "windows expand from the first origin (December 2016), and learned models are refitted every three origins. Time order "
          "is never shuffled, because random splits would let future months train models that forecast the past. An observation "
          "is used at origin *M* only if its first-release date falls on or before the end of *M*; with publication lags, a "
          "one-month-ahead forecast therefore typically lies three to four months beyond the last visible observation. The design "
          "is pseudo-real-time with release-lag emulation on final-vintage values: revised values appear at their first-release "
          "date. Public Comtrade does not expose earlier vintages, so the first-release evaluation promised in the proposal was "
          "not possible [@stark2002]."),
    ("p", "Import volumes differ by orders of magnitude across series, so point accuracy is measured by the scale-free MASE "
          "[@hyndman2006]:"),
    ("eq", EQ_MASE, "eq:mase"),
    ("p", "where *f*_{c}(0.5) is the median forecast for case *c* and *d*_{i} the in-sample mean absolute seasonal difference "
          "of series *i*; a value of 1.0 equals the historical error of a seasonal-naive forecast. Probabilistic accuracy uses "
          "the pinball loss scaled like MASE and the coverage and width of 80% and 95% intervals. Shortfall probabilities are "
          "scored by PR-AUC [@saito2015], which suits rare events better than ROC curves, by the Brier score [@brier1950] against "
          "a constant base-rate forecast, and by recall at an alert budget of 10% of forecast cases. Models are compared on the "
          "cases every model produced: 778 at *h* = 1, 738 at *h* = 3, 678 at *h* = 6 and 732 for the three-month total. "
          "Pairwise comparisons use every case both models produced with an observed outcome, for example 867 at *h* = 3 for H2 "
          "and the ablations. The shortfall analysis needs all three months of the target window to be observed, which leaves "
          "861 cases.", "noindent"),
    ("p", "Four tests are primary and confirmatory, Holm-adjusted [@holm1979]: H1; the shock half of H2; H3; and H4 on the "
          "PR-AUC difference. H4 named both PR-AUC and recall when it was pre-specified; the formal test was implemented on the "
          "PR-AUC difference, so PR-AUC is the confirmatory criterion and recall is descriptive. This clarifies the "
          "operationalization and does not change the verdict. H1–H3 use the Diebold–Mariano test with the "
          "Harvey–Leybourne–Newbold (HLN) correction [@diebold1995,harvey1997] on per-origin mean loss differences. Intervals "
          "for H1, H3 and H4 are 95% moving-block bootstrap intervals over origins (blocks of six, 2,000 resamples), and the H4 "
          "*p*-value is the share of resamples with a difference at or below zero. Shock windows are documented supply-shortfall "
          "events plus two months; H3 uses the nine evaluation series whose largest supplier held at least 70% of imports before "
          "2023; H4 uses all 861 shortfall forecast cases. Everything else is exploratory and not Holm-adjusted: recall, strata "
          "by importer type, simple-forecast benchmarks, recalibration, ablations and sensitivity analyses."),
    ("p", "Three features qualify the confirmatory tests. The H1 reference, local LightGBM, was the best local model on the "
          "Kyrgyz test cases; this selection favours the reference and makes H1 conservative. Overlapping three-month windows "
          "make errors and labels serially dependent; the HLN correction and the block bootstrap address this only in part, and "
          "the 64 positives form only 28 episodes, so the effective sample for H4 is small. Finally, the H3 contrast also adds "
          "economic and unit-value features, so it bounds the joint supplier-and-shock contribution rather than isolating it."),

    # ------------------------------------------------------------------ IV
    ("h1", "Results", "sec:results"),
    ("p", "Five findings stand out. Point accuracy differs little among the better models; conformal adjustment, not the "
          "learners, delivers interval coverage; forecast-based screening ranks import-shortfall signals better than the HHI; "
          "the shortfall probabilities discriminate but are not calibrated; and none of H1–H3 is supported, while one data error "
          "is enough to reorder the point-accuracy ranking."),
    ("h2", "Dataset Characteristics"),
    ("p", "Kyrgyzstan sits near the panel centre for gasoline (mean 43.48 kt a month against 41.62 kt) and well below it for "
          "distillates (60.74 against 117.06 kt; {tab:data}, Panel B). Kyrgyz annual gasoline imports changed by −12% to +28% "
          "between adjacent full years, and distillates rose to 894.4 and 1,080.2 kt in 2024 and 2025, partly because fuel oil "
          "sits in the same HS line ({fig:kgz})."),
    ("h2", "Point Forecasting Performance"),
    ("p", "The better models differ little in point accuracy, and none beats the seasonal-naive scale by a wide margin "
          "({tab:mase}, {fig:mase}). Global LightGBM has the lowest MASE at one month, three months and for the three-month "
          "total, whereas ETS is best at six months. Apart from the naive forecast and SARIMA for the three-month total, every "
          "model scores between 0.929 and 1.154, and the two networks are worse than the 12-month mean at every horizon. This "
          "ranking should not be over-read: it does not survive the correction of one data error ({sec:results}-E). Kyrgyzstan "
          "is a small case, with 30 gasoline and 11 distillate cases at *h* = 3 (Supplementary Table S8). For gasoline, local "
          "LightGBM (MASE 0.786) and ETS (0.843) are best and global LightGBM is worse (1.041); for distillates, local LightGBM "
          "is best (0.904)."),
    ("fig", "fig01_kyrgyz_monthly_imports.png", 13.0,
     "Monthly recorded imports of gasoline and middle distillates in Kyrgyzstan, 2015–2026, in thousand tonnes (kt). Grey bands "
     "mark months that are missing or whose mass was rejected; absent months are gaps, not zeros. The distillates panel shows "
     "HS 271019; for Kyrgyzstan the blends line (271020) adds less than 0.5 kt a year.", "fig:kgz"),
    ("table", {
        "id": "tab:mase", "title": "Point Forecast Accuracy: MASE by Model and Horizon, Evaluation Set, Test Origins 2023–2026",
        "widths": [4.4, 2.6, 2.6, 2.6, 3.2], "align": "lcccc",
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
        "note": "Lower is better; 1.0 equals the historical seasonal-naive error. Cases common to all models: 778, 738, 678 and "
                "732. Bold: lowest per column. Scaled CRPS for every horizon: Supplementary Table S5.",
    }),
    ("fig", "fig4_mase.png", 13.5, "MASE by model and horizon in the evaluation set (dimensionless). The dashed line at 1.0 is "
                                   "the historical seasonal-naive error.", "fig:mase"),
    ("h2", "Probabilistic Forecast Evaluation"),
    ("p", "The learners produce intervals that are too narrow, and calibration comes from the conformal step ({tab:prob}, "
          "{fig:coverage}). Before adjustment, the 80% intervals of the learned models cover only 0.37 to 0.67 of outcomes. "
          "After the conformal step every model covers between 0.840 and 0.892 at the 80% level and between 0.966 and 0.992 at "
          "the 95% level, with a similar pattern at other horizons (Supplementary Table S6). The adjusted intervals are "
          "therefore conservative and err on the wide side; differences of a few points are within noise because cases overlap. "
          "Global LightGBM has the best pinball loss and the narrowest 80% interval. Shock windows are hard for every model, but "
          "global LightGBM degrades least among the better ones: its MASE at *h* = 3 rises by 0.090 from normal to shock windows, "
          "against 0.257 for ETS (Supplementary Table S7)."),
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
        "note": "Pinball loss and interval width are scaled like MASE (dimensionless). Cov. = empirical coverage; raw = learner "
                "or model intervals; conformal = after conformal adjustment. Nominal coverage 0.80 and 0.95.",
    }),
    ("fig", "fig5_coverage.png", 13.5, "Empirical coverage of the 80% interval at h = 3, before and after the conformal "
                                       "adjustment. The dashed line marks the nominal level of 0.80.", "fig:coverage"),
    ("h2", "Import-Shortfall Detection"),
    ("p", "Of the 861 forecast cases, 64 (7.4%) were import-shortfall signals under *Q*/*B* < 0.75. The forecast probability "
          "ranks them better than concentration does: its PR-AUC is 0.190, whereas the HHI ranks the signals below the base rate "
          "of 0.074 (PR-AUC 0.065) and the largest-supplier share reaches only 0.090 ({fig:pr}). Flagging the top 10% of cases "
          "catches 30% of signals with the forecast probability and 8% with the HHI. The same ordering holds at thresholds of "
          "0.70 and 0.80 ({tab:hyp}, Panel B) and for the event-calendar label, but not significantly for the supply-side label "
          "(Supplementary Table S9)."),
    ("p", "Discrimination and calibration are, however, separate properties. The raw probabilities overstate risk about "
          "twofold (mean 0.171 against a base rate of 0.074), and their Brier score (0.0806) is worse than that of a constant "
          "base-rate forecast (0.0688). The exploratory recalibration removes most of the overstatement, but the largest Brier "
          "gain over the base rate, at the 0.80 threshold, is about 0.001 (Supplementary Table S10). The forecast distribution "
          "therefore indicates which series are more likely to show a signal, not reliably how likely a signal is."),
    ("fig", "fig6_pr.png", 9.0, "Precision–recall curves for next-three-month import-shortfall signals (Q/B < 0.75; 861 cases, "
                                 "64 positives): forecast probability from global LightGBM and the HHI ranking. The dotted line "
                                 "is the base rate.", "fig:pr"),
    ("h2", "Hypothesis Testing and Robustness"),
    ("p", "Panel A of {tab:hyp} gives the four pre-specified tests (test statistics in Supplementary Table S13); Panel B "
          "collects the detection, calibration and robustness checks behind H4. Only H4 is supported."),
    ("table", {
        "id": "tab:hyp", "title": "Hypothesis Tests, Shortfall Detection and Robustness",
        "panels": [
            {"title": "A. Pre-specified hypothesis tests (h = 3)", "widths": [1.1, 6.0, 5.4, 1.6, 2.9],
             "header": ["H", "Comparison and criterion", "Estimate (95% CI)", "p (Holm)", "Verdict"],
             "rows": [
                 ["H1", "Global LightGBM vs. best local model (local LightGBM), Kyrgyz MASE; gain ≥ 5%", "−13.8% (−26.0% to +1.5%)", "1.000", "Not supported"],
                 ["H2", "MLP vs. global LightGBM, MASE; not better overall, better in shock windows", "Overall −12.0%; shock windows −12.1% (111 cases for this pair; 104 common to all models); intervals not reported", "1.000", "Not supported"],
                 ["H3", "Global vs. own-history LightGBM, pinball loss, nine high-concentration series; gain ≥ 3%", "+4.5% (−3.0% to +12.4%)", "0.490", "Not supported"],
                 ["H4", "Forecast probability vs. HHI, PR-AUC difference (confirmatory); recall at 10% budget (descriptive)", "PR-AUC 0.190 vs. 0.065, difference +0.125 (+0.058 to +0.271); base rate 0.074; recall 0.30 vs. 0.08", "< 0.001", "Supported, against HHI on PR-AUC only"],
             ]},
            {"title": "B. Shortfall detection, calibration and robustness", "widths": [5.2, 4.0, 3.2, 4.6],
             "header": ["Check", "Forecast-based", "Comparator", "Reading"],
             "rows": [
                 ["Q/B < 0.75 (64 positives), PR-AUC", "0.190", "HHI 0.065", "Higher PR-AUC; recall 0.30 vs. 0.08"],
                 ["Q/B < 0.70 (45 positives), PR-AUC", "0.148", "HHI 0.048", "Same ordering; recall 0.31 vs. 0.09"],
                 ["Q/B < 0.80 (95 positives), PR-AUC", "0.234", "HHI 0.089", "Same ordering; recall 0.25 vs. 0.06"],
                 ["Raw probability, Brier score", "0.0806", "Base rate 0.0688", "Worse than a constant forecast; mean p 0.171 vs. 0.074"],
                 ["Recalibrated, Brier (rolling / fixed)", "0.0697 / 0.0688", "Base rate 0.0688", "No Brier skill"],
                 ["(B) Bolivian distillates dropped", "PR-AUC 0.220 vs. 0.064", "Main 0.190 vs. 0.065", "Holm verdicts unchanged"],
                 ["(A) Bolivian 2019–2021 masked, models rebuilt", "PR-AUC 0.272 vs. 0.072 (78 positives)", "Main 0.190 vs. 0.065", "Holm verdicts unchanged; H3 +0.4%"],
             ]},
        ],
        "note": "Effects in Panel A are relative changes of the first model against the second, positive when the first is "
                "better; p-values are one-sided and Holm-adjusted over the four primary tests. Q/B = three-month mean of recorded "
                "imports over its seasonal baseline. Full sensitivity results: Supplementary Tables S9–S12.",
    }),
    ("p", "*H1.* Global LightGBM was 13.8% worse than the best local model for Kyrgyzstan. The interval excludes the required "
          "5% gain but contains zero, and it rests on two series."),
    ("p", "*H2.* The MLP was worse than global LightGBM overall, as H2 expects, but it was also 12.1% worse in shock windows. "
          "The shock half therefore fails on direction, not only on power."),
    ("p", "*H3.* H3 is not supported even though its point estimate, +4.5%, exceeds the 3% threshold. The hypothesis required a "
          "gain distinguishable from chance, and the 95% interval (−3.0% to +12.4%) contains both zero and the threshold, with a "
          "one-sided *p*-value of 0.163 before and 0.490 after Holm adjustment. The estimate also falls to +0.4% after the "
          "Bolivian correction. Extra information shows in the quantiles rather than in the median (Supplementary Table S11)."),
    ("p", "*H4.* Forecast-based screening outperformed concentration screening on the confirmatory PR-AUC criterion, but four "
          "exploratory qualifications narrow the result (Supplementary Table S14). First, against simple forecasts the PR-AUC of "
          "the LightGBM probability is higher by 0.025 to 0.040 than for the naive, seasonal naive, 12-month mean, SARIMA and "
          "persistence rules, but every interval includes zero, and ETS ranks signals slightly better on the 796 cases they "
          "share (0.226 against 0.198). Second, the positives cluster: 64 positives form 28 episodes in 12 of the 22 series. "
          "Third, within importer-type strata the advantage over the HHI is not significant. With importer types sourced from "
          "the UN Energy Statistics Database [@unsd_energy] (net imports of gasoline and gas/diesel oil at least 0.90 of supply "
          "over 2015–2024), 10 import-dominant series hold 12 positives in 7 episodes and 12 other series hold 52 positives in "
          "21 episodes. The difference is +0.096 (95% CI −0.022 to +0.260) in the import-dominant stratum and +0.049 (−0.011 to "
          "+0.281) in the other stratum. The HHI is above the stratum base rate in both (0.041 against 0.031; 0.160 against "
          "0.109), so its below-base-rate result in the pooled sample appears only when the two strata are combined. Fourth, "
          "the advantage is not significant for the supply-side label (34 positives, *p* = 0.113), and the event-calendar label "
          "is not independent validation, because the same calendar supplies the shock features."),
    ("p", "*Bolivian unit error.* The Bolivian distillate net weights are about 1,000 times too small for January 2019 to "
          "December 2021 (median monthly mass 128–201 t against 67–136 kt in other years; unit value about 420–620 thousand US "
          "dollars per tonne). The error passed cleaning because the density check applies only to the kilogram fallback and a "
          "high unit value only flags a record. The uncorrected run remains the main analysis, because the protocol and cleaning "
          "rules were fixed before the test block was scored and changing them after seeing results would be a data-dependent "
          "revision. The correction is therefore a sensitivity analysis, specified and logged before it was run, with two "
          "variants: (B) Bolivian distillates dropped from the evaluation without retraining, and (A) the 36 affected months "
          "masked as missing and all models rebuilt (Supplementary Table S12). Every Holm verdict is unchanged, and the H4 "
          "advantage keeps its sign and grows; under A the label set has 78 positives because masking changes the Bolivian "
          "baseline. Three results are sensitive. After masking, ETS has the lowest MASE at *h* = 1, 3 and 6 (at *h* = 3: ETS "
          "0.979, local LightGBM 0.991, global LightGBM 0.995), so the point-accuracy ranking is not robust. The H3 estimate "
          "falls from +4.5% to +0.4%, so the estimated supplier-and-shock gain depends on that one series. Under A, the "
          "exploratory gap between LightGBM and SARIMA becomes significant while the gap to the 12-month mean turns negative."),
    ("p", "*Labels, vintage and ablations.* Against the event calendar, the volume label fired in 13 of 33 event–series pairs "
          "with data (39%), close to the 12.8 expected by chance, so volume labels are a weak proxy for supply stress. The second "
          "snapshot, taken 23 days after the first, changed 24 of 5,536 common months (0.43%) in mass, none of them Kyrgyz; this "
          "is a lower bound on lifetime revision. Removing one information source at a time from global LightGBM changes MASE by "
          "only −3.1% to +1.1%. The sources show their value in the pinball loss: dropping external indicators or using own "
          "history only raises it by 3.6% to 3.7%, local instead of global training by 24.9%, and training on the 10 "
          "import-dominant series alone raises their pinball loss by 18.5% (Supplementary Table S11). These are single, "
          "untested runs."),

    # ------------------------------------------------------------------ V
    ("h1", "Discussion", "sec:discussion"),
    ("h2", "Interpretation of Main Findings"),
    ("p", "Public customs data support useful but modest forecasts of monthly fuel imports. Scaled errors for the better models "
          "stay near the seasonal-naive level, and the point-accuracy ranking is fragile. What survives the Bolivian correction "
          "is probabilistic and specific to one model: global LightGBM keeps the best pinball loss (0.244 against 0.289 for ETS "
          "after masking), whereas the other learned models fall level with or behind exponential smoothing. The conformal step, "
          "not the learner, brings every model's intervals to or above nominal coverage; the interval width may reflect "
          "conformity scores pooled over 44 series, which was not tested."),
    ("p", "The three null results have a common reading. They come from a small, heterogeneous panel with little co-movement "
          "and few shock cases, and they do not show that pooling, neural networks or supplier and shock information are "
          "useless. Theory and simulation favour global models by default [@montero2021,hewamalage2022]; the Kyrgyz result runs "
          "against that default and is consistent with evidence that pooling gains reverse under strong heterogeneity "
          "[@yolusever2026], although the mechanism is not tested here. A model that fits the average can lose to one that fits "
          "each series. That the two small networks lost to boosting is what the tabular-data literature leads one to expect "
          "[@grinsztajn2022], and it says nothing about the architectures that were not run. Fuel-demand studies report strong "
          "neural results [@sharma2024,li2022], but they forecast consumption, not recorded imports under publication lags."),
    ("p", "H4 is supported on its confirmatory criterion, but narrowly. The bar was low, because the HHI fell below the base "
          "rate in the pooled sample; the gain over simple forecasts was not significant; neither importer-type stratum shows a "
          "significant gain on its own; and the evidence rests on 28 episodes. Concentration describes slowly changing exposure, "
          "whereas a volume forecast picks up recent dynamics and seasonal position; this is an association, not a mechanism. "
          "The result agrees in direction with the only earlier out-of-sample test we found, in which concentration rankings "
          "fell below the base rate for disruption onsets in Korean imports [@kwon2026]. It extends that comparison to physical "
          "fuel volumes but is not a replication: setting, goods, labels and alert budgets differ, so the shares of onsets "
          "caught are not comparable."),
    ("p", "Two further facts explain why the study does not deliver an operational shortage-warning system. The probabilities "
          "discriminate but are not calibrated: raw values overstated risk about twofold, and recalibrated values showed no "
          "Brier skill, so a stated probability cannot be read as a frequency. And the predicted event is a decline in recorded "
          "imports, whose link to physical shortage was weak in the event check and cannot be established without data on "
          "stocks, domestic output and retail supply."),
    ("h2", "Implications for Kyrgyzstan and Other Landlocked Economies"),
    ("p", "For Kyrgyzstan, the results caution against reading the signal as a shortage. National balances show domestic "
          "production supplying 2% to 5% of gasoline use in 2020–2023 but 23% in 2024, and year-end gasoline stocks equal to "
          "4.5 months of use in 2022 and 2.0 in 2023 [@nsc2026]. A 25% fall in three-month imports could thus be absorbed by "
          "stocks or offset by domestic output, which may itself rely on imported crude (not analysed here). Fuel oil also sits "
          "in the distillates line (0.2 kt in 2021 and 176.3 kt in 2024 in the balance). The mid-2026 fuel crisis and export ban "
          "[@kunuz2026,kwan2026] cannot be evaluated, because June and July 2026 are absent from the customs data at the "
          "snapshot; the model neither caught nor missed it. At the October 2026 origin, outside the evaluated test block, "
          "Kyrgyz gasoline ranks second of the 36 modelled series with a forecast at that origin (raw probability 0.62, "
          "recalibrated 0.31). This is a watch-list item built on provisional months, not a probability of shortage."),
    ("p", "For monitoring, the evidence supports exponential smoothing or a 12-month mean for point forecasts and conformally "
          "adjusted quantile forecasts for intervals (sharpest for global LightGBM); raw learner intervals are too narrow "
          "without such an adjustment. Departures should feed a watch-list that is checked against stocks, domestic output and "
          "border or retail information before anyone acts, and the signal should not be presented as a forecast of shortage. "
          "A supplier-concentration index alone is a weak short-run monitor, since it ranked near-term declines poorly in the "
          "pooled panel, although this does not show that concentration is harmless. Better data would help most: faster and "
          "more detailed monthly fuel-import statistics, fuel oil reported separately from diesel, and monthly figures on fuel "
          "stocks and domestic production, which Kyrgyzstan publishes only annually or at year end."),
    ("p", "For other landlocked importers, “landlocked” is a sampling frame. The evaluation set also contains European, "
          "South American and Caucasus economies, and with no non-landlocked comparison group nothing here shows that "
          "landlockedness changes forecast difficulty. Long release lags and missing monthly data mean that the approach cannot "
          "yet be evaluated for most of Kyrgyzstan's neighbours."),
    ("h2", "Methodological and Practical Limitations"),
    ("p", "The target is an import-shortfall signal built from recorded volumes (*Q*/*B* < 0.75), not an observed supply "
          "shortfall, and volume labels matched documented supply events no better than chance. Values are final-vintage, so "
          "accuracy and signal results may differ on first-release data, and some look-ahead remains in the features "
          "({sec:method}-D). Series were screened on the full window, including the test block. The importer types behind the "
          "strata come from annual national balances; the threshold of 0.90 was fixed before download, but the measure is "
          "sensitive to stock changes, and reclassifying two series (Kyrgyzstan and Paraguay) changed which stratum appeared "
          "significant. The confirmatory tests have low power: the 64 positives form 28 episodes in 12 series, the Kyrgyz "
          "comparisons rest on two series, and the 104 shock cases common to all models at *h* = 3 are few. Several models in "
          "the original protocol were not run, LightGBM used a single seed, and hyperparameters were not tuned. Recalibration, "
          "simple-forecast benchmarks, strata and sensitivity analyses were added after the primary results were seen, and "
          "several protocol robustness checks were not run (leave-one-country-out beyond Kyrgyzstan, exclusion of the COVID-19 "
          "period, error analysis by country and season). Validation against national data exists for one country only; the "
          "partner country is the origin of the fuel, not its transit route; and similar unit-scale breaks may remain in "
          "unedited training series."),
    ("h2", "Future Research Directions"),
    ("p", "Evaluation on true first-release data, a rerun of LightGBM with several seeds and series re-screened on pre-2023 "
          "data would address the main weaknesses. The signal should also be checked against independent evidence of physical "
          "shortages, such as stock, retail or border-crossing records, and compared with non-landlocked importers."),

    # ------------------------------------------------------------------ VI
    ("h1", "Conclusion", "sec:conclusion"),
    ("p", "This study asked whether monthly recorded imports of refined fuel in landlocked economies, and the risk of an "
          "import-shortfall signal, can be forecast out of sample from public customs data under realistic publication lags. "
          "Nine models were evaluated on 22 series from 13 economies over 43 monthly origins, in a pseudo-real-time design with "
          "final-vintage values."),
    ("p", "Training across countries did not improve Kyrgyz forecasts (H1), the neural candidate did not outperform global "
          "LightGBM overall or in shock windows (H2), and supplier and shock information did not clear the 3% pinball threshold "
          "(H3). Forecast-based screening discriminated signals better than the HHI, so H4 is supported on its confirmatory "
          "criterion; the gain was not significant against simple forecasts or within either importer-type stratum, and the "
          "probabilities discriminate but are not calibrated. Conformal adjustment brings 80% coverage at three months to "
          "between 0.84 and 0.89, at the price of conservative intervals. Correcting a Bolivian unit error changed no verdict "
          "but changed the ranking of point accuracy."),
    ("p", "The contribution is one of application and evaluation: a release-dated physical target, a lag-aware benchmark and an "
          "out-of-sample comparison of screening methods for fuel imports, together with evidence that one unit error can "
          "reorder a point-accuracy ranking. In practice, the forecast distribution supports a watch-list of unusual import "
          "declines, stated with the age of the data, rather than a probability of shortage. Future work should use "
          "first-release data, independent evidence of physical shortages and a non-landlocked comparison group."),
    ("h1n", "Data and Code Availability"),
    ("p", "All data are public. The UN Comtrade API needs a free registered key, although a keyless preview endpoint exists; "
          "the snapshot used here holds 878 stored responses, kept unmodified with retrieval dates and SHA-256 hashes. "
          "Energy-price, geopolitical-risk, exchange-rate and price series and the national fuel and energy balance are "
          "available from the sources in {tab:data}. Raw responses are redistributed only as the providers' terms permit. The "
          "pipeline, configuration, rules fixed before evaluation with a dated decision log, and evaluation code are in the "
          "project repository at [PLACEHOLDER: repository URL]. Supplementary material (dataset and country selection, feature "
          "dictionary, model specifications, additional results, robustness and statistical test tables) accompanies this "
          "paper.", "noindent"),
]
