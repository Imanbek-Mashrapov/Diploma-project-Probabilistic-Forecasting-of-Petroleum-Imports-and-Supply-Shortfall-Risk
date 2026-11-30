> **AI-ASSISTED DRAFT. Working material, not final prose.** The student must rewrite it in their own words and verify every cited source (faculty cap: plagiarism plus AI-generated content at 30%). Citation style: APA 7 author-year, matching `thesis/section1_literature_review.md`. Only works from that file's reference list are cited. Every project number is quoted from a named file (line or table row); "[INTERPRETATION]" marks my reading, not a result.

# Phase 2.5: preliminary empirical findings and literature alignment

Scope: the Phase 2 EDA foundation (snapshot 2026-11-02, dataset v1.0.0, January 2015 to August 2026; `reports/phase2/eda_report.md` l.3). The EDA is descriptive and fits no model (l.3). Phase 3 is mentioned only where an EDA finding foreshadows it, with numbers from `reports/phase3/results.md` l.19-22.

Terminology: "import-shortfall signal" means a fall in customs-recorded import mass below a reference level (`S = 1[Q/B < 0.75]`, `.claude/research_decisions.md` l.41-46). It is not a confirmed physical shortage. Value is not volume; a proxy is not an observation.

Abbreviations: EDA = `eda_report.md`; FEAS = `research_feasibility_report.md`; KV = `kyrgyz_validation.md`; EV = `event_validation.md`; UI = `unresolved_issues.md`; RD = `research_decisions.md`; P0 = `phase0_audit.md`; S1 = `thesis/section1_literature_review.md`. All reports are under `petroleum-import-risk/reports/phase2/` unless stated.

---

## A. Findings by topic

### A1. Petroleum import dependency (Kyrgyzstan only)

- Net import dependency = (imports - exports) / domestic use. It is computed for Kyrgyzstan only, because no comparable production and consumption data exist for other panel countries (KV l.142; UI l.33).
- 2024 values: gasoline 0.77 and diesel 0.86 (KV l.179; table rows `gasoline 2024`, `diesel 2024`, l.177 and l.157).
- Domestic gasoline production share: 0.16 to 0.33 in 2015-2019, 0.02 to 0.05 in 2020-2023, and 0.23 in 2024 (`tables/kyrgyz_import_dependency.csv`, KV l.168-177). The balance shows gasoline output jumping from 25.8 to 156 kt in 2024; KV l.179 says this "should be confirmed before use".
- Gasoline stock cover: 4.49 months in 2022 and 1.99 in 2023 (KV l.175-176).
- Fuel oil: net imports negative in 2021-2023 (-2.98, -2.73, -2.27) and imports 0.2 kt (2021) to 176.3 kt (2024) (KV l.164-167). HS 271019 therefore mixes fuels; the mid-heavy to diesel-plus-fuel-oil ratio is 1.09 to 1.39 in several years (KV l.23-32).
- Mass against the energy balance: mean absolute gasoline difference 3.7% from 2018, 4.5% over complete years (KV l.19). Value ratio 0.99 in 2024 and 0.78 in 2025 (KV l.48-49).

[INTERPRETATION] High and time-varying dependency, with a small and unstable domestic buffer and multi-month stocks, means a 25% fall in three-month recorded imports is not by itself a physical shortage. This supports the "import-shortfall signal" wording (R2, RD l.94-97; P0 section 6).

### A2. Supplier concentration

- Kyrgyz gasoline median 12-month HHI is 0.89, among the highest in the panel (panel median 0.53) (EDA l.100; `tables/supplier_concentration_summary.csv`, row `KGZ,gasoline`: hhi_12m_median 0.894, largest_share 0.960, russia_share 0.959, 4 suppliers). Distillates: 0.698, largest share 0.858 (same file, row `KGZ,middle_incl_blends`).
- Trailing HHI stays high in most years, so it offers limited variation as a predictor (EDA l.104).
- Supplier data are nearly complete: partner rows with mass cover at least 90% of import value in 99.4% of series-months, and only 81 of 6,505 have more than 10% unallocated (FEAS l.72).
- Concentration is distinct from dependency (EDA l.96; FEAS l.78).
- "Partner" seems to mean origin or seller, not corridor; Rwanda's and Zambia's leading partner is the UAE (FEAS l.76). Unconfirmed (UI l.21, item 8).

[INTERPRETATION] A near-constant, single-supplier HHI in the focal country gives little within-country signal and says nothing about corridor risk. This agrees in direction with the static-index critique in S1 section 1.5.

### A3. Energy security in landlocked economies

- All 44 series are landlocked; there is no non-landlocked control (P0 4.15). "Landlocked" is a sampling frame, not a tested mechanism.
- The panel is mixed: exporters, transit markets, microstates, low-income importers (FEAS l.50). Thirteen countries have a Tier 1 series (FEAS l.26). Kyrgyzstan is the only Central Asian country in Tier 1; Kazakhstan and Uzbekistan are Tier 2 (FEAS l.33; UI l.34).
- Kyrgyz exposure to Russia: Russia share of Kyrgyz gasoline imports 0.959 and of distillates 0.858 (supplier table, rows above). Kazakhstan gasoline 0.940, Armenia gasoline 0.879, Uzbekistan 0.735 (same file). Moldova gasoline has HHI 0.945 with Romania as top supplier.
- Events: 37 sourced events touch 22 panel countries; 33 event-series pairs with data supply events (EV l.7-8).

### A4. Probabilistic forecasting: what the EDA implies for forecastability

- Seasonality is weak: median seasonal strength 0.22 and trend 0.49 across the panel; Kyrgyz gasoline seasonal 0.35, trend 0.09 (EDA l.40). Kyrgyz gasoline has a monthly pattern (Kruskal-Wallis p < 0.001, peak Dec 1.36, trough Sep 0.66); HS 271019 does not (p = 0.42) (EDA l.36). Lag-12 autocorrelation median is 0.20 (EDA l.82).
- Co-movement is weak: median pairwise correlation of year-on-year gasoline changes is 0.04 across the panel and 0.01 for Kyrgyzstan (EDA l.82; FEAS l.49).
- Structural breaks: Kyrgyz gasoline mean falls to 29.0 kt/month from 2025-07 (12 months), after 42.2 kt over 99 months from 2016-12; distillates 80.9 kt from 2024-04 (EDA l.48-57). Panel breaks by year range from 3 (2026) to 25 (2016, 2020) (EDA l.61-74). EDA l.59: the July 2025 shift coincides with Russian restrictions and with first-release months, "so its size is uncertain".
- Sample: 44 series, 22 countries, 5,549 observations for training; 22 series, 13 countries, 3,021 for evaluation (FEAS l.46). Only 12 of 22 gasoline series reach June 2026; eight countries have median release lag of at least 200 days (FEAS l.51-52).
- Foreshadowing, not evidence: Phase 3 reports H1 not supported (-13.8%, 95% CI -26.0% to +1.5%) and H2 not supported (`reports/phase3/results.md` l.19-20). [INTERPRETATION] Consistent with weak co-movement and a mixed panel (EDA; FEAS l.49-50), but the EDA did not test this and does not explain the Phase 3 sign.

### A5. Import volatility

- Kyrgyz gasoline: robust SD of monthly log change 0.39, rank 14 of 22, against panel median 0.32 (EDA l.82). So Kyrgyzstan is mid-pack, not an outlier.
- Annual Kyrgyz gasoline year-on-year changes between adjacent full years range from -12% to 28% (EDA l.30). Monthly gasoline swings 21 to 46 kt by segment (EDA l.11).
- Annual gasoline (kt): 566.2 (2015), 381.3 (2016), 642.2 (2018), 505.7 (2025); distillates rose from 552.1 (2022) to 1,080.2 (2025) (EDA l.15-27). Note 2016, 2017, 2019 have 10 or 11 observed months, so annual sums there are not like-for-like (EDA gas_months column).
- Price/value caveat: FX and local-currency effects do not appear in USD unit values [INTERPRETATION, P0 section 6, marked there as a hypothesis].

### A6. Supply-disruption indicators (labels, events, external indicators)

- Labels recomputed: 11 gasoline and 7 distillate episodes on clean data, against 11 and 8 in the proposal (EDA l.143-148). Dates move.
- Event check: the label fired in 13 of 33 supply event-series pairs (39%) (EV l.8). Of 171 label episodes, 17 have a supply event, 24 a demand shock, 130 none documented (EV l.9). EV l.12: labels are a weak proxy and must not be used as ground truth for a shortfall classifier.
- Kyrgyz specifics: only the 2025-09 to 2025-12 gasoline episode is "explained by supply_shortfall" (min ratio 0.44); the other 10 gasoline episodes are "none" or "demand_shock" (EV l.69-79). For KGZ_2023_QUOTA and KGZ_2017_KAZ_BORDER the label did not fire (min ratios 0.79 and 0.99 gasoline) (EV l.33-36). The 2026 Kyrgyz event has no data (June-July 2026 absent) (EV l.39-40).
- Russian bans: the label fired for Azerbaijan gasoline (e.g. 4 of 5 months, min 0.37, RUS_2024_GASOLINE_BAN_1) and Uzbek distillates (5 of 7, min 0.35), but not for Uzbek gasoline (EV l.47-57).
- Unit-value check passes in 51% of episodes with a supply event, against 59% without (EV l.10).
- External indicators (year-on-year log changes, 44 series): Brent median rho 0.13 at lag 0; global GPR 0.07; Russia GPR 0.07 (EDA l.114, 122, 130). 155 of 862 tests pass Benjamini-Hochberg, but overlapping windows inflate this and signs vary (EDA l.135). Kyrgyzstan: 0 of 40 pass, strongest rho = 0.23. GDP: 0 of 39 (EDA l.135).
- Vintages: for 2025 onward, Comtrade matches the first national all-goods release in most months and none matches the latest (KV l.85); the comparison ratio to the latest figure ranges 0.810 to 1.000 (KV l.64-83); UI l.9 gives about 9% higher at the median. Effect on fuel unknown (KV l.85).

[INTERPRETATION] Documented supply events leave no label in most cases, and most labels have no documented event. For Kyrgyzstan the exempted-ban episodes (Enerdata, 2024; 24.kg, 2025) show no label, which is consistent with an exemption protecting recorded flows. It does not prove that physical deliveries were unchanged (S1 section 1.2), and the calendar is built from English-language sources and thins out for small markets (EV l.12).

---

## B. RQ1-RQ4: does the EDA support them?

RQ wording from RD l.16-21. The EDA can bear on what is a plausible or measurable question; it cannot answer any RQ.

| RQ | Evidence for (EDA) | Evidence against or caution (EDA) | Verdict [INTERPRETATION] |
|---|---|---|---|
| RQ1: does cross-country training help Kyrgyz forecasts? | Kyrgyzstan is Tier 1 for both products, 133 of 140 months observed (FEAS l.58). Panel feasible: 44 series, 5,549 obs (FEAS l.46). Kyrgyz series are validated from 2018 (3.7% mean absolute mass difference, KV l.19). | Median co-movement 0.04 (Kyrgyzstan 0.01) so pooling cannot rely on shared shocks (EDA l.82; FEAS l.49). Panel is mixed (FEAS l.50). Lag-12 autocorrelation low (0.20, EDA l.82). Small sample suits small models only (FEAS l.46). Only Kyrgyzstan in Central Asia is Tier 1 (FEAS l.33). | Question is well-posed and data-feasible. EDA gave an early warning that gains from pooling were doubtful. Phase 3: H1 not supported (`results.md` l.19). |
| RQ2: do neural models beat gradient boosting? | None specific. The EDA shows structural breaks (Kyrgyz gasoline from 2025-07, distillates from 2024-04, EDA l.52-57) that could in principle favour flexible models in shock windows. | Short, noisy, weakly seasonal series (EDA l.40, l.82) and 22 evaluation series (FEAS l.46) favour small models, as the proposal concluded (FEAS l.46). Few documented events (EV l.7). | Not informed by the EDA. It cannot support the shock half of H2. Phase 3: H2 not supported (`results.md` l.20, shock comparison with 111 cases, l.27 notes low power). |
| RQ3: do supplier and shock data add value? | Supplier data are nearly complete (FEAS l.72). The event calendar exists (37 events, EV l.7). Brent correlations are positive in 31 of 44 series at lag 0 (EDA l.114). | Kyrgyz HHI near-constant, so "little variation" (EDA l.104; FEAS l.74-75). 0 of 40 Kyrgyz external correlations pass correction (EDA l.135). Documented events leave no label in most cases (EV l.8). Partner is not corridor (FEAS l.76). | Weakest support. EDA predicts a small or null effect, and FEAS l.90 says to keep indicators for ablation without expecting much. Phase 3: H3 not supported (CI -3.0% to +12.4%, `results.md` l.21); RD l.77 labels it inconclusive. |
| RQ4: do forecast warnings beat concentration screening? | Kyrgyz HHI is high and static, so a screening ranking has little time variation (EDA l.100-104). Labels exist (27 flagged gasoline months, 11 episodes, EDA l.143). Phase 3 H4 supported on PR-AUC 0.190 against 0.065 (`results.md` l.22). | Labels are weak: 13 of 33 events, 130 of 171 episodes with no documented event (EV l.8-9). Few events, so effective sample is small (FEAS l.115; P0 section 7: 28 episodes). Recent months provisional (UI l.9). Supply-side unit-value check passes in only 51% vs 59% (EV l.10). | RQ4 is estimable, but its target is not validated. The EDA itself says labels must not serve as ground truth (EV l.12). Claim must stay "import-shortfall signal", with the P0 4.3 qualifications. |

---

## C. H1-H4: retain or revise?

Fixed before modelling (RD l.13). Phase 3 has already tested all four (`results.md` l.19-22), so any change below is **post hoc** and would be a labelled reporting decision, never a replacement of the pre-specified test. Per RD l.3, nothing here is a change to the approved decisions; it is input for the student and supervisor.

| H | Phase 2 EDA consideration | Phase 3 result (quoted, `results.md`) | Recommendation (post hoc, labelled) |
|---|---|---|---|
| H1 | Weak co-movement (EDA l.82) and mixed panel (FEAS l.50) were flagged before modelling. | Point -13.8%, 95% CI -26.0% to +1.5%, not supported (l.19) | **Retain as pre-specified, report as not supported.** Do not rewrite as "directional". RD l.77 allows only that the CI includes 0, so "global is worse" stays open. A post-hoc secondary reading: pooling is not a safe default for this mixed panel [INTERPRETATION]. |
| H2 | Nothing in the EDA supports a shock-window advantage. Shock windows are few (EV l.7). | overall -12.0% (p=0.980); shock -12.1% on 111 cases (l.20) | **Retain**, with two verdicts: the overall half is a negative result, and the shock half has low power (l.27; RD l.76-77). |
| H3 | Kyrgyz HHI near-constant (EDA l.104); 0 of 40 external correlations pass (EDA l.135); the target's "high-dependence" definition rests on largest supplier share >=70% (`results.md` l.24), a concentration measure, not import dependency. | +4.5% (CI -3.0% to +12.4%), not supported (l.21) | **Retain.** Report verdict as RD l.77 does (inconclusive: the CI spans both 0 and the 3% threshold). Post-hoc note: the high-dependence set is defined by supplier share, which is the quantity the EDA says barely varies; true import dependency is available only for Kyrgyzstan (UI l.33). Flag the label inconsistency: `results.md` l.21 says "not supported", RD l.77 says "inconclusive". Reconcile in one wording. |
| H4 | Labels weak (EV l.8-12); recent months provisional (UI l.9); HHI high and static (EDA l.104). | PR-AUC 0.190 vs 0.065 (base rate 0.074); recall 0.30 vs 0.08; supported (l.22) | **Retain with the three qualifications in RD l.78** (not significant vs simple forecasts, not significant on import-dominant series, effective N 28 episodes). Report as an extension of Kwon and Jeong (2026) and as a comparison of screening methods, not evidence of machine-learning skill (P0 section 7). Rename the outcome "import-shortfall signal" (R2, approved). |

Post-hoc exploratory suggestions, all to be labelled as such if used: (a) add the EDA's event-fire rate (13 of 33) as an upper bound on label validity wherever H4 is stated; (b) show H4 with and without Kyrgyz 2025-26 (provisional); (c) show results with and without 2015-2017 (UI l.24 item 7; FEAS l.68).

---

## D. Findings with potential scientific contribution (versus S1 literature)

Standard: S1 says the gap is an application and evaluation gap, not a new method, and that absence from the searches does not prove absence from the literature (S1 section 1.10). No novelty is claimed; items are candidates, ranked by my judgement. Gap letters refer to `research/literature_review/analysis/research_gaps.csv`.

| # | Finding (source) | Relevant literature (S1 reference list) | What it adds [INTERPRETATION] | Strength |
|---|---|---|---|---|
| 1 | Proxy validity: label fired in 13 of 33 supply event-series pairs; 130 of 171 episodes have no documented event (EV l.8-9) | Kwon and Jeong (2026) define and test onsets but, per S1 1.5, not against a sourced fuel-event calendar for landlocked importers; Islam et al. is not in S1's list, so not cited | A direct check of a volume-based signal against a sourced event list for refined fuels (gap F: "weakest part" for data, research_gaps.csv row F). A transparent negative or weak result is itself informative | Medium, as validation evidence |
| 2 | Release and revision pattern: Comtrade matches first national all-goods release, not the latest (KV l.85) | Stark and Croushore (2002); Croushore (2006); Hu et al. (2022); Golovanova et al. (2026); Agyekum and Obese (2026) | Evidence from a landlocked importer that provisional customs records can lag national revisions; supports pseudo-real-time design (S1 1.9). All-goods only; fuel effect unknown | Medium; limited by one case and all-goods scope |
| 3 | Kyrgyz dependency disaggregated by fuel with stock cover and volatile domestic output (KV l.146-179) | Akhmetov (2015); Kosowska and Kosowski (2022); Athukorala and Hill (2023) (descriptive or hydropower or trade-policy work) | Fuel-level, year-level dependency, production share and stock cover alongside customs flows. Mostly background | Low to medium; descriptive |
| 4 | Static, very high Kyrgyz HHI (0.89) and Russia share 0.959 (EDA l.100; supplier table) | Gupta (2008); Le Coq and Paltseva (2009); Veselinović and Radukić (2021); Kwon and Jeong (2026) | Illustrates why a concentration ranking carries little time variation for a single dominant-supplier importer. Consistent with S1 1.5 argument | Medium, as motivation for the H4 comparison |
| 5 | Weak external correlations: Kyrgyzstan 0 of 40; Russia GPR median rho 0.07 (EDA l.130, l.135) | Caldara and Iacoviello (2022); Lin and Zhang (2025); Peng et al. (2025) | A contrast with explanatory GPR-import findings, but the data differ (large Chinese aggregates vs monthly product-level small importers; year-on-year windows). Not a refutation | Low to medium; null result |
| 6 | Weak seasonality (0.22) and co-movement (0.04) (EDA l.40, l.82) | Montero-Manso and Hyndman (2021); Hewamalage et al. (2022); Yolusever (2026) | Gives the heterogeneity measure that Yolusever's reversal condition refers to, in monthly refined-fuel data. Pooling benefit is an open empirical question (gap A) | Medium, as explanation for Phase 3 H1 |
| 7 | Mirror gap: Russian gasoline exports about three times Kyrgyz imports in 2016-2017 (ratio 0.37 and 0.33), ratio 1.02 in 2018 (KV l.94-96, l.106) | Hu et al. (2022); Golovanova et al. (2026); Chupilkin et al. (2023) | A documented, unresolved reporter-partner discrepancy for fuels, relevant to data quality (gap H). Cause unknown | Low; data-quality note |
| 8 | Heterogeneous Russian-ban response: Azerbaijan gasoline fired, Uzbekistan gasoline did not (EV l.48-57) | Enerdata (2024); Global Trade Alert (2023); 24.kg (2025) | Suggests exemption or route differences matter. Pure observation; the EDA cannot attribute cause | Low to medium; hypothesis generation only |

---

## E. Placement in the report and article

| Finding | Thesis | Article |
|---|---|---|
| Panel, tiers, series counts (FEAS l.46, l.26-33), exclusions, HS 271019 caveat (FEAS l.37-42) | Section 3 (Material) | Data section |
| Release lags, snapshot design and first-release finding (KV l.58-85; FEAS l.51-52) | Section 3 (Methods), results of the vintage check in Section 4 | Data section and Limitations |
| Kyrgyz validation against energy balance (KV l.19-33) | Section 3 (data validation) | Data section (short) |
| Kyrgyz import dependency and stock cover (KV l.146-179) | Section 1.2 market research (already used there), Section 3 | One paragraph in Data/Context |
| Supplier concentration and Russia share (EDA l.100; supplier table) | Section 3 (features), Section 4 (H4 comparison context) | Data section, H3 and H4 text |
| Seasonality, co-movement, volatility, breaks (EDA l.36-82) | Section 4 (descriptive outcomes) | Data section (one table) |
| Label recount and event validation (EDA l.143-148; EV l.7-12, l.69-79) | Section 3 (target definition), Section 4 (validity of signal) | Data and Limitations (essential for the H4 claim) |
| External indicator correlations (EDA l.114-135) | Section 4 (supporting H3) | Optional; short sentence |
| Mirror and Kazakh pair discrepancies (KV l.106-129) | Appendix or Section 3 limits | Limitations only |
| Press figure checks (KV l.131-138) | Do not use as evidence | Omit |

Rule from P0 4.5: S1 must contain no project results, so the figures above, including those in S1 section 1.2, should move to Section 3 or 4 (S1 1.2 currently quotes `kyrgyz_import_dependency.csv`; this is market context and not a model result, but the student should decide).

---

## F. Methodological limitations to disclose

1. **Vintage.** Kyrgyz 2025 onward looks like first-release data, later national figures run higher (all-goods ratio 0.810 to 1.000, KV l.64-83; about 9% median, UI l.9). Fuel effect unknown. Phase 3 uses the latest vintage with release-lag emulation, a "pseudo-real-time" design and a deviation from the proposal (RD l.98-100).
2. **Proxy, not shortage.** Label weak (13 of 33; 130 of 171 without an event, EV l.8-9). Mass falls also arise from demand changes, stock draw, domestic refining and recording artefacts (RD l.94-96).
3. **Kyrgyz buffers.** Domestic gasoline share 0.02 to 0.33 and stock cover 0.6 to 4.49 months (KV l.168-177). A 25% three-month import fall can be absorbed. Annual and year-end only.
4. **Product definition.** HS six digits cannot separate diesel, jet, kerosene, fuel oil, lubricants (UI l.29). Kyrgyz "distillates" include fuel oil that went from 0.2 kt to 176.3 kt (KV l.164-167). Always say "distillates", never "diesel".
5. **Missing months and data gaps.** 133 of 140 months for Kyrgyzstan (FEAS l.58); Jun-Jul 2026 absent (EV l.39-40); gaps are not interpolated. Only 12 of 22 gasoline series reach June 2026 (FEAS l.51).
6. **Early-period quality.** 2015-2017 gasoline mass ratios 0.72 to 0.91 and value ratios 0.71 to 0.79 against the balance, with an unexplained Russian mirror gap (KV l.23-26, l.38-41, l.94-96). Report with and without 2015-2017 (FEAS l.68).
7. **Panel heterogeneity and sample size.** Mixed panel; 22 Tier 1 evaluation series (FEAS l.46, l.50). Landlocked status is not tested against a control (P0 4.15).
8. **Dependency only for Kyrgyzstan**; importer types hand-assigned (UI l.12, l.33; P0 3.6).
9. **Partner meaning unconfirmed** (origin, consignment or trader) (UI l.21); shared-supplier features may not capture corridor risk (FEAS l.76).
10. **Selection and cleaning rules** are judgement calls awaiting supervisor sign-off (UI l.11). Tiers were chosen on the full window including the test block (P0 3.5). Cleaning rules use a centred median (P0 3.2; low impact, 0 Tier 1 test months rejected).
11. **External indicators.** Overlapping year-on-year windows inflate significance (EDA l.135). Correlation is not causation, and weak linear association does not rule out a role in shocks. Country GPR excluded (FEAS l.90). Exchange rates and USD unit values cannot show local-currency rationing [INTERPRETATION, P0 section 6].
12. **Event calendar** built from English-language press and official sources, thinner for small markets; absence is not proof of no event (EV l.12). Unit-value check passes in only 51% and 59% (EV l.10).
13. **Multiple testing and few events.** 155 of 862 tests pass, but the count is overstated (EDA l.135); classifier-style evaluation rests on few events (FEAS l.115).
14. **Unmatched checks**: press figures (KV l.138), LPG 2021 ratio 2.87 unexplained (KV l.55), 2025 diesel value 48.1 billion excluded (KV l.56), Hungary six-digit line differences (UI l.25).
15. **No causal claims.** Break dates (PELT) describe level shifts and do not prove causes (EDA l.44).

## G. Items for the student or supervisor to resolve

- Wording of H3 verdict: `results.md` l.21 "not supported" vs RD l.77 "inconclusive".
- Whether the Section 1.2 numbers move to Section 3/4 (P0 4.5).
- Number of "episodes" in EDA l.143 (27 flagged months, 11 episodes) is for pooled-by-product Kyrgyz series; do not mix with the 171 panel episodes in EV l.9.
- Verification: items in D rely on S1's verification log; nine cited works are abstract-only per S1 (e.g. Lin and Zhang, Peng et al., Golovanova et al., Hu et al., Akhmetov, Kosowska and Kosowski, Veselinović and Radukić, Athukorala and Hill, Chupilkin et al.), so the student should read them before using the comparisons in D.
