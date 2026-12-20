# Brief: final draft of the research paper (7 Dec 2026)

## Output
- `02_Research_Paper/draft 07.12.2026/working/paper.md`: the full manuscript in Markdown (English).
- Tables as Markdown pipe tables. Figures as `![Figure N. Caption](FIGURE_PATH)` with paths relative to the repo root, e.g.
  `04_Experiments_and_Data/Figures/phase3/fig03_shortfall_pr.png`. 6-9 figures in total.
- Citations in APA 7 author-year form in the text: (Montero-Manso & Hyndman, 2021); Kwon and Jeong (2026).
- A `## References` list at the end in APA 7, alphabetical, only works cited in the text.

## Markdown conventions (the Word builder relies on them)
```
# <Paper title>
## Authors and Affiliations
<lines>
## Abstract
<one paragraph>
## Keywords
k1; k2; k3; k4; k5; k6
## List of Abbreviations
| Abbreviation | Meaning |
|---|---|
# 1 Introduction
## 1.1 Research Background
# 2 Related Work
...
# Data and Code Availability
# References
```
- Level-1 `#` only for the title and the numbered sections, Data and Code Availability, References.
- Table captions: a line `Table N. Caption` directly above the table. Figure: `![Figure N. Caption](path)` on its own line.
- Equations: one per line in a paragraph that starts with `$$` and ends with `$$`, plain linear notation
  (e.g. `$$ S(i,t) = 1[ Q(i,t) / B(i,t) < 0.75 ] $$`), numbered in text as (1), (2), ...
- Inline emphasis with `*italic*` and `**bold**` only.

## Structure (use exactly these headings and numbers)
Preliminary: Title; Authors and Affiliations; Abstract (200-250 words); Keywords (5-7).
1 Introduction: 1.1 Research Background; 1.2 Problem Statement; 1.3 Research Gap; 1.4 Research Objectives and Questions; 1.5 Research Contributions.
2 Related Work: 2.1 Petroleum Import Forecasting; 2.2 Probabilistic Time-Series Forecasting; 2.3 Energy Supply Security; 2.4 Supply-Shortfall Risk Assessment; 2.5 Comparative Analysis and Research Gap.
3 Data and Methodology: 3.1 Data Sources and Collection; 3.2 Dataset Description; 3.3 Data Preprocessing and ETL; 3.4 Exploratory Data Analysis; 3.5 Feature Engineering; 3.6 Forecasting Models; 3.7 Probabilistic Forecasting Framework; 3.8 Supply-Shortfall Risk Estimation; 3.9 Evaluation Metrics and Backtesting.
4 Results: 4.1 Descriptive Statistics; 4.2 Forecasting Performance; 4.3 Model Comparison; 4.4 Prediction Interval Evaluation; 4.5 Supply-Shortfall Probability; 4.6 Supplier Concentration Analysis; 4.7 Sensitivity Analysis.
5 Discussion: 5.1 Interpretation of Results; 5.2 Comparison with Previous Studies; 5.3 Implications for Kyrgyzstan; 5.4 Implications for Other Landlocked Economies; 5.5 Limitations.
6 Conclusion: 6.1 Main Findings; 6.2 Scientific Contributions; 6.3 Policy Recommendations; 6.4 Future Research Directions.
Then: Data and Code Availability (one short paragraph: public data, repository URL placeholder `[REPOSITORY URL]`); References.

Word budget (main text about 9,000-10,000 words): 1 ≈ 1,100; 2 ≈ 1,500; 3 ≈ 2,700; 4 ≈ 2,100 plus tables; 5 ≈ 1,600; 6 ≈ 600.

## Front matter
- Title: Probabilistic Forecasting of Petroleum Imports and Supply-Shortfall Risk in Landlocked Economies: Evidence from Kyrgyzstan
- Authors and Affiliations: Iman Mashrapov, Department of Applied Mathematics and Informatics, Faculty of Engineering and Informatics, Ala-Too International University, Bishkek, Kyrgyzstan. Supervisor line: `[Supervisor name, title]`, same affiliation. Corresponding e-mail: `[e-mail]`.

## Sources of truth (never contradict them)
1. `working/facts.md` (verified numbers with sources).
2. `04_Experiments_and_Data/Results/phase3/results.md`, `results.json`, `tables/*.csv`; `Results/phase3/sensitivity/*`; `Results/phase3/vintage_comparison.md`.
3. `04_Experiments_and_Data/Results/phase2/*.md` and `tables/*.csv`.
4. `spec.md` (design), `research_decisions.md` (verified review findings), `04_Experiments_and_Data/docs/decision_log.md`, `docs/methodology.md`.
5. Prior drafts to reuse and improve, not copy blindly: `02_Research_Paper/Manuscript_LaTeX/main.tex` (article v0.1),
   `03_Diploma_Report/Drafts/section1_literature_review.md`, `section2_aim_objectives.md`, `section3_methods_material.md`.

## Citations
- Cite only works that appear in `02_Research_Paper/Manuscript_LaTeX/references.bib` or in
  `02_Research_Paper/Literature_Review/metadata/papers_master.csv` (use its `apa7` column) or in the APA reference list of
  `03_Diploma_Report/Drafts/section1_literature_review.md`. Never invent a work, author, year, DOI or page.
- Claims that rest only on an abstract must stay general (what the study did and found in one line).
- Kyrgyz context: the Russia share of supply has no verified official number. Write "most of its refined fuel, by official
  statements over 90%" only with a citation that supports it (Economist.kg, 2026 or 24.kg, 2025); otherwise phrase it without a number.
  The late-2025 export ban citation (`gta2025`) is unverified: mark any sentence that depends on it with `[VERIFY]`.

## Content rules (scientific integrity)
- v1.0 run is the primary result. Report every hypothesis verdict exactly: H1, H2, H3 not supported; H4 supported against HHI only.
- Null results get the same weight as the positive one. No hype words ("groundbreaking", "remarkable", "novel framework").
- Use "import-shortfall signal" for the volume rule Q/B < 0.75: it is a fall in recorded imports, not an observed physical shortage.
- Design label: pseudo-real-time with release-lag emulation (values are final vintage; release dates only decide visibility).
  The proposal promised first-release evaluation; say plainly that this was not possible from the public API.
- Distillates = HS 271019 + 271020 ("middle distillates incl. blends"); note once that for Kyrgyzstan this line also contains fuel oil.
- H4 must carry its qualifications: HHI ranks below the base rate; the forecast-based signal is not significantly better than
  simple forecasts (naive, seasonal naive, 12-month mean, SARIMA, ETS, persistence); raw probabilities overstate risk about twofold and
  recalibration gives no Brier skill over the base rate; in the import-dominant stratum the difference to HHI is not significant;
  many positives sit on producer or refiner series. The event-calendar label is not independent validation (the same calendar feeds features).
- Sensitivity (4.7): the Bolivian distillates unit error and the two BOL variants; no Holm verdict changes; H4 sign unchanged and
  stronger; the point-accuracy ranking is not robust (ETS best at m1, m3, m6 after correction); H3 estimate falls to +0.4%.
  Also thresholds 0.70/0.80, supply-side and event labels, recalibration, and the vintage comparison (0.43% of common months revised).
- Deviations from the proposal (RF, XGBoost, TCN, N-BEATS, TFT not run; MLP used as the neural candidate chosen on 2021-22 origins)
  are stated once in 3.6 and again briefly in 5.5.
- Policy recommendations must follow from the evidence: e.g. monitor recorded imports with simple seasonal forecasts and treat the
  signal as a watch-list, publish monthly data faster, track stocks; never claim the system predicts shortages.
- Kyrgyzstan 2026 AI-95 shortage: the June-July 2026 months are missing in Comtrade at the snapshot, so the episode cannot be evaluated;
  say so instead of implying the model caught it.

## Style ("humanized" academic prose)
- Write as a careful researcher writing about their own study: "this study", "we" is acceptable; plain, specific sentences.
- Vary sentence length and openings; prefer concrete numbers to adjectives; one idea per paragraph; short transitions.
- Avoid stock phrases: "delve", "in today's rapidly evolving", "it is important to note", "plays a crucial role", "a testament to",
  "furthermore/moreover" chains, "in conclusion," at the start of the conclusion, rhetorical questions, lists where a paragraph works.
- Avoid em dashes in running text (use commas, colons or separate sentences).
- No project-internal jargon: no file paths, no "Phase 2.5", no "rules v1.0", no "R1/R2/D1", no "Tier" without definition,
  no code identifiers in prose (write "partner-level records", not `dataset_a_bilateral`). Define every abbreviation at first use.
