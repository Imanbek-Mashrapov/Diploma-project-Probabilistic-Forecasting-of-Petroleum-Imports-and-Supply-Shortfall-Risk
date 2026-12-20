# Review of paper.md (draft 07.12.2026) and main-session decisions

Independent read-only review (research-supervisor): 10 MUST, 19 SHOULD, 10 NICE. Verdict: READY AFTER FIXES,
on condition that the uncorrected run stays the main analysis (decision D1, the author's call; not yet recorded).
Main-session checks added below each item where data were re-checked.

## MUST
1. **H3 sample is wrong.** The test (Models/evaluate.py `h3`) uses only evaluation-set members of the 17-series list.
   *Checked:* 9 tested series: ARM, AZE, CHE, KGZ, MDA, MKD gasoline; KGZ, LUX, MKD distillates.
   Fix: "the nine evaluation-set series whose largest supplier held at least 70% of imports before 2023 (high supplier
   concentration)"; use "high-concentration" in Table 8, 3.9, 4.3; the set measures concentration, not dependence.
2. **Import-dominant stratum misread.** There the HHI PR-AUC (0.066) is above the stratum base rate (0.041); the LightGBM
   probability (0.094) ranks below seasonal naive (0.140), ETS (0.187), SARIMA (0.111) and naive (0.099). The pooled
   "HHI below base rate" comes from the other stratum (0.108 vs 0.128, recall 0.00). Add this to 4.5; soften 4.6, 5.4,
   6.3 item 5: "a weak ranking of near-term import declines in the pooled panel; on import-dominant series neither
   concentration nor the forecast probability ranked signals well."
3. **Overclaim in 4.5** ("The gain in H4 therefore comes from using any forecast of volumes"). Replace: "The data do not
   show that LightGBM ranks signals better than simple forecasts, whose PR-AUCs (0.150 to 0.226) also lie well above the
   HHI's; that comparison was not tested formally, and these exploratory differences change sign under the Bolivian
   correction (Section 4.7)."
4. **Policy 6.3 item 1 and 5.4 contradict the evidence** (seasonal naive MASE 1.137, worst pinball 2.460; simple rules
   have 80% widths 19.8-31.0 vs 3.925 for global LightGBM). Fix 6.3(1): "For point forecasts, exponential smoothing or a
   12-month mean is as accurate as the learned models; for intervals, use conformally adjusted forecasts, which were
   sharpest for global LightGBM. Treat departures as a watch-list for follow-up." Fix 5.4: "Exponential smoothing and a
   12-month mean were hard to beat on point accuracy."
5. **Kyrgyz rank.** *Checked from the forecast archive:* at the October 2026 origin Kyrgyz gasoline ranks 2nd of 36 series
   with a forecast, on both the raw (0.62) and the recalibrated (0.31) probability; Azerbaijan distillates rank first.
   Remove [VERIFY]; add "This origin lies after the test block and has not been evaluated." In 5.3 keep it as a
   watch-list statement only.
6. **Uncited shortage claim in 5.3.** Use sources in references.bib: "In mid-2026 Kyrgyzstan faced a fuel crisis and
   banned fuel exports to prevent shortages (Kun.uz, 2026; Kwan, 2026)." Reference: Kwan, S. (2026, July). *Kyrgyzstan
   fuel crisis: Bishkek relaxes fuel import rules to ease supply pressures*. The Times of Central Asia.
   https://timesca.com/kyrgyzstan-fuel-crisis-import-rules/ . Do not mention AI-95 specifically.
7. **References with [VERIFY].** Replace with (remove every [VERIFY]):
   - Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review, 78*(1), 1-3. https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2  (checked in Crossref)
   - Cleveland, R. B., Cleveland, W. S., McRae, J. E., & Terpenning, I. (1990). STL: A seasonal-trend decomposition procedure based on loess. *Journal of Official Statistics, 6*(1), 3-73.
   - Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*(2), 65-70. https://www.jstor.org/stable/4615733
   - Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. In *Advances in Neural Information Processing Systems 30* (pp. 3146-3154).
8. **Abstract** 270 words; absence claim; ambiguous "but not simple forecasts". Use the reviewer's version (about 235
   words) below as the base; keep it at or under 250 words:
   > Landlocked economies import refined fuel over few routes from few suppliers, and their customs statistics appear months late. We ask whether monthly imports of gasoline and of middle distillates, and the probability of an import-shortfall signal (a three-month mean of recorded imports below 75% of its seasonal baseline, not an observed physical shortage), can be forecast out of sample with calibrated intervals from public data. Using UN Comtrade records for 44 series from 22 landlocked economies, with Kyrgyzstan as the detailed case, we evaluate nine statistical, gradient-boosting and neural models on 22 series over 43 monthly origins, January 2023 to July 2026. The design is pseudo-real-time: release dates decide what is visible, but values are final-vintage. Point accuracy differs little across the better models, and exponential smoothing is the most accurate once a data error is corrected. After conformal adjustment, 80% intervals at three months cover between 0.84 and 0.89 of outcomes. Three of four pre-specified hypotheses are not supported: global training did not reduce Kyrgyz error, neural networks were not better in shock windows, and supplier and shock information did not clear its threshold. Forecast-based screening ranked signals better than the Herfindahl-Hirschman index (precision-recall area 0.190 against 0.065; base rate 0.074), but was not significantly better than simple forecasts or on import-dominant series. Raw probabilities overstate risk, and recalibrated ones show no Brier skill. The signal is a watch-list device, not a shortage probability.
9. **Length** 11,100 words; target about 9,800. Cuts: (a) 1.3 to two sentences pointing to 2.5; (b) delete 1.5 second
   paragraph; (c) shorten 1.4 objectives, move the monitor to Data and Code Availability; (d) 2.3 "public monitoring
   tools" to one sentence; (e) 2.3 merge index list into one sentence; (f) 2.5 delete the "Three points follow" paragraph
   and the "About 25 claims" sentence; (g) 3.1 move snapshot details (878 responses, SHA-256, header key) to Data and Code
   Availability; (h) 3.2 replace the six validation ratios with "0.89 to 1.02 in complete years since 2018";
   (i) 3.4 compress external-correlation paragraph and trend-strength detail; (j) 3.6 deviations to three sentences;
   (k) 3.9 condense hypothesis bullets and the 104/111 sentence; (l) 4.1 drop training-pool rows of Table 4;
   (m) 4.2 delete "At h = 3 it scores 0.976 against..."; (n) 4.4 delete final restatement of pinball values;
   (o) 4.6 drop Table 14 (keep three numbers in text), the Kyrgyz annual-HHI sentence and the last paragraph;
   (p) 4.7 shorten the ablation paragraph; (q) 5.1 third paragraph to three sentences; (r) 5.3 delete third paragraph;
   (s) 5.5 models/seeds paragraph to one sentence referring to 3.6; (t) shorten 6.1, merge 6.2 with 1.5 content.
   Optionally merge Table 9 into Table 6. Renumber tables and figures afterwards.
10. **Main analysis justification (4.7).** Add: "The uncorrected run remains the main analysis because its protocol was
    fixed before the test block was scored; the correction is reported as a sensitivity analysis and changes no verdict."

## SHOULD
11. 4.3 H2: the shock half fails on the direction of the effect: "In shock windows the MLP was 12.1% worse (111 cases), so
    the shock half fails on the direction of the effect, not only for lack of power."
12. 5.1: "Its probabilistic lead survives the Bolivian correction, though it shrinks (0.244 against 0.289 for ETS); its
    point-accuracy lead does not."
13. 5.1: intervals "cover at or above the nominal levels, erring on the wide side" (0.84-0.89 at 80%; 0.966-0.992 at 95%).
14. 3.8 eq. (8): the baseline is that of the target window from visible data: write B_tau(i, tau+3) and add "the seasonal
    baseline of months tau+1 to tau+3, computed from data visible at tau."
15. 1.4 and 3.9: "H4 is tested on the PR-AUC difference; recall is reported descriptively. Intervals are two-sided 95%
    percentile intervals; p-values are one-sided."
16. 3.9 H1: "with the best local model on the Kyrgyz test cases, which was local LightGBM."
17. 3.9 H3: "The contrast also adds external and unit-value features, so it is an upper bound on the joint supplier and
    shock contribution." (dropping supplier features alone changes pinball by -0.1%, Table 16).
18. 3.5 and 5.5: partial look-ahead, in two sentences: HHI includes an unreleased month at 2.7% of test origins; the fixed
    2-month CPI lag is shorter than the actual lag for 10 of 22 reporters; the event calendar was compiled with hindsight
    and 9 of 37 events lack an announcement date; cleaning uses a centred 13-month median (0 test months affected,
    18 historic months).
19. 3.3 and 4.7: release date belongs to the reporter-month, not the current record, so revised values (about 51% of
    reporter-months re-released) are shown at their first-release date; recent-edge revision rates 4.0% (2025 months)
    and 10.5% (2026 months), not only 0.43%.
20. 4.7: 13 of 33 "which is what chance alone would give (12.8 expected)."
21. 5.5: a screen as of December 2022 would add 9 series to the evaluation set.
22. 3.3: "A sensitivity analysis, specified and logged before it was run but after the error was found, ..."
23. 3.3: move the Stark & Croushore (2002) citation to a general statement about real-time evaluation; the 3-4 month lag
    is this study's own measurement.
24. 2.4 and Table 1: "None of these studies, as far as their abstracts or texts show, reports ..."; Chinn cell "(from abstract)".
25. 2.1 second paragraph, 2.3 first paragraph: synthesise around one claim each instead of listing papers.
26. 5.5: add one sentence each: Kyrgyz refining may depend on imported crude, which was not analysed, so domestic output
    may not be an independent buffer; partner country is origin, not transit route, so route risk is unmeasured.
27. 5.3: add 2-3 sentences reconciling Kyrgyz signal episodes with the energy balance: the 2023 episode coincides with a
    stock draw, the 2016 episode with a refinery ramp-up (use words saved by cut 9r).
28. Keep the "not a physical shortage" and "pseudo-real-time" disclaimers only in the abstract, the defining section
    (3.8 / 3.3) and 5.5.
29. 4.5: "the series provisionally classed as producers or refiners."

## NICE
30. Abbreviations: remove unused (BH, CQR, GPR if unused); add used ones (MAE, RMSE, WAPE, ARDL, OECD, N-BEATS, M5).
31. Jargon: "sum3" -> "three-month total"; "series-origins"/"evaluation cases" -> "forecast cases"; "first/second tier"
    -> "evaluation set / training-only series"; "provisional importer type" -> "hand-assigned importer type";
    "primary run" -> "main analysis"; "frozen rules" -> "pre-registered rules".
32. Style: vary the "Three X..." openers (2.5, 3.4, 5.1); break repeated "X. It is not Y." pairs; delete self-referential
    sentences ("claims no more than they allow", "honest null results", "The recommendations are modest and follow from
    the evidence above").
33. Table 16 caption: add "(single run, untested)".
34. 5.1: label the "intervals somewhat too wide" explanation as a likely reason, citing lower-quantile hit rates 0.008 and
    0.076 against nominal 0.025 and 0.10.
35. Published versions of Romano (2019), Zaffran (2022), Grinsztajn (2022): only if they are in the approved lists;
    otherwise keep as is.
36. Move the monitor out of the contributions list into Data and Code Availability.
37. 1.1: keep "about 95% historically (Economist.kg, 2026)" (the article gives 95% "historically").
38. Data and Code Availability: the full Comtrade API needs a free registered key (a keyless preview endpoint exists);
    raw responses are redistributed only as permitted by the providers' terms.
39. 4.3 after Table 9: "descriptively; the margin narrows after the Bolivian correction (+0.186 for global LightGBM
    against +0.228 for ETS)."

## Mechanical check (check_paper.py)
- Figures 1, 2, 4 and 9 are never referred to in the text: refer to each in the paragraph it supports.
