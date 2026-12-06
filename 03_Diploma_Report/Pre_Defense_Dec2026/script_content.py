# -*- coding: utf-8 -*-
"""Speaker script for the first pre-defence (December 2026).

Shared by build_deck.py (slide notes) and build_docs.py (speaker-script DOCX).
Every number here is taken from a project file named in EVIDENCE (build_docs.py).
AI-assisted draft: the student must rewrite it in their own words before use.
"""

SLIDES = [
    dict(
        n=1, title="Title", time=30,
        speech=(
            "Good morning, members of the committee. My name is Imanbek Mashrapov, and my supervisor is "
            "Dr. Remudin Reshid Mekuria. Today I present the first pre-defence of my diploma thesis, "
            "\"Probabilistic Forecasting of Petroleum Imports and Supply-Shortfall Risk: Evidence from Kyrgyzstan "
            "and Other Landlocked Economies\". My project is in the Scientific Article category. As the faculty "
            "guideline requires for the first pre-defence, I will focus on Sections 1 to 3: the problem, the aim and "
            "objectives, and the methods and material. I will also show some first results, and I will clearly "
            "mark them as preliminary."
        ),
        key="This is a scientific-research thesis at the first pre-defence stage: Sections 1-3, with preliminary results only.",
        question="Why did you choose the Scientific Article category and not Full-Stack Development?",
        transition="Let me begin with why this topic matters.",
    ),
    dict(
        n=2, title="Research background and context", time=50,
        speech=(
            "Kyrgyzstan is a landlocked country. Petrol and diesel arrive by road and rail, from few suppliers and "
            "through few border crossings. The national fuel and energy balance shows that in 2024 net imports covered "
            "about 77 percent of domestic gasoline use and 86 percent of diesel use. The chart shows monthly imports "
            "of gasoline and distillates from UN Comtrade, the United Nations customs database. Supply is very "
            "concentrated. Over the last twelve released months, Russia supplied about 90 percent of Kyrgyz gasoline "
            "imports by mass. The Herfindahl-Hirschman index, or HHI, is the sum of squared supplier shares. For Kyrgyz "
            "gasoline its median value is 0.89, which is close to one dominant supplier. When Russia restricted fuel "
            "exports in 2023, and when Kyrgyzstan banned its own fuel exports in July 2026, it became clear that a "
            "small importer needs an early signal of falling imports."
        ),
        key="Kyrgyzstan depends on imports and on one supplier, so an early signal of falling imports has practical value.",
        question="Why Kyrgyzstan and not Kazakhstan or Uzbekistan?",
        transition="This leads to the research problem.",
    ),
    dict(
        n=3, title="Problem statement", time=45,
        speech=(
            "So what is the problem? Customs statistics describe the past, and they appear with a delay: from about "
            "one month to more than two years, depending on the country. Planners therefore see a fall in imports only "
            "after it has happened. Existing studies mostly forecast fuel demand, not imports. They usually study one "
            "country, often with annual data, and they give a single number without any uncertainty. Supply-security "
            "indices such as HHI only describe the supplier mix. They give a ranking, not a probability, and they have "
            "rarely been tested as predictors. The research gap is this: I did not find a tested, calibrated and "
            "publication-lag-aware probabilistic forecast of monthly fuel imports for landlocked economies. One "
            "important point: my signal measures a fall in recorded imports. It is not a confirmed physical fuel shortage."
        ),
        key="No existing approach gives a tested, calibrated, lag-aware probability of a fall in monthly fuel imports.",
        question="What exactly does your shortfall signal measure, and why is it not a physical shortage?",
        transition="From this gap I derived the aim and the objectives.",
    ),
    dict(
        n=4, title="Research aim and objectives", time=40,
        speech=(
            "The aim is to find out whether monthly physical imports of refined fuel, and the risk of an "
            "import-shortfall signal, can be forecast out of sample with calibrated uncertainty, using only "
            "information that was public on each forecast date. The six objectives come from my approved proposal: "
            "build an audited data panel; define the shortfall target; compare the models; measure the value of "
            "pooling, supplier and shock information; calibrate the forecasts and evaluate the warnings; and build a "
            "prototype monitor. The labels show the status. The first objective is largely met. The others are partly "
            "met. The scope is two products, gasoline and distillates, and monthly data from 2015 to August 2026."
        ),
        key="Each objective maps to one step of the method and one measurable output.",
        question="Objective 2 says the target separates supply stress from weak demand. Did you show that?",
        transition="The objectives are tested through four research questions.",
    ),
    dict(
        n=5, title="Research questions and hypotheses", time=50,
        speech=(
            "There are four research questions, each with one hypothesis. I fixed them before I trained any model. "
            "H1 says that one global model trained on all countries reduces the Kyrgyz forecast error by at least five "
            "percent compared with the best local model, three months ahead. H2 says that neural networks will not "
            "beat gradient boosting overall, but will beat it during shock periods. H3 says that supplier structure "
            "and shock information reduce the quantile loss by at least three percent for series that depend on one "
            "supplier. H4 says that a shortfall probability taken from the forecast ranks real shortfalls better than "
            "an HHI ranking. Each hypothesis is tested at the five percent level with Holm correction, because there "
            "are four tests. A negative result is reported in the same way as a positive one."
        ),
        key="Four pre-registered hypotheses, each with a fixed metric, comparison and decision rule.",
        question="Why Holm correction, and what happens if a hypothesis is rejected?",
        transition="Next, how these questions relate to the existing literature.",
    ),
    dict(
        n=6, title="Literature review and research gap", time=45,
        speech=(
            "This table summarises the literature review. Petroleum studies, such as Zhu 2023 and Sharma and "
            "co-authors 2024, forecast demand rather than imports, and they give point forecasts. Probabilistic "
            "forecasting is well developed: Gneiting and Raftery defined proper scoring rules, and Romano and "
            "co-authors proposed conformalised quantile regression, which I use. Montero-Manso and Hyndman showed that "
            "global models can be as good as local ones. Concentration indices, like those of Gupta and of Le Coq and "
            "Paltseva, are descriptive. The closest study is Kwon and Jeong 2026, who tested concentration as an early "
            "warning for Korea, a maritime economy. So my contribution is not a new algorithm. It is a careful "
            "application and evaluation for landlocked fuel importers."
        ),
        key="The gap is an application and evaluation gap, not a new algorithm.",
        question="What is the actual scientific novelty of your research?",
        transition="To answer these questions I needed a reliable dataset.",
    ),
    dict(
        n=7, title="Data and research materials", time=50,
        speech=(
            "The main source is UN Comtrade: monthly imports by six-digit product code and by partner country. "
            "The snapshot of 2 November 2026 has 878 raw responses. Each one is stored unchanged with a SHA-256 "
            "checksum, so I can show that the data were not changed. After cleaning, the research dataset has two "
            "levels. Tier 1 is used for evaluation: 22 series from 13 countries, with 3,021 monthly observations. "
            "Tiers 1 and 2 together are used for training: 44 series from 22 countries. The targets are imports in "
            "tonnes of the gasoline proxy and of distillates. I do not call the second one diesel, because six-digit "
            "codes cannot separate diesel from jet fuel or fuel oil. For Kyrgyz gasoline, Comtrade agrees with the "
            "national energy balance within 3.7 percent on average over six full years. Missing months stay missing. "
            "I never fill them with zero."
        ),
        key="The panel is audited, versioned and validated against an official national source for Kyrgyzstan.",
        question="How do you handle missing and unreliable trade data?",
        transition="Now the method that turns these data into forecasts.",
    ),
    dict(
        n=8, title="Research methodology", time=45,
        speech=(
            "This is the research workflow in eleven steps. The most important design choice is step five. The "
            "feature store is as-of: at each forecast date a model can only see data that had been released by that "
            "date. This prevents look-ahead leakage. The models go from simple to complex: naive and seasonal "
            "baselines, ETS and SARIMA, then LightGBM gradient boosting, and two small global neural networks, an "
            "MLP and a GRU. All models produce quantiles, so we get intervals, not only one number. A conformal step "
            "then corrects the interval width using past errors. The shortfall probability is read directly from this "
            "forecast distribution, so no separate classifier is trained on the rare labels."
        ),
        key="The as-of design means every forecast uses only data that were public at that time.",
        question="How exactly do you prevent data leakage?",
        transition="The next slide shows how this is implemented and how the experiment is designed.",
    ),
    dict(
        n=9, title="Research architecture and experimental design", time=50,
        speech=(
            "Here is the architecture of the research prototype. Data flow strictly forward: ingestion, validation, "
            "processing, the versioned research dataset, the as-of feature store, the models, calibration and the "
            "risk signal. At the end, a FastAPI service and a Streamlit dashboard show the stored results. The "
            "screenshot shows the dashboard running locally for Kyrgyz gasoline. Below is the experimental design. "
            "Training data start in 2015. Origins in 2021 and 2022 are used only for calibration. The test block has "
            "43 monthly origins, from January 2023 to July 2026, with horizons of one, three and six months. For "
            "reproducibility, the software versions are pinned, and one command recreates the evaluation tables "
            "exactly. This is a research prototype, not a production system. Docker is prepared but not yet verified."
        ),
        key="A reproducible, layered research prototype with a strict rolling-origin test design.",
        question="How can another researcher reproduce your experiments?",
        transition="Now the preliminary results of the first full run.",
    ),
    dict(
        n=10, title="Preliminary results: forecast accuracy", time=55,
        speech=(
            "These results come from version 1.0 of the run, so they are preliminary. The chart shows MASE three "
            "months ahead. MASE is the mean absolute scaled error: one equals the historical error of a seasonal naive "
            "forecast, and lower is better. Global LightGBM is the best with 0.976, but the differences are small. The "
            "twelve-month mean, ETS and local LightGBM are almost the same. The table shows the hypothesis tests. H1 "
            "is not supported: for Kyrgyzstan the global model was 13.8 percent worse, but the interval is wide. H2 is "
            "not supported: the neural models were worse overall and also in shock windows. H3 is not supported: the "
            "effect is positive, 4.5 percent, but not significant. One positive finding: after the conformal step, the "
            "80 percent intervals cover 86 percent of outcomes, compared with 67 percent before."
        ),
        key="H1-H3 are not supported; calibration of the intervals works.",
        question="Your hypotheses H1 to H3 failed. Is the research still valuable?",
        transition="The second group of results concerns the shortfall signal.",
    ),
    dict(
        n=11, title="Preliminary results: import-shortfall signal", time=55,
        speech=(
            "This is hypothesis H4. The chart shows PR-AUC, the area under the precision-recall curve. It is a good "
            "metric when events are rare: here only 7.4 percent of cases are shortfalls. For the primary label, the "
            "forecast probability reaches 0.19, while the HHI ranking reaches 0.065. With an alert budget of 10 "
            "percent of cases, the forecast catches 30 percent of shortfalls, and HHI only 8 percent. So H4 is "
            "supported, with p below 0.001 after Holm correction. But I must state three limits. First, in an "
            "exploratory check the forecast is not significantly better than simple forecasts. Second, there are only "
            "28 separate episodes. Third, the raw probabilities are too high, and even after recalibration they are not "
            "better than the base rate on the Brier score. So the signal ranks risk, but it is not a reliable "
            "probability, and it is not a physical shortage."
        ),
        key="The forecast ranks shortfall signals better than HHI, but its probability level is not yet reliable.",
        question="Can you claim that your model predicts physical fuel shortages?",
        transition="Let me summarise where the project stands.",
    ),
    dict(
        n=12, title="Current progress and limitations", time=40,
        speech=(
            "Where is the project now? Data collection and validation are done. The model benchmark, calibration and "
            "evaluation have run once, as version 1.0. The prototype monitor works locally, and 134 automated tests "
            "pass. Sections 1 to 3 of the thesis exist as drafts, which I am rewriting in my own words. The main "
            "limitations are on the right. There is one data snapshot with the latest values, so the design is "
            "pseudo-real-time. The shortfall labels are weak: they matched only 13 of 33 documented events, about what "
            "chance gives. Some planned models and robustness checks are not run yet, and the hyperparameters are not "
            "tuned. Finally, the frozen rules still need my supervisor's review."
        ),
        key="The work is at the planned 40-50 percent stage, with its limitations stated openly.",
        question="What are the limitations of your current dataset?",
        transition="Finally, the plan until the final defence.",
    ),
    dict(
        n=13, title="Next steps and conclusion", time=35,
        speech=(
            "Before the April pre-defence I plan: supervisor review of the frozen rules, a third Comtrade snapshot to "
            "measure revisions, a re-selection of the series using data up to 2022 only, and the planned robustness "
            "checks. I will also verify the Docker deployment and a clean installation on Linux. Then I will write "
            "Section 4 and prepare the article, with arXiv as the planned preprint route. To conclude: as far as my "
            "searches show, this is the first tested, calibrated and publication-lag-aware benchmark of fuel-import "
            "shortfall signals for landlocked economies, and it reports negative results as openly as positive ones."
        ),
        key="The contribution is an honest, reproducible benchmark; the next steps strengthen its validity.",
        question="What is your individual contribution?",
        transition="",
    ),
    dict(
        n=14, title="Thank you / Questions", time=10,
        speech="Thank you for your attention. I am ready for your questions.",
        key="",
        question="",
        transition="",
    ),
]

TOTAL_SECONDS = sum(s["time"] for s in SLIDES)
