# Response to the reviewer (comments C1–C46)

Reviewed version: draft of 14 December 2026. Revised version: `revised_manuscript.docx` / `.pdf` (11 pages) and
`revised_supplementary_material.docx` / `.pdf` (14 pages, Tables S1–S29), 19 December 2026.

We thank the reviewer for the detailed comments. Section, table and figure numbers below refer to the revised version. Results marked *exploratory* were
computed after the primary results were known; they are labelled in the same way in the paper. The primary results (rules v1.1) did not change.

| Status | Number | Comments |
|---|---|---|
| Fully addressed | 41 | all others |
| Partially addressed | 4 | C3, C17, C33, C41 |
| Not addressed, additional data needed | 1 | C40 |
| Not applicable | 0 | – |

## Changes the reviewer did not ask for

While checking the numbers we found and corrected the following points ourselves.

1. **Pilot study.** The draft said that the hypotheses were fixed "before any model was trained". This was wrong. A small untuned pilot had compared point forecasts for targets from September 2024 to
   August 2026, months that are also in our evaluation. Section III-E now says so.
2. **Azerbaijani gasoline.** Recorded mass is implausibly low for its value in 14 months of 2015–2018. Together with the known Bolivian error it distorts several averages. Sections III-A, IV-B and IV-E report the effect.
3. **"Global LightGBM is the most accurate model" is withdrawn.** ETS has the lowest MASE at *h* = 3 in four of five data-error analyses. The paper now says that the better models are practically tied.
4. **The pinball advantage over ETS is much smaller than it looked:** 38.8% in all data, 9.0% without the two problem series, and not significant (3.2%) after symmetric cleaning.
5. **Corrected numbers:** 33 and 18 cleaned series-months instead of 89; 24 instead of 26 shortfall cases with an unreleased month in the HHI window; the full ablation range (−3.1% to +2.8%); domestic gasoline production is a share of production plus imports,
   not of use.

---

## Title, abstract and introduction

**C1 [Major] Title says "supply-shortfall risk".** *Fully addressed.* New title: "Probabilistic Forecasting of Petroleum Import-Shortfall Signals in Landlocked Economies: A Panel Benchmark with a Kyrgyzstan Case Study". "Supply-shortfall risk" no longer
appears as a description of the output.

**C2 [Major] "Evidence from Kyrgyzstan" over-promises.** *Fully addressed.* The title now announces a panel benchmark with a case study. The Kyrgyz analysis is also larger: 39 cases per product instead of 30 and 11 (Table IV; see C24).

**C3 [Editorial] Second author's e-mail, corresponding author.** *Partially addressed.* The first author is marked as corresponding author and the second as thesis supervisor. The supervisor's name and title and both e-mail addresses are still placeholders (red) and must be filled in by the authors.

**C4 [Minor] H1–H4 undefined in the abstract.** *Fully addressed.* The abstract states each result in words and uses no hypothesis labels.

**C5 [Minor] Data-cleaning detail in the abstract.** *Fully addressed.* The Bolivian sentence is gone. The abstract now gives the event check (13 of 33 events, 12.5 expected by chance) and the October 2026 rank of Kyrgyz gasoline.

**C6 [Major] Russian share sourced to a news site.** *Fully addressed.* We computed the share from Comtrade partner records: median of monthly shares 2018–2026, 93% for gasoline and 85% for diesel/fuel oil, with a fall to 65% in 2025 for the latter (Section I, Table S5). The
news article is no longer cited. Reports are cited only for events.

**C7 [Minor] Publication lag of Kyrgyzstan.** *Fully addressed.* Kyrgyzstan: median 67.5 days; panel median 85.5 days; eight economies at 200 days or more (Section I; full distribution in Table S4). Kyrgyzstan is a relatively fast reporter, and the motivation now says so.

**C8 [Major] H1 tested on two series; evidence of pre-specification.** *Fully addressed.* (a) H1 stays on the Kyrgyz series because the research question is about Kyrgyzstan; its low power is stated. (b) We added an exploratory comparison over all 22 series: pooling changes MASE by +0.8% (−3.4% to
+6.7%) and improves the pinball loss by 19.9% (13.0% to 25.0%) (Sections IV-B and IV-C, Table S24). (c) Section I gives the commits and dates, and Section III-E says what they cannot prove and that a pilot came first.

## Data and methodology

**C9 [Minor] Source of the country list, exclusions.** *Fully addressed.* UN list of landlocked developing countries [32] plus the landlocked states of Europe. Table S2 gives the reason for each of the 21 excluded economies.

**C10 [Minor] Coverage rules use the evaluation period.** *Fully addressed.* Section III-A calls this look-ahead and gives the count: the same rules on data released by the end of 2022 select 23 series and keep 19 of our 22.

**C11 [Major] "Middle distillates" is misleading.** *Fully addressed.* The product is now "other oils including diesel and fuel oil (HS 271019/20)", in short "diesel/fuel oil", in the text, tables and figures. Section III-A states that fuel oil explains about 55% of the 2023–2024 rise in Kyrgyzstan.
Sections III-A and V explain that a signal on this line cannot be read as a change in diesel supply.

**C12 [Minor] Unit-value thresholds, symmetric rule.** *Fully addressed.* Thresholds and the asymmetry are in Section III-A. The symmetric rule was run with a full rebuild (exploratory): no verdict changes, the H3 estimate falls from +4.5% to −0.4%, and the pinball advantage over ETS is no longer
significant (Section IV-E, Tables VII and S26). We treat it as a stress test, because it also removes 27 probably correct months of April 2020.

**C13 [Minor] Validate distillates.** *Fully addressed.* Ratio to the national balance 0.98–1.39 in complete years, mean absolute difference about 17%, with the reason for ratios above one (Section III-A, Table S5).

**C14 [Minor] Coding of the event calendar.** *Fully addressed.* Section III-A and Supplement S2 name the coder, the rules and the two dates, and state that there was no second coder. Table S6 lists all 37 events with links to their sources.

**C15 [Minor] Definition of ℓ and back-transformation.** *Fully addressed.* Section III-B defines ℓ as the mean of log(1 + *y*), and Equation (2) gives the back-transformation.

**C16 [Minor] One paragraph for deviations.** *Fully addressed.* New Section III-E: what was known beforehand, deviations, remaining look-ahead.

**C17 [Major] Untuned networks, one LightGBM seed.** *Partially addressed.* The networks were **not** tuned. The wording now limits H2 to "default settings" in the abstract, Section III-B, Table VI, Section V and the conclusion. LightGBM was refitted with four more seeds (exploratory): no verdict changes, and the
MASE of the global model at *h* = 3 ranges from 0.972 to 0.996 (Table S27).

**C18 [Minor] N-BEATS citation.** *Fully addressed.* Section III-B and Table S8 describe the residual MLP in full (layers, dropout, epochs, no early stopping, optimizer). N-BEATS is cited only as the inspiration for the block design, with the statement that the model is not N-BEATS.

**C19 [Minor] "At least 30", conformity score, exchangeability.** *Fully addressed.* Equation (4) gives the score and its scale; "30" refers to scores per model and horizon, pooled over series. Exchangeability is called doubtful for this panel. Table S14 reports coverage by series: 0.71 to 1.00, Kyrgyz gasoline 0.72,
Kyrgyz diesel/fuel oil 0.90. Adaptive conformal prediction was not tried.

**C20 [Major] How the probability is obtained.** *Fully addressed.* Equation (6) and the text give the procedure: conformal quantiles, linear interpolation, normal tails, with the threshold in the tail in 10% of cases. Five interpolation and tail rules give almost the same PR-AUC (0.190–0.193). Raw instead of
conformal quantiles reduce the mean probability from 0.171 to 0.102, so the conformal widening is the main cause of the overstatement; there is no Brier skill in any variant (Table S18, exploratory).

**C21 [Editorial] "Promised in the proposal".** *Fully addressed.* Now "the planned evaluation on first-release values".

## Evaluation and results

**C22 [Minor] Why cases are missing.** *Fully addressed.* ETS needs 36 months without a gap (65 cases missing); local LightGBM needs 40 training rows (70 missing). Without these models, on up to 867 cases, the same model has the lowest MASE at *h* = 1 and *h* = 3 (Section III-D, Table S12).

**C23 [Minor] Block length.** *Fully addressed.* Six is twice the three-month target window. The H4 result holds for blocks of 1, 3, 6 and 12 (Table S19).

**C24 [Major] Only 11 Kyrgyz distillate cases.** *Fully addressed.* The loss came from ETS alone, whose 36-month rule cut the common set of all nine models. Table IV now uses 39 cases per product for eight models and shows ETS separately on its own cases (30 and 11). Local LightGBM remains best: 0.892 for gasoline and 0.859 for diesel/fuel oil.

**C25 [Minor] Units.** *Fully addressed.* "kt a year" for annual totals and "kt a month" for monthly means.

**C26 [Major] Wrong reference for shock windows.** *Fully addressed.* The text now cites Table S11. The change for global LightGBM is +0.089 (the draft said +0.090); ETS +0.256.

**C27 [Minor] Pooled coverage hides volatile series.** *Fully addressed.* Coverage by series and by product in Table S14; the range and the two Kyrgyz values are in Section IV-B.

**C28 [Major] Figure 1 and the text disagree.** *Fully addressed.* The old band was mislabelled: the calendar has the Russian gasoline ban from August 2025, and October–December 2025 is the Kyrgyz supply stress. The new Figure 1 shows all Russian bans of 2023–2026 and all Kyrgyz supply events in a separate panel. Section I
describes them with sources and mentions the exemption of Eurasian Economic Union members.

**C29 [Editorial] Figure style.** *Fully addressed.* All figures were redrawn in one style with axis labels. They are stored as vector PDF (used in the LaTeX version) and as 600-dpi images in the Word file.

**C30 [Major] Scaling of pinball loss and widths.** *Fully addressed.* Equations (3) and (8) give the exact formula: five levels, conformal quantiles, tonnes divided by the MASE scale. The code is correct. Two series with data errors produce 88% of the seasonal-naive total, through extreme upper quantiles. Without them the seasonal naive falls
from 2.460 to 0.327. Table V adds medians and a column without the two series, and Table S13 gives the loss for each quantile level.

**C31 [Editorial] Bold type, ETS narrowing.** *Fully addressed.* Both are explained (note to Table V, Section IV-B).

**C32 [Minor] HHI curve, ties.** *Fully addressed.* The curve runs to recall 1. In the old figure it was a thin grey line close to the base-rate line; it now has its own colour. Tied cases enter at one threshold; the HHI takes 436 distinct values in 861 cases (Section III-D, caption of Figure 2).

**C33 [Major] Sign of the ETS difference.** *Partially addressed.* The rows are now labelled "LightGBM minus ..." and the text agrees: ETS ranks slightly better (0.226 against 0.198), not significantly. ETS has no forecast for 65 of the 861 cases, so a comparison on 861 is not possible; both models are compared on the same 796 cases (Table S21).

**C34 [Minor] Cluster bootstrap.** *Fully addressed.* When whole series are resampled, the 95% interval of the PR-AUC difference is −0.003 to +0.298; with series and origins together, −0.031 to +0.407 (exploratory; Table S19). Table VI and Sections IV-C and V now say that H4 depends on a few series.

**C35 [Major] The negative event check is buried.** *Fully addressed.* It has its own Section IV-D and appears in the abstract, the discussion and the conclusion. We replaced the rough reference of 12.8 by an exact one: 12.5 expected, probability of 13 or more 0.50. Kyrgyzstan: one of six, 2.9 expected. Table S22 lists all 33 pairs.

**C36 [Minor] One series moves PR-AUC from 0.190 to 0.272.** *Fully addressed.* Section IV-E explains the mechanism: masking raises later baselines and so changes the labels (64 to 78 positives). Table S20 leaves out one series at a time (0.137 to 0.220).

**C37 [Minor] Was 0.244 copied?** *Fully addressed.* No. The values are 0.2440 (738 cases) and 0.2443 (717 cases) and come from separate runs; they agree only after rounding. ETS changes more because its upper quantiles were inflated by the Bolivian error.

## Discussion and references

**C38 [Major] 111 against 104 shock cases.** *Fully addressed.* H2 uses 111 cases (those of its two models); 104 is the number common to all nine models. The text uses 111, and Table S3 defines both.

**C39 [Minor] Which 36 series?** *Fully addressed.* The number was wrong. The rank is second of the 42 modelled series (out of 44) that have a forecast at the October 2026 origin.

**C40 [Minor] Mirror statistics, monthly national data.** *Not addressed, additional data needed.* Comtrade holds no Russian monthly records after 2021, and the monthly reports of the Kyrgyz statistical office give no fuel detail. Kazakh export records exist but were not collected; they would cover a minor supplier. Section V states this.

**C41 [Editorial] Link and archive with a DOI.** *Partially addressed.* Links in the reference list are clickable, and the LaTeX version uses `\url`. The repository address and the archive DOI are placeholders: the author still has to publish a release.

**C42 [Minor] Check [7] and the 2026 references.** *Fully addressed.* Every DOI was checked against Crossref on 19 December 2026. Kwon and Jeong, Chinn et al. and Yolusever match. We found no peer-reviewed version of Intarasat et al.; the text calls it a preprint. Details: `reference_check.md`.

**C43 [Editorial] Year of Sizza et al.** *Fully addressed.* Volume 60 (issue 1) is 2026; the article appeared online in July 2025. The year is now 2026.

**C44 [Editorial] Peer-reviewed versions.** *Fully addressed.* NeurIPS 2022 (with the published title, "... on *typical* tabular data"), NeurIPS 2019, ICML 2022 and ICLR 2020 are cited.

**C45 [Editorial] [28] incomplete.** *Fully addressed.* Vol. 17, no. 4, pp. 343–356, 2020, from the first page of the article.

**C46 [Editorial] Access date of the Brent series.** *Fully addressed.* Accessed 2 November 2026. The entry also named the daily series; the study uses the monthly one.

## General remarks of the reviewer

- *Text too compressed.* The methods section is longer and gives each procedure its own paragraph and equation. The main text grew from six to about ten pages.
- *Supplement.* Every table number quoted in the paper exists in the supplement, whose result tables are generated from the stored result files. `manuscript/check_numbers.py` confirms 76 statements of the text against these files.
