# Editorial and scientific audit: single-column revision (draft 14.12.2026)

- Source (authoritative): `02_Research_Paper/draft 13.12.2026/main.tex` (IEEE two-column, rules v1.1), checked earlier against the project result files (see `draft 13.12.2026/Editorial_Change_Log_and_Integrity_Audit.md`).
- Output:
  - `Research_Paper_single_column.docx` / `.pdf` (main paper);
  - `Supplementary_Material.docx` / `.pdf`;
  - build sources: `content_main.py` and `content_supp.py` (text), `build.py` (DOCX and PDF through MS Word), `make_figures.py` (Figs. 4–6), `refs.bib`.
- Rebuild:
  - `"C:/Program Files/Python311/python.exe" build.py`;
  - figures, from `04_Experiments_and_Data`: `.venv/Scripts/python "../02_Research_Paper/draft 14.12.2026/make_figures.py"`.

## 1. Page count

| Document | Pages |
|---|---|
| 07.12 AIU-template paper (`Research_Paper_Final.pdf`, 6 chapters, Appendices A–F) | 41 |
| 13.12 IEEE two-column `main.tex` | Not compiled (no local TeX); about 9,000 words of main text plus 17 appendix tables |
| **14.12 main paper, single column** | **14**: main text pp. 1–12 (ends with Conclusion and Data and Code Availability early on p. 13), references pp. 13–14 |
| **14.12 Supplementary Material** | **5** |

Layout:
- A4, single column, 2 cm margins, Times New Roman.
- Body text 10.5 pt, single spacing, justified; abstract and keywords 10 pt; tables 9 pt, notes 8.5 pt.
- Title 19 pt, bold, centred. Section headings in Roman numerals and small caps; subsection headings A, B, C in italics.
- Equations centred, numbered on the right, as native Word equations.
- Table titles above, figure captions below; page numbers centred in the footer.
- PDF rendered by MS Word and checked page by page:
  - no clipped table or figure;
  - no heading stranded at the bottom of a page;
  - every page except the last reference page is filled to at least 82% of its height.

## 2. Sections merged or removed

| 13.12 | 14.12 |
|---|---|
| I Introduction | Kept in the required sequence: context, dependency, lags and concentration, gap, RQs/H1–H4, contributions |
| II A–D Related Work | A–C kept; D "Research Gap and Positioning" kept and shortened. The two paragraphs of II-B were merged into one |
| III A–H | Kept with the required subsection titles (G renamed "Import-Shortfall Signal Definition"). The feature-category table was turned into one paragraph; the full dictionary moved to Supplementary Table S3 |
| IV A–F | Merged into A–E as required: "Hypothesis Testing" and "Robustness and Sensitivity" became IV-E. A short lead paragraph names the five main findings |
| V A–D | Kept. The five numbered policy recommendations were condensed into one paragraph with the same content. A new paragraph in V-A states why the study is not an operational shortage-warning system, using only results already in the paper (calibration, weak label–event link) |
| VI Conclusion | Kept (3 paragraphs). Adds "at the price of conservative intervals", which restates IV-C |
| Appendices A–F | Moved to the Supplementary Material (S1–S6) |

## 3. Tables and figures combined or relocated

Main-paper tables (6, down from 8 main plus 17 appendix):

| New | Content | From 13.12 |
|---|---|---|
| Table I | Literature comparison | Table I (labels shortened; SVR and ML defined in a note) |
| Table II | Panel A data sources; Panel B dataset summary | Tables II and IV combined |
| Table III | Nine forecasting models: scope, specification, source of quantiles, role in tests | New compact table, built from Sec. III-E, Table C1 and the code (see item 5.6) |
| Table IV | MASE by model and horizon | Table V |
| Table V | Probabilistic evaluation at h = 3 | Table VI |
| Table VI | Panel A hypothesis tests; Panel B detection, calibration and robustness | Tables VII and VIII combined |

Figures (6):

| New | Content | Change |
|---|---|---|
| Fig. 1 | Research framework | Same image, smaller |
| Fig. 2 | Workflow | Same image |
| Fig. 3 | Kyrgyz monthly imports | Same image; caption now explains the grey bands and the HS 271019 panel label (item 5.4) |
| Fig. 4 | MASE by model and horizon | **Redrawn** from `Results/phase3/tables/accuracy.csv`: readable horizon legend instead of the codes m1/m3/m6/sum3, legend no longer covers bars, greyscale |
| Fig. 5 | 80% coverage, raw and conformal, h = 3 | **Redrawn** from `coverage_by_horizon.csv`: legend no longer hides the GRU bar; nominal line labelled |
| Fig. 6 | Precision–recall curves | **Redrawn** from `shortfall_cases.csv` with the project's own `Models.metrics.pr_auc`. The script refuses to draw unless it reproduces 861 cases, 64 positives and PR-AUC 0.190 / 0.065 (it did; recall@10% 0.30 / 0.08). Title "Shortfall warnings" replaced by "import-shortfall signals" in the caption |

No figure was replaced by an illustration; Figs. 4–6 plot the same stored numbers.

## 4. Content moved to the Supplementary Material

| Supplement | Former 13.12 appendix |
|---|---|
| S1 Dataset and Country Selection: Tables S1–S2 and the candidate list | Appendix A (Tables A1–A2) |
| S2 Feature Dictionary: Table S3 | Appendix B (Table B1) |
| S3 Model Specifications: Table S4 | Appendix C (Table C1) |
| S4 Additional Forecasting Results: Tables S5–S8 | Appendix D (Tables D1–D4) |
| S5 Sensitivity and Robustness: Tables S9–S12 | Appendix E (Tables E1–E4) |
| S6 Detailed Statistical Testing: Tables S13–S14 | Appendix F (Tables F1–F2) |

All 14 tables were carried over cell by cell. The main paper keeps summaries of:
- the Bolivian unit error and its effect on rankings (IV-E, Table VI-B);
- the H4 qualifications;
- the ablations and the calibration results.

## 5. Scientific inconsistencies identified (not silently corrected)

1. **HHI look-ahead count.** Paper: "26 of the 861 shortfall cases (3.0%; 20 Kyrgyz)". `Results/phase2_5/statistical_review.md` PR-06: "26 of 962 Tier-1 test series-origins (2.7%) … KGZ 18". The source wording is kept; check the denominator and the Kyrgyz count.
2. **Tier rules.** The paper states the Tier 1 rule (120 months, gap of 6 months or less, data to June 2025, median of 100 t or more). Three gaps against other sources:
   - `config/settings.yaml` also requires `tier1.min_mass_share: 0.95` and has a Tier 2 rule (60 months, 0.80; `min_panel_months: 84`); the paper states neither;
   - "data to June 2025 or later" was not found in `settings.yaml`;
   - `Manuscript_LaTeX/main.tex` says "Tier 2 needs 84 observed months".
3. **Other manuscript out of step.** `02_Research_Paper/Manuscript_LaTeX/main.tex` says H3 was tested "on the 17 series" and calls H3 "inconclusive". This paper (and `results.json`) uses the nine evaluation series among the 17 high-dependence series, with the verdict "not supported".
4. **Fig. 3 label.** The distillates panel is titled "HS 271019", while the text defines distillates as HS 271019 + 271020. For Kyrgyzstan the two series differ by less than 0.5 kt a year (computed from `Datasets/research/petroleum_imports_monthly.parquet`), so the figure is kept and the caption explains the label. Redraw the panel from the blended series if a strict match is required.
5. **Kyrgyz watch-list statement** ("second of the 36 modelled series …, raw 0.62, recalibrated 0.31", October 2026 origin). Not found in the result files checked; it comes from the 07.12/13.12 source. Verify against the monitor output.
6. **New wording that is not from the 13.12 text but is verified.**
   - Table III states that naive-family quantiles come from the rule's past errors and that ETS and SARIMA quantiles come from 400 simulated paths. Both are confirmed in `Models/baselines.py` (`empirical_quantiles`; `reps=400`) and stated in `Manuscript_LaTeX/main.tex`.
   - The "Training scope" column (44 series) is confirmed in Sec. III-E.

## 6. Missing information requiring author verification

| Item | Where | Status |
|---|---|---|
| Supervisor name and title | Author block | Red placeholder; not invented |
| Corresponding e-mail | Author block | Red placeholder |
| Repository URL | Data and Code Availability | Red placeholder. The project repository on GitHub is public; decide whether to cite it (it also holds drafts) |
| Author name form and department | Author block | "Iman Mashrapov, Department of Applied Mathematics and Informatics" (as in the 07.12/13.12 source); `Manuscript_LaTeX` uses "Imanbek Mashrapov, Informatics and Engineering Department". Confirm the official form |
| Items 5.1, 5.2, 5.5 | Text | Check against code or result files |

## 7. Numerical discrepancies

An automated comparison extracted every number from the new main paper and supplement (PDF text) and from the 13.12 source (body and appendices).
- **Numbers in the new documents but not in the source:** only citation numbers [14]–[50] (author–key citations in LaTeX) and "400" (item 5.6, verified in code).
- **Numbers in the source but not in the new documents:** only LaTeX layout values (column widths in cm) and the draft folder name.
- Within the new documents, six values from the earlier F2 table (13.12) follow the rounding in `results.md` (0.233, 0.705, 0.255, 0.151, 0.603), as already applied in the 13.12 version.
- No statistical value, interval, p-value, verdict or count differs from the source.

Retained integrity points (all visible in the main paper):
1. H1 not supported.
2. H2 not supported.
3. H3 not supported.
4. H4 supported against the HHI on PR-AUC only.
5. Not significantly better than all simple benchmarks.
6. Raw probabilities overstate risk.
7. No Brier skill after recalibration.
8. Conformal intervals are conservative.
9. The Bolivian error reorders point accuracy but no verdict.
10. Signal, not physical shortage.
11. Pseudo-real-time on final-vintage values.
12. Look-ahead documented in III-D.

## 8. Remaining publication-readiness issues

- Fill the three placeholders (supervisor, e-mail, repository URL) and resolve items 5.1, 5.2 and 5.5.
- **Faculty AI rule:** the prose of this version is AI-edited. The faculty caps AI-generated content plus plagiarism at 30% and requires disclosure, so rewrite the prose in your own words and log the AI use in `06_AI_Records/`.
- The references are numbered IEEE-style, and every in-text citation resolves (50 cited, 50 in the list, no `[?]`). Bibliographic details were carried over unchanged and not re-checked against publishers in this revision. Ten items are preprints or press reports:
  - six preprints: [Agyekum 2026], [Grinsztajn 2022], [Intarasat 2026], [Oreshkin 2019], [Romano 2019], [Zaffran 2022];
  - four press reports: Kun.uz, Economist.kg, Enerdata, Kwan.

  Check whether peer-reviewed versions of the preprints exist and cite those instead.
- The 13.12 LaTeX version and this DOCX/PDF version now coexist. Keep one as the master copy to avoid drift; `Manuscript_LaTeX/main.tex` is a third, older text (item 5.3).
