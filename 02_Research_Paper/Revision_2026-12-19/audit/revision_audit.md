# Revision tracking: reviewer comments C1–C46

Reviewed document: `Diploma_paper_annotated_review.pdf` (draft 14.12.2026, 9 pp., 42 references; the reviewer's
"46" counts comments, not references). Audit date 2026-12-19. Companion files:
`methodology_audit.md` (MA), `numerical_consistency_report.md` (NC), `audit_outputs/`.

**Type:** W = writing only; V = verified from stored outputs during this audit; X = needs a new exploratory run;
U = needs input from the author/supervisor; R = reference check (web).
**Status** (final, after the rewrite of 2026-12-19; point-by-point answers in `../response_to_reviewers.md`):
FA = fully addressed, PA = partially addressed, NA-data = not addressed, additional data needed, N/A = not applicable.
Totals: 41 FA, 4 PA, 1 NA-data. The column "Verification" shows the state at the audit.

| ID | Sev. | Reviewer concern | Required correction | Section | Verification done / needed | Proposed resolution | Type | Status |
|---|---|---|---|---|---|---|---|---|
| C1 | MAJOR | Title says "supply-shortfall risk" | Align title with an import-shortfall signal | Title, abstract, keywords | — | Retitle: "Probabilistic Forecasting of Petroleum Import-Shortfall Signals in Landlocked Economies: A Panel Benchmark with a Kyrgyzstan Case Study"; replace "supply-shortfall" throughout | W | **FA** |
| C2 | MAJOR | "Evidence from Kyrgyzstan" over-promises | Panel benchmark + case study framing | Title, I, IV-A | Kyrgyz case sizes rechecked (NC-N5) | Same retitle; Kyrgyz section reports 39 h = 3 cases per product | W, V | **FA** |
| C3 | Ed. | No e-mail for second author; no corresponding author | Add e-mail, roles | Front matter | — | Need supervisor's e-mail, title and role; mark corresponding author | U | **PA (names and e-mails needed)** |
| C4 | Minor | H1–H4 undefined in abstract | State results in words | Abstract | — | "pooling, neural networks and supplier/shock information did not improve accuracy" | W | **FA** |
| C5 | Minor | Bolivian detail in abstract | Use space for Kyrgyz result / event link | Abstract | Event check recomputed (MA §8); watch-list verified (NC-N6) | Drop Bolivian sentence; add event-validation result and Oct-2026 Kyrgyz watch-list rank | W, V | **FA** |
| C6 | MAJOR | 95% Russian share sourced to news site | Use official/academic source or compute from Comtrade | I | Computed: median Russian share 2018–2026 0.93 gasoline, 0.85 distillates (0.65 in 2025) | Replace [4] claim with Comtrade-derived shares (Table/Fig. in supplement); keep [3]/[5]/[6] only for events | V | **FA** |
| C7 | Minor | Give Kyrgyz publication lag; show lag distribution | Number + table/figure | I, III-A | Computed: KGZ 67.5 days (2021+), panel median 85.5, 8 of 22 ≥ 200 days | Add Kyrgyz figure and a lag table/figure (supplement); reword motivation: lag is panel-wide, KGZ is a fast reporter | V | **FA** |
| C8 | MAJOR | H1 on two Kyrgyz series; low power; prove pre-specification | Justify / add panel comparison; give evidence | I, III-D, IV-C | Panel global vs local LightGBM: MASE +0.8% (n.s.), pinball +19.9% (sig.). Hypotheses in proposal commit `6302713` (23 Nov) before modelling commits (25 Nov); freeze commit is 1 s before modelling commits | Keep H1 confirmatory as pre-specified (RQ1 is about Kyrgyzstan); add exploratory panel comparison; cite commit hashes with the caveat in MA §6 | V, W | **FA** |
| C9 | Minor | Source of landlocked list; exclusions | Name source; reference Table S1 | III-A | `config/countries.csv` (UN LLDC + European landlocked) | Name source; cite Table S1 with exclusion reasons | W | **FA** |
| C10 | Minor | Coverage rules use evaluation period | Flag; count series under pre-2023 rules | III-A, Limitations | Computed: 23 pass pre-2023 (released by 2022-12-31); 19 of 22 kept | Report numbers and add to look-ahead list | V | **FA** |
| C11 | MAJOR | "Middle distillates" misleading; fuel oil in 271019 | Relabel; discuss effect on Kyrgyz signal | Title of Fig. 1, abstract, tables, IV-A, V | NSC fuel oil 176.3 kt in 2024 vs ≤ 4.8 kt 2021–23 ≈ 55% of the 2024 rise | Use "other oils incl. diesel and fuel oil (HS 271019/20)"; short label "diesel and fuel oil"; discuss signal dilution | V, W | **FA** |
| C12 | Minor | State UV thresholds; asymmetric rule; symmetric robustness run | Thresholds + sensitivity | III-A, IV-D | Thresholds documented; 68 high-UV months kept in evaluation series (BOL dist 36, AZE gas 15) | E1 done: no verdict changes; H3 +4.5% → −0.4%; pinball lead over ETS no longer significant (MA §12). Report in text and supplement | X | **FA** |
| C13 | Minor | Validate distillates too | Report comparison | III-A | Ratio to NSC diesel + fuel oil 0.85–1.45; mean abs ≈ 17% (complete years) | Report with HS-scope caveat | V | **FA** |
| C14 | Minor | How was the event calendar coded | Coder, criteria, dates, second coder, sources | III-A, Supplement | 37 events; 9 without announcement date; single coder | Describe; add full sourced table (S-new); state no second coder as limitation | W | **FA** |
| C15 | Minor | Define ℓ and back-transform | Explicit formula | III-B | Code checked (MA §2) | ℓ = mean log1p(y) over last 12 visible months; quantiles back-transformed by expm1(q + ℓ) (exact for quantiles) | W | **FA** |
| C16 | Minor | Move deviations into one paragraph | "Deviations from the pre-specified plan" | III | Decision log + spec list | New paragraph: models not run, 1 LightGBM seed, no tuning, no first-release vintages, post-hoc recalibration/strata/sensitivities | W | **FA** |
| C17 | MAJOR | Untuned networks; one LightGBM seed | Tune on 2021–22 or reword; seed variability | III-B, IV-C, V | Settings documented | E3 done: no verdict depends on the LightGBM seed (MA §12). Networks not tuned (E4 not run) → H2 worded as "evaluated default configurations" | X, W | **PA (networks untuned)** |
| C18 | Minor | [34] is N-BEATS; model is residual MLP | Cite correctly; describe architecture | Table II, Supplement S4 | `Models/learners.py` | Describe layers, dropout, epochs, early stopping, lr; call it "residual MLP"; cite N-BEATS only as inspiration or drop | W | **FA** |
| C19 | Minor | "at least 30" unclear; exchangeability; per-series coverage; ACI | Clarify; report per-series coverage | III-C, IV-B, Supplement | Computed per-series coverage 0.67–1.00; KGZ 0.72 / 0.90 | 30 = conformity scores per model × task pooled across series; add table; ACI named as future work (or exploratory run) | V, W | **FA** |
| C20 | MAJOR | How is p obtained from five quantiles | Interpolation, tails, raw vs conformal | III-C | Fully traced (MA §4); 10.1% in Gaussian tail; raw-quantile alternative mean 0.102, Brier 0.0728 | Write the exact procedure; report raw-quantile alternative; E5 done: five interpolation/tail rules give PR-AUC 0.190–0.193 (conformal) and 0.205–0.220 (raw) | V, X | **FA** |
| C21 | Ed. | "promised in the proposal" | Rephrase | III-D | — | "the planned first-release evaluation" | W | **FA** |
| C22 | Minor | Why models miss cases; filter bias | Explain; check | III-D | ETS 65, local LightGBM 70 missing of 867; ranking unchanged on 797 / 867 cases | Add sentence + supplement table | V | **FA** |
| C23 | Minor | Block length 6; show 3 and 12 | Robustness | III-D, IV-C | Done: lengths 1/3/6/12 all p < 0.001 | Report | V | **FA** |
| C24 | MAJOR | Only 11 Kyrgyz distillate cases | Explain loss of cases | IV-A, Table S8 | ETS unbroken-run rule cut the common set; 39 cases otherwise | Recompute Kyrgyz table on 39 cases without ETS; ETS separately | V | **FA** |
| C25 | Minor | Annual vs monthly units | "kt a year" | IV-A | Verified | Fix units | W | **FA** |
| C26 | MAJOR | Table IV has no shock-window results | Correct reference / add column | IV-B | Values from Table S7; +0.089 not +0.090 | Cite Table S7 (or add column), fix value | V | **FA** |
| C27 | Minor | Pooled coverage hides volatile series | Coverage by series/product | IV-B | Computed (MA §5) | Supplement table + one sentence | V | **FA** |
| C28 | MAJOR | Fig. 1 band (RUS gasoline ban Oct–Dec 2025) not in text; 2023/2024 not marked | Consistent marking with sources | Fig. 1, I | Events in `config/shock_events.csv` (RUS_2023_*, RUS_2024_*, RUS_2025_GASOLINE_BAN, KGZ_2023_QUOTA, KGZ_2025_SUPPLY_STRESS) | Redraw Fig. 1 marking all Russian restrictions and Kyrgyz events from the calendar; mention in text with sources; note EAEU exemption | W (figure) | **FA** |
| C29 | Ed. | Figure style, "Gasoline proxy", resolution | Vector, consistent style | Fig. 1 | — | Regenerate all figures as vector (PDF/SVG + 300-dpi PNG for Word), one style | W (figure) | **FA** |
| C30 | MAJOR | Pinball scaling implausible | Exact formula; investigate | III-C, IV-B, Table IV | Formula verified; 88% of snaive pinball from AZE gasoline + BOL distillates (log-residual tails) | Give formula; add per-level/median and two-series-excluded results; qualify comparisons | V | **FA** |
| C31 | Ed. | Explain bold; ETS narrowing | Table note | Table IV | ETS narrowed in 55% of forecasts by design (signed scores) | Add note | V, W | **FA** |
| C32 | Minor | HHI curve stops at low recall; ties | Explain tie handling | Fig. 2b | 436 distinct HHI values for 861 cases; sklearn AP treats ties as one threshold | Add note; draw curve to recall 1 | V, W | **FA** |
| C33 | MAJOR | ETS sign inconsistent | Fix sign/label; compare on common cases | IV-C, Table V-B | Differences are LightGBM − benchmark; ETS on 796 cases | Relabel row; give ETS-vs-LightGBM on 796 common cases | V | **PA (ETS has 796 of 861 cases)** |
| C34 | Minor | Bootstrap ignores episode/series clustering | Cluster bootstrap | IV-C | Series-cluster CI −0.003 to +0.298 (p 0.029); two-way CI −0.031 to +0.407 (p 0.058) | Report prominently; soften H4 wording | V | **FA** |
| C35 | MAJOR | Event check negative; buried | Move to abstract, results, discussion, conclusion | Abstract, IV, V, VI | Reproduced; exact chance 12.5, P(X ≥ 13) = 0.50 | New Results subsection "Validation against documented events"; abstract sentence | V, W | **FA** |
| C36 | Minor | One series moves PR-AUC 0.190→0.272 | Explain fragility | IV-D, V | Masking changes labels (64→78 positives); leave-one-series-out 0.137–0.220; E1/E2 results in MA §12 | Explain; report lifts and LOSO | V | **FA** |
| C37 | Minor | LightGBM pinball 0.244 identical after correction | Confirm not copied | V | 0.2443 (717 cases) vs 0.2440 (738) | Confirm in response; print 4 dp in supplement | V | **FA** |
| C38 | MAJOR | 111 vs 104 shock cases | Fix | Table V, Limitations | 111 = H2 pair; 104 = nine-model common | Use 111 for H2; define both | V | **FA** |
| C39 | Minor | "36 series" | Which set | V | Rank 2 of 42 series with a forecast at 2026-10 | Fix to 42 and say "all 44 modelled series that had a forecast" | V | **FA** |
| C40 | Minor | Mirror statistics / NSC monthly | Independent check | V, Limitations | No Russian mirror after 2021; NSC monthly has no product detail | Discuss; optional new pull of KAZ→KGZ mirror exports (minor supplier) | U, X (optional) | **NA-data** |
| C41 | Ed. | \url; archive with DOI | Fix link; Zenodo release | Data availability | — | Author to create a GitHub release archived on Zenodo (code archive, not a preprint) | U | **PA (archive needed)** |
| C42 | Minor | Check [7] and 2026 refs [13], [14], [18] | Verify details, DOI | References | Not yet | Web check (DOI resolution, volume, pages); replace preprint [14] if published | R | **FA** |
| C43 | Ed. | [11] year vs volume | Fix | References | Not yet | Check Crossref record | R | **FA** |
| C44 | Ed. | Cite peer-reviewed versions of [17], [21], [23], [34] | Replace arXiv | References | Not yet | NeurIPS 2022 (D&B), NeurIPS 2019, ICML 2022, ICLR 2020 — confirm exact records | R | **FA** |
| C45 | Ed. | [28] incomplete | Volume/issue/pages | References | Not yet | Crossref | R | **FA** |
| C46 | Ed. | [30] "n.d." | Add access date | References | — | Access date = date the Brent series was downloaded (from the raw manifest) | V, W | **FA** |

## Additional findings not raised by the reviewer

| ID | Finding | Action |
|---|---|---|
| A1 | Conformal widening is the main cause of the probability overstatement (MA §4) | Report; keep conformal p as primary (pre-specified), raw-quantile p exploratory |
| A2 | H4 significance depends on resampling origins; not robust to series clustering (MA §6) | Report; soften claim; Discussion |
| A3 | AZE gasoline: mass understated at the source in 14 months of 2015–2018 (e.g. 0.27 t for USD 807,303); drives the pinball anomaly. Holds 19 of 64 positives, which do not come from those months | E2 done: without the series H4 Holm p = 0.046 and the 0.70 threshold is not significant; report in Results and Limitations |
| A4 | Inference convention inconsistent (one-sided p vs two-sided CI) for strata | Unify |
| A5 | Tier rules hard-coded in `coverage.py`; `settings.yaml` tier1 block unused/misleading | Move to config (no result change); document |
| A6 | Ablation MASE range omits two arms (NC-N9) | Fix text |
| A7 | Proposal text (`content.py`) still quotes "about 93%" Russian share from Economist.kg / 24.kg | Thesis text should use the Comtrade figure too |
| A8 | `02_Research_Paper/Manuscript_LaTeX/main.tex` (archived on 2026-12-20 as `Archive/2026-11-25_draft_v0.1/`) still says H3 on 17 series / "inconclusive" (earlier audit item 5) | Archive or update to avoid two conflicting manuscripts |
| A9 | Global LightGBM's lowest h = 3 MASE is not robust: ETS is lower in E1, E1b, E2a and both Bolivian variants; seed spread 0.972–0.996 | Say "practically tied" |
| A10 | Pinball lead over ETS: +38.8% → +9.0% without two series → +3.2% (n.s.) under the symmetric rule | Rewrite the probabilistic-accuracy claim in abstract, §IV-B and conclusion |
| A11 | The draft claimed that the hypotheses were fixed "before any model was trained". An untuned pilot (`04_Experiments_and_Data/Pilot_Evidence/`, proposal Appendix B) had already compared point forecasts for targets 2024-09 to 2026-08, which overlap the evaluation block | Corrected and disclosed in Section III-E. The same claim must not be used in the thesis or the defence |
| A12 | Fig. 1 of the draft labelled October–December 2025 as a Russian export ban; the calendar has the ban from August 2025 and codes October–December 2025 as Kyrgyz supply stress | Figure redrawn from the calendar. `ETL/research/eda.py` still draws the old label |

## Experiments before the rewrite (all exploratory, logged in `docs/decision_log.md`)

E1, E2, E3, E5 and E6 were approved and run on 2026-12-19 (results: `methodology_audit.md` §12). E4 and E7 were not approved and not run.

| # | Experiment | Comments | Cost | Changes code? |
|---|---|---|---|---|
| E1 | Symmetric unit-value rule: mask high-flag months, full rebuild + evaluate | C12, A3 | ~30–40 min | New `mask_cells` sensitivity kind in `Models/panel.py` + settings entry |
| E2 | AZE gasoline sensitivity (mask near-zero / flagged months, or drop from evaluation) | A3, C36 | ~30 min (mask) / 2 min (drop) | Settings entry |
| E3 | LightGBM global seeds 1–4 (H1/H2/H3/H4 spread) | C17 | ~10 min | `--seed` option for `backtest --only lgbm_global` |
| E4 | NN tuning grid on 2021–2022 origins only (optional) | C17 | 1–3 h | New tuning script; no change to frozen v1.1 results |
| E5 | Alternative CDF tails / interpolation for p | C20 | minutes | Option in `calibrate.cdf` |
| E6 | Promote audit robustness (block lengths, cluster bootstraps, LOSO, panel pooling, per-series coverage, event chance test) into `Models/h4_extra.py` / `evaluate.py` outputs | C8, C23, C27, C34, C35 | minutes | Yes (new tables, no change to primary results) |
| E7 | Optional: Kazakh mirror exports to Kyrgyzstan | C40 | API pull | New download plan |

## Order of work
1. ~~Run E1–E3, E5, E6.~~ Done 2026-12-19.
2. ~~Update supplementary tables/figures.~~ Done; generated from the result files.
3. ~~Reference verification (C42–C46).~~ Done, `../reference_check.md`.
4. ~~Rewrite the manuscript and write `response_to_reviewers.md`.~~ Done 2026-12-19.
5. ~~Final QC.~~ `../manuscript/check_numbers.py`: 76 of 76 statements confirmed.
6. Open: placeholders (C3, C41), supervisor review, rewriting of the prose in the author's own words (faculty AI rule), AI-use log.
