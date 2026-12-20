# Response to the reviewer (comments C1–C46)

Reviewed version: draft of 14 December 2026. This document answers all 46 comments for the revision of 20 December 2026 (`revised_manuscript.docx`, `revised_supplementary_material.docx`). It replaces the answers of 19 December.
The five comments that were still open are answered first.

Results marked *exploratory* were computed after the primary results were known. The primary results (rules v1.1) have not changed.

| Status | Number | Comments |
|---|---|---|
| Fully addressed | 41 | all others |
| Partially addressed | 5 | C3, C17, C33, C40, C41 |
| Not addressed, additional data needed | 0 | – |
| Not applicable | 0 | – |

## The five remaining comments in brief

| Comment | What was done | Result |
|---|---|---|
| C14 | Written criteria for inclusion, role, country, product and dates; Tables S6, S7 and S8 | All 37 events with start, end and public date and all 91 source addresses |
| C22 | Ranking on common cases, on each model's own cases and on all cases with gaps filled (Table IV, Tables S15–S17) | The most accurate model is the same in all three comparisons at every horizon |
| C37 | The Bolivian masses were corrected from the source records and all nine models rebuilt (Section IV-E, Table IX, Tables S33 and S34) | H1–H3 stay unsupported and H4 holds in the corrected data. H4 does **not** hold if the three problem series are left out |
| C40 | Exports to Kyrgyzstan of all Comtrade reporters downloaded and compared; the newly published crisis months described (Section IV-D, Tables S35–S37) | No independent check of current gasoline imports is possible. The signal fired in the crisis, but the forecasts had not warned of it |
| C42 | All 44 references and 91 event links rechecked (`reference_check.md`) | 27 of 27 DOIs work; the metadata of the 2026 papers are right; [17] is still a preprint |

## Changes the reviewer did not ask for

While checking the numbers we found and corrected the following points ourselves.

1. **Pilot study.** The draft said that the hypotheses were fixed "before any model was trained". This was wrong. A small untuned pilot had compared point forecasts for targets from September 2024 to
   August 2026, months that are also in our evaluation. Section III-E now says so.
2. **Azerbaijani gasoline.** Recorded mass is implausibly low for its value in 14 months of 2015–2018. Together with the Bolivian error it distorts several averages. Sections III-A, IV-B and IV-E report the effect.
3. **The Bolivian error is larger and different from what we wrote.** It is not a factor of 1,000. In 2019–2021 the net-weight field holds cubic metres or zero, and from 2022 every Bolivian net weight is a Comtrade estimate from the value. Both Bolivian series are affected, including the whole test period. See C37.
4. **Kazakh export records.** The version of 19 December said that we had not used them. They were already in our data for 2015–2026. See C40.
5. **"Global LightGBM is the most accurate model" is withdrawn.** ETS has the lowest MASE at *h* = 3 when problem series are excluded or masked; after correction global LightGBM is first again, by 0.008. The paper says that the better models are practically tied.
6. **The pinball advantage over ETS is much smaller than it looked:** 38.8% in the data as published, 9.0% without the two problem series, and 12.3% (7.5% to 18.1%) in the corrected data.
7. **Corrected numbers:** 33 and 18 cleaned series-months instead of 89; 24 instead of 26 shortfall cases with an unreleased month in the HHI window; the full ablation range (−3.1% to +2.8%); domestic gasoline production is a share of production plus imports,
   not of use.

---

## Title, abstract and introduction

**C1 [Major] Title says "supply-shortfall risk".** *Fully addressed.* New title: "Probabilistic Forecasting of Petroleum Import-Shortfall Signals in Landlocked Economies: A Panel Benchmark with a Kyrgyzstan Case Study". "Supply-shortfall risk" no longer
appears as a description of the output.

**C2 [Major] "Evidence from Kyrgyzstan" over-promises.** *Fully addressed.* The title now announces a panel benchmark with a case study. The Kyrgyz analysis is also larger: 39 cases per product instead of 30 and 11 (Table V; see C24).

**C3 [Editorial] Second author's e-mail, corresponding author.** *Partially addressed.* The first author is marked as corresponding author and the second as thesis supervisor. The supervisor's name and title and both e-mail addresses are still placeholders (red) and must be filled in by the authors.

**C4 [Minor] H1–H4 undefined in the abstract.** *Fully addressed.* The abstract states each result in words and uses no hypothesis labels.

**C5 [Minor] Data-cleaning detail in the abstract.** *Fully addressed.* The detail about the Bolivian error is gone; one sentence says that the main result survives correction of the faulty series but not their exclusion. The abstract now gives the event check (13 of 33 events, 12.5 expected by chance) and the Kyrgyz result for the crisis of mid-2026.

**C6 [Major] Russian share sourced to a news site.** *Fully addressed.* We computed the share from Comtrade partner records: median of monthly shares 2018–2026, 93% for gasoline and 85% for diesel/fuel oil, with a fall to 65% in 2025 for the latter (Section I, Table S5). The
news article is no longer cited. Reports are cited only for events.

**C7 [Minor] Publication lag of Kyrgyzstan.** *Fully addressed.* Kyrgyzstan: median 67.5 days; panel median 85.5 days; eight economies at 200 days or more (Section I; full distribution in Table S4). Kyrgyzstan is a relatively fast reporter, and the motivation now says so.

**C8 [Major] H1 tested on two series; evidence of pre-specification.** *Fully addressed.* (a) H1 stays on the Kyrgyz series because the research question is about Kyrgyzstan; its low power is stated. (b) We added an exploratory comparison over all 22 series: pooling changes MASE by +0.8% (−3.4% to
+6.7%) and improves the pinball loss by 19.9% (13.0% to 25.0%) (Sections IV-B and IV-C, Table S29). (c) Section I gives the commits and dates, and Section III-E says what they cannot prove and that a pilot came first.

## Data and methodology

**C9 [Minor] Source of the country list, exclusions.** *Fully addressed.* UN list of landlocked developing countries [32] plus the landlocked states of Europe. Table S2 gives the reason for each of the 21 excluded economies.

**C10 [Minor] Coverage rules use the evaluation period.** *Fully addressed.* Section III-A calls this look-ahead and gives the count: the same rules on data released by the end of 2022 select 23 series and keep 19 of our 22.

**C11 [Major] "Middle distillates" is misleading.** *Fully addressed.* The product is now "other oils including diesel and fuel oil (HS 271019/20)", in short "diesel/fuel oil", in the text, tables and figures. Section III-A states that fuel oil explains about 55% of the 2023–2024 rise in Kyrgyzstan.
Sections III-A and V explain that a signal on this line cannot be read as a change in diesel supply.

**C12 [Minor] Unit-value thresholds, symmetric rule.** *Fully addressed.* Thresholds and the asymmetry are in Section III-A. The symmetric rule was run with a full rebuild (exploratory): no verdict changes, the H3 estimate falls from +4.5% to −0.4%, and the pinball advantage over ETS is no longer
significant under this rule (Section IV-E, Tables VIII and S29). We treat it as a stress test, because it also removes 27 probably correct months of April 2020.

**C13 [Minor] Validate distillates.** *Fully addressed.* Ratio to the national balance 0.98–1.39 in complete years, mean absolute difference about 17%, with the reason for ratios above one (Section III-A, Table S5).

**C14 [Minor] Coding of the event calendar.** *Fully addressed.* Section III-A states the criteria; Supplement S2 gives them in full.
- *Inclusion.* At least one public source, a start dated at least to the month, January 2015 to November 2026, and a possible effect on refined-fuel imports of a panel economy. Events are never inferred from the import data.
- *Supply, demand or policy.* A supply shortfall (24 events) can lower what reaches the country; a demand shock (1) lowers consumption; an import surge (2) follows a loss of domestic refining. Policy measures are not a role of their own: a measure that restricts supply is a supply shortfall, and one without a clear effect
  on imports, such as price regulation, is context (10) and explains no signal (Table S6).
- *Country and product.* Economies named by the source; all economies for global shocks; for Russian export bans every economy that bought at least 25% of the product from Russia in the preceding 12 months, except the exempt members of the Eurasian Economic Union. Gasoline, diesel/fuel oil or both, as the source says; crude-only
  events touch no series.
- *Announcement and start.* Models may use an event only from the date it became public. For nine events this date is unknown and the start date is used. The check of the signal uses the start date, because it asks whether imports fell during the event.
- *Dates and sources.* Table S7 gives start, end with its basis, and public date of all 37 events; Table S8 prints all 91 source addresses. Two dead links were replaced. There was no second coder, which we state as a limitation.

**C15 [Minor] Definition of ℓ and back-transformation.** *Fully addressed.* Section III-B defines ℓ as the mean of log(1 + *y*), and Equation (2) gives the back-transformation.

**C16 [Minor] One paragraph for deviations.** *Fully addressed.* New Section III-E: what was known beforehand, deviations, remaining look-ahead.

**C17 [Major] Untuned networks, one LightGBM seed.** *Partially addressed.* The networks were **not** tuned. The wording now limits H2 to "default settings" in the abstract, Section III-B, Table VII, Section V and the conclusion. LightGBM was refitted with four more seeds (exploratory): no verdict changes, and the
MASE of the global model at *h* = 3 ranges from 0.972 to 0.996 (Table S32).

**C18 [Minor] N-BEATS citation.** *Fully addressed.* Section III-B and Table S10 describe the residual MLP in full (layers, dropout, epochs, no early stopping, optimizer). N-BEATS is cited only as the inspiration for the block design, with the statement that the model is not N-BEATS.

**C19 [Minor] "At least 30", conformity score, exchangeability.** *Fully addressed.* Equation (4) gives the score and its scale; "30" refers to scores per model and horizon, pooled over series. Exchangeability is called doubtful for this panel. Table S19 reports coverage by series: 0.71 to 1.00, Kyrgyz gasoline 0.72,
Kyrgyz diesel/fuel oil 0.90. Adaptive conformal prediction was not tried.

**C20 [Major] How the probability is obtained.** *Fully addressed.* Equation (6) and the text give the procedure: conformal quantiles, linear interpolation, normal tails, with the threshold in the tail in 10% of cases. Five interpolation and tail rules give almost the same PR-AUC (0.190–0.193). Raw instead of
conformal quantiles reduce the mean probability from 0.171 to 0.102, so the conformal widening is the main cause of the overstatement; there is no Brier skill in any variant (Table S23, exploratory).

**C21 [Editorial] "Promised in the proposal".** *Fully addressed.* Now "the planned evaluation on first-release values".

## Evaluation and results

**C22 [Minor] Common-case evaluation.** *Fully addressed.*
- *Why forecasts are missing.* Seven of nine models forecast every case. ETS needs 36 consecutive visible months; gaps in the series cost it 65 of 867 cases at *h* = 3, 28 of them for Kyrgyz diesel/fuel oil. Local LightGBM needs 40 released training examples and misses 70 cases, all for Andorra, a slow reporter
  (Table S17).
- *Common against available cases.* New Table IV (*h* = 3) and Table S15 (all horizons) compare the common cases, each model's own cases, and all cases with the gaps filled by the 12-month mean. The model with the lowest MASE is the same in all three at every horizon. At *h* = 3 only ETS and local LightGBM change places
  (0.983 and 0.982 on the common cases).
- *Whom does the filter favour?* Not global LightGBM: its MASE is 0.976 on the common and 0.974 on the dropped cases. The neural networks and the naive rules look better with the filter, SARIMA looks worse (Table S16).

**C23 [Minor] Block length.** *Fully addressed.* Six is twice the three-month target window. The H4 result holds for blocks of 1, 3, 6 and 12 (Table S24).

**C24 [Major] Only 11 Kyrgyz distillate cases.** *Fully addressed.* The loss came from ETS alone, whose 36-month rule cut the common set of all nine models. Table V now uses 39 cases per product for eight models and shows ETS separately on its own cases (30 and 11). Local LightGBM remains best: 0.892 for gasoline and 0.859 for diesel/fuel oil.

**C25 [Minor] Units.** *Fully addressed.* "kt a year" for annual totals and "kt a month" for monthly means.

**C26 [Major] Wrong reference for shock windows.** *Fully addressed.* The text now cites Table S13. The change for global LightGBM is +0.089 (the draft said +0.090); ETS +0.256.

**C27 [Minor] Pooled coverage hides volatile series.** *Fully addressed.* Coverage by series and by product in Table S19; the range and the two Kyrgyz values are in Section IV-B.

**C28 [Major] Figure 1 and the text disagree.** *Fully addressed.* The old band was mislabelled: the calendar has the Russian gasoline ban from August 2025, and October–December 2025 is the Kyrgyz supply stress. The new Figure 1 shows all Russian bans of 2023–2026 and all Kyrgyz supply events in a separate panel. Section I
describes them with sources and mentions the exemption of Eurasian Economic Union members.

**C29 [Editorial] Figure style.** *Fully addressed.* All figures were redrawn in one style with axis labels. They are stored as vector PDF (used in the LaTeX version) and as 600-dpi images in the Word file.

**C30 [Major] Scaling of pinball loss and widths.** *Fully addressed.* Equations (3) and (8) give the exact formula: five levels, conformal quantiles, tonnes divided by the MASE scale. The code is correct. Two series with data errors produce 88% of the seasonal-naive total, through extreme upper quantiles. Without them the seasonal naive falls
from 2.460 to 0.327. Table VI adds medians and a column without the two series, and Table S18 gives the loss for each quantile level.

**C31 [Editorial] Bold type, ETS narrowing.** *Fully addressed.* Both are explained (note to Table VI, Section IV-B).

**C32 [Minor] HHI curve, ties.** *Fully addressed.* The curve runs to recall 1. In the old figure it was a thin grey line close to the base-rate line; it now has its own colour. Tied cases enter at one threshold; the HHI takes 436 distinct values in 861 cases (Section III-D, caption of Figure 2).

**C33 [Major] Sign of the ETS difference.** *Partially addressed.* The rows are now labelled "LightGBM minus ..." and the text agrees: ETS ranks slightly better (0.226 against 0.198), not significantly. ETS has no forecast for 65 of the 861 cases, so a comparison on 861 is not possible; both models are compared on the same 796 cases (Table S26).

**C34 [Minor] Cluster bootstrap.** *Fully addressed.* When whole series are resampled, the 95% interval of the PR-AUC difference is −0.003 to +0.298; with series and origins together, −0.031 to +0.407 (exploratory; Table S24). Table VII and Sections IV-C, IV-E and V now say that H4 depends on a few series.

**C35 [Major] The negative event check is buried.** *Fully addressed.* It has its own Section IV-D and appears in the abstract, the discussion and the conclusion. We replaced the rough reference of 12.8 by an exact one: 12.5 expected, probability of 13 or more 0.50. Kyrgyzstan: one of six, 2.9 expected. Table S27 lists all 33 pairs.

**C36 [Minor] One series moves PR-AUC from 0.190 to 0.272.** *Fully addressed.* Section IV-E explains the mechanism: masking removes three years from the baselines and so changes the labels (64 to 78 positives). With the corrected masses there are 65 positives and the PR-AUC is 0.179 to 0.200, so 0.272 was an artefact of masking. Table S25 leaves out one series at a time (0.137 to 0.220).

**C37 [Minor] Corrected-data analysis.** *Fully addressed.* The value 0.244 was not copied (0.2440 on 738 cases, 0.2443 on 717). But that run did not correct the data: it masked 36 months. We now separate three things.
- *Excluding* the problem series from the evaluation, *masking* the doubtful months, and *correcting* the records themselves (Section IV-E, Tables VIII and IX).
- *Correction.* Bolivia reported the right mass in other fields of the same records: the alternative quantity in 2019–2021 and the gross weight from 2022. We read the mass from there, for both Bolivian series, without scaling or estimating anything. The corrected price per tonne is 1.2 to 1.5 times that of other importers, as in 2015–2017;
  before, it was 1.7 to 2.5 times (Table S33). The Azerbaijani months have no second quantity, so they can only be masked.
- *Result.* Mean pinball loss at *h* = 3, global LightGBM against ETS: 0.244 against 0.404 as published, 0.243 against 0.253 with the series excluded, 0.250 against 0.248 with masking, 0.240 against 0.268 in the corrected data. On the cases both models share, the advantage in the corrected data is 12.3% (7.5% to 18.1%), not 38.8%.
- *Do the conclusions change?* H1–H3 stay unsupported in every run, and the better models stay practically tied. H4 holds in the corrected data (PR-AUC 0.179 against 0.066, Holm *p* < 0.001). **It does not hold when Azerbaijani gasoline and both Bolivian series are excluded** (35 signals, interval −0.012 to +0.257, Holm *p* = 0.228). We say this in the
  abstract, Table VII, Section IV-E, the discussion and the conclusion.

## Discussion and references

**C38 [Major] 111 against 104 shock cases.** *Fully addressed.* H2 uses 111 cases (those of its two models); 104 is the number common to all nine models. The text uses 111, and Table S3 defines both.

**C39 [Minor] Which 36 series?** *Fully addressed.* The number was wrong. The rank is second of the 42 modelled series (out of 44) that have a forecast at the October 2026 origin.

**C40 [Minor] Independent validation of Kyrgyz imports.** *Partially addressed: everything that public data allow was done; an independent check of current gasoline imports is not possible.*
- *What we checked.* All exports to Kyrgyzstan reported to Comtrade for 2015–2026 (Section IV-D, Tables S35 and S36). Russia has published nothing after December 2021; before that the ratio of Kyrgyz imports to Russian exports was 0.37–0.95 for gasoline. Uzbek records agree within 10% in most years. Kazakh
  records come close for diesel/fuel oil since 2025 (ratio 1.2). Since 2022 an exporter record exists for only 0–5% of the gasoline and 3–37% of the diesel/fuel oil. The monthly reports of the Kyrgyz statistical committee give no fuel detail.
- *The crisis of mid-2026.* Kyrgyzstan has published June and July 2026 since our snapshot. We describe them without changing any result (Table S37). Gasoline imports fell from 35.6 kt in May to 12.2 kt in July. The signal fired for the four windows ending in June to September. The forecasts issued three months earlier gave probabilities of
  0.43, 0.35, 0.32 and 0.02, so the model did not warn of the crisis. Diesel/fuel oil gave no signal.
- *Consequence.* The importer's records are consistent with the reported gasoline shortage but are not independent evidence. We cannot separate a fall in deliveries from late or incomplete recording, and Sections IV-D and V say so.

**C41 [Editorial] Link and archive with a DOI.** *Partially addressed.* Links in the reference list are clickable, and the LaTeX version uses `\url`. The repository address and the archive DOI are placeholders: the author still has to publish a release.

**C42 [Minor] Check of [10] (Kwon and Jeong, [7] in the draft) and the 2026 references.** *Fully addressed.* Rechecked on 20 December 2026 (`reference_check.md`).
- *Kwon and Jeong.* The DOI 10.3389/fmars.2026.1956773 is registered and opens the article: Frontiers in Marine Science, vol. 13, article 1956773, 23 September 2026. The two statements we quote are in its abstract.
- *Other 2026 papers.* Chinn et al. (Journal of Forecasting 45(6), 2954–2968), Yolusever (Forecasting 8(5), 89) and Sizza et al. (Quality & Quantity 60(1), 995–1021) match their records.
- *Research Square preprint.* The DOI 10.21203/rs.3.rs-9995316/v1 works. The page shows "Under Review" and no published version, so the text calls it a preprint.
- *All references.* 27 of 27 DOIs are registered. Title, authors, volume, issue, pages and year agree with Crossref for 25; for the other two the printed article or volume confirms our entry.

**C43 [Editorial] Year of Sizza et al.** *Fully addressed.* Volume 60 (issue 1) is 2026; the article appeared online in July 2025. The year is now 2026.

**C44 [Editorial] Peer-reviewed versions.** *Fully addressed.* NeurIPS 2022 (with the published title, "... on *typical* tabular data"), NeurIPS 2019, ICML 2022 and ICLR 2020 are cited.

**C45 [Editorial] [28] incomplete.** *Fully addressed.* Vol. 17, no. 4, pp. 343–356, 2020, from the first page of the article.

**C46 [Editorial] Access date of the Brent series.** *Fully addressed.* Accessed 2 November 2026. The entry also named the daily series; the study uses the monthly one.

## General remarks of the reviewer

- *Text too compressed.* The methods section is longer and gives each procedure its own paragraph and equation. The main text grew from six to about twelve pages.
- *Supplement.* Every table number quoted in the paper exists in the supplement, whose result tables are generated from the stored result files. `manuscript/check_numbers.py` confirms 106 statements of the text against these files.
