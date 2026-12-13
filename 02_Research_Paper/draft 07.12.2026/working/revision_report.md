# Revision Report

Research paper: *Probabilistic Forecasting of Petroleum Imports and Supply-Shortfall Risk in Landlocked Economies: Evidence from Kyrgyzstan*.
Input: Research_Paper_Draft_07.12.2026.docx. Output: Research_Paper_Revised_07.12.2026.docx (and PDF). Date: 7 December 2026.

## 1. Summary of the revision

Table 1. Size of the document before and after the revision.

| Item | Before | After |
|---|---|---|
| Pages (A4, as built) | 44 (reported as 49 in the author's Word view) | 39: front matter v, main text 25, Appendix 6, References 3 |
| Main text, Chapters 1-6 (words) | 9,751 | 5,240 |
| Abstract (words) | 235 | 219 |
| Tables in the main text | 15 | 8 (plus 14 in the Appendix) |
| Figures | 9 | 6 (two new diagrams, four result figures) |
| Equations | 9 | 7 |
| References | 78 | 49 (all cited) |

The 30-35-page target was approached but not fully reached: the remaining four pages could only be removed by deleting methodology,
evidence or limitations, which the revision rules exclude. Without the Appendix the paper is 33 pages.

Table 2. Words per chapter.

| Chapter | Before | After |
|---|---|---|
| 1 Introduction | 956 | 610 |
| 2 Related Work | 1,270 | 591 |
| 3 Data and Methodology | 3,075 | 1,634 |
| 4 Results | 2,465 | 1,164 |
| 5 Discussion | 1,467 | 849 |
| 6 Conclusion | 518 | 392 |

## 2. Sections shortened and merged

- Chapter 1: background, problem statement and gap condensed; the four RQs and hypotheses kept, with the H4 criterion stated once (Section 3.8).
- Chapter 2: five sections merged into four (2.1 petroleum import and time-series forecasting; 2.2 probabilistic forecasting and global vs
  local models; 2.3 energy security, supplier concentration and early warning; 2.4 comparative analysis and research gap). Study-by-study
  description replaced by synthesis; the comparison table kept and trimmed to the eight most relevant studies.
- Chapter 3: nine sections merged into eight (data sources and dataset combined; processing and validation combined; supply-shortfall
  risk framework separated from evaluation design). New Table 2 (data sources and their purpose), Table 3 (feature categories) and
  Figure 2 (processing workflow).
- Chapter 4: seven sections merged into five. Five core tables kept: dataset overview, forecasting performance, probabilistic
  evaluation, hypothesis tests, shortfall detection and robustness. Four core figures kept: monthly imports, MASE by model, interval
  coverage, precision-recall curves.
- Chapter 5: five sections merged into four (implications for Kyrgyzstan and other landlocked economies combined).
- Chapter 6: kept its four sections; 6.1 answers RQ1-RQ4 directly; no new results.
- New Figure 1: research framework from data acquisition to hypothesis testing.

## 3. Content moved to the Appendix

- Appendix A: modelled economies and the role of each series (Table A1); counts used in the design (Table A2).
- Appendix B: full feature dictionary (Table B1).
- Appendix C: model specifications and hyperparameters (Table C1).
- Appendix D: MASE and CRPS at every horizon; coverage by horizon; normal vs shock windows; Kyrgyz results (Tables D1-D4).
- Appendix E: alternative labels; raw vs recalibrated probabilities; ablations; Bolivian unit-error sensitivity (Tables E1-E4).
- Appendix F: primary hypothesis tests in full; exploratory H4 comparisons by stratum (Tables F1-F2).

All appendix tables are generated directly from the project's result files, so their numbers match the sources exactly.

## 4. Scientific corrections

1. H4 aligned with the test actually run: the PR-AUC difference is the confirmatory criterion; recall at the 10% alert budget is
   reported descriptively. The refinement of the pre-specified wording is stated in Section 3.8 and applied in 1.4, Table 7, 4.4 and 6.1.
2. Discrimination separated from calibration: forecast-based screening ranks signals better than the HHI, but raw probabilities
   overstate risk and recalibrated ones show no Brier skill; the text no longer calls them calibrated shortfall probabilities.
3. Shortfall labels described as an import-shortfall signal built from recorded volumes, not stocks, retail availability, physical
   disruption or consumption.
4. Bolivian unit error documented: size and period, how it was found, why it passed the checks, why the original data stayed in the main
   protocol, both sensitivity variants, what changed (point-accuracy ranking, H3 estimate, exploratory comparisons) and what did not
   (all Holm verdicts, sign of H4), with the changed label set (78 positives, base rate 0.091) stated.
5. Rolling-origin design explained: why 43 origins (January 2023 to July 2026), expanding windows, no shuffling, visibility by
   first-release date, pseudo-real-time on final-vintage values.
6. Counts made consistent and defined: 43 candidate economies, 44 series from 22 economies, 22 evaluation series from 13 economies,
   43 origins, 861 shortfall forecast cases, 64 positives in 28 episodes; accuracy tables use cases common to all models.
7. Validation architecture stated per source; physical-volume validation exists only for Kyrgyzstan (annual energy balance).
8. Testing caveats stated: the H1 reference is the best local model chosen on the test cases (conservative for H1); overlapping
   three-month windows make errors and labels dependent; H3's contrast also adds economic and unit-value features; confirmatory
   (Holm set) and exploratory analyses are separated.

Further corrections from the two independent reviews:
- The H3 test set is the nine evaluation-set series with high supplier concentration, not seventeen.
- In the import-dominant stratum the HHI ranks above that stratum's base rate, and the forecast probability ranks below most simple forecasts.
- The shock half of H2 fails on the direction of the effect, not only for lack of power.
- Bootstrap intervals are reported for H1, H3 and H4 only.
- The claim that learned models add probabilistic value was narrowed to global LightGBM, the only learned model whose pinball advantage survives the Bolivian correction.
- The policy recommendations were aligned with the results (point forecasts from exponential smoothing or a 12-month mean, intervals from conformally adjusted quantile forecasts).
- Over-strong wording was removed: "validated", "pre-registered", "cannot be applied", "can be absorbed".

All verdicts are unchanged: H1, H2 and H3 not supported; H4 supported against the HHI on PR-AUC, with its qualifications. No result,
statistic or reference was added that is not in the project's result files or verified reference lists.

## 5. Visual formatting

- Layout follows the Ala-Too International University thesis template:
  - title page with university name, title between rules, author and supervisor, department and date;
  - Declaration of Authorship;
  - abstract page with faculty and department header;
  - contents and a compact list of abbreviations.
- Page setup:
  - A4 with 2.5 cm margins;
  - Book Antiqua 12 pt body, 1.5 line spacing, justified, 1.25 cm first-line indent;
  - roman page numbers for the front matter and arabic numbers from Chapter 1.
- Headings:
  - chapters open on a new page with a centred "Chapter N" line and title;
  - sections are 14 pt bold and subsections 12 pt bold.
- Figures are centred, with captions below.
- Tables:
  - captions are placed above, header rows shaded, columns fitted to the page;
  - rows are kept from splitting across pages, and the header row repeats on a new page.
- Equations are numbered (1)-(7).
- References follow APA 7 with hanging indents, preprints labelled.

## 6. Checks performed

- Every number in the main text (237 values) was found verbatim in the project's result files, the generated appendix or the verified first draft.
- Every in-text citation has a reference entry and every entry is cited.
- Every figure and table is referred to in the text, and the numbering is sequential.
- Two independent methodological reviews were applied in full; all items are resolved except those in the Unresolved Issues list.
- The table of contents and page fields were updated; no blank pages remain.
