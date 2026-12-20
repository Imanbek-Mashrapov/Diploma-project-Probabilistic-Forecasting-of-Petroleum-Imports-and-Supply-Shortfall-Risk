# Review of paper_v2.md and main-session decisions

Independent read-only review. Verdict: READY AFTER FIXES. All numbers in Tables 4-8 and Chapters 1-6 match the appendix and the
result files; C1-C8 applied in substance. Remaining work: wording, consistency, length (main text about 6,600 words -> 4,900-5,100).
The appendix generator was fixed (finding 5: "Section 3.2") and appendix.md regenerated; do not edit appendix.md.

## MUST
1. Shock-case counts. Table 7 H2 row: "shock windows -12.1% (111 cases for this pair; 104 common to all models)". 5.4: "the 104 shock
   cases common to all models at h = 3 are few".
2. 3.8: intervals exist only for H1, H3 and H4: "intervals for H1, H3 and H4 are 95% moving-block bootstrap intervals over origins
   (blocks of six, 2,000 resamples), and the H4 p-value is the share of resamples with a difference at or below zero."
3. 5.1 "What the learned models add is probabilistic..." is not robust to the Bolivian correction (variant A pinball: ETS 0.289, local
   LightGBM 0.294, MLP 0.302, GRU 0.310, global LightGBM 0.244). Replace: "What survives the correction is probabilistic and specific to
   one model: global LightGBM keeps the best pinball loss (0.244 against 0.289 for ETS after masking), while the other learned models fall
   level with or behind exponential smoothing. Conformal adjustment, not the learner, brings every model's intervals to at or above
   nominal coverage."
4. 6.3 recommendation 1: "...use exponential smoothing or a 12-month mean for point forecasts and conformally adjusted quantile forecasts
   for intervals, which were sharpest for global LightGBM; treat departures as a watch-list for follow-up."
5. (done in the appendix generator.)

## SHOULD
6. Bolivian variant A changes the label set (78 positives, base rate 0.091). Table 8 row: "H4 PR-AUC 0.272 against 0.072 (base rate
   0.091, 78 positives); H3 +0.4%". 4.5: add "on a label set with 78 positives, because masking changes the Bolivian baseline".
7. Restore dropped earlier fixes: (a) 3.4 look-ahead clause: "...the two-month CPI lag is shorter than the actual lag for 10 of 22
   reporters, 9 of 37 events lack an announcement date, and the low-unit-value rule uses a centred median (18 historic months, none in
   the test block)"; (b) 3.8 after "final-vintage values": "revised values are shown at their first-release date"; (c) 5.3 after "offset
   by domestic output": "(which may itself rely on imported crude, not analysed here)".
8. The C1 statement appears twice: keep it in 3.8 only; in 1.4 end the H4 bullet with "(operationalisation in Section 3.8)".
9. 4.4: "(Tables E1 and F2)" (the supply-side label is in E1).
10. 3.8: define 861: "on all 861 shortfall forecast cases (evaluation series and origins with an observed three-month outcome; Table A2)".
11. 6.2: "...checked against the national balance for Kyrgyz gasoline" (not "validated against a national balance").
12. Data and Code Availability: "rules fixed before evaluation, with a dated decision log" (not "pre-registered").
13. 1.2: "...and from it the probability of an import-shortfall signal, a fall of recorded imports over the next three months below a
    stated share of their seasonal baseline."
14. 5.3: "cannot yet be evaluated" (Kazakhstan and Uzbekistan are modelled as training-only series).
15. 5.3: "could be absorbed by stocks" (hypothesis, not tested).

## NICE
16. Abstract: "...is the most accurate at one to six months once a data error is corrected".
17. Abstract: "Global training, neural networks in shock windows and supplier-and-shock information did not deliver their pre-specified
    gains (H1-H3)." Keep the abstract at 180-220 words.
18. Table 7 H1: "Global LightGBM against the best local model (local LightGBM)".
19. Refit wording: "learned models" in 3.5 and 3.8 (as in the code).
20. Equation for MASE: "MASE = mean over cases of |y - f(0.5)| / d_i, with d_i the in-sample mean absolute seasonal difference of series i".
21. 5.3: "of the 36 modelled series with a forecast at that origin".
22. References: IEA 2026a has no 2026b; if its sentence is cut (see cuts), delete the reference; otherwise rename to IEA (2026).
    Do not switch preprints to published versions. Leave missing volume/issue numbers as they are (they go to the author's list).

## Cuts (target main text 4,900-5,100 words; each C1-C8 element stays in its home section)
- Ch1 (-160): 1.1 delete "An exemption on paper does not show... question for data."; merge the last sentence into "These reports
  describe the setting, not measurements." 1.2 delete the final sentence; apply 13. 1.3 delete "Section 2 reviews the evidence."; shorten
  the absence caveat to "absence from our searches does not prove absence". 1.4 shorten the objectives sentence; delete the C1 paragraph
  (finding 8); delete "Unsupported hypotheses are reported with the same prominence...". 1.5 delete the second sentence.
- Ch2 (-180): 2.1 compress demand studies and import studies into one sentence each. 2.2 delete "Comtrade does not publish full vintage
  histories..." and merge the Tashman/Bergmeir/Hyndman sentence into one clause. 2.3 delete the "Public monitoring tools... IEA Oil Market
  Report" sentence (and the IEA 2026a reference); shorten the geopolitical-risk sentence; shorten the HHI limits to "describes origin
  mix, misses volume falls that leave shares unchanged, and gives a ranking, not a probability". 2.4 cut the post-table paragraph to:
  "The gap is one of application and evaluation: petroleum-import forecasting is single-country, annual or value-based and point-only,
  and the one out-of-sample concentration test is maritime and non-fuel. The methods used here are existing ones."
- Ch3 (-480): 3.1 replace the prose with: "The target data are monthly partner-level imports of HS 271011, 271012, 271019 and 271020
  from the UN Comtrade API (United Nations Statistics Division, 2026) for 43 candidate landlocked economies, January 2015 to August 2026
  (140 months), retrieved on 2 November 2026; a second snapshot of 25 November served only to measure revisions. Release dates come from
  Comtrade availability listings, which give the date each reporter-month was first published. Table 2 gives each source's role; only
  Kyrgyzstan has independent validation of physical volumes." 3.2 compress the HS sentence ("Distillates (271019 + 271020) are labelled
  'middle distillates including blends', not diesel, because six-digit codes do not separate diesel, jet fuel and fuel oil; for
  Kyrgyzstan the line includes fuel oil."); cleaning paragraph: "Cleaning rules (Figure 2) were fixed before modelling. Mass is net
  weight, or a kilogram quantity with plausible implied density; litres and value are never converted into mass, and totals sum partner
  rows. A Brent-deflated unit value below 0.5 times its centred 13-month median removes the mass (89 series-months); an implausibly high
  unit value only raises a flag. Absent months are never filled."; delete the repeated 3.7% clause (in Table 2); shorten the Bolivian
  mention to two sentences pointing to 4.5 (move the 420-620 thousand USD per tonne range to 4.5). 3.3 two sentences: seasonality
  (Kyrgyz gasoline H = 33.9, p < 0.001; distillates H = 11.2, p = 0.42) and volatility, co-movement, breaks, external correlations
  (0.39 against 0.32; 0.04; breaks every year; |median rho| <= 0.13); drop the December and September ratios. 3.4 add the 7(a) clause;
  delete "Every feature row is built... from visible data only". 3.5 compress: five local models in one list; LightGBM local and global
  and the two networks in one sentence; one sentence for fixed defaults/no tuning and the MLP choice; one for deviations and seeds.
  3.6 delete "Raw learner quantiles are not calibrated, so"; end with "A rolling window replaces the exchangeability assumption, as in
  conformal methods for time series (Xu & Xie, 2023; Zaffran et al., 2022)." 3.7 recalibration sentence: "An exploratory Platt
  recalibration (rolling and fixed; Table C1), added after raw probabilities proved to overstate risk, is reported outside H1-H4; H4 uses
  the raw probability." 3.8 replace the comparisons list (duplicates Table 7) by the three definitions Table 7 lacks (shock window =
  events plus two months; the nine-series H3 set; 861 defined); delete the refit repetition; keep C5, the single C1 statement and the
  three caveats.
- Ch4 (-330): 4.1 merge paragraphs; delete "Across the evaluation set, 98.1%..." and "missing months are not imputed". 4.2 delete the
  last sentence (first releases, 0.78). 4.3 "cover only 0.37 to 0.67 at 80% (Table 6)" and "so adjusted intervals are conservative;".
  4.4 paragraph after Table 7: "Global LightGBM was 13.8% worse than the best local model for Kyrgyzstan; the interval excludes the
  required 5% gain but contains zero and rests on two series. The MLP was worse overall, as H2 expects, but also 12.1% worse in shock
  windows, so the shock half fails on direction, not only power. H3's +4.5% exceeds the threshold, but its interval contains both zero
  and 3%; extra information shows in the quantiles rather than the median (Table E3)." "Of 861 forecast cases...": keep base rate, the
  0.090 largest-supplier share and "HHI below base rate", drop restated PR-AUC/recall. Qualifications: keep four key numbers (0.066 >
  0.041; +0.028, CI -0.052 to +0.122; 0.108 < 0.128) and the hand-assigned caveat; drop the median-HHI sentence. 4.5 Bolivian paragraph:
  drop restated Holm and H4 numbers in Table 8, keep rationale, variants, three sensitive results, unit-value range and finding 6;
  labels: delete the first sentence; vintage: two sentences; ablations: two sentences.
- Ch5 (-430): 5.1 three short paragraphs (about 210 words): accuracy (modest, ranking fragile, finding 3, conformal intervals
  conservative with a likely untested reason); H1-H3 as null results from a small heterogeneous panel (no restated verdicts); H4 (narrow,
  low bar, tie with simple forecasts, rests on producer/refiner series and 28 episodes, association not mechanism, one sentence on
  discrimination vs calibration). 5.2 delete the Stark & Croushore / Agyekum sentence; shorten the fuel-demand sentence. 5.3 paragraph 1:
  keep; add 7(c); shorten the fuel-oil sentence; apply 14, 15, 21. Paragraph 2: keep the sampling-frame sentence; move the "Four results
  may still carry over" list into 6.3; "Long release lags (Section 1.2) and missing monthly data mean the approach cannot yet be
  evaluated for most of Kyrgyzstan's neighbours." 5.4: replace the H1-selection/overlapping-window and model-departure sentences with
  "The testing caveats of Section 3.8 and the model departures of Section 3.5 apply."; keep label, vintage, screening, power, post-hoc,
  not-run checks, single-country validation, origin-not-route and unit-break items; apply finding 1.
- Ch6 (-150): 6.1 delete the first sentence; H4: "...with recall as a descriptive supplement; the gain was not significant against
  simple forecasts or on import-dominant series, and the probabilities discriminate but are not calibrated (Section 4.4)." 6.2 one
  sentence: "The contribution is one of application and evaluation, as set out in Section 1.5, plus a sensitivity analysis showing how one
  unit error can reorder a point-accuracy ranking." (apply 11). 6.3 delete "These follow from the evidence above."; apply 4; absorb the
  5.3 transferable points into recommendations 1 and 5. 6.4 merge the first two sentences.
