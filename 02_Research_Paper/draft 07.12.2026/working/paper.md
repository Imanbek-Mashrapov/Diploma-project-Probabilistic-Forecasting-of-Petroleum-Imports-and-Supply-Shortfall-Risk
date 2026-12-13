# Probabilistic Forecasting of Petroleum Imports and Supply-Shortfall Risk in Landlocked Economies: Evidence from Kyrgyzstan

## Authors and Affiliations
Iman Mashrapov, Department of Applied Mathematics and Informatics, Faculty of Engineering and Informatics, Ala-Too International University, Bishkek, Kyrgyzstan
[Supervisor name, title], Department of Applied Mathematics and Informatics, Faculty of Engineering and Informatics, Ala-Too International University, Bishkek, Kyrgyzstan
Corresponding e-mail: [e-mail]

## Abstract
Landlocked economies import refined fuel over few routes from few suppliers, and their customs statistics appear months late. We ask whether monthly imports of gasoline and of middle distillates, and the probability of an import-shortfall signal (a three-month mean of recorded imports below 75% of its seasonal baseline, not an observed physical shortage), can be forecast out of sample with calibrated intervals from public data. Using UN Comtrade records for 44 series from 22 landlocked economies, with Kyrgyzstan as the detailed case, we evaluate nine statistical, gradient-boosting and neural models on 22 series over 43 monthly origins, January 2023 to July 2026. The design is pseudo-real-time: release dates decide what is visible, but values are final-vintage. Point accuracy differs little across the better models, and exponential smoothing is the most accurate once a data error is corrected. After conformal adjustment, 80% intervals at three months cover between 0.84 and 0.89 of outcomes. Three of four pre-specified hypotheses are not supported: global training did not reduce Kyrgyz error, neural networks were not better in shock windows, and supplier and shock information did not clear its threshold. Forecast-based screening ranked signals better than the Herfindahl-Hirschman index (precision-recall area 0.190 against 0.065; base rate 0.074), but was not significantly better than simple forecasts or on import-dominant series. Raw probabilities overstate risk, and recalibrated ones show no Brier skill. The signal is a watch-list device, not a shortage probability.

## Keywords
petroleum imports; probabilistic forecasting; import-shortfall signal; landlocked economies; supplier concentration; Kyrgyzstan

## List of Abbreviations
| Abbreviation | Meaning |
|---|---|
| ARDL | Autoregressive distributed lag |
| CI | Confidence interval |
| CPI | Consumer price index |
| CRPS | Continuous ranked probability score |
| ETS | Exponential smoothing (error, trend, seasonal) state-space model |
| GRU | Gated recurrent unit |
| HHI | Herfindahl-Hirschman index |
| HLN | Harvey-Leybourne-Newbold correction of the Diebold-Mariano test |
| HS | Harmonized System of commodity classification |
| IEA | International Energy Agency |
| kt | Thousand tonnes |
| LightGBM | Light gradient boosting machine |
| MAE | Mean absolute error |
| MASE | Mean absolute scaled error |
| MLP | Multilayer perceptron |
| NSC | National Statistical Committee of the Kyrgyz Republic |
| N-BEATS | Neural basis expansion analysis for time series |
| M5 | Fifth Makridakis forecasting competition |
| OECD | Organisation for Economic Co-operation and Development |
| PELT | Pruned exact linear time change-point method |
| PIT | Probability integral transform |
| PR-AUC | Area under the precision-recall curve |
| Q/B | Ratio of recent three-month imports to their seasonal baseline |
| RMSE | Root mean squared error |
| RQ | Research question |
| SARIMA | Seasonal autoregressive integrated moving average |
| STL | Seasonal-trend decomposition based on loess |
| WAPE | Weighted absolute percentage error |

# 1 Introduction

## 1.1 Research Background

A landlocked country receives its refined fuel across at least one neighbouring territory, usually by rail or road, and often from one or two suppliers. A refinery outage or an export restriction upstream can therefore change what reaches the border within weeks. Kyrgyzstan illustrates the case. It has small domestic oil and gas resources and relies on imports of oil and oil products (International Energy Agency [IEA], 2022). The national Fuel and Energy Balance (National Statistical Committee of the Kyrgyz Republic [NSC], 2026) puts net import dependency, defined as imports minus exports divided by domestic use, at 0.77 for gasoline and 0.86 for diesel in 2024. Press reports describe Russia as the main supplier of fuel and lubricants (Kun.uz, 2026) and put its share of annual needs at about 95% historically (Economist.kg, 2026).

Supplier policy is the main documented external risk. Russia banned gasoline and diesel exports from 21 September 2023 (Global Trade Alert, 2023) and announced a six-month gasoline export ban from March 2024 that exempted Kyrgyzstan and other members of the Eurasian Economic Union (Enerdata, 2024). A Kyrgyz press report in 2025 repeated that such a ban was not expected to affect Kyrgyz supply because of an intergovernmental agreement (24.kg, 2025). A paper exemption does not show that physical deliveries stayed unchanged; that is a question for data. In July 2026 Kyrgyzstan itself banned fuel exports to prevent shortages (Kun.uz, 2026), and a second report put reserves at about 1.5 months against an official aim of at least 2.5 months (Economist.kg, 2026). These items are news reports. They describe the setting and are not measurements.

## 1.2 Problem Statement

For a planner in such a country the practical question is not only how much fuel will be consumed but how much will cross the border next month, and how likely it is that the amount falls well below normal. Two things make that hard to answer. First, customs statistics describe the past: monthly records reach public databases after a lag that differs by reporting country, and for 8 of the 22 countries in the panel the median lag is 200 days or more. Second, planners lack a tested forward-looking signal. Supplier-concentration indices describe the origin mix but give no probability of a fall, and demand-forecasting models answer a different question.

The problem addressed here is therefore to produce a calibrated, probabilistic forecast of monthly recorded imports of refined products for landlocked economies, and to derive from it an import-shortfall signal: the probability that recorded imports over the next three months fall below a stated reference level. Stocks, domestic production, re-exports, recording errors and timing can separate such a decline from a physical shortage, and the study does not observe retail availability.

## 1.3 Research Gap

Section 2 reviews the evidence. In short, no study was found that gives a calibrated, release-lag-aware probabilistic benchmark for monthly physical imports of refined products in landlocked economies, or that compares forecast-based screening with concentration screening outside the Korean case of Kwon and Jeong (2026). The gap is one of application and evaluation, not of method, and absence from the searches behind this paper does not prove absence from the literature.

## 1.4 Research Objectives and Questions

The aim is to determine whether monthly imports of refined petroleum in landlocked economies, and the risk of an import-shortfall signal, can be forecast out of sample with calibrated uncertainty using only information public on each forecast date, and under what conditions globally trained neural models improve on gradient boosting and simple baselines. The objectives are to build an audited, reproducible monthly panel from UN Comtrade; to define a shortfall target; to compare baseline, tree-based and neural models under rolling-origin evaluation that respects publication lags; to measure by ablation the value of pooling, supplier structure and shock information; and to calibrate the forecast distributions and compare the resulting warnings with concentration screening.

Four research questions, each with a hypothesis fixed before any model was trained, structure the evaluation.

- **RQ1.** Does training one model across countries improve forecasts for Kyrgyzstan against local models? **H1:** global models reduce the Kyrgyz mean absolute scaled error (MASE) by at least 5% relative to the best local model at a three-month horizon.
- **RQ2.** Do global neural models outperform gradient boosting, in normal and in shock periods? **H2:** they do not outperform LightGBM overall, but do in documented shock windows.
- **RQ3.** Do supplier structure and documented shocks add predictive value beyond a series' own history? **H3:** adding them reduces pinball loss by at least 3% for series with high supplier concentration.
- **RQ4.** Can calibrated probabilistic forecasts warn of shortfalls better than screening by supplier concentration? **H4:** the forecast-based shortfall probability achieves a higher PR-AUC, and higher recall at a fixed alert budget, than a ranking by the Herfindahl-Hirschman index (HHI).

All four are tested at the 5% level with Holm's (1979) correction. H4 is tested on the PR-AUC difference; recall is reported descriptively. Hypotheses that are not supported are reported with the same prominence as those that are.

## 1.5 Research Contributions

The study provides a reproducible route from raw customs records to a monthly physical target, with every observation tagged by its release date so that each forecast can be replayed as of its origin, and validated against the national energy balance for Kyrgyz gasoline. It benchmarks nine statistical, tree-based and neural models on a panel of landlocked economies for point accuracy, interval coverage and probabilistic loss. And it reports an out-of-sample comparison of forecast-based screening and concentration screening as a short-run import-shortfall signal, extending the design of Kwon and Jeong (2026) to physical fuel volumes. The findings are mostly negative or qualified: H1, H2 and H3 are not supported, and H4 is supported against the HHI only.

# 2 Related Work

## 2.1 Petroleum Import Forecasting

Petroleum forecasting is mostly about demand, not physical imports. Gasoline demand has been forecast with machine-learning regression in Australia (Li et al., 2022), diesel demand in India with a neural autoregression that had the lowest error among the methods compared (Sharma et al., 2024), and annual oil demand across 30 countries with support vector regression using contemporaneous macroeconomic inputs (Zhu, 2023). Studies of imports are mostly explanatory or based on value data: autoregressive distributed-lag and error-correction models for Tanzania examine the determinants of petroleum-product import demand rather than out-of-sample forecasts (Sizza et al., 2025), and further work covers petroleum imports of Nepal (Pradhan et al., 2023), the value of Indonesia's oil and gas imports (Santi et al., 2023) and imports of OECD members and Iran (Khajoui et al., 2024). Trade forecasting more broadly has moved toward graph-based and neural models (Ma et al., 2024; Sellami et al., 2024; Zhao et al., 2026).

Work closer to the present design uses monthly data with timely inputs. Regression-based machine learning outperformed tree-based and traditional methods in nowcasting aggregate world trade (Chinn et al., 2026), and a release-calendar-aware network nowcasts oil exports of Norway and Thailand (Intarasat et al., 2026, a preprint). The evidence concentrates on single countries, annual or value data, point forecasts and demand. No study reviewed here pools landlocked importers.

## 2.2 Probabilistic Time-Series Forecasting

Whether to train one model across many series or one per series is a long-standing question. A global model is not more restrictive than a local one in theory (Montero-Manso & Hyndman, 2021), and simulations suggest that global models cope with many short series and that gradient boosting can match recurrent networks at lower cost (Hewamalage et al., 2022). Cross-learning has been compared systematically (Semenoglou et al., 2021), tree-based global models did well in the M5 competition (Januschowski et al., 2022; Makridakis et al., 2022), and trees often outperform deep networks on tabular data (Grinsztajn et al., 2022, a preprint). The benefit depends on how similar the series are: on short cross-country annual panels, pooling reduced error by 15% to 28% against country-specific estimation, but the gain reversed under strong heterogeneity (Yolusever, 2026). None of this concerns monthly refined-fuel imports.

A probabilistic forecast should be calibrated and as sharp as possible (Gneiting et al., 2007) and scored with strictly proper rules (Gneiting & Raftery, 2007). Conformalised quantile regression adjusts quantile forecasts without distributional assumptions (Romano et al., 2019, a preprint), and extensions treat time series, where exchangeability fails (Xu & Xie, 2023; Zaffran et al., 2022, a preprint). Evaluation design matters as much. Rolling origins respect time order (Tashman, 2000), cross-validation that ignores it can mislead for autoregressive models (Bergmeir et al., 2018), and errors are best compared on a scaled basis (Hyndman & Koehler, 2006). Results can change when forecasts use only the data available at the time (Stark & Croushore, 2002; Croushore, 2006), including under data revision (Agyekum & Obese, 2026, a preprint whose machine-learning gain, confined to boosting, survived real-time data). Customs data bring problems of their own, such as statistical imbalance in UN Comtrade (Hu et al., 2022) and mirror discrepancies affected by sanctions (Golovanova et al., 2026). Comtrade does not publish full vintage histories, so a study can respect release dates but cannot reconstruct first-release values.

## 2.3 Energy Supply Security

Energy security has many definitions and indicators (Ang et al., 2015), and most import-focused measures combine supplier shares, supplier risk and vulnerability: an oil vulnerability index (Gupta, 2008), diversification measures for the European Union and for oil and gas supplies (Le Coq & Paltseva, 2009; Cohen et al., 2011), the IEA's model of short-term energy security (Jewell, 2011), an early-warning system for oil security in China (Wang et al., 2018) and simulations of oil trade-network resilience (Chen et al., 2025). The Herfindahl-Hirschman index of supplier shares is the common core; a study of the Serbian market, which is landlocked, applies it to oil and its derivatives (Veselinović & Radukić, 2021). As a predictor the HHI has three limits. It describes the origin mix and says nothing about whether, when or how far volumes will fall. It is share-based, so it misses a fall in total volume that leaves shares unchanged, and it scores a single stable-contract supplier as risky. And it gives a ranking, not a probability.

Research on landlocked countries centres on trade costs, transit and connectivity (World Trade Organization, 2021; Athukorala & Hill, 2023, who describe Kyrgyzstan as a double-landlocked transition economy). Energy-security work on the region is mostly descriptive or index-based, for example an index of external supply security for Central Asia (Akhmetov, 2015) and a study of hydropower in Kyrgyzstan and Tajikistan (Kosowska & Kosowski, 2022); sanctions after 2022 rerouted trade into Russia through the Caucasus and Central Asia (Chupilkin et al., 2023). No forecasting study of landlocked fuel importers as a group was found.

Disruption research is mostly about crude oil, prices and large importers. Extreme-value and copula models describe the tail risk of oil and gas supply disruptions (Gülpınar & Katata, 2013). Geopolitical risk is measured by a news-based index (Caldara & Iacoviello, 2022), and its links with energy imports are explanatory: a shock lowers China's energy import volumes in the short run (Lin & Zhang, 2025) and raises the hazard that energy-import relationships end (Peng et al., 2025). For refined products, a 2026 working paper finds that crack spreads rose more where prewar import dependence was higher (Luong, 2026). Disruption to refined fuels starts in the supplier's refineries and export policy, which a global risk index does not capture, and an exemption need not protect physical supply. Public monitoring tools, such as the IEA Oil Market Report (IEA, 2026a), the emergency-stock system (IEA, 2026b), the Joint Organisations Data Initiative (JODI, 2026) and UN Comtrade (United Nations Statistics Division, 2026), serve market balance, preparedness or data collection; none of the pages checked offers a forward distribution of one country's monthly imports of a product.

## 2.4 Supply-Shortfall Risk Assessment

Two bodies of work come near the problem of forecasting a fall in imports. The first is early-warning research. Kwon and Jeong (2026) test, out of sample, whether import concentration or dynamic trade-flow indicators better anticipate supply disruptions in Korean product-level imports. Concentration rankings performed below the base rate for disruption onsets, while gradient-boosted rankings of trade-flow indicators captured about 31% of onsets with a median lead of nine months. That is one maritime, non-fuel-specific economy, and the study does not model publication lags. Outside petroleum, probabilistic warnings that combine boosted forecasts with a classifier have been built for renewable-energy supply shortfalls in Europe (Khan & Wyrwa, 2025), using hourly electricity data.

The second is probabilistic forecasting of fuel demand, where output is rare: a preprint applies quantile regression to aviation-fuel demand (Salim, 2026). None of these studies, as far as their abstracts or texts show, reports interval coverage or calibration for petroleum imports or fuel demand. This study uses a hand-coded event calendar both as a source of features and as a weak check on labels.

## 2.5 Comparative Analysis and Research Gap

Table 1 compares the studies closest to the present design.

Table 1. Comparison of the most relevant studies.

| Study | Setting and target | Method | Probabilistic output | Release lags handled | Relevance |
|---|---|---|---|---|---|
| Zhu (2023) | 30 countries, annual oil demand | Statistical models, support vector regression | No | No | Pooled panel, but demand and annual |
| Sharma et al. (2024) | India, monthly diesel demand | ARIMA-type models, neural networks | No | No | Monthly fuel, demand not imports |
| Sizza et al. (2025) | Tanzania, petroleum import demand | ARDL, error correction | No | No | Import determinants, explanatory |
| Kwon & Jeong (2026) | Korea, monthly product imports, disruption onset | Gradient boosting against concentration | Rankings, precision-recall | Not modelled | Nearest prior study for H4 |
| Intarasat et al. (2026) | Norway, Thailand, oil exports | Deep network | No | Yes (preprint) | Release-calendar masking |
| Chinn et al. (2026) | World trade, monthly | Machine-learning nowcasting | No | Real-time design (from abstract) | Real-time machine learning for trade |
| Yolusever (2026) | Cross-country annual panels | Pooled and shrunk models | No | No | Pooling gain reverses with heterogeneity |
| Khan & Wyrwa (2025) | Europe, hourly renewable shortfall | Boosting plus classifier | Yes (alarm) | No | Probabilistic warning template |
| Akhmetov (2015) | Central Asia, oil security | Indices | No | No | Regional descriptive baseline |

The review points to an application and evaluation gap. Petroleum import and fuel-demand forecasting is single-country, mostly annual or value-based and reports point forecasts; supply-security indices, including the HHI, are descriptive, and the one out-of-sample test found reports concentration below the base rate in a maritime, non-fuel setting. Calibration, conformal methods and release-date-aware evaluation are mature in general forecasting and rare in petroleum trade. In the searches behind this paper, no study provides a calibrated, release-lag-aware probabilistic benchmark for monthly physical imports of refined products in landlocked economies. The methods used here are existing ones.

# 3 Data and Methodology

## 3.1 Data Sources and Collection

The target data are monthly partner-level imports by six-digit Harmonized System (HS) code from the UN Comtrade API (United Nations Statistics Division, 2026). They cover 43 candidate landlocked reporting economies, drawn from the UN list of landlocked developing countries plus European landlocked states with reliable reporting. The analysis window runs from January 2015 to August 2026, which is 140 months. The four target lines are HS 271011, 271012, 271019 and 271020; headings 2709 (crude), 2710 and 2711 were pulled for context and reconciliation only. The data were retrieved on 2 November 2026, and a second snapshot of 25 November 2026 was used only to measure revisions. Release dates come from Comtrade availability listings, which give the date on which each reporter-month was first published.

Covariates and validation sources are listed in Table 2. Annual series (World Bank indicators, the national energy balance) are used for validation and description only; they never enter the features, and annual values are never spread across months. The Joint Organisations Data Initiative database was not used because it holds no data for Kyrgyzstan, Uzbekistan, Turkmenistan or Mongolia.

Table 2. Data sources.

| Source | Content | Use | Period and frequency |
|---|---|---|---|
| UN Comtrade, partner-level records | Imports by HS six-digit line, mass, value, partner | Targets, supplier shares | 2015-01 to 2026-08, monthly |
| UN Comtrade, World rows and availability listings | Aggregate imports; release dates | Audit, fallback totals, visibility | Same |
| UN Comtrade annual, mirror exports of Russia | Annual world imports; partner-side records | Validation only | 2015-2025; 2015-2021 |
| U.S. Energy Information Administration (n.d.) | Europe Brent spot price | External indicator (lag 1 month) | Monthly, to 2026-09 |
| Caldara and Iacoviello (2022) geopolitical risk index | Global and Russia components | External indicator (lag 1 month) | Monthly, to 2026-09 |
| Bank for International Settlements | Exchange rates | External indicator (lag 2 months) | Monthly, to 2026-09 |
| International Monetary Fund | Consumer price index | External indicator (lag 2 months) | Monthly, to 2026 |
| World Bank (n.d.) World Development Indicators | GDP, population, industry share | Description only | Annual, to 2025 |
| NSC (2026) Fuel and Energy Balance, 2024 edition | Production, imports, exports, stocks | Validation and dependency (Kyrgyzstan only) | Annual, to 2024 |
| NSC import tables | Imports of main commodities, value | Value validation | Annual, 1994-2025 |
| Hand-coded event calendar | 37 documented supply and demand events | Shock features; label check | 2015-2026 |

## 3.2 Dataset Description

Series are assigned to groups by fixed rules applied to the full window. A series in the evaluation set needs a target product, at least 120 observed months, at least 85% coverage of the 140-month window, no gap longer than six months, data reaching June 2025 or later, at least 84 months with supplier information, a median of at least 100 tonnes a month, and exports below half of imports. A training-only series needs at least 84 observed months and supplier months and the same minimum size. All remaining series are described but not modelled. Of the 43 candidate economies, 34 report any monthly mass.

The evaluation set holds 22 series, 11 of gasoline and 11 of distillates including blends, from 13 countries: Andorra, Armenia, Azerbaijan, Bolivia, Czechia, Hungary, Kyrgyzstan, Luxembourg, Moldova, North Macedonia, Paraguay, Serbia and Switzerland. Adding the training-only series gives a pool of 44 series from 22 countries, the nine added countries including Kazakhstan and Uzbekistan. Kyrgyzstan is the only Central Asian country in the evaluation set; Tajikistan and Turkmenistan have no monthly data. Gasoline is HS 271011 plus 271012. Distillates are HS 271019 plus 271020, labelled "middle distillates including blends" and never "diesel", because six-digit codes cannot separate diesel, jet fuel and fuel oil. For Kyrgyzstan this line also contains fuel oil (Section 5.3).

Table 3 shows what the 140 months contain. Absent months are not interpolated and not filled with zero.

Table 3. Series-months by status, January 2015 to August 2026.

| Status | Evaluation set (22 series, 3,080 series-months) | Training pool (44 series, 6,160 series-months) |
|---|---|---|
| Observed (mass present) | 3,021 (98.1%) | 5,549 (90.1%) |
| Outside the reporting span | 23 (0.75%) | 462 (7.5%) |
| Reporting interruption | 15 (0.49%) | 110 (1.8%) |
| Mass rejected by the unit-value check | 18 (0.58%) | 33 (0.54%) |
| No record in a published month | 2 (0.06%) | 3 (0.05%) |
| Value reported, mass missing | 1 (0.03%) | 3 (0.05%) |

Validation against national sources was possible for Kyrgyzstan only. Comtrade gasoline mass differs from the NSC energy balance by a mean absolute 3.7% over the complete years 2018 and 2020-2024, with annual ratios of 0.89 to 1.02; the ratios for 2016 and 2017 are lower (0.72 and 0.82). Gasoline import value agrees with the national table within 5% in 2022-2024, and the 2025 ratio is 0.78. Partner rows with mass cover at least 90% of import value in 99.4% of the series-months checked. Kyrgyzstan has 133 of 140 months observed for each product.

## 3.3 Data Preprocessing and ETL

The cleaning rules were fixed before modelling and logged with their reasons. Mass is the net weight when positive. Otherwise a quantity field is used, but only when its unit is kilograms and any volume on the same row implies a plausible density (0.68 to 0.80 kg/L for gasoline, 0.60 to 1.05 for other products). Litres and trade value are never converted into mass. Monthly totals are sums of partner rows; the World row is a check or a labelled fallback and is never added to them. Heading 2710 is never summed with its six-digit lines, and crude is never combined with refined products. Across the research dataset, 135,970 partner rows were summed, the World row served as a fallback in 578 series-months, a kilogram quantity replaced an empty net weight in 1,822 rows, and the density test rejected three quantities.

A unit-value check guards against overstated mass. Each month's Brent-deflated unit value is compared with its centred 13-month median; a value below 0.5 times the median removes the mass but keeps the record (89 series-months), and a value above 2.0 only raises a flag. Values must also lie in product bands (gasoline 150 to 4,000 US dollars per tonne; distillates 150 to 6,000). Outliers beyond four robust standard deviations on log mass are flagged but kept, because shocks are the object of study. The centred median looks at later months, but it affected no test month and 18 historic months.

The checks have a blind spot. The density test applies only to the kilogram-quantity fallback, so a net weight reported in the wrong unit can pass. Bolivian distillates are about 1,000 times too small in 2019-2021, and similar breaks appear in some training series. The data were not edited. A sensitivity analysis, specified and logged before it was run but after the error was found, either drops Bolivian distillates from the evaluation or masks the affected months and reruns all models (Section 4.7).

*Visibility and design label.* An observation of month *t* is visible at forecast origin *M* only if its first-release date is on or before the last day of *M*. Brent and the geopolitical indices are shifted by one month and exchange rates and consumer prices by two, and a shock enters the information set only from its announcement date. In this study, because of publication lag, a one-month-ahead forecast typically lies three to four months beyond the last visible observation. The design is pseudo-real-time with release-lag emulation, not real-time (see Stark & Croushore, 2002, on real-time evaluation in general). Values are those of the latest snapshot. The release date belongs to the reporter-month, not to the current record, so a revised value, in about 51% of reporter-months that were re-released, is shown at its first-release date. The approved proposal promised evaluation on first-release data; that was not possible from the public interface, which does not expose earlier vintages. The revision check in Section 4.7 bounds the problem from below but cannot remove it.

## 3.4 Exploratory Data Analysis

Exploratory work described each series and the panel before any model was fitted. Seasonality was tested with the Kruskal-Wallis test across calendar months and measured by the strength of the seasonal component of an STL decomposition (Cleveland et al., 1990). Structural breaks were located with the PELT change-point method (Killick et al., 2012), with a minimum segment of six months. Year-on-year changes were correlated with external indicators, controlling the tests with the Benjamini-Hochberg procedure (Benjamini & Hochberg, 1995). Figure 1 shows the Kyrgyz series.

![Figure 1. Monthly recorded imports of gasoline and distillates in Kyrgyzstan, 2015-2026, in thousand tonnes. Absent months are gaps, not zeros.](04_Experiments_and_Data/Figures/phase2/fig01_kyrgyz_monthly_imports.png)

Seasonality is modest and uneven. Kyrgyz gasoline is seasonal (H = 33.9, p < 0.001), with imports highest in December (1.36 times the annual mean) and lowest in September (0.66), whereas Kyrgyz distillates show no clear seasonality (H = 11.2, p = 0.42). The STL seasonal strength is 0.35 for Kyrgyz gasoline against a panel median of 0.22. Series are also volatile and barely co-move: the robust standard deviation of monthly log change is 0.39 for Kyrgyz gasoline (rank 14 of 22, panel median 0.32), the median lag-12 autocorrelation of log mass is 0.20, and the median pairwise correlation of year-on-year gasoline changes is 0.04. Little shared movement limits what pooling can borrow. Structural breaks fall in every year of the window, and for Kyrgyz gasoline at 2016-06, 2016-12 and 2025-07; the 2025 shift coincides with first-release data, so its size is uncertain. External indicators are weakly related to import changes (median correlations 0.13 with Brent, -0.06 with exchange rates and 0.07 with global geopolitical risk). Of 862 tests, 155 pass the Benjamini-Hochberg threshold at 5%, although overlapping windows make the p-values too small, and none of the 40 Kyrgyz tests passes.

## 3.5 Feature Engineering

Every feature row is built per origin, series and horizon from visible data only. Own-history features are 18 monthly lags, the last visible value, the mean of the last three, same-month values one and two years back, the age of the last visible month, the number of visible months in 24, a volatility measure, sine and cosine of the month, a horizon indicator and a product indicator. Supplier features are the trailing 12-month HHI, the largest-supplier share and Russia's share, each at its last visible month. The HHI, given in (1), is the sum of squared supplier shares:

$$ HHI(i,t) = sum_k s(k,i,t)^2 $$

where s(k,i,t) is supplier k's share of the mass imported by series i over the twelve months to t. It equals 1 for a single supplier. External features are log Brent, its 3- and 12-month changes, global and Russian geopolitical risk, and 12-month changes of the exchange rate and consumer prices, each lagged by its release delay. Shock features count supply shocks that are active or recent and demand shocks that are active, from the announcement date of each documented event. A last feature is the latest visible Brent-deflated unit value relative to its median over the previous twelve visible months. Look-ahead cleaning fields, publication-lag summaries, annual covariates and the Kyrgyz supply balance are left out.

Some look-ahead remains. The HHI includes a month not yet released at 2.7% of test origins; the fixed two-month CPI lag is shorter than the actual lag for 10 of 22 reporters; the event calendar was compiled with hindsight, and 9 of 37 events lack an announcement date. Supplier shares and the unit-value signal also use final-vintage data.

Targets are measured relative to a series level, as in (2), so that one model can serve series of any size:

$$ z(i,tau,h) = log(1 + y(i,tau+h)) - l(i,tau) $$

where y is imported mass in tonnes, tau is the forecast origin, h the horizon in months and l(i,tau) the mean of the last twelve visible log masses (at least six are required). Forecasts are converted back to tonnes with the same level.

## 3.6 Forecasting Models

Nine models are compared. Five are local. The naive forecast repeats the last visible value, the seasonal naive repeats the value of the same month a year earlier, and the 12-month mean averages the last twelve visible months. Exponential smoothing (ETS) with additive seasonality is fitted to the latest unbroken run of at least 36 months, and a seasonal ARIMA model, SARIMA(0,1,1)(0,1,1) with period 12, is fitted to log mass in a state-space form that tolerates gaps. Quantiles for ETS and SARIMA come from simulated paths, and those for the simple rules from the rule's own past errors whose targets had been released.

Four models are learned. LightGBM (Ke et al., 2017) is trained with the quantile objective for the five levels in Section 3.7, either per series (local) or across the whole training pool with the country as a categorical variable (global). It uses 300 trees, a learning rate of 0.05, 15 leaves, a minimum of 20 observations per leaf (10 for the local version), and row and column subsampling of 0.8. Two small neural networks are trained globally: a residual multilayer perceptron whose blocks follow the style of N-BEATS (Oreshkin et al., 2019), and a gated recurrent unit network (Cho et al., 2014) run over the lag sequence with a mask for months that are not visible. Both have 64 hidden units, an eight-dimensional country embedding, dropout of 0.1 and 60 training epochs, and each is averaged over five random seeds. Learned models are refitted every third origin on examples whose targets had been released by the refit date. Hyperparameters are fixed defaults with the same budget for all learned models. For H2 the multilayer perceptron was chosen over the recurrent network on the 2021-2022 calibration origins, before the test block.

Three departures from the approved proposal apply. Random forest, XGBoost, a temporal convolutional network, the full N-BEATS and the Temporal Fusion Transformer were not run, so conclusions about neural models concern these two networks only. LightGBM was run with a single seed (seed 0) instead of the five seeds of the protocol, and no multi-seed result is claimed for it. Nothing was tuned.

## 3.7 Probabilistic Forecasting Framework

Every model outputs five quantiles, 0.025, 0.10, 0.50, 0.90 and 0.975, for horizons of one, three and six months after the origin month and for months one to three together (the three-month total). The learned models are trained on the pinball loss, which for quantile level q is given in (3):

$$ L(q) = max( q * (y - f(q)), (q - 1) * (y - f(q)) ) $$

Here y is the outcome and f(q) the forecast quantile. The pinball loss is a proper scoring rule for quantiles (Gneiting & Raftery, 2007) and is the main probabilistic score reported in Section 4.

Raw learner quantiles are not calibrated, so intervals are adjusted by conformalised quantile regression (Romano et al., 2019), separately for each model and task and pooled across series. At origin tau the conformity scores in (4) are computed for forecasts made at the previous 24 origins whose targets had been released by tau, with at least 30 scores required:

$$ s = max( f(lo) - z, z - f(hi) ) $$

The 80% and 95% intervals are moved outward or inward by the empirical conformal quantile of these scores, and the quantiles are then sorted to remove crossings. Scores of a time series cannot be assumed exchangeable, so the adjustment uses a rolling window of recent origins, in the spirit of conformal methods for time series (Xu & Xie, 2023; Zaffran et al., 2022). Calibration therefore comes from the conformal step and not from the learners. A predictive distribution is obtained by linear interpolation between the adjusted quantiles, with normal tails fitted to the outer pair.

## 3.8 Supply-Shortfall Risk Estimation

For series i and month t, let Q be the mean of recorded imports over months t-2 to t, as in (5), and let B be a seasonal baseline, the mean of Q over the same three calendar months of the previous three years, as in (6). Missing years are skipped. The import-shortfall signal in (7) is defined by the ratio Q/B.

$$ Q(i,t) = ( y(i,t-2) + y(i,t-1) + y(i,t) ) / 3 $$

$$ B(i,t) = mean over j = 1, 2, 3 of Q(i,t-12j) $$

$$ S(i,t) = 1[ Q(i,t) / B(i,t) < 0.75 ] $$

The signal is a fall in recorded imports, not an observed physical shortage. The same rule fires when demand falls, stocks are drawn down, domestic refining replaces imports, exchange-rate rationing limits purchases, or a record is wrong. Thresholds of 0.70 and 0.80 serve as sensitivity checks. A supply-side label additionally requires a rising Brent-deflated unit value, which should separate supply stress from weak demand, and an event label marks target windows that overlap a documented supply-shortfall event, extended by two months. The volume rule at 0.75 is the primary label.

No classifier is trained on these rare and noisy labels. The shortfall probability is read from the forecast distribution of the three-month mean, as in (8):

$$ p(i,tau) = Pr( Q(i,tau+3) < 0.75 * B(i,tau+3) | information at tau ) $$

where B(i,tau+3) is the seasonal baseline of months tau+1 to tau+3, computed from data visible at tau. The benchmark for H4 is the trailing 12-month HHI at the origin, with the largest-supplier share as a second concentration benchmark. After the primary results showed that raw probabilities overstate risk, a recalibration step was added that is not part of H1 to H4. A logistic map (Platt scaling) from the log-odds of the raw probability to the realised label is fitted at each origin on the previous 24 origins whose outcomes had been released, pooled over all 44 series, with at least ten events. A second variant fits the map once at the first test origin and keeps it fixed. H4 is tested on the raw probability.

## 3.9 Evaluation Metrics and Backtesting

Evaluation uses an expanding rolling-origin design, one origin per month. The first origin that produces training examples is December 2016. Origins from January 2021 to December 2022 serve only for the conformal step and for choosing between the two neural networks. The test block runs from January 2023 to July 2026, 43 monthly origins, the last with a released target. No random splits are used, and models are compared on the forecast cases that every model produced.

Point accuracy is measured by MASE (Hyndman & Koehler, 2006), scaled by each series' in-sample seasonal difference, as in (9):

$$ MASE = mean |y - f(0.5)| / mean |y(s) - y(s-12)| $$

The denominator is taken over the visible history, so that 1.0 equals the historical error of a seasonal-naive forecast and values below 1 are better. Pooled errors in tonnes (MAE, RMSE, WAPE) are also given, but large importers dominate them. Probabilistic accuracy is measured by pinball loss scaled like MASE, by coverage of the 80% and 95% intervals, by interval width, quantile hit rates and the probability integral transform (PIT). The continuous ranked probability score (CRPS) is approximated from the five stored quantiles; it runs about 11% below the exact value for a normal forecast, so it ranks models and its level is not used. Shortfall probabilities are scored by PR-AUC (Saito & Rehmsmeier, 2015), the Brier score (Brier, 1950) against that of a constant base-rate forecast, and recall at an alert budget of 10% of forecast cases.

Pairs of forecasts are compared with the Diebold-Mariano test with the Harvey-Leybourne-Newbold correction (Diebold & Mariano, 1995; Harvey et al., 1997), applied to the per-origin mean loss difference, and the four primary tests are adjusted by Holm's method (Holm, 1979). Intervals for effect sizes and for H4 are two-sided 95% percentile intervals from a moving-block bootstrap over origins (blocks of six, 2,000 resamples); p-values are one-sided. H1 compares global LightGBM with the best local model on the Kyrgyz test cases, which was local LightGBM and was chosen on the test block, favouring the local side. H2 compares the multilayer perceptron with global LightGBM on MASE at h = 3, overall and in shock windows (documented supply-shortfall events plus two months). H3 compares global LightGBM with an own-history LightGBM on pinball loss for the nine evaluation-set series whose largest supplier held at least 70% of imports before 2023 (high supplier concentration). The contrast also adds external and unit-value features, so it is an upper bound on the joint supplier and shock contribution. H4 compares the forecast probability with the HHI ranking on all 861 forecast cases.

Exploratory comparisons, added after the primary results were seen and not Holm-adjusted, set the forecast probability against each simple forecast and a persistence rule (the last visible Q/B ratio), and repeat H4 in two strata by importer type. That type was assigned by hand and is not sourced; only Kyrgyzstan has a supply balance in the data. Because overlapping three-month windows make positives cluster, runs of consecutive positive origins within a series are counted as episodes. Ablations remove one information source at a time from global LightGBM, and Section 4.7 repeats the evaluation under alternative cleaning, thresholds, labels and data vintages.

# 4 Results

## 4.1 Descriptive Statistics

Table 4 summarises monthly imports in thousand tonnes (kt) for the observed months of the evaluation set and of Kyrgyzstan. The statistics are pooled over series-months, so large importers dominate them. Missing months are not imputed.

Table 4. Monthly recorded imports, January 2015 to August 2026 (kt; observed months only).

| Scope | Product | Series | Series-months | Observed | Missing | Mean | Median | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|---|---|
| Evaluation set | Gasoline | 11 | 1,540 | 1,506 | 2.2% | 41.62 | 26.90 | 40.12 | 0.00001 | 206.53 |
| Evaluation set | Distillates incl. blends | 11 | 1,540 | 1,515 | 1.6% | 117.06 | 73.07 | 117.66 | 0.002 | 603.18 |
| Kyrgyzstan | Gasoline | 1 | 140 | 133 | 5.0% | 43.48 | 42.27 | 17.34 | 7.93 | 92.09 |
| Kyrgyzstan | Distillates incl. blends | 1 | 140 | 133 | 5.0% | 60.74 | 59.49 | 25.38 | 16.72 | 194.43 |

The distributions are right-skewed, and the standard deviation is close to the mean in the panel. The minimum of 0.01 tonnes for gasoline is a near-zero reported value kept as observed, not a filled zero. Kyrgyzstan sits near the centre of the panel for gasoline (mean 43.48 kt a month against 41.62 kt) and well below it for distillates (60.74 against 117.06 kt). Table 5 gives Kyrgyz annual imports; years with fewer than twelve observed months are partial sums.

Table 5. Kyrgyz annual import mass (kt).

| Year | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (6 months) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gasoline | 566.2 | 381.3 | 384.3 | 642.2 | 392.1 | 488.3 | 623.7 | 546.6 | 486.6 | 529.6 | 505.7 | 235.8 |
| Months observed | 12 | 11 | 10 | 12 | 10 | 12 | 12 | 12 | 12 | 12 | 12 | 6 |
| Distillates | 621.8 | 552.7 | 736.3 | 816.8 | 502.0 | 599.8 | 667.6 | 552.1 | 585.0 | 894.4 | 1,080.2 | 468.3 |

Between adjacent full years, annual gasoline imports changed by -12% to +28%. Distillate imports rose to 894.4 and 1,080.2 kt in 2024 and 2025, partly because fuel oil sits in the same HS line (Section 5.3).

## 4.2 Forecasting Performance

Table 6 reports MASE on the cases that every model forecast: 778 at h = 1, 738 at h = 3, 678 at h = 6 and 732 for the three-month total.

Table 6. MASE by model and task, evaluation set, test origins 2023-2026 (lower is better).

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

![Figure 2. MASE by model and horizon in the evaluation set. A value of 1.0 equals the historical seasonal-naive error.](04_Experiments_and_Data/Figures/phase3/fig01_mase_by_model.png)

Global LightGBM has the lowest MASE at one month, at three months and for the three-month total, but its lead is small (Figure 2); at h = 6 ETS is best (0.990). Apart from the naive forecast (1.200 to 1.416) and SARIMA for the three-month total (1.335), every model scores between 0.929 and 1.154, so none beats the seasonal-naive scale by a wide margin. The two neural networks are worse than the 12-month mean at every horizon. In tonnes, global LightGBM has a pooled mean absolute error of 19,063 tonnes at h = 3 and a WAPE of 0.202. The point-accuracy ranking should not be over-read: Section 4.7 shows that it does not survive a correction of one data error.

Kyrgyzstan is a small case. Table 7 gives MASE for its two series at h = 3 and for the three-month total; the gasoline series has 30 and 29 cases and the distillates series 11 and 10, overlapping across origins.

Table 7. MASE for Kyrgyzstan (lower is better).

| Product and task | ETS | SARIMA | LightGBM, local | LightGBM, global | MLP | GRU | 12-month mean | Naive | Seasonal naive |
|---|---|---|---|---|---|---|---|---|---|
| Gasoline, h = 3 | 0.843 | 1.010 | 0.786 | 1.041 | 1.010 | 0.907 | 0.938 | 1.594 | 1.272 |
| Gasoline, three-month total | 0.905 | 1.204 | 1.048 | 1.389 | 1.114 | 1.129 | 1.226 | 2.048 | 1.176 |
| Distillates, h = 3 | 1.544 | 1.219 | 0.904 | 0.993 | 1.352 | 1.219 | 1.314 | 1.438 | 1.319 |
| Distillates, three-month total | 2.216 | 1.460 | 1.042 | 0.921 | 1.131 | 0.905 | 1.369 | 1.106 | 1.418 |

For Kyrgyz gasoline at h = 3, local LightGBM (0.786) and ETS (0.843) are best and global LightGBM is worse (1.041). For distillates, local LightGBM is best at h = 3 (0.904), and the recurrent network and global LightGBM for the three-month total (0.905 and 0.921). Figure 3 shows the three-month-ahead forecasts. For both products the intervals widen markedly from spring 2024, and the median forecast moves smoothly while single months swing widely. All 2025-2026 Kyrgyz values are first releases, and the 2025 gasoline import value in Comtrade is 0.78 of the national figure, so these results carry that caveat.

![Figure 3. Kyrgyzstan: monthly imports and global LightGBM median forecasts made three months earlier, with 80% and 95% conformal intervals, for the gasoline proxy and distillates.](04_Experiments_and_Data/Figures/phase3/fig04_kgz_forecasts.png)

## 4.3 Model Comparison

Table 8 gives the four pre-specified tests. Effects are relative changes of the first model against the second, positive when the first is better; p-values are one-sided and Holm-adjusted over the four tests.

Table 8. Hypothesis tests.

| Hypothesis | Comparison | Result | p (raw) | p (Holm) | Verdict |
|---|---|---|---|---|---|
| H1 | Global against local LightGBM, Kyrgyz MASE, h = 3 | -13.8% (95% CI -26.0% to +1.5%) | 0.943 | 1.000 | Not supported |
| H2 | MLP against global LightGBM, MASE, h = 3 | Overall -12.0% (p = 0.980); shock windows -12.1% (111 cases) | 0.999 | 1.000 | Not supported |
| H3 | Global LightGBM against own-history LightGBM, pinball, nine high-concentration series | +4.5% (95% CI -3.0% to +12.4%) | 0.163 | 0.490 | Not supported |
| H4 | Forecast probability against HHI, PR-AUC (recall at a 10% budget descriptive) | PR-AUC 0.190 against 0.065 (base rate 0.074); recall 0.30 against 0.08 | < 0.001 | < 0.001 | Supported, against HHI only |

**H1.** Global LightGBM was 13.8% worse than the best local model on Kyrgyz MASE at h = 3. The upper end of the interval is +1.5%, so it excludes the pre-specified 5% gain, and H1 is not supported. Whether global training is actually worse remains open: the interval contains zero, the comparison rests on two series with few overlapping cases, and the best local comparator was picked on the test block.

**H2.** The first half of H2, that neural networks do not beat LightGBM overall, holds: the multilayer perceptron was 12.0% worse on MASE. In shock windows it was 12.1% worse (111 cases), so the shock half fails on the direction of the effect, not only for lack of power. Shock windows are hard for every model (Table 9), but global LightGBM degrades least among the better models: its MASE rises by 0.090 from normal to shock windows, against 0.257 for ETS and 0.501 for SARIMA. Across all models the test block has 104 shock cases at h = 3, so power is low in any case.

Table 9. MASE at h = 3 in normal and shock windows.

| Model | Normal | Shock |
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

This comparison is descriptive; the margin narrows after the Bolivian correction (+0.186 for global LightGBM against +0.228 for ETS).

**H3.** Adding supplier, shock, external and unit-value features to an own-history LightGBM reduced pinball loss on the nine high-concentration series by 4.5%, above the 3% threshold as a point estimate. The 95% interval (-3.0% to +12.4%) contains both zero and the threshold, and the Holm-adjusted p-value is 0.490, so H3 is not supported. The ablations in Section 4.7 point the same way: the value of the extra information, where it exists, shows in the quantiles and not in the median. H4 is examined in Sections 4.5 and 4.6.

## 4.4 Prediction Interval Evaluation

Table 10 reports probabilistic accuracy and coverage at h = 3 on the 738 cases that every model forecast. Pinball loss and width are scaled like MASE; nominal coverage is 0.80 and 0.95.

Table 10. Probabilistic accuracy and coverage at h = 3.

| Model | Pinball | Coverage 80%, raw | Coverage 80% | Coverage 95%, raw | Coverage 95% | Width 80% | CRPS |
|---|---|---|---|---|---|---|---|
| Naive | 1.795 | 0.791 | 0.840 | 0.946 | 0.991 | 23.304 | 2.403 |
| Seasonal naive | 2.460 | 0.825 | 0.875 | 0.946 | 0.985 | 30.984 | 3.041 |
| 12-month mean | 1.313 | 0.805 | 0.864 | 0.962 | 0.992 | 19.799 | 1.878 |
| ETS | 0.404 | 0.862 | 0.855 | 0.962 | 0.966 | 7.203 | 0.872 |
| SARIMA | 0.472 | 0.885 | 0.848 | 0.959 | 0.972 | 8.824 | 0.996 |
| LightGBM, local | 0.305 | 0.371 | 0.892 | 0.641 | 0.981 | 5.203 | 0.733 |
| LightGBM, global | **0.244** | 0.672 | 0.864 | 0.897 | 0.978 | **3.925** | **0.654** |
| MLP, global | 0.315 | 0.485 | 0.864 | 0.672 | 0.981 | 5.301 | 0.780 |
| GRU, global | 0.335 | 0.489 | 0.888 | 0.705 | 0.986 | 5.832 | 0.816 |

The raw intervals of the learned models are too narrow: at the 80% level they cover 0.371 (local LightGBM), 0.485 (MLP), 0.489 (GRU) and 0.672 (global LightGBM) of outcomes (Figure 4). After the conformal step every model covers between 0.840 and 0.892 at the 80% level and between 0.966 and 0.992 at the 95% level, and the pattern is similar at one month, six months and for the three-month total (global LightGBM: 0.856, 0.879 and 0.892 at 80%). Adjusted intervals therefore cover at or above the nominal levels and err on the wide side. Coverage differences of a few points are within noise, because cases overlap across origins and series.

![Figure 4. Empirical interval coverage by model compared with the nominal levels, before and after the conformal adjustment.](04_Experiments_and_Data/Figures/phase3/fig02_coverage.png)

Other diagnostics agree. For global LightGBM the share of outcomes below each conformal quantile is 0.008, 0.076, 0.507, 0.940 and 0.986 for the nominal levels 0.025, 0.10, 0.50, 0.90 and 0.975, so the median is well centred and the outer quantiles are conservative. The share of PIT values in the two outer deciles is 0.136, against an ideal 0.20. After the conformal step at most 0.15% of forecast rows had crossing quantiles for any model. On the probabilistic scores global LightGBM is best and its 80% interval is the narrowest, whereas the naive-family rules have wide intervals (width 19.8 to 31.0) because their quantiles come from the rule's own past errors. The CRPS is approximated from five quantiles, so only its ranking is informative.

## 4.5 Supply-Shortfall Probability

Of 861 forecast cases in the evaluation set, 64 (7.4%) were import-shortfall signals under the primary rule Q/B < 0.75. Table 11 compares the forecast probability with two concentration rankings for each label.

Table 11. Shortfall labels: PR-AUC, Brier score and recall at a 10% alert budget (861 forecast cases).

| Label | Positives | PR-AUC, forecast | PR-AUC, HHI | PR-AUC, top-supplier share | Brier | Recall, forecast | Recall, HHI | p |
|---|---|---|---|---|---|---|---|---|
| Q/B < 0.75 (primary) | 64 | 0.190 | 0.065 | 0.090 | 0.081 | 0.30 | 0.08 | < 0.001 |
| Q/B < 0.70 | 45 | 0.148 | 0.048 | 0.066 | 0.061 | 0.31 | 0.09 | 0.006 |
| Q/B < 0.80 | 95 | 0.234 | 0.089 | 0.106 | 0.110 | 0.25 | 0.06 | < 0.001 |
| Supply-side | 34 | 0.098 | 0.037 | 0.055 | 0.068 | 0.32 | 0.06 | 0.113 |
| Event calendar | 126 | 0.387 | 0.107 | 0.129 | 0.109 | 0.30 | 0.00 | < 0.001 |

On the primary label the forecast probability reaches a PR-AUC of 0.190 against 0.065 for the HHI and 0.090 for the largest-supplier share (Figure 5). The HHI is below the base rate of 0.074. The bootstrap interval for the difference from the HHI is +0.058 to +0.271, and flagging the top 10% of cases catches 30% of signals with the forecast probability and 8% with the HHI. The advantage holds at thresholds of 0.70 and 0.80. It is not significant for the supply-side label (p = 0.113), which has only 34 positives. The event-calendar row is not independent validation, because the same calendar supplies the shock features. H4 is supported against the HHI, with the qualifications below.

![Figure 5. Precision-recall curves for next-three-month import-shortfall signals: forecast probability and HHI ranking.](04_Experiments_and_Data/Figures/phase3/fig03_shortfall_pr.png)

*Calibration.* Ranking and calibration are separate properties. The raw probabilities average 0.171 against a base rate of 0.074, so they overstate risk about twofold (Figure 6), and their Brier score of 0.0806 is worse than the 0.0688 of a constant base-rate forecast. Table 12 shows the post hoc recalibration. Both variants remove most of the overstatement, but the largest Brier gain over the base rate, at the 0.80 threshold, is about 0.001. The fixed map keeps the PR-AUC of 0.190 because it preserves the ranking; the rolling map keeps the ranking within each origin but shifts the scale between origins, which lowers the pooled PR-AUC to 0.137. The forecast distribution therefore tells us which series are more likely to show a signal, but not reliably how likely one is.

Table 12. Raw and recalibrated shortfall probabilities, Q/B < 0.75 (exploratory; base rate 0.074, base-rate Brier 0.0688).

| Probability | Mean p | Brier | PR-AUC | Recall at 10% budget |
|---|---|---|---|---|
| Raw | 0.171 | 0.0806 | 0.190 | 0.30 |
| Recalibrated, rolling | 0.100 | 0.0697 | 0.137 | 0.22 |
| Recalibrated, fixed | 0.140 | 0.0688 | 0.190 | 0.30 |

![Figure 6. Reliability of import-shortfall probabilities, raw and recalibrated. Points below the diagonal indicate overstated risk.](04_Experiments_and_Data/Figures/phase3/fig06_shortfall_reliability.png)

*Simple forecasts.* H4 compares screening methods, not models. Table 13 compares the LightGBM probability with the probability derived from each simple forecast, on the cases both cover (exploratory, not Holm-adjusted).

Table 13. PR-AUC difference, global LightGBM minus benchmark (95% bootstrap interval), Q/B < 0.75.

| Benchmark | Cases | Positives | PR-AUC, LightGBM | PR-AUC, benchmark | Difference (95% CI) | p (one-sided) |
|---|---|---|---|---|---|---|
| Naive | 861 | 64 | 0.190 | 0.165 | +0.025 (-0.018, +0.137) | 0.096 |
| Seasonal naive | 861 | 64 | 0.190 | 0.150 | +0.040 (-0.047, +0.160) | 0.233 |
| 12-month mean | 861 | 64 | 0.190 | 0.152 | +0.038 (-0.018, +0.147) | 0.095 |
| SARIMA | 861 | 64 | 0.190 | 0.159 | +0.031 (-0.037, +0.174) | 0.192 |
| ETS | 796 | 60 | 0.198 | 0.226 | -0.028 (-0.131, +0.111) | 0.705 |
| Persistence (last visible Q/B) | 861 | 64 | 0.190 | 0.150 | +0.040 (-0.069, +0.192) | 0.255 |
| HHI ranking | 861 | 64 | 0.190 | 0.065 | +0.125 (+0.058, +0.271) | < 0.001 |

LightGBM's PR-AUC is higher by 0.025 to 0.040 than that of the naive, seasonal naive, 12-month mean, SARIMA and persistence rules, but every interval includes zero, and ETS ranks the signals slightly better on the 796 cases they share (0.226 against 0.198). Only the HHI comparison excludes zero. The data do not show that LightGBM ranks signals better than simple forecasts, whose PR-AUCs (0.150 to 0.226) also lie well above the HHI's; that comparison was not tested formally, and these exploratory differences are unstable under the Bolivian correction (Section 4.7).

*Import dominance.* Positives cluster: the 64 positives form 28 episodes in 12 of the 22 series, so the effective sample is far smaller than 861. Splitting the series by a hand-assigned importer type gives 14 import-dominant series (534 cases, 22 positives, 12 episodes, base rate 0.041) and 8 series provisionally classed as producers or refiners (327 cases, 42 positives, 16 episodes, base rate 0.128). In the import-dominant stratum the HHI PR-AUC (0.066) is above the stratum base rate, and the LightGBM probability (0.094) is not significantly better than the HHI (difference +0.028, 95% CI -0.052 to +0.122, p = 0.215); it also ranks below seasonal naive (0.140), ETS (0.187), SARIMA (0.111) and naive (0.099). The pooled finding that the HHI falls below the base rate comes from the other stratum, where its PR-AUC is 0.108 against a base rate of 0.128 and its recall is 0.00, while the LightGBM probability reaches 0.261 (difference +0.153, 95% CI +0.067 to +0.378, p < 0.001). On import-dominant series, then, neither concentration nor the forecast probability ranked signals well. Because the importer types are hand-assigned and the strata small, this split describes the data and tests no mechanism.

*Kyrgyzstan at the latest origin.* The latest forecast origin is October 2026, covering November 2026 to January 2027. For Kyrgyz gasoline the raw shortfall probability is 0.62 and the recalibrated one 0.31; on both, Kyrgyz gasoline ranks second of the 36 series with a forecast, after Azerbaijan distillates. For Kyrgyz distillates the values are 0.20 and 0.11. At the July 2026 origin the gasoline values were 0.07 and 0.04. This origin lies after the test block and has not been evaluated. The entry is a watch-list item and not a probability of shortage: the recalibrated probability has no Brier skill over the base rate, simple forecasts rank about as well, the latest Kyrgyz months are provisional, and June and July 2026 are absent from the data.

## 4.6 Supplier Concentration Analysis

Concentration is high in most evaluation series. The median of the trailing 12-month HHI is 0.514 across the 22 series (0.578 for gasoline and 0.406 for distillates), and the median largest-supplier share is 0.669, higher for gasoline (0.738) than for distillates (0.590). Russia is the top supplier for Armenia and Kyrgyzstan in both products and for Azerbaijan gasoline, where its share is 0.387. Figure 7 shows the distribution by country. These medians use all supplier months available for each series, some of which precede 2015.

![Figure 7. Distribution of the trailing 12-month supplier HHI by country (reference line at 0.25).](04_Experiments_and_Data/Figures/phase2/fig07_supplier_concentration_by_country.png)

Kyrgyzstan is among the most concentrated. Its median 12-month HHI is 0.894 for gasoline and 0.698 for distillates, the median largest-supplier share is 0.960 and 0.858, gasoline comes from four suppliers and distillates from 18, and Russia is the top supplier in every year for both products (Figure 8). Because gasoline concentration is high in most years, it has little variation to use as a predictor.

![Figure 8. Kyrgyzstan: trailing 12-month supplier HHI and supplier shares over time.](04_Experiments_and_Data/Figures/phase2/fig08_kyrgyz_supplier_concentration.png)

## 4.7 Sensitivity Analysis

*Unit-scale error.* Bolivian distillates carry a unit error of about 1,000 times in 2019-2021 that passes the density test. Two variants were run: dropping Bolivian distillates from the evaluation, and masking the affected months and rebuilding all models. The uncorrected run remains the main analysis because its protocol was fixed before the test block was scored; the correction is reported as a sensitivity analysis and changes no verdict (Table 14).

Table 14. Sensitivity to the Bolivian distillates unit error.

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

No Holm verdict changes, and the sign of H4 is unchanged and stronger. The exploratory comparisons with simple forecasts are less stable: with the Bolivian months masked, the gap between LightGBM and SARIMA becomes significant (interval 0.015 to 0.199) while the gap to the 12-month mean turns negative. Two findings of the main comparisons do move. The point-accuracy ranking is not robust: once the error is masked, ETS has the lowest MASE at one, three and six months (at h = 3, ETS 0.979, local LightGBM 0.991, global LightGBM 0.995). And the H3 estimate falls from +4.5% to +0.4%, so the estimated supplier-and-shock gain is sensitive to that one series. The probabilistic lead of global LightGBM survives the correction, though it shrinks.

*Thresholds, labels and recalibration.* Thresholds of 0.70 and 0.80 leave the H4 ordering unchanged (Table 11), and the supply-side label does not reach significance. A separate check of the volume labels against the documented event calendar found that 37 sourced events touch 22 panel countries and that the label fired in 13 of 33 event-series pairs with data (39%), which is what chance alone would give (12.8 expected). Of 171 label episodes, 17 coincided with a supply event, 24 with a demand shock and 130 with no documented event. The volume labels are a weak proxy for supply stress. Recalibration changes the level of the probabilities but not the conclusion (Table 12).

*Data vintage.* A second snapshot, 23 days after the first, was compared with it for the 44 modelled series. Of 5,536 months present in both, 24 (0.43%) changed in mass; among those the median absolute revision was 1.22% and the 90th percentile 16.05%. A further 38 months were added and none dropped, and none of the 272 common Kyrgyz months changed. All 24 revisions fall in 2025-2026: 4.0% of months from 2025 onward and 10.5% of 2026 months changed. This is a lower bound on lifetime revision: later national figures for Kyrgyz imports were about 9% above Comtrade first releases at the median for all goods, and the effect on fuel is unknown.

*Ablations.* Table 15 removes one component at a time from global LightGBM at h = 3; positive changes mean the variant is worse than the full model (Figure 9).

Table 15. Ablation of global LightGBM at h = 3 (single run, untested).

| Variant | Cases | MASE change | Pinball change | Coverage 80% |
|---|---|---|---|---|
| Training targets from 2018 | 867 | -0.1% | +0.3% | 0.877 |
| No external indicators | 867 | -1.4% | +3.6% | 0.879 |
| No shock features | 867 | +1.1% | +2.7% | 0.869 |
| No supplier features | 867 | -2.4% | -0.1% | 0.860 |
| No lagged unit value | 867 | -0.3% | +1.9% | 0.862 |
| Own history only | 867 | -3.1% | +3.7% | 0.886 |
| Strict importers only (scored on them) | 540 | -0.3% | +16.5% | 0.935 |
| Training frozen at December 2021 | 867 | -2.6% | -2.4% | 0.877 |
| Kyrgyzstan left out of training (scored on Kyrgyzstan) | 78 | +2.2% | +3.8% | 0.744 |
| Raw instead of conformal intervals | 867 | +0.0% | -9.1% | 0.675 |
| Local instead of global training | n/a | +0.8% | +24.9% | 0.893 |

![Figure 9. Ablation of global LightGBM at h = 3: change in MASE and pinball loss when one information source is removed.](04_Experiments_and_Data/Figures/phase3/fig05_ablation.png)

No single source changes the median forecast much, and removing several slightly lowers MASE. Their value, where present, shows in the quantiles: dropping external indicators or using own history only raises pinball loss by 3.6% to 3.7%, dropping shock features by 2.7%, and dropping supplier features changes it by -0.1%. Local training raises pinball loss by 24.9%, and training on strict importers only raises it by 16.5% on those importers, which suggests that the other series help the model learn the shape of uncertainty. Leaving Kyrgyzstan out costs +3.8% on Kyrgyz forecasts. Raw intervals score 9.1% better on pinball loss but cover only 0.675 at the 80% level, the usual trade between sharpness and calibration.

# 5 Discussion

## 5.1 Interpretation of Results

Public customs data support forecasts of monthly fuel imports that are useful but modest. Scaled errors for the better models stay close to the historical seasonal-naive level, and the differences among them are small. What the learned models add is on the probabilistic side: after conformal adjustment their intervals cover at or above the nominal levels, erring on the wide side, and global LightGBM scores best on pinball loss. Its probabilistic lead survives the Bolivian correction, though it shrinks (0.244 against 0.289 for ETS); its point-accuracy lead does not. A likely reason for the wide intervals is that conformity scores pool all 44 series, and the lower-quantile hit rates of 0.008 and 0.076 against the nominal 0.025 and 0.10 are consistent with that, though it was not tested.

The hypotheses about model class and information did not hold. Pooling across countries did not help the Kyrgyz series, the two networks lost to boosting in normal periods and in shocks, and supplier and shock information added a gain that cannot be told from zero. These are null results from a panel with few series and few shock cases, not proof that pooling or shock information is useless. With 22 heterogeneous economies and little co-movement (median pairwise correlation of year-on-year changes 0.04), a model that fits the average can lose to one that fits the series.

The one supported hypothesis is narrower than its headline. Screening by the forecast distribution ranked import-shortfall signals better than screening by supplier concentration, but the HHI was below the base rate, so the bar was low; the forecast-based signal was not significantly better than simple forecasts; and the advantage rests on the producer and refiner series, on 28 episodes. Concentration describes exposure, which changes slowly, whereas an import decline is a short-run event that a volume forecast can pick up from recent dynamics and seasonal position. That reading is an interpretation of an association, not a causal finding. Raw probabilities overstated risk about twofold and recalibrated ones were no better than the base rate in Brier terms, so the forecast says which series to watch, not how likely a shortfall is.

## 5.2 Comparison with Previous Studies

The result on concentration agrees in direction with the only earlier out-of-sample test found, which reported concentration rankings below the base rate for disruption onsets in Korean product-level imports (Kwon & Jeong, 2026). This study extends that comparison to physical fuel volumes in landlocked economies, but it is not a replication: the setting, goods, labels and alert budgets differ, so the shares of onsets caught are not comparable, and the signal here is built from a volume forecast, not from dynamic trade-flow indicators.

On pooling, theory says a global model is not more restrictive than a local one (Montero-Manso & Hyndman, 2021), and simulations favour global models on many short series (Hewamalage et al., 2022). The Kyrgyz result, with global LightGBM 13.8% worse than the local model, runs against that default. It is in line with evidence that pooling gains can reverse under strong heterogeneity (Yolusever, 2026), although this study does not test that mechanism. That small networks lost to boosting is what the tabular-data literature leads one to expect (Grinsztajn et al., 2022) with a training pool of 5,549 observed series-months, and it says nothing about the architectures not run. Release-aware design has been shown to matter in macroeconomic forecasting (Stark & Croushore, 2002; Agyekum & Obese, 2026); the present design emulates only release timing, so its accuracy figures may differ from those on true first-release data. Fuel-demand studies report strong results for neural and machine-learning methods (Sharma et al., 2024; Li et al., 2022), but they forecast consumption with contemporaneous inputs, not recorded imports under publication lag.

## 5.3 Implications for Kyrgyzstan

For Kyrgyzstan the results caution against reading the signal as a shortage. National balances show domestic production supplying 2% to 5% of gasoline use in 2020-2023 but 23% in 2024, and year-end gasoline stocks equal to 4.5 months of use in 2022 and 2.0 in 2023 (NSC, 2026). A fall of 25% in three-month imports can be absorbed by stocks or offset by domestic output. The signal episodes can be reconciled with the balance: the 2023 episode coincides with a stock draw and the 2016 episode with a refinery ramp-up. The distillates series also contains fuel oil, whose imports in the balance rose from 0.2 kt in 2021 to 176.3 kt in 2024, so part of the 2024-2025 rise in Kyrgyz distillates may reflect heating or power fuel, not diesel.

The 2026 episode cannot be evaluated. In mid-2026 Kyrgyzstan faced a fuel crisis and banned fuel exports to prevent shortages (Kun.uz, 2026; Kwan, 2026), but June and July 2026 are absent from the customs data at the snapshot, so the model neither caught nor missed it. In the event-calendar check, the volume label fired in three of five months of a documented 2025 supply-stress episode for gasoline and not for distillates, and not at all in a 2023 quota episode. For planners the practical value lies in calibrated intervals around recorded imports and in a watch-list. The October 2026 gasoline entry (raw 0.62, recalibrated 0.31, second of 36) is such an entry, built on provisional first-release months that national figures later put about 9% higher at the median for all goods, so it may move when they are revised.

## 5.4 Implications for Other Landlocked Economies

The evaluation set is not a Central Asian panel. It contains European, South American and Caucasus economies besides Kyrgyzstan, and "landlocked" is a sampling frame: with no non-landlocked comparison group, nothing here says that landlockedness changes forecast difficulty or shortfall risk. Four results may still carry over to other importers with monthly customs data. Exponential smoothing and a 12-month mean were hard to beat on point accuracy. Concentration alone was a weak ranking of near-term import declines in the pooled panel, although on import-dominant series neither concentration nor the forecast probability ranked signals well. Calibrated intervals need an explicit adjustment step, since the raw learner intervals were too narrow. And the advantage of forecast-based screening was concentrated in series that probably do not depend on imports alone, so a country's own supply balance should be checked before an import-based signal is trusted.

Publication lag is a regional concern in its own right. For 8 of the 22 countries in the panel the median release lag is 200 days or more, and only 12 of the 22 gasoline series in the training pool reach June 2026. Kazakhstan and Uzbekistan enter the training pool but not the evaluation set, and Tajikistan and Turkmenistan have no monthly data, so for most of Kyrgyzstan's neighbours the approach cannot yet be applied.

## 5.5 Limitations

*Data vintage and design.* Values are final-vintage and only release dates are emulated, so accuracy and signal results may differ on first-release data; the 23-day revision check is a lower bound. Some look-ahead remains in features (Section 3.5). The design is pseudo-real-time throughout.

*Labels.* The Q/B rule is an import-shortfall signal, not an observed supply shortfall. Volume labels matched documented supply events poorly, unit values in US dollars miss rationing in local currency, and the event calendar is thinner for small markets.

*Kyrgyzstan.* Domestic production and stocks can separate a signal from a shortage, and the distillates series includes fuel oil. Kyrgyz refining may depend on imported crude, which was not analysed, so domestic output may not be an independent buffer. Partner country is the origin of the fuel, not its transit route, so route risk is unmeasured. Validation against national data exists for one country only, and the 2025 balance is not yet published.

*Panel selection and importer types.* Groups were screened on the full window, which includes the test block, and a screen as of December 2022 would add 9 series to the evaluation set; it was not carried out. The importer types behind the strata are hand-assigned and unsourced. A Bolivian unit error affects one evaluated series, and similar breaks may exist in unedited training series.

*Effective sample and power.* The 64 positive cases form 28 episodes in 12 series, the Kyrgyz comparisons rest on two series, shock windows number 104 cases at h = 3, and pairwise tests have low power.

*Models and robustness.* The model departures of Section 3.6 apply, including the single LightGBM seed, whose run-to-run variation is unmeasured. Recalibration, the benchmark comparisons and the strata were added after the primary results were seen. Several robustness checks in the protocol were not run: leave-one-country-out beyond Kyrgyzstan, exclusion of the COVID-19 period, structural-break tests on the forecasts, a comparison with and without 2015-2017, and Tree SHAP attribution. Warning lead time and an error analysis by country and season were not done either. Cleaning rules and group thresholds were frozen before modelling and are judgement calls.

# 6 Conclusion

## 6.1 Main Findings

Public customs data, with release dates emulated on the latest vintage, support modest forecasts of monthly fuel imports in landlocked economies. The better models stay close to the seasonal-naive level of error, and conformal adjustment brings 80% coverage at a three-month horizon to between 0.84 and 0.89. H1, H2 and H3 are not supported. H4 is supported against the HHI only: forecast-based screening reached a PR-AUC of 0.190 against 0.065, but it was not significantly better than simple forecasts or than the HHI on import-dominant series, and its positives form 28 episodes. Raw probabilities overstate risk about twofold, and recalibration gives no Brier skill. Correcting a Bolivian unit error changed no verdict, though it changed the ranking of point accuracy.

## 6.2 Scientific Contributions

The contribution is one of application and evaluation, not of new method. It lies in a documented route from raw customs records to a release-aware monthly target, validated against a national balance; a calibrated benchmark of nine models on a panel of landlocked economies; an out-of-sample comparison of forecast-based and concentration-based screening that extends Kwon and Jeong (2026) to physical fuel volumes; and a set of null and qualified results, with a sensitivity analysis showing what one unit error can do to a ranking.

## 6.3 Policy Recommendations

The following follow from the evidence above. First, monitor recorded fuel imports and treat departures as a watch-list for follow-up. For point forecasts, exponential smoothing or a 12-month mean is as accurate as the learned models; for intervals, use conformally adjusted forecasts, which were sharpest for global LightGBM. Second, do not present the signal as a forecast of shortage, and check it against stocks, domestic output and border or retail information before acting, in particular for Kyrgyzstan. Third, publish monthly fuel-import data faster and in more detail: median release lags of 200 days or more in 8 of the 22 panel countries and missing recent months for Kyrgyzstan limit any monitoring, and reporting fuel oil separately from diesel would remove a known ambiguity. Fourth, track fuel stocks and domestic production monthly, since only annual and year-end figures are available for Kyrgyzstan. Fifth, do not rely on a supplier-concentration index alone for short-run monitoring: in the pooled panel it was a weak ranking of near-term import declines, although on import-dominant series neither concentration nor the forecast probability ranked signals well, and this does not show that concentration is harmless.

## 6.4 Future Research Directions

Evaluation on true first-release data, by assembling vintages over time, would show how revisions affect the results. A rerun on corrected data with LightGBM at several seeds, importer types sourced from supply balances and groups re-screened on pre-2023 data would address the main weaknesses of the design, together with the robustness checks and models left out here and tuning of the networks. The signal should also be checked against independent evidence of physical shortages, such as stock, retail or border-crossing records, which would allow the label itself to be validated. A richer event calendar built partly from non-English sources and a comparison with non-landlocked importers are further steps the present design cannot take.

# Data and Code Availability

All data are public. The UN Comtrade API needs a free registered key, although a keyless preview endpoint exists; the snapshot used here holds 878 stored responses, kept unmodified with retrieval dates and SHA-256 hashes, and the key is sent in a request header. Energy-price, geopolitical-risk, exchange-rate and price series and the national fuel and energy balance are available from the sources in Table 2. Raw responses are redistributed only as the providers' terms permit. The pipeline, configuration, pre-registered rules, decision log, evaluation code and a prototype risk monitor that displays the stored forecasts and signals and runs locally are in the project repository at [REPOSITORY URL].

# References

24.kg. (2025). *Russia's gasoline export ban not to affect fuel supplies to Kyrgyzstan*. https://24.kg/english/338006_Russias_gasoline_export_ban_not_to_affect_fuel_supplies_to_Kyrgyzstan

Agyekum, L., & Obese, O. (2026). *Forecasting in the fog: Real-time versus revised-data evidence on machine learning's edge over the Phillips curve* [Preprint]. arXiv. https://doi.org/10.48550/arxiv.2608.09033

Akhmetov, A. (2015). Measuring the security of external energy supply and energy exports demand in Central Asia. *International Journal of Energy Economics and Policy*. https://econjournals.com/index.php/ijeep/article/view/1244

Ang, B. W., Choong, W. L., & Ng, T. S. (2015). Energy security: Definitions, dimensions and indexes. *Renewable and Sustainable Energy Reviews, 42*, 1077-1093. https://doi.org/10.1016/j.rser.2014.10.064

Athukorala, P., & Hill, H. (2023). Trade policy in a 'double-landlocked' transition economy: Kyrgyzstan. *The World Economy, 46*(12), 3455-3471. https://doi.org/10.1111/twec.13416

Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate: A practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society: Series B, 57*(1), 289-300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x

Bergmeir, C., Hyndman, R. J., & Koo, B. (2018). A note on the validity of cross-validation for evaluating autoregressive time series prediction. *Computational Statistics & Data Analysis, 120*, 70-83. https://doi.org/10.1016/j.csda.2017.11.003

Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review, 78*(1), 1-3. https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2

Caldara, D., & Iacoviello, M. (2022). Measuring geopolitical risk. *American Economic Review, 112*(4), 1194-1225. https://doi.org/10.1257/aer.20191823

Chen, S., Ji, G., Tian, K., & Ding, Y. (2025). Adaptive strategies to enhance resilience in the global oil trade network. *Energy Strategy Reviews, 62*, 101921. https://doi.org/10.1016/j.esr.2025.101921

Chinn, M., Meunier, B., & Stumpner, S. (2026). Nowcasting world trade with machine learning: A three-step approach. *Journal of Forecasting, 45*(6), 2954-2968. https://doi.org/10.1002/for.70165

Cho, K., van Merriënboer, B., Gulcehre, C., Bahdanau, D., Bougares, F., Schwenk, H., & Bengio, Y. (2014). Learning phrase representations using RNN encoder-decoder for statistical machine translation. In *Proceedings of the 2014 Conference on Empirical Methods in Natural Language Processing* (pp. 1724-1734). https://doi.org/10.3115/v1/D14-1179

Chupilkin, M., Javorcik, B., & Plekhanov, A. (2023). *The Eurasian roundabout: Trade flows into Russia through the Caucasus and Central Asia* [Working paper]. SSRN. https://doi.org/10.2139/ssrn.4368618

Cleveland, R. B., Cleveland, W. S., McRae, J. E., & Terpenning, I. (1990). STL: A seasonal-trend decomposition procedure based on loess. *Journal of Official Statistics, 6*(1), 3-73.

Cohen, G., Joutz, F., & Loungani, P. (2011). Measuring energy security: Trends in the diversification of oil and natural gas supplies. *Energy Policy, 39*(9), 4860-4869. https://doi.org/10.1016/j.enpol.2011.06.034

Croushore, D. (2006). Forecasting with real-time macroeconomic data. In *Handbook of economic forecasting* (pp. 961-982). Elsevier. https://doi.org/10.1016/S1574-0706(05)01017-7

Diebold, F. X., & Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business & Economic Statistics, 13*(3), 253-263. https://doi.org/10.1080/07350015.1995.10524599

Economist.kg. (2026, July 22). *Fuel stocks for 1.5 months: Kyrgyzstan diversifies imports* [in Russian]. https://economist.kg/transport/2026/07/22/zapasy-gsm-diversifikaciya-importa.md

Enerdata. (2024, February 29). *Russia will impose a six-month ban on gasoline exports from March 2024*. https://www.enerdata.net/publications/daily-energy-news/russia-will-impose-six-month-ban-gasoline-exports-march-2024.html

Global Trade Alert. (2023). *Russia: Restriction on the export of motor gasoline and diesel fuel*. https://globaltradealert.org/state-act/77973-russia-restriction-on-the-export-of-motor-gasoline-and-diesel-fuel

Gneiting, T., Balabdaoui, F., & Raftery, A. E. (2007). Probabilistic forecasts, calibration and sharpness. *Journal of the Royal Statistical Society: Series B, 69*(2), 243-268. https://doi.org/10.1111/j.1467-9868.2007.00587.x

Gneiting, T., & Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. *Journal of the American Statistical Association, 102*(477), 359-378. https://doi.org/10.1198/016214506000001437

Golovanova, S., Rodichev, A., & Zinyakov, Y. (2026). Discrepancies in trade statistics in 2003-2024: The impact of sanctions. *Economics & Politics, 38*(3), 653-664. https://doi.org/10.1111/ecpo.70046

Grinsztajn, L., Oyallon, E., & Varoquaux, G. (2022). *Why do tree-based models still outperform deep learning on tabular data?* [Preprint]. arXiv. https://doi.org/10.48550/arxiv.2207.08815

Gülpınar, N., & Katata, K. (2013). Modelling oil and gas supply disruption risks using extreme-value theory and copula. *Journal of Applied Statistics, 41*(1), 2-25. https://doi.org/10.1080/02664763.2013.827160

Gupta, E. (2008). Oil vulnerability index of oil-importing countries. *Energy Policy, 36*(3), 1195-1211. https://doi.org/10.1016/j.enpol.2007.11.011

Harvey, D., Leybourne, S., & Newbold, P. (1997). Testing the equality of prediction mean squared errors. *International Journal of Forecasting, 13*(2), 281-291. https://doi.org/10.1016/S0169-2070(96)00719-4

Hewamalage, H., Bergmeir, C., & Bandara, K. (2022). Global models for time series forecasting: A simulation study. *Pattern Recognition, 124*, 108441. https://doi.org/10.1016/j.patcog.2021.108441

Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*(2), 65-70. https://www.jstor.org/stable/4615733

Hu, L., Song, C., Ye, S., & Gao, P. (2022). Spatiotemporal statistical imbalance: A long-term neglected defect in UN Comtrade dataset. *Sustainability, 14*(3), 1431. https://doi.org/10.3390/su14031431

Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting, 22*(4), 679-688. https://doi.org/10.1016/j.ijforecast.2006.03.001

Intarasat, U., Bootwisas, N., & Marupanthorn, P. (2026). *VP-OilEx-STFN: Structural-gated mixed-frequency nowcasting for oil export prediction in Norway and Thailand* [Preprint]. Research Square. https://doi.org/10.21203/rs.3.rs-9995316/v1

International Energy Agency. (2022). *Kyrgyzstan 2022: Energy policy review*. https://www.iea.org/reports/kyrgyzstan-2022

International Energy Agency. (2026a). *Oil market report: October 2026*. https://www.iea.org/reports/oil-market-report-october-2026

International Energy Agency. (2026b). *Oil security and emergency response*. https://www.iea.org/about/oil-security-and-emergency-response

Januschowski, T., Wang, Y., Torkkola, K., Erkkilä, T., Hasson, H., & Gasthaus, J. (2022). Forecasting with trees. *International Journal of Forecasting, 38*(4), 1473-1481. https://doi.org/10.1016/j.ijforecast.2021.10.004

Jewell, J. (2011). *The IEA model of short-term energy security (MOSES)* (IEA Energy Papers). OECD Publishing. https://doi.org/10.1787/5k9h0wd2ghlv-en

Joint Organisations Data Initiative. (2026). *JODI-Oil world database*. https://www.jodidata.org/oil/

Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. In *Advances in Neural Information Processing Systems 30* (pp. 3146-3154).

Khajoui, S., Dehyadegari, S., & Jalaee, S. A. (2024). *Forecasting imports in OECD member countries and Iran by using neural network algorithms of LSTM* [Preprint]. arXiv. https://doi.org/10.48550/arxiv.2402.01648

Khan, A., & Wyrwa, A. (2025). An early warning system for renewable energy supply shortfalls in Europe using integrated machine learning and spatiotemporal energy data. In *2025 14th International Conference on Renewable Energy Research and Applications (ICRERA)* (pp. 1344-1350). IEEE. https://doi.org/10.1109/ICRERA66237.2025.11283745

Killick, R., Fearnhead, P., & Eckley, I. A. (2012). Optimal detection of changepoints with a linear computational cost. *Journal of the American Statistical Association, 107*(500), 1590-1598. https://doi.org/10.1080/01621459.2012.737745

Kosowska, K., & Kosowski, P. (2022). Energy security of hydropower producing countries: The cases of Tajikistan and Kyrgyzstan. *Energies, 15*(21), 7822. https://doi.org/10.3390/en15217822

Kun.uz. (2026, July 15). *Kyrgyzstan imposes indefinite ban on fuel exports to prevent shortages*. https://kun.uz/en/news/2026/07/15/kyrgyzstan-imposes-indefinite-ban-on-fuel-exports-to-prevent-shortages-ea7730

Kwan, S. (2026, July). *Kyrgyzstan fuel crisis: Bishkek relaxes fuel import rules to ease supply pressures*. The Times of Central Asia. https://timesca.com/kyrgyzstan-fuel-crisis-import-rules/

Kwon, M., & Jeong, D. (2026). Dynamic trade flow indicators outperform import concentration in supply disruption early warning for a maritime-dependent economy. *Frontiers in Marine Science, 13*, 1956773. https://doi.org/10.3389/fmars.2026.1956773

Le Coq, C., & Paltseva, E. (2009). Measuring the security of external energy supply in the European Union. *Energy Policy, 37*(11), 4474-4481. https://doi.org/10.1016/j.enpol.2009.05.069

Li, Z., Zhou, B., & Hensher, D. A. (2022). Forecasting automobile gasoline demand in Australia using machine learning-based regression. *Energy, 239*, 122312. https://doi.org/10.1016/j.energy.2021.122312

Lin, B., & Zhang, Z. (2025). Anchoring security in uncertainty: The dynamic responses of China's energy imports to geopolitical risk shocks. *Energy, 335*, 137996. https://doi.org/10.1016/j.energy.2025.137996

Luong, P. V. (2026). *Geopolitical shocks in vertically linked petroleum products supply chains* [Working paper]. SSRN. https://doi.org/10.2139/ssrn.7679879

Ma, B., Xue, Y., Chen, J., & Sun, F. (2024). Meta-learning enhanced trade forecasting: A neural framework leveraging efficient multicommodity STL decomposition. *International Journal of Intelligent Systems, 2024*, 1-21. https://doi.org/10.1155/2024/6176898

Makridakis, S., Spiliotis, E., & Assimakopoulos, V. (2022). M5 accuracy competition: Results, findings, and conclusions. *International Journal of Forecasting, 38*(4), 1346-1364. https://doi.org/10.1016/j.ijforecast.2021.11.013

Montero-Manso, P., & Hyndman, R. J. (2021). Principles and algorithms for forecasting groups of time series: Locality and globality. *International Journal of Forecasting, 37*(4), 1632-1653. https://doi.org/10.1016/j.ijforecast.2021.03.004

National Statistical Committee of the Kyrgyz Republic. (2026). *Fuel and energy balance, 2024 edition*. https://stat.gov.kg/ru/publications/toplivno-energeticheskij-balans/

Oreshkin, B. N., Carpov, D., Chapados, N., & Bengio, Y. (2019). *N-BEATS: Neural basis expansion analysis for interpretable time series forecasting* [Preprint]. arXiv. https://arxiv.org/abs/1905.10437

Peng, S., Wang, L., & Chen, Y. (2025). The survival of global energy imports and the impact of geopolitical risks. *Energy Economics, 147*, 108595. https://doi.org/10.1016/j.eneco.2025.108595

Pradhan, B. L., Upadhyay, H. P., Malla-Pradhan, R., & Kafle, M. (2023). An econometric analysis of imported petroleum products of Nepal. *Journey for Sustainable Development and Peace Journal, 1*(1), 67-80. https://doi.org/10.3126/jsdpj.v1i1.52602

Romano, Y., Patterson, E., & Candès, E. J. (2019). *Conformalized quantile regression* [Preprint]. arXiv. https://doi.org/10.48550/arxiv.1905.03222

Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLoS ONE, 10*(3), e0118432. https://doi.org/10.1371/journal.pone.0118432

Salim, H. (2026). *Hybrid SARIMA-XGBoost framework with quantile regression for aviation fuel demand forecasting and inventory planning* [Preprint]. SSRN. https://doi.org/10.2139/ssrn.6893382

Santi, V. M., Wahyu, R., & Hadi, I. (2023). Forecasting the value of Indonesia's oil and gas imports using seasonal autoregressive integrated moving average model. *BAREKENG: Jurnal Ilmu Matematika dan Terapan, 17*(4), 2047-2058. https://doi.org/10.30598/barekengvol17iss4pp2047-2058

Sellami, B., Ounoughi, C., Kalvet, T., Tiits, M., & Rincon-Yanez, D. (2024). Harnessing graph neural networks to predict international trade flows. *Big Data and Cognitive Computing, 8*(6), 65. https://doi.org/10.3390/bdcc8060065

Semenoglou, A. A., Spiliotis, E., Makridakis, S., & Assimakopoulos, V. (2021). Investigating the accuracy of cross-learning time series forecasting methods. *International Journal of Forecasting, 37*(3), 1072-1084. https://doi.org/10.1016/j.ijforecast.2020.11.009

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

Zaffran, M., Dieuleveut, A., Féron, O., Goude, Y., & Josse, J. (2022). *Adaptive conformal predictions for time series* [Preprint]. arXiv. https://doi.org/10.48550/arxiv.2202.07282

Zhao, T., Chen, G., Zhang, L., Pang, C., Phoophiwfa, T., Li, L., & Busababodhin, P. (2026). Global trade network prediction based on spatiotemporal graph neural network and gradient boosting model. *Scientific Reports*. https://doi.org/10.1038/s41598-026-72209-3

Zhu, H. (2023). Oil demand forecasting in importing and exporting countries: AI-based analysis of endogenous and exogenous factors. *Sustainability, 15*(18), 13592. https://doi.org/10.3390/su151813592
