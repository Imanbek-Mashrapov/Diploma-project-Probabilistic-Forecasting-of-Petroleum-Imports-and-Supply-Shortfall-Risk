# Glossary

Terms and abbreviations used in the code, reports and thesis. Column names are described in [data_dictionary.md](data_dictionary.md), sources in [data_sources.md](data_sources.md), rules in [methodology.md](methodology.md). Thresholds quoted here come from `config/settings.yaml`; if they differ, the config wins.

Columns: **Term** · **RU** (Russian equivalent for the thesis abstracts) · **Meaning** · **Where**.

## Trade data

| Term | RU | Meaning | Where |
|---|---|---|---|
| UN Comtrade | База ООН по торговле | UN Statistics Division database of customs trade records by reporter, partner, commodity and month | `ETL/ingestion/comtrade_client.py` |
| Reporter | Страна-отчётчик | Country that reports the trade flow (here: the importer) | All datasets |
| Partner | Страна-партнёр | Country of origin of the imports, i.e. the supplier | `petroleum_imports_bilateral` |
| World row | Строка World | Comtrade's own total over all partners. Used only as a check or a labelled fallback, never added to partner rows | `total_source` |
| nes | Не распределено по странам | "Not elsewhere specified": trade whose partner is unallocated; kept as one partner | `nes_share` |
| Mirror data | Зеркальные данные | The partner's exports to the reporter, used to cross-check the reporter's imports (Russia, to 2021) | `raw/.../mirror_russia/` |
| HS (Harmonized System) | Гармонизированная система (ТН ВЭД) | WCO commodity classification. HS2 = chapter, HS4 = heading, HS6 = subheading; editions HS2007–HS2022 | `config/hs_codes.csv` |
| HS 2709 | Сырая нефть | Crude petroleum. Context only, never combined with refined products | — |
| HS 2710 | Нефтепродукты (заголовок) | Heading for refined petroleum products. Reconciliation check only, never summed with its six-digit lines | `total_2710` |
| HS 271011 / 271012 | Лёгкие дистилляты | Light oils; the **gasoline proxy** (271011 to HS2007, 271012 from HS2012). Also holds naphtha and blending components | `gasoline` |
| HS 271019 | Средние и тяжёлые дистилляты | Diesel, kerosene, jet fuel, fuel oil and lubricants together | `middle_heavy` |
| HS 271020 | Смеси с биодизелем | Petroleum oils containing biodiesel | `biodiesel_blend` |
| Distillates | Дистилляты | 271019 + 271020, the main distillate target. Always "distillates", never "diesel" | `middle_incl_blends` |
| LPG | Сжиженный газ | Liquefied petroleum gas, HS 271112/271113/271119. Described, not forecast | `lpg` |
| Net weight | Масса нетто | Reported mass in kg; the preferred source of `import_mass_t` | — |
| qty / altQty | Количество | Reported quantity in its own unit; used for mass only when the unit is kg | — |
| Implied density | Расчётная плотность | Mass ÷ volume on rows that report both; must be physically plausible (kg/L) | Cleaning |
| Unit value (UV) | Удельная стоимость | Import value ÷ mass (USD per tonne). Used to detect implausible mass | `flag_uv_low`, `flag_uv_high` |
| `uv_relative` | Относительная удельная стоимость | Brent-deflated unit value ÷ its centred 13-month median. Uses future months, so cleaning only, never a feature | Cleaning |
| CIF | CIF | Cost, insurance and freight: import value including delivery costs | Official KG tables |

## Data management

| Term | RU | Meaning | Where |
|---|---|---|---|
| Snapshot | Снимок данных | One dated download of all raw data (`snapshot_id`); old snapshots are never changed | `Datasets/raw/<source>/<snapshot>/` |
| Vintage | Версия (выпуск) данных | The state of a figure at a given release; early releases can be revised later | — |
| First release | Первый релиз | The first published value of a month. About 9% below later national figures for recent Kyrgyz data | — |
| `first_released` | Дата первой публикации | Date a value became public; a feature is visible at origin M only if `first_released` ≤ end of M | `features.py` |
| Publication lag | Лаг публикации | Delay between a month and the release of its data | `external_lag_months` |
| Manifest | Манифест | JSONL log of every raw response with retrieval date and SHA-256 hash | `Datasets/raw/` |
| SHA-256 | Хэш SHA-256 | Checksum proving a stored file has not changed | `VERSION.json` |
| `data_status` | Статус наблюдения | Six classes describing why a month is observed or missing | [missing_data_policy.md](missing_data_policy.md) |
| `classification_flag` | Флаг классификации | Series-level warning that fuels may be reported under another HS line | — |
| Datasets A–D | Датасеты A–D | Phase 1 working tables (A bilateral, B monthly, C country/global, D integrated) in `Datasets/analytical/`; superseded by `Datasets/research/` | — |
| Research datasets | Исследовательские датасеты | Versioned Phase 2 tables in `Datasets/research/`; the modelling input | `VERSION.json` |
| Tier 1 / 2 / 3 | Уровни пригодности рядов | Tier 1 = evaluation and training; Tier 2 = training pool only; Tier 3 = descriptive only | `country_product_coverage.csv` |
| `eligible` / `core` | Допустимые / основные ряды | `eligible` = full panel; `core` also drops transit/export markets and 271019 series that miss blended diesel | `Results/series_eligibility.csv` |
| Series | Ряд | One country × product monthly time series | — |
| Shock calendar | Календарь шоков | Hand-coded, sourced list of supply events; descriptive only, never a model feature | `config/shock_events.csv` |
| LLDC | Развивающиеся страны, не имеющие выхода к морю | UN list of landlocked developing countries; the study population (plus European landlocked states) | `config/countries.csv` |

## Risk measures

| Term | RU | Meaning | Where |
|---|---|---|---|
| HHI (Herfindahl–Hirschman Index) | Индекс Херфиндаля–Хиршмана | Supplier concentration `Σ sᵢ²`, sᵢ = supplier's share of import mass. 0 = many small suppliers, 1 = one supplier | `hhi` |
| `hhi_12m` | HHI за 12 месяцев | HHI on mass pooled over the trailing 12 months; null with fewer than 6 observed months | `hhi_12m` |
| Top-1 / top-3 share | Доля крупнейшего / трёх крупнейших | Share of the largest supplier / three largest suppliers | Supplier concentration |
| Import dependency | Импортная зависимость | (imports − exports) ÷ domestic use, annual, Kyrgyzstan only | Energy balance |
| High-dependence series | Ряды высокой зависимости | Series where the largest supplier's median share before 2023 ≥ 0.70 (used for H3) | `high_dependence_share` |
| Shortfall | Дефицит поставок | `S = 1[Q / B < 0.75]`; sensitivity thresholds 0.70 and 0.80 | `shortfall` |
| Q | — | Trailing 3-month import mass | — |
| B (seasonal baseline) | Сезонная база | Mean of the same 3 calendar months over the previous 3 years | — |
| Supply-side shortfall | Дефицит со стороны предложения | A shortfall that also shows a positive standardised change in unit value (scarcity, not weak demand) | — |
| Shortfall probability (p̂) | Вероятность дефицита | `Pr(Q/B < 0.75)` read from the forecast distribution, not from a separate classifier | `calibrate.py` |
| Alert budget | Бюджет тревог | Fixed share of series-origins that may be flagged (10%) when recall is compared | `alert_budget` |

## External indicators

| Term | RU | Meaning | Where (lag) |
|---|---|---|---|
| Brent / WTI | Нефть Brent / WTI | Benchmark crude oil prices (USD per barrel), from US EIA. Brent also deflates unit values | `brent_usd_bbl` (1 month) |
| EIA | Управление энергетической информации США | US Energy Information Administration, source of oil prices | — |
| GPR (Geopolitical Risk index) | Индекс геополитического риска | Caldara & Iacoviello index from the share of news articles on wars, terrorism and tensions | `GPR` (1) |
| GPRC_RUS | GPR по России | Country-specific GPR for Russia, the main supplier | `GPRC_RUS` (1) |
| FX | Валютный курс | Exchange rate, local currency per USD, monthly average, from BIS | `fx_lcu_per_usd_avg` (2) |
| LCU | Национальная валюта | Local currency units | — |
| BIS | Банк международных расчётов | Bank for International Settlements, source of exchange rates | — |
| CPI | Индекс потребительских цен | Consumer price index, all items, from IMF | `cpi_index` (2) |
| IMF | МВФ | International Monetary Fund | — |
| WDI | Индикаторы мирового развития | World Bank World Development Indicators; annual, never used as features | `external_indicators_annual` |
| NSC | Нацстатком КР | National Statistical Committee of the Kyrgyz Republic | `Datasets/raw/official_kg/` |
| TEB | Топливно-энергетический баланс | Fuel and Energy Balance (NSC), annual, used to validate mass | `Datasets/raw/energy_balance/` |

## Forecasting setup

| Term | RU | Meaning | Where |
|---|---|---|---|
| Origin (τ) | Точка прогноза | The month at which a forecast is made, using only data released by then | `backtest.py` |
| Horizon (h) | Горизонт | Months ahead of the origin: h = 1, 3, 6 | `horizons` |
| sum3 | Сумма за 3 месяца | Total of months 1–3 after the origin; used for the shortfall probability | — |
| Rolling (expanding) origin | Скользящая точка прогноза | Origins advance one month at a time; training data grow with each origin | — |
| As-of replay | Ретроспективное воспроизведение | Rebuilding each origin's information set exactly as it was then, to avoid look-ahead | `features.py` |
| Look-ahead leakage | Утечка будущей информации | Using information not yet available at the origin | — |
| Feature store | Хранилище признаков | Table of features per origin, each lagged to its release date | `Datasets/modeling/features.parquet` |
| Level | Уровень ряда | Series level over a 12-month window; targets are `log1p(mass) − level` | `level_window` |
| Local model | Локальная модель | One model per series | — |
| Global model | Глобальная модель | One model trained on all series of the panel | — |
| Naive / seasonal naive | Наивный / сезонно-наивный прогноз | Last value / value 12 months earlier; the lower bound every model must beat | `baselines.py` |
| ETS | Экспоненциальное сглаживание | Error-Trend-Seasonal exponential smoothing | `baselines.py` |
| SARIMA | SARIMA | Seasonal ARIMA model | `baselines.py` |
| LightGBM | LightGBM | Gradient-boosted decision trees, trained here with quantile objectives | `learners.py` |
| MLP / GRU | MLP / GRU | Feed-forward and gated recurrent neural networks, global, with a country embedding | `learners.py` |
| Embedding | Эмбеддинг | Learned vector representing each country inside a neural model | `neural.embedding` |
| Quantile (q) | Квантиль | Forecast value below which the outcome falls with probability q; here 0.025, 0.10, 0.50, 0.90, 0.975 | `quantiles` |
| Conformal prediction / CQR | Конформное предсказание | Conformalised quantile regression: widens or narrows intervals using past forecast errors so coverage holds | `calibrate.py` |
| Platt recalibration | Калибровка Платта | Logistic re-mapping of shortfall probabilities; exploratory, added after test results | `recalibration` |
| Ablation | Абляция | Re-running a model with one component removed to measure its value | `abl_*` in `backtest.py` |
| Sensitivity run | Анализ чувствительности | Re-running with a changed assumption (e.g. masking a series' months) | `sensitivities` |
| SHAP | SHAP | Shapley-value feature attributions for tree models | — |
| LOCO | Исключение одной страны | Leave-one-country-out robustness check | — |
| Seed | Начальное значение генератора | Random seed; every learned model runs with 5 | `seeds` |
| Rules version | Версия правил | Frozen modelling rules; any change needs a decision-log entry and a new version | `rules_version`, `decision_log.md` |

## Evaluation metrics and tests

| Term | RU | Meaning |
|---|---|---|
| MASE | Средняя абсолютная масштабированная ошибка | MAE divided by the seasonal-naive MAE (m = 12) of the series' history visible at the origin. < 1 beats seasonal naive. Primary point metric |
| MAE / RMSE | Средняя абсолютная / среднеквадратичная ошибка | Mean absolute / root mean squared error |
| WAPE | Взвешенная абсолютная процентная ошибка | Σ\|error\| ÷ Σ\|actual\| |
| Pinball (quantile) loss | Квантильная функция потерь | Loss that scores a quantile forecast; asymmetric penalty around q |
| CRPS | Непрерывная ранжированная вероятностная оценка | Continuous ranked probability score; scores the whole predictive distribution (approximated from quantiles) |
| Coverage | Покрытие | Share of outcomes inside the 80% or 95% interval; should match the nominal level |
| Interval width | Ширина интервала | Mean upper − lower bound; narrower is better at equal coverage |
| PIT | Интегральное преобразование вероятности | Probability integral transform; a flat histogram means a calibrated distribution |
| Quantile crossing | Пересечение квантилей | A lower quantile above a higher one; a defect to count |
| PR-AUC | Площадь под PR-кривой | Area under the precision–recall curve; suited to rare events such as shortfalls |
| Brier score | Оценка Брайера | Mean squared error of probability forecasts; compared with the base-rate score for skill |
| Recall@budget | Полнота при бюджете тревог | Share of shortfalls caught when only the top 10% of series-origins may be flagged |
| Lead time | Время упреждения | How many months before a shortfall the warning appears |
| Diebold–Mariano (DM), HLN | Тест Диболда–Мариано, поправка HLN | Test of equal forecast accuracy; Harvey–Leybourne–Newbold small-sample correction |
| Holm correction | Поправка Холма | Multiple-testing correction across hypotheses at 5% |
| Benjamini–Hochberg | Поправка Бенджамини–Хохберга | False-discovery-rate correction (EDA correlations) |
| Moving-block bootstrap | Блочный бутстрап | Resampling of consecutive blocks to get confidence intervals for dependent data |
| Kruskal–Wallis | Критерий Краскела–Уоллиса | Non-parametric test used for month-of-year seasonality |
| STL | STL-декомпозиция | Seasonal-trend decomposition by Loess |
| PELT / Bai–Perron | PELT / Бай–Перрон | Structural-break detection methods |
| H1–H4 | Гипотезы H1–H4 | Research hypotheses; see `.claude/spec.md` §2 |
