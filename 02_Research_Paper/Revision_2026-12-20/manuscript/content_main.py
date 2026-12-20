"""Text of the revised paper (reviewer comments C1-C46, rules v1.1, exploratory runs of 2026-12-19 and 2026-12-20). Rendered by build.py (DOCX/PDF) and build_tex.py (LaTeX).

Markup: *italic*, **bold**, [@key1,key2] = IEEE citation, {tab:x} / {fig:x} / {eq:x} / {sec:x} = cross-reference, <<key>> = supplementary table number
(resolved from content_supp.py), ^{...} superscript, _{...} subscript. Table cells come from the result files through results.py; numbers in the prose are
checked by check_numbers.py.
"""
import re

import pandas as pd

from content_supp import NUMBERS
from results import MODELS, ROB, SENS, T, bold_min, csv, f2, f3, pct, pval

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
IT = mi("i") + C + TAU
LEVEL = sub(mi("ℓ"), IT)
FQ = sub(mi("f"), mi("q"))
EQ_TARGET = math(sub(mi("z"), IT + C + mi("h")) + mo("=") + mi("log", "normal") + mo("(") + mn("1") + mo("+") + sub(mi("y"), mi("i") + C + TAU + mo("+") + mi("h"))
                 + mo(")") + mo("−") + LEVEL)
EQ_BACK = math(FQ + mo("=") + mi("exp", "normal") + mo("(") + sub(mi("z"), mi("q")) + mo("+") + LEVEL + mo(")") + mo("−") + mn("1"))
EQ_PINBALL = math(sub(mi("L"), mi("q")) + mo("(") + mi("y") + C + FQ + mo(")") + mo("=") + mi("max", "normal") + mo("{") + mi("q") + mo("(") + mi("y") + mo("−") + FQ
                  + mo(")") + C + mo("(") + mi("q") + mo("−") + mn("1") + mo(")") + mo("(") + mi("y") + mo("−") + FQ + mo(")") + mo("}"))
EQ_MEANPIN = math(mi("PL", "normal") + mo("=") + "<mfrac>" + mn("1") + mn("5") + "</mfrac><munder>" + mo("∑") + mi("q") + "</munder><mfrac><mrow>"
                  + sub(mi("L"), mi("q")) + mo("(") + mi("y") + C + FQ + mo(")") + "</mrow>" + sub(mi("d"), IT) + "</mfrac>")
EQ_SCORE = math(mi("s") + mo("=") + mi("max", "normal") + mo("{") + sub(mi("z"), mi("lo", "normal")) + mo("−") + mi("z") + C + mi("z") + mo("−")
                + sub(mi("z"), mi("hi", "normal")) + mo("}"))
EQ_SIGNAL = math(sub(mi("S"), mi("i") + C + mi("t")) + mo("=") + mi("1", "bold") + mo("[") + sub(mi("Q"), mi("i") + C + mi("t")) + mo("/") + sub(mi("B"), mi("i") + C + mi("t"))
                 + mo("&lt;") + mn("0.75") + mo("]"))
EQ_PROB = math(sub(mi("p"), IT) + mo("=") + sub(mi("F"), IT) + mo("(") + mi("log", "normal") + mo("(") + mn("1") + mo("+") + mn("0.75")
               + "<msubsup>" + mi("B") + f"<mrow>{IT}</mrow>" + mo("*") + "</msubsup>" + mo(")") + mo("−") + LEVEL + mo(")"))
EQ_MASE = math(mi("MASE", "normal") + mo("=") + "<mfrac>" + mn("1") + mi("n") + "</mfrac><munderover>" + mo("∑") + f"<mrow>{mi('c')}{mo('=')}{mn('1')}</mrow>" + mi("n")
               + "</munderover><mfrac><mrow>" + mo("|") + sub(mi("y"), mi("c")) + mo("−") + sub(mi("f"), mi("c")) + mo("(") + mn("0.5") + mo(")") + mo("|")
               + "</mrow>" + sub(mi("d"), mi("c")) + "</mfrac>")

TITLE = ("Probabilistic Forecasting of Petroleum Import-Shortfall Signals in Landlocked Economies: "
         "A Panel Benchmark with a Kyrgyzstan Case Study")
AFF = "Department of Applied Mathematics and Informatics, Faculty of Engineering and Informatics, Ala-Too International University, Bishkek, Kyrgyzstan"
AUTHORS = [
    ("Iman Mashrapov", AFF, "Corresponding author. E-mail: [PLACEHOLDER: e-mail]"),
    ("[PLACEHOLDER: Supervisor name, title]", AFF, "Thesis supervisor. E-mail: [PLACEHOLDER: e-mail]"),
]
KEYWORDS = ("petroleum imports, probabilistic forecasting, import-shortfall signal, landlocked economies, supplier concentration, "
            "conformal prediction, Kyrgyzstan")

ABSTRACT = (
    "Landlocked economies import refined fuel over few routes and from few suppliers, while customs statistics arrive months late. We ask whether monthly "
    "recorded imports, and the probability of an import-shortfall signal, can be forecast from public data. The signal is a three-month mean of recorded imports "
    "below 75% of its seasonal baseline; it is not an observed physical shortage. Using UN Comtrade records for 44 series from 22 landlocked economies, we "
    "compare nine statistical, gradient-boosting and neural models on 22 series over 43 monthly origins (2023–2026), using at each origin only records already released, in their "
    "final-vintage values. The better models are practically tied in point accuracy. Training across countries did not improve accuracy for Kyrgyzstan, neural networks with default "
    "settings did not beat gradient boosting, and supplier and shock information gave no significant gain. The forecast probability ranked signals better than the Herfindahl–Hirschman "
    "index of supplier concentration (PR-AUC 0.190 against 0.065; base rate 0.074), but not better than simple volume forecasts. This result holds after two series with errors at the "
    "source are corrected, but not when the three problem series are left out. The probabilities have no Brier skill. The signal fired in 13 of 33 documented supply events, about as often as "
    "expected by chance (12.5). In the Kyrgyz fuel crisis of mid-2026 it fired for gasoline, but the forecasts had not warned of it. The method supports a watch-list of unusual import "
    "declines, not a shortage warning.")

# ------------------------------------------------------------------ table cells from the result files
ORDER = list(MODELS)
_acc = csv(T / "accuracy.csv").pivot(index="model", columns="task", values="MASE").reindex(ORDER)
_cells = {t: bold_min(_acc[t]) for t in ("m1", "m3", "m6", "sum3")}
MASE_ROWS = [[MODELS[m], *[_cells[t][i] for t in ("m1", "m3", "m6", "sum3")]] for i, m in enumerate(ORDER)]

_k = csv(ROB / "kyrgyz_accuracy.csv")
_k = _k[_k.task == "m3"].set_index(["product_group", "model"]).sort_index()
KGZ_ROWS = []
for _m in [m for m in ORDER if m != "ets"] + ["ets"]:
    _row = [MODELS[_m] + (" (own cases)" if _m == "ets" else "")]
    for _p in ("gasoline", "middle_incl_blends"):
        _best = _k.loc[_p].drop("ets").MASE.min()
        _r = _k.loc[(_p, _m)]
        _row += [f"**{f3(_r.MASE)}**" if _m != "ets" and _r.MASE == _best else f3(_r.MASE), f2(_r.cover80), str(int(_r.n))]
    KGZ_ROWS.append(_row)

_pin = csv(ROB / "pinball_by_level.csv")
_pin = _pin[_pin.quantiles == "conformal"]
_all, _two = (_pin[_pin.subset == s].set_index("model").reindex(ORDER) for s in ("all", "without AZE gasoline and BOL distillates"))
_cov = csv(T / "coverage_by_horizon.csv")
_cov = _cov[_cov.task == "m3"].set_index("model").reindex(ORDER)
_cols = [bold_min(_all.pinball_mean), bold_min(_two.pinball_mean), bold_min(_all.pinball_median), [f3(v) for v in _cov.cover80_raw], [f3(v) for v in _cov.cover80],
         [f3(v) for v in _cov.cover95], [f2(v) for v in _all.width80_median]]
PROB_ROWS = [[MODELS[m], *[c[i] for c in _cols]] for i, m in enumerate(ORDER)]

_av = csv(ROB / "available_cases.csv").set_index(["basis", "task", "model"])
CASE_ROWS = []
for _m in ORDER:
    _c, _o, _f = (_av.loc[(b, "m3", _m)] for b in ("common", "own", "filled"))
    CASE_ROWS.append([MODELS[_m], f"{f3(_c.MASE)} ({int(_c['rank'])})", f"{f3(_o.MASE)} ({int(_o['rank'])})", str(int(_o.cases)), f"{f3(_f.MASE)} ({int(_f['rank'])})"])

_s = csv(ROB / "sensitivity_comparison.csv").set_index("run")
RUNS = [("v1.1 (primary)", "Primary: data as published"), ("aze_drop_eval", "Excluded: Azerbaijani gasoline"), ("problem_drop_eval", "Excluded: Azerbaijani gasoline, both Bolivian series"),
        ("bol_excl_2019_21", "Masked: Bolivian diesel/fuel oil, 2019–2021"), ("uv_symmetric", "Masked: every high unit value, all 44 series"), ("bol_corrected", "Corrected: both Bolivian series (a)"),
        ("data_corrected", "Corrected: both Bolivian series; 18 Azerbaijani months masked")]
RUN_ROWS = []
for _n, _label in RUNS:
    _r = _s.loc[_n]
    _mase = {m: _r[f"mase_{m}"] for m in ORDER if not pd.isna(_r[f"mase_{m}"])}
    _b = min(_mase, key=_mase.get)
    RUN_ROWS.append([_label, pct(_r.h3), f"{int(_r.h4_positives)} / {int(_r.h4_cases)}", f"{f3(_r.pr_auc_model)} / {f3(_r.pr_auc_hhi)}",
                     f"{_r.h4_lo:+.3f} to {_r.h4_hi:+.3f}".replace("-", "−"), pval(_r.h4_holm), f"{MODELS[_b]} ({f3(_mase[_b])})"])

# mean / median pinball loss at h = 3 when the problem records are excluded, masked or corrected
APPROACH = [("v1.1 (primary)", "Primary"), ("problem_drop_eval", "Excluded"), ("uv_symmetric", "Masked"), ("data_corrected", "Corrected")]
_pr = {k: csv((ROB if k.startswith("v1") else SENS / k / "robustness") / "pinball_by_level.csv").query("subset == 'all' and quantiles == 'conformal'").set_index("model") for k, _ in APPROACH}
_lo = {k: _pr[k].pinball_mean.idxmin() for k, _ in APPROACH}
PINRUN_ROWS = [[MODELS[m], *[f"**{f3(_pr[k].pinball_mean[m])}** / {f3(_pr[k].pinball_median[m])}" if m == _lo[k] else f"{f3(_pr[k].pinball_mean[m])} / {f3(_pr[k].pinball_median[m])}" for k, _ in APPROACH]] for m in ORDER]

BLOCKS = [
    # ------------------------------------------------------------------ I
    ("h1", "Introduction", "sec:intro"),
    ("p", "A landlocked country receives refined fuel across a neighbouring territory, often from one or two suppliers, so a refinery outage or an export "
          "restriction upstream can change what reaches the border within weeks. Kyrgyzstan is an example. It depends on imported oil products [@iea2022]: net "
          "imports covered 0.77 of gasoline use and 0.86 of diesel use in 2024 [@nsc2026]. Our own calculation from UN Comtrade partner records [@comtrade2026] "
          "shows that Russia supplied a median of 93% of monthly Kyrgyz gasoline imports and 85% of imports of other oils, including diesel and fuel oil, in "
          "2018–2026; the second share fell to 65% in 2025 (<<kgz_val>>)."),
    ("p", "Russia banned gasoline exports in September–November 2023 [@gta2023], from March 2024 [@enerdata2024] and again from August 2025 [@meduza2025]. Deliveries "
          "to members of the Eurasian Economic Union, including Kyrgyzstan, were formally exempt from these bans. Even so, the Kyrgyz "
          "antimonopoly service warned of price rises in October 2025 because imports from Russia had fallen [@spglobal2025], and fuel ran short in mid-2026 "
          "[@kwan2026], when Kyrgyzstan itself banned fuel exports [@kunuz2026]. {fig:kgz} places these events next to recorded imports. The news reports describe the "
          "setting and enter the event calendar; they are not measurements."),
    ("p", "A planner needs to know how much fuel will cross the border in the coming months and how likely it is that the amount falls well below normal. Customs "
          "statistics answer late. Across the 22 economies in our panel the median publication lag since 2021 is 85.5 days, and in eight of them it is at least 200 "
          "days. Kyrgyzstan is a relatively fast reporter, with a median lag of 67.5 days (<<lags>>), but even there a forecast one month ahead typically reaches "
          "three to four months beyond the last published month. Supplier-concentration measures such as the Herfindahl–Hirschman index (HHI) describe exposure but "
          "give no probability of a fall."),
    ("p", "We therefore forecast monthly recorded imports probabilistically and derive the probability that mean imports over the next three months fall below 75% of "
          "their seasonal baseline. We call this event an *import-shortfall signal*. Because it is defined on recorded volumes, it can also be triggered by falling "
          "demand, use of stocks, domestic refining or recording errors. It is not an observed physical shortage."),
    ("p", "We found no study that provides a release-lag-aware probabilistic benchmark for monthly physical imports of refined products in landlocked economies, or that "
          "compares forecast-based with concentration-based screening outside the Korean case of Kwon and Jeong [@kwon2026]. The gap concerns application and "
          "evaluation, not method, and absence from our searches does not prove absence. We test four hypotheses, each linked to one research question:"),
    ("list", [
        "**H1 (pooling):** a model trained across countries reduces the Kyrgyz mean absolute scaled error (MASE) by at least 5% relative to the best local model at "
        "a three-month horizon.",
        "**H2 (neural models):** global neural networks do not outperform LightGBM overall, but do so in documented shock windows.",
        "**H3 (information):** supplier structure and documented shocks reduce the pinball loss by at least 3% for series with high supplier concentration.",
        "**H4 (screening):** the forecast-based shortfall probability achieves a higher area under the precision–recall curve (PR-AUC) than a ranking by the HHI.",
    ]),
    ("p", "The hypotheses and the 5% and 3% thresholds were written in the research proposal, which entered the project repository on 23 November 2026 (commit 6302713), "
          "two days before the code and results of this benchmark (commits 4542086 and c560ead). H1 uses only the Kyrgyz series because the first research question "
          "is about Kyrgyzstan. Its power is low, so we add an exploratory comparison over the whole panel. {sec:method}-E states what was known beforehand and where "
          "the study departs from the plan."),
    ("p", "The contributions are a reproducible route from raw customs records to a release-dated monthly physical target, a benchmark of nine models under publication "
          "lags, an out-of-sample comparison of forecast-based and concentration-based screening, and a check of the resulting signal against documented supply events."),

    # ------------------------------------------------------------------ II
    ("h1", "Related Work", "sec:related"),
    ("p", "Petroleum forecasting mostly concerns demand rather than imports: gasoline in Australia [@li2022], diesel in India [@sharma2024] and oil demand in 30 countries "
          "[@zhu2023]. Import studies are mostly explanatory or value-based [@sizza2026,santi2023]. Machine learning has been used to nowcast world trade [@chinn2026] "
          "and, in a preprint that uses a release calendar, oil exports [@intarasat2026]. This evidence concerns single countries, annual or value data and point "
          "forecasts; none of the studies reviewed pools landlocked importers."),
    ("p", "Global models trained across series are in theory not more restrictive than local ones [@montero2021] and cope with many short series [@hewamalage2022], and tree "
          "ensembles often beat deep networks on tabular data [@grinsztajn2022], but pooling gains can reverse when series are very different [@yolusever2026]. "
          "Probabilistic forecasts should be calibrated and sharp [@gneiting2007calib] and scored with proper rules [@gneiting2007scoring]. Conformalized quantile "
          "regression [@romano2019] and its time-series extensions [@xu2023,zaffran2022] adjust intervals without distributional assumptions. Results can also change "
          "when only the data available at the time are used [@stark2002]."),
    ("p", "Energy-security indicators combine supplier shares, supplier risk and vulnerability [@ang2015,gupta2008,wang2018], and the HHI is a common measure of supply "
          "concentration [@veselinovic2020]. As a predictor, the HHI misses volume falls that leave shares unchanged, and it yields a ranking, not a probability. In the "
          "closest test, Kwon and Jeong [@kwon2026] found concentration rankings below the base rate for disruption onsets in Korean imports, while boosted trade-flow "
          "indicators captured about 31% of onsets. Their study covers one maritime economy and all goods, and does not model publication lags. Ours differs in "
          "target (monthly physical imports of refined products), scope (a panel of landlocked importers), output (a forecast distribution and a derived signal "
          "probability) and timing (only records released by each origin). <<literature>> compares the studies."),

    # ------------------------------------------------------------------ III
    ("h1", "Data and Methodology", "sec:method"),
    ("h2", "Data, Selection and Validation"),
    ("p", "*Target data.* We use monthly partner-level imports of HS lines 271011, 271012, 271019 and 271020 from the UN Comtrade API [@comtrade2026], January 2015 to "
          "August 2026 (140 months), retrieved on 2 November 2026; release dates come from Comtrade's availability listings ({tab:data}). Gasoline is 271011 plus 271012. "
          "The second product, 271019 plus 271020, covers other oils: mainly diesel, but also jet fuel, fuel oil and lubricants, which six-digit codes do not separate. We "
          "call it *diesel/fuel oil* for short. The mixture matters: in Kyrgyzstan fuel oil explains about 55% of the rise between 2023 and 2024, so a change in this "
          "series, or a signal on it, cannot be read as a change in diesel supply."),
    ("p", "*Countries and series.* The candidate list has 43 economies: the UN list of landlocked developing countries [@ohrlls] plus the landlocked states of Europe. For 21 "
          "of them no usable monthly series exists (<<excluded>> gives the reasons). An evaluation series needs at least 120 observed months, 85% coverage, no gap longer "
          "than six months, data to June 2025 or later, 84 months of supplier data, a median of at least 100 tonnes a month, exports below half of imports and no sign of "
          "fuel filed under another line. This gives 22 series (11 per product) from 13 economies, Kyrgyzstan among them (<<roles>>). Training-only series bring the panel "
          "to 44 series from 22 economies. These rules use the full window, including the evaluation years, which is a form of look-ahead. Applying the same rules, scaled "
          "to 2015–2022, to records released by the end of 2022 selects 23 series and keeps 19 of our 22."),
    ("p", "*Cleaning.* Mass is net weight or a kilogram quantity with plausible density. Litres and values are never converted into mass, totals are sums of partner rows, and "
          "absent months are never filled. Two unit-value rules apply: an absolute band (USD 150–4,000 per tonne for gasoline, 150–6,000 for diesel/fuel oil) and a "
          "band relative to the centred 13-month median of the Brent-deflated unit value (0.5 to 2.0 times). The rule is asymmetric: a value that is too low removes the "
          "mass (33 series-months in the 44 series, 18 in the evaluation series), while a value that is too high only flags it (68 months with a mass in the evaluation series)."),
    ("p", "*Errors at the source.* The asymmetric rule let two errors through, which we found after the main run. In the Bolivian records the field “net weight” does not hold the reported mass: in 2019–2021 it holds cubic metres or zero, "
          "and from 2022 an estimate that Comtrade derives from the value. The mass that Bolivia reported is in a neighbouring field of the same records, so these two series can be corrected (<<fields>>). Azerbaijani gasoline has 14 months in "
          "2015–2018 whose mass is implausibly low for the value (in January 2016, 0.27 tonnes for USD 807,303). No other quantity is reported for them, so they can only be masked. The primary results keep the data as published, and "
          "{sec:results}-E compares excluding, masking and correcting the affected records."),
    ("p", "*Validation.* Annual Kyrgyz gasoline mass agrees with the national energy balance [@nsc2026] within 3.7% on average in complete years since 2018. For "
          "diesel/fuel oil the ratio of Comtrade mass to the balance (diesel plus fuel oil) is 0.98–1.39 in complete years, a mean absolute difference of about 17%. A "
          "ratio above one is expected, because the line also holds jet fuel and lubricants (<<kgz_val>>)."),
    ("p", "*Event calendar.* The calendar holds 37 events from January 2015 to November 2026. An event is included if at least one public source describes it and dates its start at least to the month, and if it could change the refined-fuel imports "
          "of a panel economy or was reported as a shock to them. Events are coded from sources only, never from the import data. Each gets one role. A *supply shortfall* (24 events) is an interruption or restriction that can lower what reaches the country: an export ban, a blocked route, an exhausted quota, a lack of foreign "
          "exchange. A *demand shock* (one event, COVID-19) lowers consumption. An *import surge* (two) follows a loss of domestic refining. Policy measures and market events without a clear effect on imports, such as price regulation, are *context* (ten) and explain no signal."),
    ("p", "An event is linked to the economies that the source names or, for Russian export bans, to every economy that bought at least 25% of the product from Russia in the preceding 12 months and was not exempt. It is linked to gasoline, to diesel/fuel oil or to both, "
          "as the source says. Each event has a start date and, where known, the date it became public. Models may use an event only from its public date; for nine events this date is unknown and the start date is used. The check of the signal in {sec:results}-D uses the start "
          "dates. The calendar was compiled by the first author without a second coder. Definitions, dates and all 91 source links are in <<event_rules>>, <<events>> and <<event_sources>>."),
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
                 ["Event calendar (37 sourced events)", "Shock features; check of the signal", "2015–2026"],
             ]},
            {"title": "B. Monthly recorded imports, kt a month (observed months only)",
             "widths": [2.8, 3.0, 1.4, 2.0, 1.8, 1.6, 1.6, 1.8, 1.4], "align": "llrrrrrrr",
             "header": ["Scope", "Product", "Series", "Series-months", "Observed", "Missing", "Mean", "Median", "SD"],
             "rows": [
                 ["Evaluation set", "Gasoline", "11", "1,540", "1,506", "2.2%", "41.62", "26.90", "40.12"],
                 ["Evaluation set", "Diesel/fuel oil", "11", "1,540", "1,515", "1.6%", "117.06", "73.07", "117.66"],
                 ["Kyrgyzstan", "Gasoline", "1", "140", "133", "5.0%", "43.48", "42.27", "17.34"],
                 ["Kyrgyzstan", "Diesel/fuel oil", "1", "140", "133", "5.0%", "60.74", "59.49", "25.38"],
             ]},
        ],
        "note": "NSC = National Statistical Committee of the Kyrgyz Republic; kt = thousand tonnes; SD = standard deviation. Diesel/fuel oil = HS 271019 plus 271020. "
                "Full source list: <<sources>>.",
    }),
    ("h2", "Target, Features and Models"),
    ("p", "All features are computed at each forecast origin from records visible at that origin: own history (18 monthly lags, same-month values one and two years back, data "
          "age, volatility), supplier structure (trailing 12-month HHI, i.e. the sum of squared supplier shares, and the largest-supplier and Russian shares), economic and "
          "geopolitical indicators, counts of documented shocks, and calendar terms (<<features>>). Because series differ in size by orders of magnitude, the target is "
          "measured on a log scale relative to a series level:"),
    ("eq", EQ_TARGET, "eq:target"),
    ("p", "where *y* is mass in tonnes, *τ* the origin, *h* the horizon in months and *ℓ*_{i,τ} the mean of log(1 + *y*) over the last twelve visible months of series *i*. For "
          "the three-month task, *y* is replaced by the mean of months *τ* + 1 to *τ* + 3. A forecast quantile *z*_{q} is converted to tonnes by", "noindent"),
    ("eq", EQ_BACK, "eq:back"),
    ("p", "This transformation is monotone, so a quantile of *z* becomes the same quantile of mass and no bias correction is needed.", "noindent"),
    ("p", "{tab:models} lists the nine models. The multilayer perceptron (MLP) is a residual network: an input layer of 64 units, three residual blocks of two linear layers "
          "with ReLU and dropout 0.1, and one output per quantile. The block design is inspired by N-BEATS [@oreshkin2019], but the model is not N-BEATS. The gated recurrent "
          "unit (GRU) network reads the 18 lags with a 32-unit GRU [@cho2014] and passes the result to the same blocks. Both use an eight-dimensional country embedding and "
          "are trained with AdamW (learning rate 0.002, weight decay 0.0001, batch size 256) for a fixed 60 epochs without early stopping; the quantiles of five seeds are "
          "averaged. The MLP was chosen over the GRU as the H2 candidate on the 2021–2022 origins. No model was tuned, so all comparisons concern these default "
          "configurations (<<settings>>)."),
    ("fig", "fig1_kyrgyz_imports.png", 13.5,
     "Documented events and monthly recorded imports of Kyrgyzstan, 2015–2026. (a) Russian export bans (deliveries to Eurasian Economic Union members were formally exempt; for August 2024 this is assumed) "
     "and supply events in Kyrgyzstan; dates and sources in <<events>>. (b), (c) Recorded imports in thousand tonnes (kt) a month. Grey bands mark "
     "months that are missing or whose mass was rejected; absent months are gaps, not zeros.", "fig:kgz"),
    ("table", {
        "id": "tab:models", "title": "Forecasting Models",
        "widths": [3.6, 2.0, 6.4, 5.0],
        "header": ["Model", "Scope", "Specification", "Quantiles; role"],
        "rows": [
            ["Naive / seasonal naive / 12-month mean", "Local", "Last value / same month a year earlier / mean of last 12 months", "Past errors of the rule; benchmarks"],
            ["ETS", "Local", "Additive seasonality (period 12), no trend", "400 simulated paths; benchmark"],
            ["SARIMA", "Local", "(0,1,1)(0,1,1)_{12} on log mass", "400 simulated paths; benchmark"],
            ["LightGBM, local [@ke2017]", "Per series", "Quantile objective, one model per quantile", "Learned; H1 reference"],
            ["LightGBM, global", "44 series", "As above, with a country identifier", "Learned; H1–H4"],
            ["MLP, global", "44 series", "Residual MLP, 64 units, country embedding", "Pinball loss; H2 candidate"],
            ["GRU, global [@cho2014]", "44 series", "GRU over the 18 lags, otherwise as MLP", "Pinball loss; extra benchmark"],
        ],
        "note": "Quantiles 0.025, 0.10, 0.50, 0.90, 0.975 for horizons 1, 3, 6 and the three-month mean; learned models are refitted every three origins.",
    }),
    ("h2", "Probabilistic Forecasts and the Import-Shortfall Signal"),
    ("p", "Learned models minimize the pinball loss for quantile level *q*,"),
    ("eq", EQ_PINBALL, "eq:pinball"),
    ("p", "where *f*_{q} is the forecast quantile. The learners' quantiles are not calibrated by construction, so the 80% and 95% intervals of every model are adjusted by "
          "conformalized quantile regression [@romano2019]. For each past forecast with interval limits *z*_{lo} and *z*_{hi} we compute the conformity score", "noindent"),
    ("eq", EQ_SCORE, "eq:score"),
    ("p", "on the log scale of the target *z*. It is positive when the outcome falls outside the interval and negative when it falls inside. The finite-sample quantile of these "
          "scores at the nominal level is added to both sides, so an interval that covered too much in the past becomes narrower. The scores come from the previous 24 "
          "origins whose outcomes had been released, separately for each model and horizon but pooled over all series; at least 30 scores are required. Pooling assumes that "
          "scores are exchangeable between series, which is doubtful for such a mixed panel. We therefore also report coverage by series.", "noindent"),
    ("p", "For series *i* and month *t*, let *Q*_{i,t} be the mean of recorded imports over months *t* − 2 to *t*, and *B*_{i,t} the mean of *Q* in the same months of the "
          "previous three years. The signal is"),
    ("eq", EQ_SIGNAL, "eq:signal"),
    ("p", "No classifier is trained on these rare and noisy labels. The probability is read from the forecast distribution of the three-month mean:", "noindent"),
    ("eq", EQ_PROB, "eq:prob"),
    ("p", "Here *B*^{*} is the baseline of the target window computed only from months visible at the origin, and *F* is built from the five *conformal* quantiles: linear between "
          "neighbouring quantiles and normal in the tails, with a spread set by the distance between the median and the outer quantile. In 10% of the cases the threshold "
          "lies below the 0.025 quantile, so the probability comes from the assumed tail. We therefore repeat the analysis with four other interpolation and tail rules and "
          "with the raw quantiles. An as-of Platt recalibration was added after the raw probabilities proved to overstate risk; H4 uses the probability of {eq:prob}.", "noindent"),
    ("h2", "Evaluation and Statistical Testing"),
    ("p", "Evaluation uses 43 monthly origins from January 2023 to July 2026. Origins in 2021–2022 serve only the conformal step and the choice of the neural candidate; training "
          "windows expand from December 2016. A record is used at an origin only if it was first released by the end of that month. Point accuracy is measured by the "
          "scale-free MASE [@hyndman2006],"),
    ("eq", EQ_MASE, "eq:mase"),
    ("p", "where the scale *d* of a case is the mean absolute 12-month difference of its series over the months visible at the origin. A value of 1.0 equals the historical "
          "seasonal-naive error. Probabilistic accuracy is the pinball loss of the conformal quantiles in tonnes, averaged over the five levels and divided by the same scale,", "noindent"),
    ("eq", EQ_MEANPIN, "eq:meanpin"),
    ("p", "together with interval coverage and width. Signal probabilities are judged by the PR-AUC [@saito2015], computed as average precision with tied scores entering at one "
          "threshold; by the Brier score [@brier1950] against a constant forecast equal to the observed base rate; and by recall when the top 10% of cases are flagged.", "noindent"),
    ("p", "Models are compared on the cases that all of them produced. At *h* = 3 these are 738 of 867 cases. Seven of the nine models forecast every case. ETS is fitted only to at least 36 consecutive visible months, and a gap in the series breaks this run; it misses 65 cases, 28 of them for Kyrgyz diesel/fuel oil. "
          "Local LightGBM needs 40 released training examples; it misses 70 cases, all for Andorra, which reports late (<<missing>>). Because the missing cases are not random, we check the filter in {sec:results}-A. The shortfall analysis has 861 cases with a complete three-month target."),
    ("p", "The four confirmatory tests are H1, the shock-window half of H2, H3 and H4 on PR-AUC. They are one-sided in the direction of the hypothesis and Holm-adjusted "
          "[@holm1979]. H1–H3 use the Diebold–Mariano test with the Harvey–Leybourne–Newbold correction [@diebold1995,harvey1997]. Intervals and the H4 *p*-value come from a "
          "moving-block bootstrap over origins (2,000 resamples) with blocks of six, twice the three-month window in which targets overlap; blocks of 1, 3 and 12 are a check. "
          "H3 uses the nine evaluation series whose largest supplier held at least 70% of imports before 2023. Everything else is exploratory and not adjusted for multiple "
          "testing. For exploratory comparisons we give two-sided 95% intervals and call a difference significant only if the interval excludes zero."),
    ("h2", "Deviations from the Plan and Remaining Look-Ahead"),
    ("p", "*What was known beforehand.* Before the hypotheses were written, a small untuned pilot compared point forecasts on an earlier version of the panel for targets from "
          "September 2024 to August 2026, months that are also part of our evaluation. It did not test signals or concentration. For Kyrgyz gasoline at three months it favoured "
          "the local over the global model, against H1. The repository records the final rule freeze and the benchmark code one second apart, so it supports the order of "
          "hypotheses and results but cannot prove that every modelling rule was fixed before the first run."),
    ("p", "*Deviations.* Random forest, XGBoost, TCN, full N-BEATS and the Temporal Fusion Transformer were planned but not run. No hyperparameters were tuned. LightGBM used one "
          "seed; four more were added in a later check. The planned evaluation on first-release values was not possible, because public Comtrade keeps no earlier vintages: "
          "release dates decide what is visible, but the values are final-vintage. Recalibration, importer-type strata, comparisons with simple forecasts, the panel "
          "comparison, cluster resampling and all data-error analyses were designed after the primary results were known."),
    ("p", "*Remaining look-ahead.* The 12-month HHI window contains a month not yet released in 24 of the 861 shortfall cases. The two-month lag assumed for consumer prices is "
          "shorter than the delay observed at the snapshot for 10 of the 22 economies. Nine events enter from their start date. Supplier shares and unit values are "
          "final-vintage. Finally, the H3 contrast adds economic and unit-value features together with supplier and shock features."),

    # ------------------------------------------------------------------ IV
    ("h1", "Results", "sec:results"),
    ("h2", "Point Forecast Accuracy"),
    ("p", "The better models are practically tied ({tab:mase}). In the primary data global LightGBM has the lowest MASE at one and three months and for the three-month mean, and "
          "ETS at six months, but the gaps are small: 0.976, 0.982, 0.983 and 0.989 for global LightGBM, local LightGBM, ETS and the 12-month mean at *h* = 3. Changing only the "
          "LightGBM seed moves the score of the global model between 0.972 and 0.996 (<<seeds>>), and which of them comes first depends on how a few erroneous records are treated "
          "({sec:results}-E). The two networks are worse than the 12-month mean at every horizon."),
    ("table", {
        "id": "tab:mase", "title": "MASE by Model and Horizon (Evaluation Set, 2023–2026)",
        "widths": [4.4, 2.4, 2.4, 2.4, 3.0], "align": "lcccc",
        "header": ["Model", "h = 1", "h = 3", "h = 6", "3-month mean"],
        "rows": MASE_ROWS,
        "note": "Lower is better; 1.0 = historical seasonal-naive error. Common cases: 778, 738, 678, 732. Bold: lowest value per column, not a significant difference. "
                "Further scores: <<crps>>.",
    }),
    ("p", "*Does the common-case filter favour a model?* {tab:cases} scores the models at *h* = 3 in three ways: on the common cases, on all cases each model forecast, and on all 867 cases with the gaps of ETS and local LightGBM filled by the 12-month mean. The model with the lowest "
          "MASE is the same in all three at every horizon (<<avail>>), and at *h* = 3 only ETS and local LightGBM, which are practically tied, change places. On the dropped cases global LightGBM has almost the same error as on the common ones (0.974 against 0.976). The filter flatters the neural networks "
          "and the naive rules, whose errors are higher on the dropped cases, and it works against SARIMA (<<dropped>>). It does not create the results reported here."),
    ("table", {
        "id": "tab:cases", "title": "Sensitivity to the Common-Case Filter: MASE at h = 3 (Rank in Parentheses)",
        "widths": [4.4, 3.2, 3.2, 2.2, 3.6], "align": "lcccc",
        "header": ["Model", "Common cases (738)", "Own cases", "Number of own cases", "All 867 cases, gaps filled"],
        "rows": CASE_ROWS,
        "note": "Gaps filled: where ETS or local LightGBM has no forecast, the forecast of the 12-month mean is used. Other horizons: <<avail>>.",
    }),
    ("p", "*Kyrgyzstan.* {tab:kgz} gives the case study at *h* = 3. Every model except ETS has 39 cases per product. ETS has only 30 and 11 (gaps break the "
          "36-month run it needs), so it is scored on its own cases and not ranked. Local LightGBM has the lowest error for both products (0.892 and 0.859). Global LightGBM is "
          "worse for gasoline (1.103) and close for diesel/fuel oil (0.889). Kyrgyz gasoline imports averaged 43.48 kt a month. Imports of diesel/fuel oil rose from 585.0 kt "
          "a year in 2023 to 894.4 kt in 2024 and 1,080.2 kt in 2025, partly through fuel oil ({fig:kgz})."),
    ("table", {
        "id": "tab:kgz", "title": "Kyrgyzstan Case Study at h = 3",
        "widths": [4.4, 2.1, 2.2, 1.5, 2.3, 2.5, 1.5], "align": "lcccccc",
        "header": ["Model", "Gasoline, MASE", "Gasoline, cov. 80%", "Cases", "Diesel/fuel oil, MASE", "Diesel/fuel oil, cov. 80%", "Cases"],
        "rows": KGZ_ROWS,
        "note": "Cov. = empirical coverage of the conformal 80% interval. Bold: lowest MASE among the eight models with the same cases. ETS is not comparable with the other rows. "
                "Other horizons: <<kgz_all>>.",
    }),
    ("h2", "Probabilistic Forecasts"),
    ("p", "The learners' raw 80% intervals are too narrow and cover only 0.37 to 0.67 of outcomes. After the conformal step every model covers 0.840–0.892 at the 80% level and "
          "0.966–0.992 at the 95% level ({tab:prob}, {fig:covpr}a), so the adjusted intervals are somewhat conservative on average. For ETS the step narrows the interval "
          "(coverage 0.862 before, 0.855 after), as intended for a model that covered too much. Pooled coverage hides differences between series: for global LightGBM it ranges "
          "from 0.71 (Serbian diesel/fuel oil) to 1.00, with 0.72 for Kyrgyz gasoline and 0.90 for Kyrgyz diesel/fuel oil (<<cov_series>>)."),
    ("p", "The mean pinball loss needs care. The seasonal naive scores 2.460, more than twice its MASE, although the formula is applied correctly. The excess comes from the "
          "upper quantiles of two series with the source errors described above, Azerbaijani gasoline and Bolivian diesel/fuel oil, which produce 88% of the total. The simple "
          "rules build quantiles from their past log errors. Errors by a factor of a thousand enter that pool and, transformed back to tonnes, give absurdly high upper limits. "
          "Without the two series the same score is 0.327 (<<pin_levels>>). For this reason {tab:prob} also reports medians and the mean without these series."),
    ("p", "Global LightGBM has the lowest mean pinball loss (0.244) and loses less accuracy in shock windows than ETS (MASE +0.09 against +0.26; <<shock>>). Its pinball advantage "
          "over ETS, however, is mostly an effect of the two problem series. On the cases both models share it falls from 38.8% to 9.0% (95% interval 2.9% to 15.0%) without "
          "them, and in the corrected data it is 12.3% (7.5% to 18.1%). Its advantage over local LightGBM is stable: 19.9% (13.0% to 25.0%), and 15.5% (9.9% to 21.6%) in the corrected data (<<pooling>>). Training across countries thus improved the forecast distribution but not point accuracy."),
    ("table", {
        "id": "tab:prob", "title": "Probabilistic Forecast Evaluation at h = 3 (738 Common Cases)",
        "widths": [3.4, 1.8, 2.3, 1.8, 1.9, 2.1, 2.1, 1.9], "align": "lccccccc",
        "header": ["Model", "Pinball, mean", "Pinball, mean without two series (a)", "Pinball, median", "Cov. 80%, raw", "Cov. 80%, conformal", "Cov. 95%, conformal", "Width 80%, median"],
        "rows": PROB_ROWS,
        "note": "Pinball loss {eq:meanpin} and width use conformal quantiles and are scaled like MASE. Cov. = empirical coverage. Bold: lowest pinball loss per column. Width is not ranked, because "
                "coverage differs. (a) Without Azerbaijani gasoline and Bolivian diesel/fuel oil (663 cases).",
    }),
    ("fig", "fig2_coverage_pr.png", 16.0,
     "(a) Empirical coverage of the 80% interval at h = 3 before (raw) and after the conformal adjustment. LGBM-L/-G = local/global LightGBM. (b) Precision–recall curves for "
     "import-shortfall signals (Q/B < 0.75; 861 cases, 64 positives) ranked by the forecast probability of global LightGBM and by the HHI. The HHI changes slowly and takes 436 "
     "distinct values; tied cases enter together. The precision axis ends at 0.45.", "fig:covpr"),
    ("h2", "Hypothesis Tests and Signal Ranking"),
    ("p", "*H1–H3 are not supported* ({tab:hyp}). For the two Kyrgyz series the global model was 13.8% worse than the best local model. The interval excludes the required 5% gain "
          "but rests on 39 origins. The exploratory comparison over all 22 series also shows no gain in point accuracy: pooling changed MASE by +0.8% (−3.4% to +6.7%; positive = better). "
          "The MLP was worse than LightGBM overall and in shock windows, so the neural advantage that H2 predicts for shocks did not appear; this concerns the default "
          "configurations tested here. The H3 estimate of +4.5% exceeds the 3% threshold, but its interval contains zero, and the estimate falls to between −1.2% and +2.0% when the "
          "Bolivian records are corrected."),
    ("p", "*H4 is supported on its pre-specified test, with limits.* Of 861 cases, 64 (7.4%) were signals. The forecast probability ranks them better than concentration does: PR-AUC "
          "0.190 against 0.065 for the HHI, which is below the base rate of 0.074, and 0.090 for the largest-supplier share ({fig:covpr}b). The top 10% of cases by forecast "
          "probability contain 30% of the signals, against 8% for the HHI. Four findings limit this result:"),
    ("list", [
        "*Simple forecasts do as well.* LightGBM is ahead of the naive rules and SARIMA by 0.025 to 0.040 in PR-AUC, with every interval including zero. ETS ranks signals slightly "
        "better than LightGBM on the 796 cases that both cover (0.226 against 0.198; <<h4_bench>>).",
        "*A few series carry the evidence.* The 64 positives form 28 episodes in 12 series, and 19 belong to Azerbaijani gasoline. The result holds for every block length, but when "
        "whole series are resampled the interval of the difference is −0.003 to +0.298, and −0.031 to +0.407 when series and origins are resampled together (<<h4_resample>>). Leaving "
        "out one series at a time gives a PR-AUC between 0.137 and 0.220, always above the HHI (<<h4_loso>>). Without "
        "the three problem series together, the difference is no longer significant ({sec:results}-E).",
        "*Subgroups and other labels are less clear.* Within importer-type strata the gain over the HHI is +0.096 (−0.022 to +0.260) for import-dominant economies and +0.049 (−0.011 to "
        "+0.281) for the others. For a label that also requires a unit-value rise the gain is not significant (one-sided *p* = 0.113; <<labels>>).",
        "*Ranking is not calibration.* The probabilities overstate risk about twofold (mean 0.171) and have a worse Brier score than a constant forecast (0.0806 against 0.0688). Most of "
        "this comes from the conformal widening: with raw quantiles the mean is 0.102 and the Brier score 0.0728, still without skill. Five interpolation and tail rules give almost the "
        "same PR-AUC (0.190–0.193; <<prob_rules>>). Recalibration removes most of the overstatement but adds no skill (<<recal>>).",
    ]),
    ("table", {
        "id": "tab:hyp", "title": "Hypothesis Tests, Signal Ranking and Calibration",
        "panels": [
            {"title": "A. Pre-specified tests (h = 3)", "widths": [1.0, 6.2, 5.4, 1.6, 2.8],
             "header": ["H", "Comparison and criterion", "Estimate (95% interval)", "p (Holm)", "Verdict"],
             "rows": [
                 ["H1", "Global LightGBM vs. best local model (local LightGBM), Kyrgyz MASE; gain ≥ 5%", "−13.8% (−26.0% to +1.5%)", "1.000", "Not supported"],
                 ["H2", "MLP vs. global LightGBM, MASE; better in shock windows", "Overall −12.0%; shock −12.1% (111 cases)", "1.000", "Not supported (default settings)"],
                 ["H3", "Full vs. own-history LightGBM, pinball, nine series; gain ≥ 3%", "+4.5% (−3.0% to +12.4%)", "0.490", "Not supported"],
                 ["H4", "Forecast probability vs. HHI, PR-AUC", "0.190 vs. 0.065; difference +0.125 (+0.058 to +0.271)", "< 0.001", "Supported vs. HHI; not without three series"],
             ]},
            {"title": "B. Ranking and calibration (exploratory except the first row)", "widths": [6.2, 4.0, 3.2, 3.6],
             "header": ["Check", "Forecast probability", "Comparator", "Reading"],
             "rows": [
                 ["Planned thresholds 0.70 / 0.80, PR-AUC", "0.148 / 0.234", "HHI 0.048 / 0.089", "Same ordering"],
                 ["PR-AUC, LightGBM minus naive rules and SARIMA", "+0.025 to +0.040", "All intervals include zero", "Not significantly better"],
                 ["PR-AUC, LightGBM minus ETS (796 cases)", "−0.028 (−0.131 to +0.111)", "ETS 0.226", "ETS slightly better, not significant"],
                 ["PR-AUC difference to HHI, whole series resampled", "+0.125 (−0.003 to +0.298)", "HHI 0.065", "Includes zero"],
                 ["Brier score, conformal / raw quantiles", "0.0806 / 0.0728", "Base rate 0.0688", "No skill"],
                 ["Brier score, recalibrated (rolling / fixed)", "0.0697 / 0.0688", "Base rate 0.0688", "No skill"],
             ]},
        ],
        "note": "Panel A: relative change of the first model against the second, positive = better; one-sided p-values, Holm-adjusted over four tests. H2 uses all cases of its two models: 867, of which "
                "111 in shock windows. Details: <<tests>>.",
    }),
    ("h2", "Validation against Documented Events and Independent Records"),
    ("p", "*Documented events.* The key question is whether the signal says anything about real supply problems. The event calendar provides 33 pairs of a documented supply event and an affected series "
          "with data in the event window. The signal fired in 13 of them (39%). Windows of the same length placed anywhere in the same series would contain a signal in 12.5 pairs on "
          "average, and 13 or more would occur with probability 0.50. If one window position is shared by all series that an event touches, the expected number is 12.9. The signal "
          "therefore does not mark documented supply events more often than chance (<<event_pairs>>)."),
    ("p", "For Kyrgyzstan the signal fired in one of six pairs, gasoline in the supply stress of late 2025, against 2.9 expected. The 2023 quota problem and the 2017 border delays "
          "left no signal. In the other direction, 130 of 171 signal episodes in the 44 series overlap no documented supply or demand event. The calendar is incomplete, and shortages "
          "caused by a lack of foreign exchange may appear as queues and prices rather than as lower monthly tonnage. Still, this check gives no support for reading the signal as a "
          "shortage indicator."),
    ("p", "*Exporter records.* Can the Kyrgyz import records themselves be checked? We compared them with the exports to Kyrgyzstan that its partners report to Comtrade (status of 20 December 2026). Russia, the source of about nine tenths of the gasoline, has published no month after December 2021. Up to then "
          "exporter records covered nearly all Kyrgyz imports but did not match them closely: the yearly ratio of Kyrgyz imports to Russian exports was 0.37–0.95 for gasoline and 0.55–0.99 for diesel/fuel oil. Kazakhstan and Uzbekistan still report. Uzbek records agree within 10% in most years; Kazakh "
          "records come close for diesel/fuel oil only since 2025 (ratio 1.2) and not for gasoline. From 2022 an exporter record exists for only 0–5% of the recorded gasoline and 3–37% of the diesel/fuel oil (<<mirror_last>>, <<mirror_ratio>>). The monthly reports of the Kyrgyz statistical committee "
          "give no fuel detail. An independent check of current Kyrgyz gasoline imports is therefore not possible with public data; the yearly energy balance ({sec:method}-A) remains the only one, and it ends in 2024."),
    ("p", "*The crisis of mid-2026.* June and July 2026 were not yet published at our snapshot, so the crisis is not part of the evaluation. Kyrgyzstan has released them since, and we describe them without changing any result (<<crisis>>). Recorded gasoline imports fell from 35.6 kt in May to 12.2 kt in July and stayed "
          "at 17–18 kt in August and September, and the signal fired for all four windows ending in June to September (0.51 to 0.69 of the baseline). Diesel/fuel oil stayed near or above its baseline (0.98 to 1.44) and gave no signal, although diesel was reported to be short as well. The forecasts did not warn: issued three months "
          "earlier, the probability for these four gasoline windows was 0.43, 0.35, 0.32 and 0.02. The records of the importer are thus consistent with the reported gasoline shortage, but they are not independent evidence, since no supplier of gasoline confirms them. For diesel/fuel oil, Kazakh exports "
          "support the August figure (40.6 kt against 40.0 kt recorded)."),
    ("h2", "Robustness to Data Errors and Random Seeds"),
    ("p", "Faulty records can be treated in three ways, and the difference matters. *Excluding* a series removes it from the evaluation; the forecasts stay the same, and the remaining sample is smaller. *Masking* treats doubtful months as missing and rebuilds all models; the information in these months is lost, and so are "
          "parts of the seasonal baselines. *Correcting* replaces the wrong number by the one the country reported in another field, and rebuilds all models. Only the Bolivian series can be corrected. Their corrected price per tonne is 1.2 to 1.5 times that of other importers, as in 2015–2017; as published it was 1.7 to 2.5 "
          "times as high for diesel/fuel oil from 2022 (<<fields>>)."),
    ("table", {
        "id": "tab:runs", "title": "Excluding, Masking and Correcting the Problem Records (Exploratory)",
        "widths": [4.7, 1.7, 1.8, 2.3, 2.4, 1.7, 2.6], "align": "lcccccl",
        "header": ["Run", "H3 estimate", "Positives / cases", "PR-AUC, forecast / HHI", "Difference, 95% interval", "H4 p (Holm)", "Lowest MASE at h = 3"],
        "rows": RUN_ROWS,
        "note": "H1, H2 and H3 are not supported in any run. PR-AUC values of runs with different positives are not directly comparable. (a) Without the GRU, which no hypothesis test needs. "
                "All runs in full: <<runs_full>>.",
    }),
    ("p", "*Hypotheses.* H1–H3 stay unsupported in every run ({tab:runs}). H4 holds in the corrected data (PR-AUC 0.179 against 0.066, Holm *p* < 0.001), and after masking. It does not hold when the three problem series are excluded: 35 signals remain, the estimate is still positive (0.145 against 0.057), but the interval is "
          "−0.012 to +0.257 and the Holm *p*-value 0.228. Excluding Azerbaijani gasoline alone gives a Holm *p* of 0.046. The conclusion is therefore that the forecasts rank signals better than the HHI in this panel, and that the statistical support comes to a large part from three volatile series. Resampling whole series says the same "
          "for the corrected data (−0.001 to +0.254)."),
    ("p", "*Forecast accuracy.* {tab:pinruns} shows the pinball loss under the three treatments. The extreme averages of the simple rules disappear as soon as the erroneous records are excluded or corrected: the seasonal naive falls from 2.460 to 0.317 and 0.366. Global LightGBM changes little (0.240 to 0.250) and has the lowest mean "
          "in all treatments but one; under masking ETS is level with it (0.248 against 0.250). The median loss is lowest for ETS throughout. In MASE at *h* = 3, global LightGBM is first in the corrected data (0.964 against 0.972 for ETS), while ETS is first when problem series are excluded or masked. These gaps are smaller than "
          "the spread between seeds. One estimate changes sign: in shock windows the MLP is 3.0% better than global LightGBM in the corrected data, but the test over origins gives this no support (one-sided *p* = 0.64), and the MLP is 11.6% worse in pinball loss."),
    ("table", {
        "id": "tab:pinruns", "title": "Pinball Loss at h = 3 by Treatment of the Problem Records, Mean / Median (Exploratory)",
        "widths": [3.8, 3.3, 3.3, 3.3, 3.3], "align": "lcccc",
        "header": ["Model", *[n for _, n in APPROACH]],
        "rows": PINRUN_ROWS,
        "note": "Scaled like MASE; common cases of each run: " + ", ".join(f"{n.lower()} {int(_pr[k].cases.iloc[0])}" for k, n in APPROACH) + ". Excluded: both Bolivian series and Azerbaijani gasoline. Masked: every flagged high unit value in all 44 series. Corrected: both Bolivian series, "
                "with 18 Azerbaijani months masked. Bold: lowest mean. MASE: <<pin_runs>>.",
    }),
    ("p", "*Do the main conclusions change?* Two do not: the expected gains (H1–H3) are absent, and the better models are practically tied. Two need a qualification: the pinball advantage over ETS is about 12%, not 39%, and H4 depends on keeping three series with a history of recording errors in the evaluation, even if these "
          "records are corrected. Masking can also mislead. Masking the Bolivian months raised the number of signals from 64 to 78 and the PR-AUC to 0.272, because it removed three years from the baselines; with the correct masses there are 65 signals and the PR-AUC is 0.179 to 0.200. The symmetric rule is a stress test rather "
          "than a better rule, since 27 of the 151 months it removes are April 2020, when Brent collapsed while customs prices did not."),
    ("p", "*Seeds and ablations.* Five LightGBM seeds leave every verdict unchanged: H1 −10.3% to −16.4%, H2 in shock windows −6.6% to −12.1%, H3 +1.4% to +4.5%, and H4 PR-AUC 0.176 to 0.207 (<<seeds>>). "
          "The feature and training-data ablations, each a single run, change MASE by −3.1% to +2.8% (<<ablations>>). A second snapshot 23 days later revised 0.43% of the months."),

    # ------------------------------------------------------------------ V
    ("h1", "Discussion", "sec:discussion"),
    ("p", "*What the forecasts can do.* Public customs data support useful but modest forecasts of monthly fuel imports. The better models stay near the seasonal-naive error and cannot "
          "be separated in point accuracy. The more robust gains are probabilistic: pooling countries gives a better forecast distribution than training per series, and the conformal "
          "step, not the learner, delivers coverage. Even that holds only on average, since intervals for volatile series such as Kyrgyz gasoline cover too little."),
    ("p", "*Why the expected gains did not appear.* The panel is small and heterogeneous, its series move little together (median correlation of year-on-year gasoline changes 0.04) and "
          "shock cases are few. The results agree with evidence that pooling gains can reverse under heterogeneity [@yolusever2026] and that boosting often beats networks on tabular "
          "data [@grinsztajn2022]. They do not show that pooling, neural networks or supplier information are useless: the tests have low power and the networks were not tuned."),
    ("p", "*What H4 means.* The result is about screening methods, not about machine learning. Any reasonable volume forecast ranks near-term import declines better than a slowly "
          "changing concentration index, in line with Kwon and Jeong [@kwon2026]. But the evidence comes from 28 episodes, its significance depends on treating origins and not series "
          "as the independent units, and it is lost when three volatile series are left out."),
    ("p", "*What the signal does not measure.* The study does not deliver a shortage warning. The probabilities rank cases but are not calibrated, so a stated probability is not a "
          "frequency. And the event itself is a decline in recorded imports, which marked documented supply problems no more often than chance. Part of the reason may be the product "
          "definition: in HS 271019 a fall in diesel can be hidden by a rise in fuel oil."),
    ("p", "*Kyrgyzstan.* A 25% fall in imports need not mean a shortage. Domestic production supplied 2–5% of gasoline (production plus imports) in 2020–2023 but 23% in 2024, and "
          "year-end stocks equalled 4.5 months of use in 2022 [@nsc2026]. In the crisis of mid-2026 the signal did fire for gasoline, but the forecasts "
          "had not anticipated it. At the October 2026 origin Kyrgyz gasoline ranks second of the 42 modelled series (out of 44) that have a forecast, with a probability of 0.62 before and 0.31 "
          "after recalibration. This is a reason to look closer, not a shortage probability. Planners could use such a list next to information on stocks, domestic output and border "
          "traffic. They would gain most from faster monthly fuel statistics, with fuel oil reported separately and with monthly stock data."),
    ("p", "*Limitations.* (i) The target is recorded imports, not supply, and values are final-vintage. (ii) Some look-ahead remains in the features and in the selection of series. "
          "(iii) The tests have low power: 28 episodes, two Kyrgyz series, 111 shock cases. (iv) Several planned models were not run and none was tuned. (v) Many checks were designed "
          "after the primary results, and a pilot had already used part of the evaluation months. (vi) Event coding had one coder and depends on English- and Russian-language press. "
          "(vii) National validation exists only for Kyrgyzstan, and similar errors may remain in other series; for Czech diesel/fuel oil, for example, Comtrade estimated the net weight of 33–74% of the import value since 2022. (viii) Since 2022 no independent record "
          "exists for most Kyrgyz fuel imports, because Russia stopped publishing. The size of the mid-2026 fall rests on the importer's own records, which may still be revised, and we cannot tell a fall in deliveries from late or incomplete recording."),

    # ------------------------------------------------------------------ VI
    ("h1", "Conclusion", "sec:conclusion"),
    ("p", "Using release-dated public customs data for 22 landlocked economies, we compared nine models for monthly fuel imports and for an import-shortfall signal. Training across "
          "countries, neural networks with default settings, and supplier and shock information did not bring the expected gains. Forecast-based screening ranked import declines better "
          "than supplier concentration, but not better than simple forecasts, and the evidence rests on a few series. The probabilities are not calibrated, the signal did not mark "
          "documented supply events more often than chance, and the forecasts did not anticipate the Kyrgyz crisis of mid-2026. Errors in a few source records were enough to change which model looked best and to triple a probabilistic "
          "advantage. They could be corrected only because the country had reported the right quantity in another field, a practical lesson for work with customs data. The forecasts can support a watch-list of unusual import declines, not a probability of shortage. Future work needs first-release "
          "data, product-level fuel statistics and independent records of physical shortages."),
    ("h1n", "Data and Code Availability"),
    ("p", "All data are public. The snapshot holds 878 stored Comtrade responses with retrieval dates and SHA-256 hashes. Code, configuration, the dated decision log and the result files "
          "are at [PLACEHOLDER: repository URL and archive DOI]. The Supplementary Material contains the country selection, event calendar, model settings and all additional tables.",
     "noindent"),
]


def _resolve(x):
    """Replace <<key>> by the number of the supplementary table."""
    if isinstance(x, str):
        x = re.sub(r"<<(\w+)>>", lambda m: f"Supplementary Table {NUMBERS[m.group(1)]}", x)
        while True:  # "Supplementary Table S6, Supplementary Table S7 and Supplementary Table S8" -> "Supplementary Tables S6, S7 and S8"
            y = re.sub(r"Supplementary Tables? ((?:S\d+(?:, | and ))*S\d+)(, | and )Supplementary Table (S\d+)", r"Supplementary Tables \1\2\3", x)
            if y == x:
                return x
            x = y
    if isinstance(x, (list, tuple)):
        return type(x)(_resolve(v) for v in x)
    if isinstance(x, dict):
        return {k: _resolve(v) for k, v in x.items()}
    return x


BLOCKS = _resolve(BLOCKS)
