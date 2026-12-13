# Editorial change log and scientific integrity audit

Paper: *Probabilistic Forecasting of Petroleum Imports and Supply-Shortfall Risk in Landlocked Economies: Evidence from Kyrgyzstan*

- Source: `02_Research_Paper/draft 07.12.2026/Final/Research_Paper_Final.tex` (AIU report template, six chapters, Appendices A-F).
- Output: `02_Research_Paper/draft 13.12.2026/main.tex` + `refs.bib` + `figures/` (IEEEtran conference class, two columns).
- Evidence checked against: `04_Experiments_and_Data/Results/phase3/results.md`, `results.json`, `tables/*.csv`, `Results/phase3/sensitivity/*/results.{md,json}`, `Results/phase3/vintage_comparison.md`, `Results/phase2_5/statistical_review.md`, `config/settings.yaml`, and `draft 07.12.2026/working/facts.md` (fact sheet of the 07.12 draft).
- Rules version: the paper now reports **rules v1.1** (decision log 2026-12-13: importer types sourced from the UN Energy Statistics Database). v1.1 changes only the strict-importer ablation and the exploratory importer-type strata; every other number is identical to v1.0.

---

## Deliverable 2: Editorial change log

### Structural changes

| Source (07.12) | Revised (13.12) |
|---|---|
| `report` class, 12 pt, one column, 1.5 spacing, Palatino | `IEEEtran` conference class, 10 pt Times, two columns, single spacing |
| Title page, declaration of authorship, table of contents, list of abbreviations | Removed (not part of a conference paper). Abbreviations are defined at first use and in table notes. The declaration belongs in the thesis, not the article. |
| Abstract with a separate author block | IEEE author block (author, supervisor placeholder, affiliation, corresponding-author placeholder), abstract of 217 words, 7 index terms |
| Ch. 1 Introduction (5 sections: background, problem, gap, objectives and RQs, contributions) | Sec. I Introduction, one narrative: context, problem, gap, RQs/hypotheses, contributions |
| Ch. 2 Related Work (4 sections) | Sec. II A-D; "Comparative Analysis and Research Gap" became II-D "Research Gap and Positioning", which now states how the study differs (target, scope, probabilistic output, release lags) |
| Ch. 3 Data and Methodology (8 sections) | Sec. III A-H. "Supply-Shortfall Risk Framework" was renamed "Import-Shortfall Signal" to keep the signal/shortage distinction in the heading |
| Ch. 4 Results: descriptive, performance, probabilistic, "Shortfall Risk Detection and Hypothesis Testing", robustness | Sec. IV A-F. Shortfall detection (IV-D) and hypothesis testing (IV-E) are split; each hypothesis has its own paragraph |
| Ch. 5 Discussion: interpretation, comparison with previous studies, implications, limitations | Sec. V A-D. "Comparison with previous studies" was merged into V-A, "Policy Recommendations" moved from the Conclusion into V-B, and "Future Research Directions" moved from the Conclusion to V-D |
| Ch. 6 Conclusion (4 sections) | Sec. VI, three paragraphs. "Scientific Contributions" was folded into the last paragraph |
| Appendix A-F (17 tables) | Appendices A-F kept in full: Tables A1, A2, B1, C1, D1-D4, E1-E4, F1, F2. Table numbers now carry the appendix letter |
| APA author-year citations | IEEE numeric citations via BibTeX (`IEEEtran.bst`, numbered by first appearance). DOIs are given as `https://doi.org/...` URLs, because IEEEtran.bst does not print the `doi` field |
| 8 main-text tables, 6 figures | 8 main-text tables (Roman numerals) and 6 figures (Arabic numerals), all referenced in the text |

### Text substantially rewritten

- Section openings now state the problem first: why release-dated data, why a scale-free metric, why PR-AUC for rare events, why conformal adjustment, and why targets are measured relative to a series level.
- Results paragraphs follow the order finding, evidence, meaning, qualification. Numbers already in tables are not repeated, except the key ones.
- H1-H4 are discussed one by one in Sec. IV-E. The H4 qualifications are numbered: first, second, third, fourth.
- The look-ahead caveats are a separate paragraph in III-D, introduced as documented rather than hidden.
- The policy recommendations were turned from a list in the Conclusion into one paragraph in Discussion V-B.
- Captions were shortened, and table notes now define abbreviations and give units and nominal levels.
- No equation was changed. Eq. (6) writes "information at $\tau$" as $\mathcal{F}_\tau$ and defines it in the text. $f_{\mathrm{lo}}, f_{\mathrm{hi}}, z$ in Eq. (4) and $f_c(0.5)$ in Eq. (7) are now defined explicitly.

### Content changed because of rules v1.1 (not silent: each change and its source)

| Location | 07.12 (v1.0, hand-assigned types) | 13.12 (v1.1, UNSD-sourced types) | Source |
|---|---|---|---|
| Table E3, strict importers only | 540 cases, MASE -0.3%, pinball +16.5%, coverage 0.935 | 390 cases, +2.8%, +18.5%, 0.954 | `Results/phase3/tables/ablation.csv` |
| Table F2, strata rows | Import-dominant 14 series / 534 / 22 positives; other 8 / 327 / 42 | Import-dominant 10 / 386 / 12; other 12 / 475 / 52 | `tables/h4_exploratory_benchmarks.csv`, `h4_exploratory_strata.csv` |
| H4 strata narrative | HHI vs. LightGBM not significant on import-dominant series (+0.028); pooled HHI below base rate "comes from" the producer/refiner series | Neither stratum significant (+0.096, CI -0.022 to +0.260; +0.049, CI -0.011 to +0.281). HHI is above the stratum base rate in both, so its below-base-rate pooled result appears only when the strata are combined | same |
| Abstract and conclusion | "not significantly better ... on import-dominant series" | "... or within either importer-type stratum" | same |
| Methods, exploratory list | "strata by importer type (hand-assigned and unsourced)" | "strata by importer type"; source and rule given in IV-E; UNSD row added to Table II | `Results/phase2/importer_type_unsd.md` |
| Limitations | "importer types behind the strata are hand-assigned and unsourced" | Sourced from annual national balances; threshold fixed before download; sensitive to stocks; reclassifying KGZ and PRY changed which stratum looked significant | decision log 2026-12-13 |
| Future work | "importer types sourced from supply balances" | Removed (done) | — |
| References | 49 | 50 (added UN Energy Statistics Database) | — |
| Ablation narrative | (not in source text) | One sentence: training on the 10 import-dominant series alone raises their pinball loss by 18.5% | `ablation.csv` |

### Content removed

- Title page, declaration of authorship, table of contents and list of abbreviations: not used in conference papers.
- No result, caveat, hypothesis or limitation was removed.

### Scientific inconsistencies identified (for author verification; not silently corrected)

1. **HHI look-ahead count.** The paper (and the 07.12 source) says "26 of the 861 shortfall cases (3.0%; 20 of them Kyrgyz)". `Results/phase2_5/statistical_review.md` PR-06 says "26 of 962 Tier-1 test series-origins (2.7%) ... KGZ 18". The source wording is kept; check the denominator and the Kyrgyz count.
2. **Author name and department.** The source says "Iman Mashrapov, Department of Applied Mathematics and Informatics, Faculty of Engineering and Informatics". `Manuscript_LaTeX/main.tex` says "Imanbek Mashrapov, Informatics and Engineering Department". The source version is kept; confirm the official form.
3. **H3 series count in the other manuscript.** The new paper (following the source and `results.json`) tests H3 on the nine *evaluation* series among the 17 high-dependence series. `Manuscript_LaTeX/main.tex` (line 168) says "On the 17 series" and calls H3 "inconclusive", whereas the source says "not supported". Align the two manuscripts.
4. **Tier rules.** The paper gives the Tier 1 rule (120 months = 85% of 140, gap of 6 months or less, data to June 2025, median of 100 t or more). `config/settings.yaml` also has `tier1.min_mass_share: 0.95`, a Tier 2 rule (60 months, 0.80) and `min_panel_months: 84`. Neither paper states the mass-share condition. `Manuscript_LaTeX/main.tex` says "Tier 2 needs 84 observed months". The "data to June 2025 or later" condition was not found in `settings.yaml`.
5. **Kyrgyz watch-list statement** ("ranks second of the 36 modelled series ..., raw 0.62, recalibrated 0.31", October 2026 origin). Not found in the result files checked; taken from the source. Verify against the monitor output.
6. **Exploratory p-values.** The CSV stores values such as 0.2325; the paper follows the rounding in `results.md` (0.233). No substantive difference.

### Information requiring author input

- Supervisor name and title, corresponding e-mail and repository URL are red placeholders. The project repository on GitHub is currently public; decide whether to cite it.
- Faculty rule: AI-generated content plus plagiarism must stay under 30%, and AI use must be disclosed. This revision is AI-assisted; record it in `06_AI_Records/` and rewrite the prose in your own words before submission.
- Compile in Overleaf (pdfLaTeX + BibTeX). The paper was not compiled locally because no TeX engine is installed, so check float placement and table widths in the PDF.

---

## Deliverable 3: Scientific integrity audit

"Verified" means checked in this revision against the file named. "Verified (fact sheet)" means checked against `working/facts.md` of the 07.12 draft, which records its own sources, but not re-traced to the result file here.

| Item | Status | Comments |
|---|---|---|
| Research questions | Verified | RQ1-RQ4 text identical in meaning to the source; matches `.claude/spec.md` section 2 |
| Hypotheses | Verified | H1-H4 wording and thresholds (5%, 3%, PR-AUC vs. HHI) unchanged; the PR-AUC/recall operationalization note kept |
| Dataset | Verified, with issues | 43 candidates, 140 months, 44/22 series, 22 evaluation series from 13 economies, Table A1, counts in Table A2 (861, 867, 64, 28 episodes): checked against `results.md`/`h4_exploratory_strata.csv`/source. Table 4 values and EDA numbers: verified (fact sheet and `statistical_review.md` PR-14). Tier-rule details: see issue 4 |
| Equations | Verified | Eqs. (1)-(7) mathematically identical to the source; only notation for the information set was made explicit |
| Model results | Verified | Tables V, VI, D1-D4 match `results.md` (MASE, pinball, coverage, CRPS, normal/shock, Kyrgyz); ablation Table E3 matches `ablation.csv` (v1.1); Bolivian sensitivity Table E4 and the masked-run numbers (ETS 0.979, local 0.991, global 0.995; ETS pinball 0.289) match `sensitivity/*/results.{md,json}` |
| Statistical tests | Verified | Table VII/F1: estimates, CIs, n, HLN statistics, one-sided and Holm p-values match `results.json` (H1 n=39, stat 1.62, p=0.943; H2 overall n=41, 2.13, 0.980; shock n=36, 3.47, 0.999; H3 n=41, -0.99, 0.163, Holm 0.490; H4 +0.125, CI 0.058-0.271). Tables E1, E2, F2 match `results.md` |
| Figures and tables | Verified | 6 figures kept (MASE, coverage and PR figures are the current `Figures/phase3` files, byte-identical to the 07.12 copies; the framework, workflow and Kyrgyz imports figures are taken from the 07.12 draft). Every table and figure is referenced in the text. Layout not checked (not compiled) |
| References | Verified | 50 entries; every `\cite` key exists in `refs.bib`, and no entry is uncited. Authors, titles, years, volumes, pages, DOIs and URLs were carried over from the source list unchanged; UNSD added. Not re-checked against the publishers in this revision |
| Limitations | Verified | All eight required qualifications are visible: (1) signal is not a shortage: Abstract, I, III-G, V-B, V-C; (2) pseudo-real-time on final vintage: Abstract, III-H, V-C; (3) look-ahead documented: III-D; (4) Bolivian unit error reorders point accuracy, verdicts unchanged: Abstract, IV-F, Table E4; (5) H1-H3 not supported: Abstract, IV-E, VI; (6) H4 supported against HHI on PR-AUC only, not an operational warning system: IV-E, V-A, V-B; (7) raw probabilities overstate risk, recalibration has no Brier skill: Abstract, IV-D, Table E2; (8) not better than all simple benchmarks: Abstract, IV-E, Table F2 |
| Importer-type update (v1.1) | Verified | Numbers from the v1.1 run; reproduction check PASS (19/19 artifacts) on 2026-12-13 |
| Open checks | Issue | Inconsistencies 1, 4 and 5 above need the author's check against the code or result files |
