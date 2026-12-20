# Editorial and scientific audit: current paper (draft 14.12.2026)

## Files

| File | Content |
|---|---|
| `Research_Paper.pdf` / `.docx` | Paper: 8 pages (main text pp. 1–6, 42 references pp. 7–8), single column, A4, Times New Roman 10.5 pt |
| `Research_Paper.tex`, `Research_Paper_Overleaf.zip` | LaTeX version of the same text (pdfLaTeX + BibTeX, `IEEEtran.bst`); not compiled locally (no TeX installed) |
| `Supplementary_Material.pdf` / `.docx` / `.tex` | 7 pages: Tables S1–S16, Figs. S1–S3 |
| `content_main.py`, `content_supp.py` | The text of both documents; edit here, then rebuild |
| `build.py`, `build_tex.py`, `make_figures.py`, `refs.bib`, `figures/` | Build scripts, bibliography (42 cited entries), figures |

Rebuild after any change to the text:
- `"C:/Program Files/Python311/python.exe" build.py` (DOCX and PDF through MS Word);
- `"C:/Program Files/Python311/python.exe" build_tex.py` (LaTeX and Overleaf zip).

To redraw the figures, run from `04_Experiments_and_Data`:
`.venv/Scripts/python "../02_Research_Paper/draft 14.12.2026/make_figures.py"`.

Earlier versions are kept elsewhere:
- 07.12 AIU-template paper: `draft 07.12.2026/`;
- 13.12 IEEE two-column LaTeX with the full 50-entry bibliography: `draft 13.12.2026/`;
- 14-page single-column version: git commit `acfbc71`.

## Structure

| Paper | Content |
|---|---|
| Title, authors, abstract (217 words), 7 index terms | |
| I Introduction | Context; publication lags and concentration; import-shortfall signal (not a physical shortage); gap; H1–H4 (RQ1–RQ4); contributions |
| II Related Work | Petroleum forecasting; global vs. local and probabilistic forecasting; energy security and concentration; positioning |
| III Data and Methodology | A Data and Validation (Table I); B Features, Target and Models (Eq. 1, Table II); C Probabilistic Forecasts and the Signal (Eqs. 2–4); D Evaluation and Testing (Eq. 5) |
| IV Results | A Point Forecast Accuracy (Fig. 1, Table III); B Probabilistic Forecasts (Table IV, Fig. 2a); C Signal Detection and Hypothesis Tests (Fig. 2b, Table V), robustness |
| V Discussion | Interpretation, H4 scope and why this is not an operational shortage warning, Kyrgyz implications, limitations |
| VI Conclusion; Data and Code Availability; References | |

| Supplement | Content |
|---|---|
| S1 | Country selection (Tables S1–S2) |
| S2 | Feature dictionary (Table S3) |
| S3 | Model settings (Table S4) |
| S4 | Additional results: MASE/CRPS, coverage by horizon, shock windows, Kyrgyzstan (Tables S5–S8) |
| S5 | Robustness: alternative labels, recalibration, ablations, Bolivian sensitivity (Tables S9–S12) |
| S6 | Detailed tests (Tables S13–S14) |
| S7 | Literature comparison (S15), full data sources (S16), framework, workflow and MASE figures (Figs. S1–S3) |

## Scientific integrity

**Checks performed:**
- Every number in the paper and the supplement comes from the v1.1 result files, as checked in the earlier audits:
  - `Results/phase3/results.{md,json}` and `tables/*.csv`;
  - `sensitivity/*`;
  - `vintage_comparison.md`;
  - `Results/phase2/importer_type_unsd.md`.
- An automated comparison found no number in the paper text that is absent from the checked 14-page version or the supplement.
- Fig. 2 is redrawn from the stored tables; the script stops unless it reproduces 861 cases, 64 positives and PR-AUC 0.190 / 0.065 (recall@10% 0.30 / 0.08).

**Qualifications visible in the paper:**
1. H1 not supported.
2. H2 not supported.
3. H3 not supported.
4. H4 supported against the HHI on PR-AUC only.
5. Forecast screening is not significantly better than simple benchmarks.
6. Raw probabilities overstate risk.
7. No Brier skill after recalibration.
8. Conformal intervals are conservative.
9. The Bolivian unit error reorders point accuracy but no verdict.
10. The study predicts an import-shortfall signal, not a physical shortage.
11. The design is pseudo-real-time on final-vintage values.
12. Look-ahead in the features is documented.

**Changes against the full-length text, all reversible from the earlier versions:**
- Literature table and full data-source list moved to Tables S15–S16.
- Framework, workflow and MASE figures moved to Figs. S1–S3.
- Coverage and PR curves merged into a two-panel Fig. 2.
- The HHI and conformal-score equations are described in words.
- EDA statistics, per-threshold recall, recalibration variants, most ablation rows and the itemized policy recommendations are condensed or moved to the supplement.
- Eight references are no longer cited: Agyekum and Obese 2026; Akhmetov 2015; Athukorala and Hill 2023; Bergmeir et al. 2018; Khan and Wyrwa 2025 (full reference in the note to Table S15); Tashman 2000; World Bank WDI; WTO 2021.

## Open issues for the author

1. **HHI look-ahead count.** The paper says "26 of the 861 shortfall cases"; `Results/phase2_5/statistical_review.md` PR-06 says "26 of 962 Tier-1 test series-origins (2.7%), KGZ 18". Check the denominator.
2. **Tier rules.** `config/settings.yaml` also has `tier1.min_mass_share: 0.95` and a Tier 2 rule (60 months, 0.80; `min_panel_months: 84`), not stated in the paper. "Data to June 2025 or later" was not found in `settings.yaml`.
3. **"Second of 36" Kyrgyz watch-list statement** (raw 0.62, recalibrated 0.31, October 2026). Not found in the result files checked; verify against the monitor output.
4. **Fig. 1 label.** The distillates panel reads "HS 271019", while the text uses 271019 + 271020. The difference for Kyrgyzstan is under 0.5 kt a year, and the caption says so.
5. **Other manuscript.** `02_Research_Paper/Manuscript_LaTeX/main.tex` still says H3 was tested "on the 17 series" and calls it "inconclusive". The result files and this paper use the nine evaluation series and the verdict "not supported".
6. **Placeholders** (red): supervisor name and title, corresponding e-mail, repository URL. The GitHub repository is public; decide whether to cite it.
7. **Author form.** "Iman Mashrapov, Department of Applied Mathematics and Informatics" here; `Manuscript_LaTeX` uses "Imanbek Mashrapov, Informatics and Engineering Department".
8. **Faculty AI rule.** The prose is AI-edited, while the limit on AI-generated content plus plagiarism is 30% and AI use must be disclosed. Rewrite the text in your own words and record the AI use in `06_AI_Records/`.
9. **References.** Bibliographic details were carried over unchanged from the 07.12 source and not re-checked against publishers. Five cited preprints may have published versions: Grinsztajn 2022, Intarasat 2026, Oreshkin 2019, Romano 2019, Zaffran 2022.
10. **LaTeX version.** Compile it once in Overleaf to check float placement; the 11 pt LaTeX layout may differ by a page from the 10.5 pt PDF.
