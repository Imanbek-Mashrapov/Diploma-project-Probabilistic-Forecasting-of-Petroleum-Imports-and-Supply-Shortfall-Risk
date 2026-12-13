# Probabilistic Forecasting of Petroleum Imports and Supply-Shortfall Risk in Landlocked Economies: Evidence from Kyrgyzstan

## Authors and Affiliations
Iman Mashrapov, Department of Applied Mathematics and Informatics, Faculty of Engineering and Informatics, Ala-Too International University, Bishkek, Kyrgyzstan
[Supervisor name, title], Department of Applied Mathematics and Informatics, Faculty of Engineering and Informatics, Ala-Too International University, Bishkek, Kyrgyzstan
Corresponding e-mail: [e-mail]

## Abstract
Landlocked economies import refined fuel from few suppliers, and customs statistics appear months late. We ask whether monthly imports of gasoline and middle distillates, and the probability of an import-shortfall signal (a three-month mean of recorded imports below 75% of its seasonal baseline, not an observed physical shortage), can be forecast out of sample from public data. Using UN Comtrade records for 44 series from 22 landlocked economies, we evaluate nine statistical, gradient-boosting and neural models on 22 series from 13 economies over 43 monthly origins in a pseudo-real-time design: release dates decide what is visible, but values are final-vintage. In the main analysis, point accuracy differs little among the better models, and conformal 80% intervals at three months cover 0.84 to 0.89 of outcomes. Global training, neural networks in shock windows and supplier-and-shock information did not deliver their pre-specified gains (H1-H3). Forecast-based screening ranked signals better than the Herfindahl-Hirschman index (PR-AUC 0.190 against 0.065; base rate 0.074; H4), but not significantly better than simple forecasts or on import-dominant series; raw probabilities overstate risk, and recalibrated ones show no Brier skill. A separate sensitivity analysis correcting a unit error in one Bolivian series changes no verdict but makes exponential smoothing the most accurate point forecaster at one to six months. The signal is a watch-list device, not a shortage probability.

## Keywords
petroleum imports; probabilistic forecasting; import-shortfall signal; landlocked economies; supplier concentration; Kyrgyzstan

## List of Abbreviations
| Abbreviation | Meaning |
|---|---|
| CI | Confidence interval |
| ETS | Exponential smoothing (error, trend, seasonal) model |
| GRU | Gated recurrent unit |
| HHI | Herfindahl-Hirschman index |
| HLN | Harvey-Leybourne-Newbold correction of the Diebold-Mariano test |
| HS | Harmonized System of commodity classification |
| IEA | International Energy Agency |
| kt | Thousand tonnes |
| LightGBM | Light gradient boosting machine |
| MASE | Mean absolute scaled error |
| MLP | Multilayer perceptron |
| NSC | National Statistical Committee of the Kyrgyz Republic |
| PR-AUC | Area under the precision-recall curve |
| Q/B | Ratio of recent three-month imports to their seasonal baseline |
| RQ | Research question |
| SARIMA | Seasonal autoregressive integrated moving average |

# 1 Introduction

## 1.1 Research Background

A landlocked country receives refined fuel across a neighbouring territory, often from one or two suppliers, so a refinery outage or an export restriction upstream can change what reaches the border within weeks. Kyrgyzstan relies on imports of oil products (International Energy Agency [IEA], 2022); its Fuel and Energy Balance (National Statistical Committee of the Kyrgyz Republic [NSC], 2026) puts net import dependency at 0.77 for gasoline and 0.86 for diesel in 2024. Press reports describe Russia as the main supplier (Kun.uz, 2026), with about 95% of annual needs historically (Economist.kg, 2026). Russia banned gasoline and diesel exports from 21 September 2023 (Global Trade Alert, 2023) and announced a six-month gasoline ban from March 2024 that exempted Eurasian Economic Union members, Kyrgyzstan among them (Enerdata, 2024). In July 2026 Kyrgyzstan itself banned fuel exports to prevent shortages (Kun.uz, 2026). These reports describe the setting, not measurements.

## 1.2 Problem Statement

A planner needs to know how much fuel will cross the border next month and how likely it is that the amount falls well below normal. Customs statistics describe the past: monthly records appear after a lag that differs by country, and for 8 of the 22 countries in the panel the median lag is 200 days or more. Concentration indices give no probability of a fall, and demand models answer a different question. The problem is therefore to produce a calibrated probabilistic forecast of monthly recorded imports of refined products and from it the probability of an import-shortfall signal, a fall of recorded imports over the next three months below a stated share of their seasonal baseline.

## 1.3 Research Gap

No study was found that gives a calibrated, release-lag-aware probabilistic benchmark for monthly physical imports of refined products in landlocked economies, or that compares forecast-based with concentration screening outside the Korean case of Kwon and Jeong (2026). The gap is one of application and evaluation, not of method, and absence from our searches does not prove absence.

## 1.4 Research Objectives and Questions

The aim is to determine whether monthly imports of refined petroleum in landlocked economies, and the risk of an import-shortfall signal, can be forecast out of sample with calibrated uncertainty from information public on each forecast date (Figure 1), and to compare statistical, tree-based and neural models, the value of pooling, supplier structure and shock information, and forecast-based against concentration screening.

![Figure 1. Research framework: from data acquisition to hypothesis testing.](02_Research_Paper/draft 07.12.2026/working/figures/fig_framework.png)

Four research questions, each with a hypothesis fixed before any model was trained, structure the evaluation.

- **RQ1.** Does training one model across countries improve forecasts for Kyrgyzstan against local models? **H1:** global models reduce the Kyrgyz mean absolute scaled error (MASE) by at least 5% relative to the best local model at a three-month horizon.
- **RQ2.** Do global neural models outperform gradient boosting, in normal and in shock periods? **H2:** they do not outperform LightGBM overall, but do in documented shock windows.
- **RQ3.** Do supplier structure and documented shocks add predictive value beyond a series' own history? **H3:** adding them reduces pinball loss by at least 3% for series with high supplier concentration.
- **RQ4.** Can forecast-based screening warn of import shortfalls better than screening by supplier concentration? **H4:** the forecast-based shortfall probability achieves a higher area under the precision-recall curve (PR-AUC) than a ranking by the Herfindahl-Hirschman index (HHI); recall at a fixed 10% alert budget is a supplementary descriptive measure (operationalisation in Section 3.8).

## 1.5 Research Contributions

The study offers a reproducible route from raw customs records to a release-dated monthly physical target, a benchmark of nine models for accuracy, coverage and probabilistic loss, and an out-of-sample comparison of forecast-based and concentration screening that extends Kwon and Jeong (2026) to physical fuel volumes.

# 2 Related Work

## 2.1 Petroleum Import and Time-Series Forecasting

Petroleum forecasting is mostly about demand, not imports: gasoline in Australia (Li et al., 2022), diesel in India (Sharma et al., 2024) and annual oil demand in 30 countries (Zhu, 2023). Studies of imports are mostly explanatory or value-based (Sizza et al., 2025; Santi et al., 2023). Closer to the present design, machine-learning regression outperformed tree-based and traditional methods in nowcasting world trade (Chinn et al., 2026), and a release-calendar-aware network nowcasts oil exports of Norway and Thailand (Intarasat et al., 2026). The evidence concentrates on single countries, annual or value data, point forecasts and demand; no study reviewed here pools landlocked importers.

## 2.2 Probabilistic Forecasting and Global vs Local Models

Whether to train one model across many series or one per series is a long-standing question. A global model is not more restrictive than a local one in theory (Montero-Manso & Hyndman, 2021); simulations suggest that global models cope with many short series and that gradient boosting can match recurrent networks at lower cost (Hewamalage et al., 2022); and trees often beat deep networks on tabular data (Grinsztajn et al., 2022). The benefit depends on how similar the series are: on short cross-country annual panels pooling reduced error by 15% to 28%, but the gain reversed under strong heterogeneity (Yolusever, 2026).

A probabilistic forecast should be calibrated and sharp (Gneiting et al., 2007) and scored with strictly proper rules (Gneiting & Raftery, 2007). Conformalised quantile regression adjusts quantiles without distributional assumptions (Romano et al., 2019), with extensions for time series, where exchangeability fails (Xu & Xie, 2023; Zaffran et al., 2022). Evaluation should respect time order and scale errors (Tashman, 2000; Bergmeir et al., 2018; Hyndman & Koehler, 2006), and results can change when only data available at the time are used (Stark & Croushore, 2002; Agyekum & Obese, 2026). None of this work concerns monthly refined-fuel imports.

## 2.3 Energy Security, Supplier Concentration and Early-Warning Systems

Energy security has many definitions and indicators (Ang et al., 2015). Import-focused measures combine supplier shares, supplier risk and vulnerability, as in an oil vulnerability index (Gupta, 2008) and an early-warning system for oil security in China (Wang et al., 2018). The Herfindahl-Hirschman index of supplier shares is the common core, applied for example to oil and its derivatives in landlocked Serbia (Veselinović & Radukić, 2021). As a predictor it describes the origin mix, misses volume falls that leave shares unchanged, and gives a ranking, not a probability. Research on landlocked countries centres on trade costs and transit (World Trade Organization, 2021; Athukorala & Hill, 2023), and energy-security work on Central Asia is mostly descriptive (Akhmetov, 2015). Geopolitical risk indices (Caldara & Iacoviello, 2022) do not capture disruption that starts in suppliers' refineries and export policy.

The closest early-warning study is that of Kwon and Jeong (2026), who test out of sample whether import concentration or dynamic trade-flow indicators better anticipate supply disruptions in Korean product-level imports. Concentration rankings fell below the base rate for disruption onsets, while boosted rankings of trade-flow indicators captured about 31% of onsets with a median lead of nine months. That is one maritime, non-fuel-specific economy, and publication lags are not modelled. Probabilistic warnings combining boosted forecasts with a classifier have also been built for renewable-energy shortfalls in Europe (Khan & Wyrwa, 2025).

## 2.4 Comparative Analysis and Research Gap

Table 1 compares the studies closest to the present design.

Table 1. Comparison of the most relevant studies.

| Study | Setting and target | Method | Probabilistic output | Release lags handled | Relevance |
|---|---|---|---|---|---|
| Zhu (2023) | 30 countries, annual oil demand | Statistical models, support vector regression | No | No | Pooled panel, but demand and annual |
| Sharma et al. (2024) | India, monthly diesel demand | ARIMA-type models, neural networks | No | No | Monthly fuel, demand not imports |
| Sizza et al. (2025) | Tanzania, petroleum import demand | Distributed-lag and error-correction models | No | No | Import determinants, explanatory |
| Kwon & Jeong (2026) | Korea, monthly product imports, disruption onset | Gradient boosting against concentration | Rankings, precision-recall | Not modelled | Nearest prior study for H4 |
| Intarasat et al. (2026) | Norway, Thailand, oil exports | Deep network | No | Yes (preprint) | Release-calendar masking |
| Chinn et al. (2026) | World trade, monthly | Machine-learning nowcasting | No | Real-time design (from abstract) | Real-time machine learning for trade |
| Yolusever (2026) | Cross-country annual panels | Pooled and shrunk models | No | No | Pooling gain reverses with heterogeneity |
| Khan & Wyrwa (2025) | Europe, hourly renewable shortfall | Boosting plus classifier | Yes (alarm) | No | Probabilistic warning template |

The gap is one of application and evaluation: petroleum-import forecasting is single-country, annual or value-based and point-only, and the one out-of-sample concentration test is maritime and non-fuel. The methods used here are existing ones.

# 3 Data and Methodology

## 3.1 Data Sources and Dataset

The target data are monthly partner-level imports of HS 271011, 271012, 271019 and 271020 from the UN Comtrade API (United Nations Statistics Division, 2026) for 43 candidate landlocked economies, January 2015 to August 2026 (140 months), retrieved on 2 November 2026; a second snapshot of 25 November served only to measure revisions. Release dates come from Comtrade availability listings, which give the date each reporter-month was first published. Table 2 gives each source's role; only Kyrgyzstan has independent validation of physical volumes.

Table 2. Data sources and their role in validation.

| Source | Role in the study | Coverage |
|---|---|---|
| UN Comtrade monthly partner records | Primary monthly physical import data: targets and supplier shares | All series, 2015-01 to 2026-08 |
| NSC (2026) Fuel and Energy Balance | Annual physical-volume validation; mean absolute difference 3.7% for gasoline over complete years since 2018 | Kyrgyzstan only, to 2024 |
| NSC import tables and monthly express reports | Import value validation | Kyrgyzstan only |
| Mirror trade statistics (Russian exports to the candidates, 2015-2021) and annual World rows | Record reconciliation | Candidate economies |
| U.S. Energy Information Administration (n.d.) Brent price, Bank for International Settlements exchange rates, International Monetary Fund consumer prices, Caldara and Iacoviello (2022) geopolitical risk index | Explanatory variables, lagged one or two months | Monthly, to 2026-09 |
| World Bank (n.d.) World Development Indicators | Descriptive only | Annual, to 2025 |
| Hand-coded event calendar (37 sourced events) | Shock features and an alternative label | 2015-2026 |

## 3.2 Data Processing and Validation

Fixed coverage rules (at least 120 observed months, 85% of the 140-month window, no gap above six months, data to June 2025 or later, a median of at least 100 tonnes a month) assign series to groups. The 22 evaluation series (11 gasoline, 11 distillates) come from 13 economies, including Kyrgyzstan, the only Central Asian economy with enough data (Table A1); adding training-only series gives 44 series from 22 economies (Table A2). Gasoline is HS 271011 plus 271012. Distillates (271019 plus 271020) are labelled "middle distillates including blends", not diesel, because six-digit codes do not separate diesel, jet fuel and fuel oil; for Kyrgyzstan the line includes fuel oil.

Cleaning rules (Figure 2) were fixed before modelling. Mass is net weight, or a kilogram quantity with plausible implied density; litres and value are never converted into mass, and totals sum partner rows. A Brent-deflated unit value below 0.5 times its centred 13-month median removes the mass (89 target series-months across all candidate series); an implausibly high unit value only raises a flag. Absent months are never filled.

![Figure 2. Data processing and validation workflow.](02_Research_Paper/draft 07.12.2026/working/figures/fig_workflow.png)

Import value for Kyrgyz gasoline agrees with the national table within 5% in 2022-2024. An independent review of unit values after the main evaluation found a blind spot in these checks: Bolivian middle distillates for January 2019 to December 2021 carry net weights about 1,000 times too small. Section 4.5 treats it.

## 3.3 Exploratory Data Analysis

Seasonality is uneven: Kyrgyz gasoline is seasonal (Kruskal-Wallis H = 33.9, p < 0.001) and Kyrgyz distillates are not (H = 11.2, p = 0.42). Series are volatile and barely co-move (robust standard deviation of monthly log change 0.39 for Kyrgyz gasoline against a panel median of 0.32; median pairwise correlation of year-on-year gasoline changes 0.04), structural breaks fall in every year of the window, and external indicators are weakly related to import changes (median correlations at most 0.13 in absolute value). Little shared movement limits what pooling can borrow.

## 3.4 Feature Engineering

Table 3 groups the features; Table B1 gives the full dictionary.

Table 3. Feature categories.

| Category | Features |
|---|---|
| Historical | 18 monthly lags, last visible value, mean of the last three, same-month values one and two years back, age of the last visible month, volatility |
| Supplier | Trailing 12-month HHI, largest-supplier share, Russia's share |
| Economic | Log Brent and its 3- and 12-month changes, 12-month changes of exchange rate and consumer prices, lagged unit value |
| Geopolitical and shock | Global and Russian geopolitical risk; counts of active or recent supply shocks and active demand shocks, from each event's announcement date |
| Temporal | Sine and cosine of the month, horizon indicator, product indicator |

The HHI in (1) is the sum of squared supplier shares:

$$ HHI(i,t) = sum_k s(k,i,t)^2 $$

where s(k,i,t) is supplier k's share of the mass imported by series i over the twelve months to t. Targets are measured relative to a series level, as in (2), so that one model can serve series of any size:

$$ z(i,tau,h) = log(1 + y(i,tau+h)) - l(i,tau) $$

where y is mass in tonnes, tau the forecast origin, h the horizon in months and l the mean of the last twelve visible log masses. Some look-ahead remains. The 12-month HHI window includes a month not yet released at the origin in 26 of the 861 shortfall cases (3.0%; 20 of them Kyrgyz), whereas the largest-supplier and Russian shares are single-month values of the last visible month. The fixed two-month consumer-price lag is shorter than the publication delay seen at the snapshot for 10 of 22 economies (Andorra has no monthly index). Nine of 37 events lack an announcement date and enter the information set from their start date. The unit-value feature uses visible months only, but the low-unit-value cleaning rule uses a centred median; it removed 31 months in the modelled series, none in an evaluation series during the test block. Supplier shares and unit values are final-vintage.

## 3.5 Forecasting Models

Nine models are compared (Table C1 gives settings). Five are local: the naive forecast, the seasonal naive, the 12-month mean, exponential smoothing (ETS) and a seasonal ARIMA (SARIMA). Four are learned: LightGBM (Ke et al., 2017), trained with the quantile objective either per series (local) or across the training pool (global), and two global networks, a residual multilayer perceptron (MLP) in the style of N-BEATS (Oreshkin et al., 2019) and a gated recurrent unit (GRU) network (Cho et al., 2014). Hyperparameters are fixed defaults with no tuning, and the MLP was chosen over the GRU as the neural candidate for H2 on the 2021-2022 calibration origins. The confirmatory H2 test therefore compares the MLP with global LightGBM; the GRU is reported only as an additional benchmark and enters no hypothesis test. Random forest, XGBoost, a temporal convolutional network, the full N-BEATS and the Temporal Fusion Transformer were not run, so conclusions about neural models concern these two networks only; LightGBM was run with a single seed while the networks average five.

## 3.6 Probabilistic Forecasting Framework

Every model outputs five quantiles (0.025, 0.10, 0.50, 0.90, 0.975) for horizons of one, three and six months and for the three-month total of months one to three. Learned models minimise the pinball loss in (3), for quantile level q:

$$ L(q) = max( q * (y - f(q)), (q - 1) * (y - f(q)) ) $$

where y is the outcome and f(q) the forecast quantile. Intervals are adjusted by conformalised quantile regression (Romano et al., 2019), separately for each model and task and pooled across series. At origin tau the conformity scores in (4) are computed for forecasts from the previous 24 origins whose targets had been released (at least 30 scores required):

$$ s = max( f(lo) - z, z - f(hi) ) $$

The 80% and 95% intervals are moved by the empirical conformal quantile of these scores, and quantiles are then sorted to remove crossings. A rolling window replaces the exchangeability assumption, as in conformal methods for time series (Xu & Xie, 2023; Zaffran et al., 2022).

## 3.7 Supply-Shortfall Risk Framework

The target is an import-shortfall signal built from recorded import volumes, not stocks, retail availability, physical supply disruption or consumption. For series i and month t, let Q be the mean of recorded imports over months t-2 to t and B a seasonal baseline, the mean of Q over the same three calendar months of the previous three years (missing years skipped). The signal in (5) is:

$$ S(i,t) = 1[ Q(i,t) / B(i,t) < 0.75 ] $$

The same rule fires when demand falls, stocks are drawn down, domestic refining replaces imports or a record is wrong. Thresholds of 0.70 and 0.80, a supply-side label that also requires a rising Brent-deflated unit value, and an event label based on documented supply-shortfall events serve as alternatives; the volume rule at 0.75 is primary.

No classifier is trained on these rare, noisy labels. The shortfall probability is read from the forecast distribution of the three-month mean, as in (6):

$$ p(i,tau) = Pr( Q(i,tau+3) < 0.75 * B(i,tau+3) | information at tau ) $$

where B(i,tau+3) is the baseline of months tau+1 to tau+3 computed from data visible at tau. The benchmark for H4 is the trailing 12-month HHI at the origin, with the largest-supplier share as a second benchmark. An exploratory Platt recalibration (rolling and fixed; Table C1), added after raw probabilities proved to overstate risk, is reported outside H1-H4; H4 uses the raw probability.

## 3.8 Evaluation Design and Statistical Testing

Evaluation uses 43 monthly rolling origins from January 2023 to July 2026. The test block starts in January 2023 as fixed in the approved protocol, after the 2021-2022 origins used only for the conformal step and for choosing the neural candidate; it ends in July 2026 because August 2026 was the latest month released at the snapshot, so cases without an observed outcome drop out. Training windows expand from the first origin (December 2016), and learned models refit every three origins. Time order cannot be shuffled: random splits would let future months train models that forecast the past and would break serial dependence. An observation is used at origin M only if its first-release date is on or before the end of M, so with publication lags a one-month-ahead forecast typically lies three to four months beyond the last visible observation. The design is pseudo-real-time with release-lag emulation on final-vintage values; revised values are shown at their first-release date. Public Comtrade does not expose earlier vintages, so the first-release evaluation promised in the proposal was not possible (see Stark & Croushore, 2002).

Point accuracy is measured by MASE (Hyndman & Koehler, 2006), as in (7):

$$ MASE = mean over cases of |y - f(0.5)| / d(i) $$

where d(i) is the in-sample mean absolute seasonal difference of series i, so 1.0 equals the historical error of a seasonal-naive forecast. Probabilistic accuracy uses pinball loss scaled like MASE and the coverage and width of 80% and 95% intervals; shortfall probabilities use PR-AUC (Saito & Rehmsmeier, 2015), the Brier score (Brier, 1950) against a constant base-rate forecast, and recall at an alert budget of 10% of forecast cases. Models are compared on the cases every model produced: 778 at h = 1, 738 at h = 3, 678 at h = 6 and 732 for the three-month total. Pairwise comparisons use every case both models produced with an observed outcome, for example 867 at h = 3 for H2 and the ablations (Table E3); the shortfall analysis needs all three months of the target window observed, which leaves 861 cases (Table A2).

Four tests are primary and confirmatory, Holm-adjusted (Holm, 1979): H1; the shock half of H2; H3; and H4 on the PR-AUC difference. As pre-specified, H4 named both PR-AUC and recall; the formal test was implemented on the PR-AUC difference, so PR-AUC is the confirmatory criterion and recall is reported descriptively. This clarifies the operationalisation and does not change the verdict. H1 to H3 use the Diebold-Mariano test with the Harvey-Leybourne-Newbold (HLN) correction (Diebold & Mariano, 1995; Harvey et al., 1997) on per-origin mean loss differences. Intervals for H1, H3 and H4 are 95% moving-block bootstrap intervals over origins (blocks of six, 2,000 resamples), and the H4 p-value is the share of resamples with a difference at or below zero. Shock windows are documented supply-shortfall events plus two months; H3 uses the nine evaluation series whose largest supplier held at least 70% of imports before 2023; H4 uses all 861 shortfall forecast cases (evaluation series and origins with an observed three-month outcome; Table A2). Everything else is exploratory and not Holm-adjusted: recall, strata by importer type (hand-assigned and unsourced), simple-forecast benchmarks, recalibration, ablations and sensitivity analyses.

Three features qualify the confirmatory tests. The H1 reference, local LightGBM, was the best local model on the Kyrgyz test cases, a selection that favours the reference and makes H1 conservative. Overlapping three-month windows make errors and labels serially dependent; the HLN correction and the block bootstrap address this only in part, and the 64 positives form only 28 episodes, so the effective sample for H4 is small. The H3 contrast also adds economic and unit-value features, so it bounds the joint supplier-and-shock contribution.

# 4 Results

## 4.1 Descriptive Statistics

Table 4 summarises monthly imports in thousand tonnes (kt) for observed months; the statistics are pooled over series-months, so large importers dominate them.

Table 4. Dataset overview: monthly recorded imports, January 2015 to August 2026 (kt; observed months only).

| Scope | Product | Series | Series-months | Observed | Missing | Mean | Median | SD |
|---|---|---|---|---|---|---|---|---|
| Evaluation set | Gasoline | 11 | 1,540 | 1,506 | 2.2% | 41.62 | 26.90 | 40.12 |
| Evaluation set | Distillates incl. blends | 11 | 1,540 | 1,515 | 1.6% | 117.06 | 73.07 | 117.66 |
| Kyrgyzstan | Gasoline | 1 | 140 | 133 | 5.0% | 43.48 | 42.27 | 17.34 |
| Kyrgyzstan | Distillates incl. blends | 1 | 140 | 133 | 5.0% | 60.74 | 59.49 | 25.38 |

Kyrgyzstan sits near the panel centre for gasoline (mean 43.48 kt a month against 41.62 kt) and well below it for distillates (60.74 against 117.06 kt). Kyrgyz annual gasoline imports changed by -12% to +28% between adjacent full years, and distillates rose to 894.4 and 1,080.2 kt in 2024 and 2025, partly because fuel oil sits in the same HS line (Figure 3).

![Figure 3. Monthly recorded imports of gasoline and distillates in Kyrgyzstan, 2015-2026, in thousand tonnes. Absent months are gaps, not zeros.](04_Experiments_and_Data/Figures/phase2/fig01_kyrgyz_monthly_imports.png)

## 4.2 Forecasting Performance

Table 5 reports MASE on the common cases (lower is better; 1.0 is the seasonal-naive scale); Table D1 adds the scaled CRPS for every horizon.

Table 5. Forecasting performance comparison: MASE by model and task, evaluation set, test origins 2023-2026.

| Model | h = 1 | h = 3 | h = 6 | Three-month total |
|---|---|---|---|---|
| Naive | 1.200 | 1.264 | 1.297 | 1.416 |
| Seasonal naive | 1.136 | 1.137 | 1.148 | 1.075 |
| 12-month mean | 0.947 | 0.989 | 1.036 | 1.006 |
| ETS | 0.964 | 0.983 | **0.990** | 1.148 |
| SARIMA | 1.007 | 1.059 | 1.069 | 1.335 |
| LightGBM, local | 0.974 | 0.982 | 1.011 | 1.009 |
| LightGBM, global | **0.929** | **0.976** | 1.015 | **0.981** |
| MLP, global | 1.017 | 1.064 | 1.121 | 1.049 |
| GRU, global | 1.032 | 1.092 | 1.154 | 1.072 |

![Figure 4. MASE by model and horizon in the evaluation set. A value of 1.0 equals the historical seasonal-naive error.](04_Experiments_and_Data/Figures/phase3/fig01_mase_by_model.png)

Global LightGBM has the lowest MASE at one month, three months and for the three-month total, but its lead is small (Figure 4); at h = 6 ETS is best. Apart from the naive forecast and SARIMA for the three-month total, every model scores between 0.929 and 1.154, so none beats the seasonal-naive scale by a wide margin, and the two networks are worse than the 12-month mean at every horizon. The ranking should not be over-read, because it does not survive the correction of one data error (Section 4.5). For Kyrgyzstan, a small case with 30 gasoline and 11 distillates cases at h = 3 (Table D4), local LightGBM (MASE 0.786) and ETS (0.843) are best for gasoline and global LightGBM is worse (1.041); for distillates, local LightGBM is best (0.904).

## 4.3 Probabilistic Forecast Evaluation

Table 6 reports probabilistic accuracy at h = 3 on the 738 common cases; pinball loss and width are scaled like MASE.

Table 6. Probabilistic forecast evaluation at h = 3 (nominal coverage 0.80 and 0.95).

| Model | Pinball | Coverage 80%, raw | Coverage 80% | Coverage 95%, raw | Coverage 95% | Width 80% |
|---|---|---|---|---|---|---|
| Naive | 1.795 | 0.791 | 0.840 | 0.946 | 0.991 | 23.304 |
| Seasonal naive | 2.460 | 0.825 | 0.875 | 0.946 | 0.985 | 30.984 |
| 12-month mean | 1.313 | 0.805 | 0.864 | 0.962 | 0.992 | 19.799 |
| ETS | 0.404 | 0.862 | 0.855 | 0.962 | 0.966 | 7.203 |
| SARIMA | 0.472 | 0.885 | 0.848 | 0.959 | 0.972 | 8.824 |
| LightGBM, local | 0.305 | 0.371 | 0.892 | 0.641 | 0.981 | 5.203 |
| LightGBM, global | **0.244** | 0.672 | 0.864 | 0.897 | 0.978 | **3.925** |
| MLP, global | 0.315 | 0.485 | 0.864 | 0.672 | 0.981 | 5.301 |
| GRU, global | 0.335 | 0.489 | 0.888 | 0.705 | 0.986 | 5.832 |

![Figure 5. Empirical interval coverage by model compared with the nominal levels, before and after the conformal adjustment.](04_Experiments_and_Data/Figures/phase3/fig02_coverage.png)

The raw intervals of the learned models are too narrow: they cover only 0.37 to 0.67 at the 80% level (Table 6, Figure 5). After the conformal step every model covers between 0.840 and 0.892 at 80% and between 0.966 and 0.992 at 95%, with a similar pattern at other horizons (Table D2), so adjusted intervals are conservative and err on the wide side; differences of a few points are within noise because cases overlap. Global LightGBM has the best pinball loss and the narrowest 80% interval. Shock windows are hard for every model, but it degrades least among the better ones: its MASE at h = 3 rises by 0.090 from normal to shock windows, against 0.257 for ETS (Table D3).

## 4.4 Shortfall Risk Detection and Hypothesis Testing

Table 7 gives the four pre-specified tests. Effects are relative changes of the first model against the second, positive when the first is better; p-values are one-sided and Holm-adjusted over the four primary tests (Table F1).

Table 7. Hypothesis testing results.

| Hypothesis | Comparison and criterion | Estimate (95% CI) | p (Holm) | Verdict |
|---|---|---|---|---|
| H1 | Global LightGBM against the best local model (local LightGBM), Kyrgyz MASE at h = 3; gain of at least 5% | -13.8% (-26.0% to +1.5%) | 1.000 | Not supported |
| H2 | MLP against global LightGBM, MASE at h = 3; not better overall, better in shock windows | Overall -12.0%; shock windows -12.1% (111 cases for this pair; 104 common to all models); intervals not reported | 1.000 | Not supported |
| H3 | Global against own-history LightGBM, pinball loss, nine high-concentration series; gain of at least 3% | +4.5% (-3.0% to +12.4%) | 0.490 | Not supported |
| H4 | Forecast probability against HHI, PR-AUC difference (confirmatory); recall at a 10% budget (descriptive) | PR-AUC 0.190 against 0.065, difference +0.125 (+0.058 to +0.271); base rate 0.074; recall 0.30 against 0.08 | < 0.001 | Supported, against HHI on PR-AUC only |

Global LightGBM was 13.8% worse than the best local model for Kyrgyzstan; the interval excludes the required 5% gain but contains zero and rests on two series. The MLP was worse overall, as H2 expects, but also 12.1% worse in shock windows, so the shock half fails on direction, not only power. H3 is not supported although its point estimate, +4.5%, exceeds the 3% threshold: the hypothesis required a gain distinguishable from chance, and the 95% interval (-3.0% to +12.4%) contains both zero and the threshold, with a one-sided p-value of 0.163 before and 0.490 after Holm adjustment. The estimate also falls to +0.4% after the Bolivian correction (Section 4.5). Extra information shows in the quantiles rather than the median (Table E3).

Of 861 forecast cases, 64 (7.4%) were import-shortfall signals under Q/B < 0.75. The HHI ranks them below the base rate of 0.074, and the largest-supplier share reaches a PR-AUC of only 0.090 (Figure 6). H4 is supported against the HHI on PR-AUC, with the qualifications in Table 8 and below.

![Figure 6. Precision-recall curves for next-three-month import-shortfall signals: forecast probability and HHI ranking.](04_Experiments_and_Data/Figures/phase3/fig03_shortfall_pr.png)

Table 8. Shortfall detection and robustness.

| Check | Forecast-based | Comparator | Reading |
|---|---|---|---|
| Primary label Q/B < 0.75 (64 positives): PR-AUC | 0.190 | HHI 0.065 | Higher PR-AUC; recall 0.30 against 0.08 |
| Q/B < 0.70 (45 positives): PR-AUC | 0.148 | HHI 0.048 | Same ordering; recall 0.31 against 0.09 |
| Q/B < 0.80 (95 positives): PR-AUC | 0.234 | HHI 0.089 | Same ordering; recall 0.25 against 0.06 |
| Raw probability, Brier score | 0.0806 | Base rate 0.0688 | Worse than a constant forecast; mean p 0.171 against 0.074 |
| Recalibrated, Brier (rolling / fixed) | 0.0697 / 0.0688 | Base rate 0.0688 | No Brier skill |
| Bolivian distillates dropped | H4 PR-AUC 0.220 against 0.064 | Main analysis 0.190 against 0.065 | All Holm verdicts unchanged; lowest MASE LightGBM / ETS / ETS / LightGBM |
| Bolivian 2019-2021 masked, models rebuilt | H4 PR-AUC 0.272 against 0.072 (base rate 0.091, 78 positives); H3 +0.4% | Main analysis H3 +4.5% | All Holm verdicts unchanged; ETS lowest MASE at h = 1, 3, 6 |

Discrimination and calibration are separate properties. The raw probabilities overstate risk about twofold, and recalibration removes most of the overstatement, but the largest Brier gain over the base rate, at the 0.80 threshold, is about 0.001. The forecast distribution tells us which series are more likely to show a signal, not reliably how likely one is (Table E2).

Four exploratory qualifications weaken the H4 result (Tables E1 and F2). Against simple forecasts, the PR-AUC of the LightGBM probability is higher by 0.025 to 0.040 than for the naive, seasonal naive, 12-month mean, SARIMA and persistence rules, but every interval includes zero, and ETS ranks signals slightly better on the 796 cases they share (0.226 against 0.198). The positives cluster: 64 positives form 28 episodes in 12 of the 22 series. In the 14 import-dominant series the HHI PR-AUC (0.066) is above the stratum base rate of 0.041, and the LightGBM probability is not significantly better (difference +0.028, 95% CI -0.052 to +0.122); the pooled finding that the HHI falls below the base rate comes from the 8 producer-or-refiner series (0.108 against a base rate of 0.128). These strata are hand-assigned and small, so the split describes the data and tests no mechanism. Finally, the advantage is not significant for the supply-side label (34 positives), and the event-calendar label is not independent validation because the same calendar supplies the shock features.

## 4.5 Robustness and Sensitivity Analysis

*Bolivian unit error.* The Bolivian distillates net weights are about 1,000 times too small for January 2019 to December 2021 (median monthly mass 128-201 t against 67-136 kt in other years; unit value about 420-620 thousand US dollars per tonne). The error passed cleaning because the density check applies only to the kilogram fallback and a high unit value only flags a record. The uncorrected run remains the main analysis: the protocol and cleaning rules were fixed before the test block was scored, and changing them after seeing results would be a data-dependent revision. The correction is therefore a sensitivity analysis, specified and logged before it was run, with two variants: (B) Bolivian distillates dropped from the evaluation without retraining, and (A) the 36 affected months masked as missing and all models rebuilt (Table E4; Bolivia is an evaluation economy for both products). Every Holm verdict is unchanged, and the sign of H4 is unchanged and stronger, on a label set with 78 positives under A, because masking changes the Bolivian baseline. Three results are sensitive. After masking, ETS has the lowest MASE at h = 1, 3 and 6 (at h = 3, ETS 0.979, local LightGBM 0.991, global LightGBM 0.995), so the point-accuracy ranking is not robust. The H3 estimate falls from +4.5% to +0.4%, so the estimated supplier-and-shock gain depends on that one series. And under A the exploratory gap between LightGBM and SARIMA becomes significant while the gap to the 12-month mean turns negative.

*Labels, vintage and ablations.* Against the event calendar, the volume label fired in 13 of 33 event-series pairs with data (39%), about what chance alone gives (12.8 expected), so volume labels are a weak proxy for supply stress. A second snapshot, 23 days after the first, changed 24 of 5,536 common months (0.43%) in mass, none of them Kyrgyz; this is a lower bound on lifetime revision. Removing one information source at a time from global LightGBM changes MASE by only -3.1% to +1.1%; the sources show their value in pinball loss (dropping external indicators or using own history only raises it by 3.6% to 3.7%, local instead of global training by 24.9%), in single untested runs (Table E3).

# 5 Discussion

## 5.1 Interpretation of Main Findings

Public customs data support useful but modest forecasts of monthly fuel imports: scaled errors for the better models stay near the seasonal-naive level, and the point-accuracy ranking is fragile. What survives the Bolivian correction (Section 4.5) is probabilistic and specific to one model: global LightGBM keeps the best pinball loss (0.244 against 0.289 for ETS after masking), while the other learned models fall level with or behind exponential smoothing. Conformal adjustment, not the learner, brings every model's intervals to at or above nominal coverage; the width may reflect conformity scores pooled over 44 series, which was not tested.

H1 (a global gain of at least 5% for Kyrgyzstan), H2 (a neural gain in shock windows) and H3 (a pinball gain of at least 3% from supplier and shock information) are not supported. These are null results from a small, heterogeneous panel with little co-movement and few shock cases, not proof that pooling, neural networks or supplier and shock information are useless; a model that fits the average can lose to one that fits each series.

H4 is supported on its confirmatory PR-AUC criterion, but narrowly: in the pooled sample the HHI fell below the base rate, so the bar was low; the gain over simple forecasts was not significant; and it rests largely on series provisionally classed as producers or refiners and on 28 episodes. Concentration describes slowly changing exposure, whereas a volume forecast picks up recent dynamics; this is an association, not a mechanism. The probabilities discriminate but are not calibrated: raw values overstated risk about twofold, and recalibrated ones had no Brier skill.

## 5.2 Comparison with Previous Studies

The result on concentration agrees in direction with the only earlier out-of-sample test found, in which concentration rankings fell below the base rate for disruption onsets in Korean imports (Kwon & Jeong, 2026). This study extends that comparison to physical fuel volumes, but it is not a replication: setting, goods, labels and alert budgets differ, so the shares of onsets caught are not comparable. On pooling, theory and simulation favour global models by default (Montero-Manso & Hyndman, 2021; Hewamalage et al., 2022); the Kyrgyz result runs against that default and is in line with evidence that pooling gains can reverse under strong heterogeneity (Yolusever, 2026), though the mechanism is not tested here. That small networks lost to boosting is what the tabular-data literature leads one to expect (Grinsztajn et al., 2022), and says nothing about the architectures not run. Fuel-demand studies report strong neural results (Sharma et al., 2024; Li et al., 2022) but forecast consumption, not recorded imports under publication lag.

## 5.3 Practical Implications for Kyrgyzstan and Other Landlocked Economies

For Kyrgyzstan the results caution against reading the signal as a shortage. National balances show domestic production supplying 2% to 5% of gasoline use in 2020-2023 but 23% in 2024, and year-end gasoline stocks equal to 4.5 months of use in 2022 and 2.0 in 2023 (NSC, 2026), so a 25% fall in three-month imports could be absorbed by stocks or offset by domestic output (which may itself rely on imported crude, not analysed here). Fuel oil also sits in the distillates line (0.2 kt in 2021, 176.3 kt in 2024 in the balance). The mid-2026 fuel crisis and export ban (Kun.uz, 2026; Kwan, 2026) cannot be evaluated, because June and July 2026 are absent from the customs data at the snapshot; the model neither caught nor missed it. At the October 2026 origin, outside the evaluated test block, Kyrgyz gasoline ranks second of the 36 modelled series with a forecast at that origin (raw probability 0.62, recalibrated 0.31); this is a watch-list item built on provisional months, not a probability of shortage.

For other landlocked importers, "landlocked" is a sampling frame: the evaluation set also contains European, South American and Caucasus economies, and with no non-landlocked comparison group nothing here shows that landlockedness changes forecast difficulty. Long release lags (Section 1.2) and missing monthly data mean the approach cannot yet be evaluated for most of Kyrgyzstan's neighbours.

## 5.4 Limitations

The target is an import-shortfall signal built from recorded volumes (Q/B < 0.75), not an observed supply shortfall; volume labels matched documented supply events no better than chance. Values are final-vintage, so accuracy and signal results may differ on first-release data, and some look-ahead remains in features (Section 3.4). Groups were screened on the full window, including the test block, and the importer types behind the strata are hand-assigned and unsourced. The confirmatory tests have low power: the 64 positives form 28 episodes in 12 series, the Kyrgyz comparisons rest on two series, and the 104 shock cases common to all models at h = 3 are few. The testing caveats of Section 3.8 and the model departures of Section 3.5 apply. Recalibration, simple-forecast benchmarks, strata and sensitivity analyses were added after the primary results were seen, and several protocol robustness checks were not run (leave-one-country-out beyond Kyrgyzstan, exclusion of the COVID-19 period, error analysis by country and season). Validation against national data exists for one country, partner country is the origin of the fuel and not its transit route, and similar unit-scale breaks may remain in unedited training series.

# 6 Conclusion

## 6.1 Main Findings

RQ1: training across countries did not improve Kyrgyz forecasts, and H1 (a gain of at least 5% over the best local model) is not supported. RQ2: the neural candidate (MLP) did not outperform global LightGBM, overall or in shock windows, so H2 is not supported; the GRU, an additional benchmark outside the test, was also weaker. RQ3: supplier and shock information did not clear the 3% pinball threshold, and H3 is not supported. RQ4: forecast-based shortfall screening discriminated better than the HHI (PR-AUC 0.190 against 0.065; base rate 0.074), so H4 is supported on its confirmatory criterion, with recall as a descriptive supplement; the gain was not significant against simple forecasts or on import-dominant series, and the probabilities discriminate but are not calibrated (Section 4.4). Conformal adjustment brings 80% coverage at three months to between 0.84 and 0.89. Correcting a Bolivian unit error changed no verdict, but it changed the ranking of point accuracy.

## 6.2 Scientific Contributions

The contribution is one of application and evaluation, as set out in Section 1.5, plus a sensitivity analysis showing how one unit error can reorder a point-accuracy ranking.

## 6.3 Policy Recommendations

First, monitor recorded fuel imports, use exponential smoothing or a 12-month mean for point forecasts and conformally adjusted quantile forecasts for intervals, which were sharpest for global LightGBM, and treat departures as a watch-list for follow-up; raw learner intervals were too narrow and need such an adjustment step. Second, do not present the signal as a forecast of shortage, and check it against stocks, domestic output and border or retail information before acting. Third, publish monthly fuel-import data faster and in more detail, and report fuel oil separately from diesel. Fourth, track fuel stocks and domestic production monthly, since only annual and year-end figures are available for Kyrgyzstan. Fifth, do not rely on a supplier-concentration index alone for short-run monitoring, since it was a weak ranking of near-term declines in the pooled panel, though this does not show that concentration is harmless, and check a country's own supply balance before trusting an import-based signal.

## 6.4 Future Research Directions

Evaluation on true first-release data, a rerun with LightGBM at several seeds, importer types sourced from supply balances and groups re-screened on pre-2023 data would address the main weaknesses. The signal should also be checked against independent evidence of physical shortages, such as stock, retail or border-crossing records, and compared with non-landlocked importers.

# Data and Code Availability

All data are public. The UN Comtrade API needs a free registered key, although a keyless preview endpoint exists; the snapshot used here holds 878 stored responses, kept unmodified with retrieval dates and SHA-256 hashes. Energy-price, geopolitical-risk, exchange-rate and price series and the national fuel and energy balance are available from the sources in Table 2. Raw responses are redistributed only as the providers' terms permit. The pipeline, configuration, rules fixed before evaluation with a dated decision log, evaluation code and a prototype risk monitor are in the project repository at [REPOSITORY URL].

# References

Agyekum, L., & Obese, O. (2026). *Forecasting in the fog: Real-time versus revised-data evidence on machine learning's edge over the Phillips curve* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2608.09033

Akhmetov, A. (2015). Measuring the security of external energy supply and energy exports demand in Central Asia. *International Journal of Energy Economics and Policy*. https://econjournals.com/index.php/ijeep/article/view/1244

Ang, B. W., Choong, W. L., & Ng, T. S. (2015). Energy security: Definitions, dimensions and indexes. *Renewable and Sustainable Energy Reviews, 42*, 1077-1093. https://doi.org/10.1016/j.rser.2014.10.064

Athukorala, P., & Hill, H. (2023). Trade policy in a 'double-landlocked' transition economy: Kyrgyzstan. *The World Economy, 46*(12), 3455-3471. https://doi.org/10.1111/twec.13416

Bergmeir, C., Hyndman, R. J., & Koo, B. (2018). A note on the validity of cross-validation for evaluating autoregressive time series prediction. *Computational Statistics & Data Analysis, 120*, 70-83. https://doi.org/10.1016/j.csda.2017.11.003

Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review, 78*(1), 1-3. https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2

Caldara, D., & Iacoviello, M. (2022). Measuring geopolitical risk. *American Economic Review, 112*(4), 1194-1225. https://doi.org/10.1257/aer.20191823

Chinn, M., Meunier, B., & Stumpner, S. (2026). Nowcasting world trade with machine learning: A three-step approach. *Journal of Forecasting, 45*(6), 2954-2968. https://doi.org/10.1002/for.70165

Cho, K., van Merriënboer, B., Gulcehre, C., Bahdanau, D., Bougares, F., Schwenk, H., & Bengio, Y. (2014). Learning phrase representations using RNN encoder-decoder for statistical machine translation. In *Proceedings of the 2014 Conference on Empirical Methods in Natural Language Processing* (pp. 1724-1734). https://doi.org/10.3115/v1/D14-1179

Diebold, F. X., & Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business & Economic Statistics, 13*(3), 253-263. https://doi.org/10.1080/07350015.1995.10524599

Economist.kg. (2026, July 22). *Fuel stocks for 1.5 months: Kyrgyzstan diversifies imports* [in Russian]. https://economist.kg/transport/2026/07/22/zapasy-gsm-diversifikaciya-importa.md

Enerdata. (2024, February 29). *Russia will impose a six-month ban on gasoline exports from March 2024*. https://www.enerdata.net/publications/daily-energy-news/russia-will-impose-six-month-ban-gasoline-exports-march-2024.html

Global Trade Alert. (2023). *Russia: Restriction on the export of motor gasoline and diesel fuel*. https://globaltradealert.org/state-act/77973-russia-restriction-on-the-export-of-motor-gasoline-and-diesel-fuel

Gneiting, T., Balabdaoui, F., & Raftery, A. E. (2007). Probabilistic forecasts, calibration and sharpness. *Journal of the Royal Statistical Society: Series B, 69*(2), 243-268. https://doi.org/10.1111/j.1467-9868.2007.00587.x

Gneiting, T., & Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. *Journal of the American Statistical Association, 102*(477), 359-378. https://doi.org/10.1198/016214506000001437

Grinsztajn, L., Oyallon, E., & Varoquaux, G. (2022). *Why do tree-based models still outperform deep learning on tabular data?* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2207.08815

Gupta, E. (2008). Oil vulnerability index of oil-importing countries. *Energy Policy, 36*(3), 1195-1211. https://doi.org/10.1016/j.enpol.2007.11.011

Harvey, D., Leybourne, S., & Newbold, P. (1997). Testing the equality of prediction mean squared errors. *International Journal of Forecasting, 13*(2), 281-291. https://doi.org/10.1016/S0169-2070(96)00719-4

Hewamalage, H., Bergmeir, C., & Bandara, K. (2022). Global models for time series forecasting: A simulation study. *Pattern Recognition, 124*, 108441. https://doi.org/10.1016/j.patcog.2021.108441

Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*(2), 65-70. https://www.jstor.org/stable/4615733

Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting, 22*(4), 679-688. https://doi.org/10.1016/j.ijforecast.2006.03.001

Intarasat, U., Bootwisas, N., & Marupanthorn, P. (2026). *VP-OilEx-STFN: Structural-gated mixed-frequency nowcasting for oil export prediction in Norway and Thailand* [Preprint]. Research Square. https://doi.org/10.21203/rs.3.rs-9995316/v1

International Energy Agency. (2022). *Kyrgyzstan 2022: Energy policy review*. https://www.iea.org/reports/kyrgyzstan-2022

Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. In *Advances in Neural Information Processing Systems 30* (pp. 3146-3154).

Khan, A., & Wyrwa, A. (2025). An early warning system for renewable energy supply shortfalls in Europe using integrated machine learning and spatiotemporal energy data. In *2025 14th International Conference on Renewable Energy Research and Applications (ICRERA)* (pp. 1344-1350). IEEE. https://doi.org/10.1109/ICRERA66237.2025.11283745

Kun.uz. (2026, July 15). *Kyrgyzstan imposes indefinite ban on fuel exports to prevent shortages*. https://kun.uz/en/news/2026/07/15/kyrgyzstan-imposes-indefinite-ban-on-fuel-exports-to-prevent-shortages-ea7730

Kwan, S. (2026, July). *Kyrgyzstan fuel crisis: Bishkek relaxes fuel import rules to ease supply pressures*. The Times of Central Asia. https://timesca.com/kyrgyzstan-fuel-crisis-import-rules/

Kwon, M., & Jeong, D. (2026). Dynamic trade flow indicators outperform import concentration in supply disruption early warning for a maritime-dependent economy. *Frontiers in Marine Science, 13*, 1956773. https://doi.org/10.3389/fmars.2026.1956773

Li, Z., Zhou, B., & Hensher, D. A. (2022). Forecasting automobile gasoline demand in Australia using machine learning-based regression. *Energy, 239*, 122312. https://doi.org/10.1016/j.energy.2021.122312

Montero-Manso, P., & Hyndman, R. J. (2021). Principles and algorithms for forecasting groups of time series: Locality and globality. *International Journal of Forecasting, 37*(4), 1632-1653. https://doi.org/10.1016/j.ijforecast.2021.03.004

National Statistical Committee of the Kyrgyz Republic. (2026). *Fuel and energy balance, 2024 edition*. https://stat.gov.kg/ru/publications/toplivno-energeticheskij-balans/

Oreshkin, B. N., Carpov, D., Chapados, N., & Bengio, Y. (2019). *N-BEATS: Neural basis expansion analysis for interpretable time series forecasting* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.1905.10437

Romano, Y., Patterson, E., & Candès, E. J. (2019). *Conformalized quantile regression* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.1905.03222

Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLoS ONE, 10*(3), e0118432. https://doi.org/10.1371/journal.pone.0118432

Santi, V. M., Wahyu, R., & Hadi, I. (2023). Forecasting the value of Indonesia's oil and gas imports using seasonal autoregressive integrated moving average model. *BAREKENG: Jurnal Ilmu Matematika dan Terapan, 17*(4), 2047-2058. https://doi.org/10.30598/barekengvol17iss4pp2047-2058

Sharma, A. M., Baby, S., & Raghu, V. (2024). Forecasting high speed diesel demand in India with econometric and machine learning methods. *International Journal of Energy Economics and Policy, 14*(1), 496-506. https://doi.org/10.32479/ijeep.15572

Sizza, H., Nyangarika, A., & Kivevele, T. (2025). Determinants of petroleum product import demand in Tanzania: A time series analysis using ARDL and ECM approaches. *Quality & Quantity, 60*(1), 995-1021. https://doi.org/10.1007/s11135-025-02268-7

Stark, T., & Croushore, D. (2002). Forecasting with a real-time data set for macroeconomists. *Journal of Macroeconomics, 24*(4), 507-531. https://doi.org/10.1016/S0164-0704(02)00062-9

Tashman, L. J. (2000). Out-of-sample tests of forecasting accuracy: An analysis and review. *International Journal of Forecasting, 16*(4), 437-450. https://doi.org/10.1016/S0169-2070(00)00065-0

U.S. Energy Information Administration. (n.d.). *Europe Brent spot price FOB, daily*. https://www.eia.gov/dnav/pet/hist/RBRTEd.htm

United Nations Statistics Division. (2026). *UN Comtrade*. https://comtrade.un.org/

Veselinović, M., & Radukić, S. (2021). Measuring supply concentration on the Serbian oil and oil derivates market by Herfindahl-Hirschman index. *Facta Universitatis, Series: Economics and Organization*, 343. https://doi.org/10.22190/FUEO201005025V

Wang, Q., Tang, H., Yuan, X., Wang, M., Xiao, H., & Ma, Z. (2018). An early warning system for oil security in China. *Sustainability, 10*(1), 283. https://doi.org/10.3390/su10010283

World Bank. (n.d.). *World development indicators*. https://api.worldbank.org/v2/

World Trade Organization. (2021). Landlocked developing countries and trade bottlenecks. In *Easing trade bottlenecks of landlocked developing countries* (pp. 5-6). https://doi.org/10.30875/9789287053305-003.zhtml

Xu, C., & Xie, Y. (2023). Conformal prediction for time series. *IEEE Transactions on Pattern Analysis and Machine Intelligence, 45*(10), 11575-11587. https://doi.org/10.1109/TPAMI.2023.3272339

Yolusever, A. (2026). Pooling beats structure on short annual panels: Parameter sharing and the forecast accuracy of evolutionary models for compositional time series. *Forecasting, 8*(5), 89. https://doi.org/10.3390/forecast8050089

Zaffran, M., Dieuleveut, A., Féron, O., Goude, Y., & Josse, J. (2022). *Adaptive conformal predictions for time series* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2202.07282

Zhu, H. (2023). Oil demand forecasting in importing and exporting countries: AI-based analysis of endogenous and exogenous factors. *Sustainability, 15*(18), 13592. https://doi.org/10.3390/su151813592
