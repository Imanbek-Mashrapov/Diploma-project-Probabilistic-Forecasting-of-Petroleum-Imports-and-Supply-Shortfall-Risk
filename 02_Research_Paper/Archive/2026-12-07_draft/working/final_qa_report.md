# Final QA Report

Research paper: *Probabilistic Forecasting of Petroleum Imports and Supply-Shortfall Risk in Landlocked Economies: Evidence from Kyrgyzstan*.
Input: Research_Paper_Revised_07.12.2026.docx (second revision stage). Date: 7 December 2026.
Status legend: **Verified** means re-checked against the project's code or experimental data in this stage; **Carried over** means taken
from an earlier review and not re-derived here.

## 1. Deliverables

Table 1. Files produced in the Final folder.

| File | Content |
|---|---|
| Final/Research_Paper_Final.tex | Complete LaTeX source in the AIU thesis-template layout; figures in Final/figures/ |
| Final/Research_Paper_Final.pdf | Compiled from the .tex with Tectonic 0.17 (XeTeX), 41 pages: front matter i-v, Chapters 1-6 on pages 1-25, Appendix 8 pages, References 3 pages |
| Final_QA_Report.docx | This report: corrections, checks, unresolved issues and the issues that need the original experimental data |

The Word file Research_Paper_Revised_07.12.2026.docx is superseded: it does not contain the corrections below.

## 2. Scientific corrections

1. **Abstract.**
   - The main-analysis results and the Bolivian sensitivity experiment are now reported in separate sentences.
   - Main analysis: point accuracy differs little among the better models; 80% coverage 0.84-0.89.
   - Sensitivity: the correction changes no verdict but makes exponential smoothing the most accurate at one to six months.
   - Verified against Tables 5 and E4. 220 words.
2. **H2 comparison.**
   - The confirmatory H2 test compares the MLP with global LightGBM. The GRU is an additional benchmark and enters no hypothesis test.
   - Stated in Section 3.5 and in the answer to RQ2 (6.1).
   - Verified: results.json records neural_selected = mlp_global, chosen on the 2021-2022 calibration origins, and every H2 comparison uses the MLP.
3. **H3 explanation.** Section 4.4 now explains why H3 is not supported despite the +4.5% point estimate:
   - the 95% interval (-3.0% to +12.4%) contains both zero and the 3% threshold;
   - the one-sided p-value is 0.163 raw and 0.490 after Holm adjustment;
   - the estimate falls to +0.4% after the Bolivian correction.

   Verified against results.json and the sensitivity results.
4. **861 versus 867 cases.** Reconciled from the feature store and forecast archive (Verified):

   | Count | What it is |
   |---|---|
   | 940 | Evaluation-series and origin pairs with a forecast (22 x 43 = 946, less 6 with too few visible months) |
   | 867 | Pairs whose single target month at h = 3 is observed (used by H2 and the ablations in Table E3) |
   | 861 | Pairs with all three months of the target window observed; the shortfall label requires this (used by H4) |
   | 738 | h = 3 cases common to all nine models |

   The explanation was added to Section 3.8, Table A2 and the caption of Table E3.
5. **Look-ahead and as-of availability.** Section 3.4 was rewritten with re-checked figures.
   - **HHI. Verified.** The 12-month HHI window includes a month not yet released at the origin in 26 of the 861 shortfall cases (3.0%), 20 of them Kyrgyz. This replaces the earlier "2.7% of test origins", which used a different base and was not reproduced.
   - **Largest-supplier and Russian shares. Verified in code.** These are single-month values of the last visible month, so they have no timing look-ahead. Their values are final-vintage.
   - **Consumer prices. Verified.** At the November 2026 snapshot the latest monthly CPI was three or more months old for 10 of 22 modelled economies, and Andorra has no monthly index, so the fixed two-month lag probably looks ahead for these economies.
   - **Events. Verified.** 9 of 37 events lack an announcement date; the code then uses the start date as the public date.
   - **Unit values. Verified.**
     - The feature uses visible months only.
     - The low-unit-value cleaning rule, which uses a centred median, removed 31 months in the 44 modelled series: 26 before 2023 and 5 from 2023, all 5 in training-only series.
     - None falls in an evaluation series during the test block.
     - This replaces the earlier "18 historic months", which was not reproduced.
6. **Pseudo-real-time.**
   - Every occurrence of "real-time" was checked. The design is described only as pseudo-real-time with release-lag emulation on final-vintage values.
   - The remaining "real-time" strings are citations of other works.
7. **Signal versus physical shortage.** Every occurrence of "shortage" was checked. The signal is described as a fall in recorded imports, never as an observed physical shortage.
8. **Consistency.**
   - H1-H4 statements and criteria were compared across Sections 1.4, 3.8, Table 7, 5.1 and 6.1.
   - Tightened: 5.1 now names the Bolivian correction, limits "HHI below the base rate" to the pooled sample, and limits the H4 basis to series "provisionally classed as producers or refiners".
   - Tightened: 6.1 states the MLP versus global LightGBM comparison.
   - All 101 numerical values in the Chapter 4 tables are found in the result files; 73 of them also appear in the appendix tables.

No verdict, statistic or table value was changed.

## 3. Formatting corrections

- **AIU template layout in LaTeX.**
  - Title page with the university name in dark red, the title between rules, author and supervisor blocks, department and date.
  - Declaration of Authorship.
  - Abstract page with faculty header, keywords and affiliations on the same page.
  - Contents, followed directly by a compact four-column List of Abbreviations, without an extra page break.
- **Typography.** Palatino (TeX Gyre Pagella, the typeface of the AIU LaTeX template), 12 pt, 1.5 spacing, justified, 1.25 cm indent, A4 with 2.5 cm margins.
- **Headings.** Chapters open on a new page with a centred "Chapter N" line; sections 14 pt bold, ragged right for long titles.
- **Page numbering.** Roman for front matter, arabic from Chapter 1. The table of contents is generated automatically.
- **Numbering of objects.**
  - Figures 1-6, Tables 1-8 and equations (1)-(7) are numbered continuously, matching the text; LaTeX's default per-chapter numbering was switched off.
  - Appendix tables are numbered A1-F2.
- **Tables.**
  - Captions sit above the table, with booktabs rules and header rows repeated on continuation pages.
  - Body text is single-spaced, and column widths are set in proportion to their content so that no column is too narrow for its longest word.
- **Figures.** Placed in position with captions below; diagrams at 95% of the text width, result figures at 72%.
- **Mathematics.** The seven equations and the symbols defined after them are set in proper mathematical notation.
- **Fixes and checks.**
  - A broken DOI link (Brier, 1950, which contains parentheses) was fixed.
  - There are no blank pages.
  - The remaining overfull lines are at most 8.6 pt, all inside table cells.

## 4. References

- 49 entries; every in-text citation has an entry and every entry is cited; no duplicates.
- **DOIs.** All 35 DOIs were resolved against Crossref (journals) or DataCite (arXiv), comparing title, year and first author. All 35 match.
  - arXiv DOIs were normalised to the form 10.48550/arXiv.NNNN.
  - The DOI of Oreshkin et al. (2019) was added after checking it in DataCite.
  - The World Trade Organization chapter DOI ends in ".zhtml"; this is the registered DOI and resolves.
- **Preprints.** Six preprints are labelled [Preprint] with their server: Agyekum and Obese, Grinsztajn et al., Intarasat et al., Oreshkin et al., Romano et al., Zaffran et al.
- **Entries without a DOI (14).**
  - Web and statistical sources: Economist.kg, Enerdata, Global Trade Alert, IEA, Kun.uz, Kwan, NSC, EIA, UN Comtrade, World Bank.
  - Holm (1979): JSTOR stable URL.
  - Ke et al. (2017): NeurIPS proceedings.
  - Akhmetov (2015).
  - Oreshkin et al. now has a DOI.

## 5. Final validation

Table 2. Final validation checklist.

| Check | Result |
|---|---|
| All six chapters present | Pass |
| RQ1-RQ4 and H1-H4 consistent across 1.4, 3.8, Table 7, 5.1, 6.1 | Pass |
| Statistical results preserved | Pass: no value changed; all table values found in result files |
| Appendix tables agree with the main text | Pass: generated from the result files; 73 shared values identical |
| All figures and tables referenced in the text | Pass: Figures 1-6, Tables 1-8, A1-F2 |
| No hidden placeholders | Pass: three visible placeholders, printed in red (Section 6) |
| No accidental blank pages | Pass |
| AIU template layout | Pass, subject to the department's confirmation of font and page limit |
| Page target 30-35 | Not met: 41 pages (33 without the 8-page Appendix) |

## 6. Unresolved issues requiring the author or supervisor

1. Placeholders: supervisor name and title, corresponding e-mail, repository URL. Not filled because the information is not available.
2. Main analysis: the uncorrected run is primary, with the Bolivian correction as a sensitivity analysis; the supervisor's earlier ruling asked for a corrected run for the article. Decide and record the decision in the project's decision log.
3. Supervisor sign-off of the cleaning rules and coverage thresholds (fixed internally on 24 November 2026), and of the H4 reading (PR-AUC confirmatory, recall descriptive).
4. References:
   - Veselinović and Radukić (2021): the Crossref record gives issue 1 and first page 343 but no volume, so the volume is left blank.
   - Akhmetov (2015) is not indexed in Crossref; volume and issue are missing.
   - Romano et al. (2019), Zaffran et al. (2022), Grinsztajn et al. (2022) and Oreshkin et al. (2019) have conference versions that could not be verified in Crossref or DataCite, so they remain cited as preprints.
   - Platt scaling has no citation in the project's verified sources.
   - The 95% Russian share is a press figure, not an official statistic.
5. Formatting to confirm:
   - whether the department counts the Appendix in the page limit;
   - whether Palatino is acceptable (Times New Roman or Book Antiqua otherwise);
   - APA 7 versus IEEE citation style;
   - the degree label "BSc" on the abstract page.

## 7. Scientific issues still requiring verification against the original experimental data

These cannot be settled by editing; each needs a rerun, a recount at feature-store level or new source data.

1. **HHI look-ahead (26 of 861 shortfall cases).**
   - The recount approximates partner presence by the monthly partner count.
   - Recompute the 12-month HHI from release-masked partner rows inside the feature store and rerun H4. The Kyrgyz cases are the most affected.
2. **Consumer-price lag.**
   - Historical CPI release dates are not in the data; staleness at the snapshot is only a proxy.
   - Country-specific lags would need sourced release calendars and a rerun.
3. **Event announcement dates.** Nine events use their start date as the public date. Source the announcement dates and rerun the shock features and the event label.
4. **Earlier figures that did not reproduce.**
   - "2.7% of test origins" (HHI) and "18 historic months" (low-unit-value rule) differ from this stage's recounts (3.0% of 861 cases; 31 months).
   - The bases probably differ. Confirm which definition earlier project documents used.
5. **LightGBM single seed.** The protocol asked for at least five seeds per learned model; rerun with five seeds.
6. **H1 reference model.** It was selected on the Kyrgyz test cases, which makes H1 conservative. Rerun with a reference fixed in advance.
7. **H2 shock windows.** No bootstrap interval was computed for H2; adding one requires a code change and a rerun.
8. **Serial dependence.** Overlapping three-month windows make errors and labels dependent; the 64 positives form only 28 episodes. Consider an episode-level or wider-block bootstrap.
9. **Bolivian correction and other unit breaks.**
   - The corrected run exists only as a sensitivity analysis.
   - Similar unit-scale breaks suspected in Burundi, Kazakhstan and Azerbaijan training series were not checked.
10. **Data vintage.** About half of the reporter-months were re-released, and revised values are shown at their first-release date. True first-release evaluation needs vintages collected over time.
11. **Coverage screening and importer types.**
    - Coverage groups were screened on the full window; a screen as of December 2022 would add 9 evaluation series, and that sensitivity was not run.
    - Importer types are hand-assigned and unsourced.
12. **Protocol checks not run.**
    - Models: random forest, XGBoost, TCN, N-BEATS, Temporal Fusion Transformer.
    - Analyses: tree SHAP, COVID-19 exclusion, Bai-Perron breaks on forecasts, results without 2015-2017, leave-one-country-out beyond Kyrgyzstan.
13. **Kyrgyz middle distillates.** The series include fuel oil, which six-digit codes cannot separate. Kyrgyz refining may rely on imported crude, which was not analysed.
