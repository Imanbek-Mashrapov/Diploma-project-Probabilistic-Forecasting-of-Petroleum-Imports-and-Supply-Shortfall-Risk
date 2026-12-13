# Unresolved Issues

Items that need the author's or the supervisor's confirmation before submission. None of them was resolved by guessing.

## 1. Personal and institutional information

1. Supervisor name and title: placeholder "[Supervisor name, title]" on the title page and in the affiliations. The AIU template shows
   a sample supervisor name; it was not copied.
2. Corresponding e-mail: placeholder "[e-mail]".
3. Repository URL in Data and Code Availability: placeholder "[REPOSITORY URL]".
4. Degree label on the abstract page ("BSc"), department and faculty names, and the date line: confirm the exact wording the
   department expects.
5. Declaration of Authorship: taken from the template; sign and date only after your own final revision of the text.

## 2. Research decisions

6. Main analysis: the paper keeps the uncorrected run as the main analysis because its protocol was fixed before the test block was
   scored, and reports the Bolivian correction as a sensitivity analysis. The supervisor's earlier ruling asked for a corrected run for
   the article. Decide which run is primary, and record the decision in the decision log. If the corrected run becomes primary, Chapters
   4-6 and the Appendix must be regenerated from new results.
7. Rule sign-off: the cleaning rules and coverage (tier) thresholds were fixed internally on 24 November 2026 and still need the
   supervisor's sign-off.
8. H4 operationalisation: the pre-specified H4 named both PR-AUC and recall; the paper treats the PR-AUC difference as the confirmatory
   test (the one implemented) and recall as descriptive. Confirm this reading with the supervisor.

## 3. Statistical and methodological points that cannot be fixed with the existing results

9. H1 reference model: the best local model was selected on the Kyrgyz test cases. The selection favours the reference, so the H1
   result is conservative, but the protocol did not fix the reference in advance. A rerun with a pre-specified reference would remove this.
10. Dependence: overlapping three-month windows make errors and labels serially dependent. The Harvey-Leybourne-Newbold correction and
    the block bootstrap (blocks of six) address this only in part; the 64 positives form 28 episodes in 12 series, so the effective
    sample for H4 is small.
11. H2 shock windows: no confidence interval was computed for the H2 comparisons; the table reports the estimate and p-value only.
12. LightGBM was run with one seed (the neural networks average five); the protocol asked for at least five seeds per learned model.
13. Models and checks not run: random forest, XGBoost, TCN, N-BEATS, the temporal fusion transformer, tree SHAP, COVID-19 exclusion,
    Bai-Perron breaks on forecasts, results without 2015-2017, and leave-one-country-out beyond Kyrgyzstan.
14. Partial look-ahead in features:
    - the supplier HHI includes an unreleased month at 2.7% of test origins;
    - the fixed two-month consumer-price lag is shorter than the actual lag for 10 of 22 reporters;
    - the event calendar was compiled with hindsight, and 9 of 37 events lack an announcement date;
    - the low-unit-value rule uses a centred median (no test-block months affected).
15. Data vintage: release dates belong to the reporter-month, not to the current record, so revised values appear at their
    first-release date. Public Comtrade does not expose earlier vintages, so first-release evaluation was not possible.
16. Coverage groups were screened on the full window, including the test block; a screen as of December 2022 would add nine series to
    the evaluation set. The code uses one tier rule set while the settings file describes another; the documentation should name the
    one actually used.
17. Importer types (import-dominant vs producer or refiner) were assigned by hand and are not sourced.
18. Kyrgyz "distillates" include fuel oil, which six-digit codes cannot separate; Kyrgyz refining may depend on imported crude, which
    was not analysed.
19. The project's decision log describes the first-release date as the date of the latest revision and calls the rule "conservative";
    the code uses the first release of the reporter-month. A correcting log entry is recommended (outside the paper).

## 4. References

20. Missing bibliographic details: volume and issue for Veselinović and Radukić (2021) and Akhmetov (2015); volume and article
    number for Zhao et al.
21. Holm (1979), Cleveland et al. (1990) and Ke et al. (2017) are not indexed in Crossref; their entries follow the standard published
    records and should be checked against the originals.
22. Romano et al. (2019), Zaffran et al. (2022), Grinsztajn et al. (2022) and Oreshkin et al. (2019) are cited as preprints although
    published versions exist (NeurIPS, ICML, ICLR); switch only after checking the published records.
23. Platt scaling (recalibration) has no citation in the project's verified sources.
24. The Russian share of Kyrgyz fuel supply (about 95%, "historically") comes from a press report, not an official statistic.
25. Several sources were assessed from abstracts only; read the full texts of the works the arguments rest on, at least Montero-Manso
    and Hyndman (2021), Romano et al. (2019) and Kwon and Jeong (2026).

## 5. Formatting requirements to confirm

26. Page target: the revised paper has 39 pages, of which 6 are appendix and 3 references (33 without the appendix). Confirm whether
    the department counts the appendix and whether a shorter version is required.
27. Font and spacing: Book Antiqua 12 pt with 1.5 spacing was used to match the template; confirm whether Times New Roman is
    required.
28. Citation style: APA 7 (author-year) is used; confirm that the department or the target journal does not require IEEE.
29. The template is a LaTeX thesis template; the Word version reproduces its look but not its exact typography. Confirm whether a LaTeX
    submission is expected.
