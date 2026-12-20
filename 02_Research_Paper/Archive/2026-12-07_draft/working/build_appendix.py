"""Generate appendix.md (Appendices A-F) directly from the project's result files, so every number matches the sources.

usage: <04_Experiments_and_Data>/.venv/Scripts/python build_appendix.py
"""
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
P = REPO / "04_Experiments_and_Data"
R3 = P / "Results" / "phase3"
T = R3 / "tables"
res = json.loads((R3 / "results.json").read_text(encoding="utf-8"))
NAMES = {"naive": "Naive", "snaive": "Seasonal naive", "mean12": "12-month mean", "ets": "ETS", "sarima": "SARIMA",
         "lgbm_local": "LightGBM, local", "lgbm_global": "LightGBM, global", "mlp_global": "MLP, global", "gru_global": "GRU, global",
         "persistence": "Persistence (last visible Q/B)", "hhi": "HHI ranking"}
ORDER = list(NAMES)[:9]
TASK = {"m1": "h = 1", "m3": "h = 3", "m6": "h = 6", "sum3": "Three-month total"}
out = []


def f3(x):
    return "n/a" if pd.isna(x) else f"{x:.3f}"


def pct(x):
    return "n/a" if pd.isna(x) else f"{x * 100:+.1f}%"


def table(caption, header, rows):
    out.append(caption)
    out.append("| " + " | ".join(header) + " |")
    out.append("|" + "---|" * len(header))
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    out.append("")


def para(t):
    out.append(t); out.append("")


out.append("# Appendix"); out.append("")

# ---------------------------------------------------------------- A
out.append("## Appendix A. Full Dataset and Country Selection"); out.append("")
cand = pd.read_csv(P / "config" / "countries.csv")
para(f"The candidate population is {len(cand)} economies: the UN list of landlocked developing countries plus European landlocked "
     "states with reliable reporting. A series is one country and one product. Series enter the training pool (two groups) or the "
     "evaluation set (first group only) by the coverage rules in Section 3.2.")
import sys
sys.path.insert(0, str(P))
import os
os.chdir(P)
from Utils.config import load_settings  # noqa: E402
from Models import panel as pn  # noqa: E402
st = pn.series_table(load_settings())
names = dict(zip(cand.iso3, cand.name))
rows = []
for iso, g in st.groupby("iso3"):
    tier = {r.product_group: r.quality_tier for r in g.itertuples()}
    ev = {r.product_group: r.evaluation for r in g.itertuples()}
    def cell(pg):
        if pg not in tier:
            return "-"
        return ("Evaluation" if ev[pg] else "Training only")
    rows.append([names.get(iso, iso), iso, cell("gasoline"), cell("middle_incl_blends")])
rows.sort(key=lambda r: (r[2] != "Evaluation" and r[3] != "Evaluation", r[0]))
n_eval_c = st[st.evaluation].iso3.nunique()
table(f"Table A1. Modelled economies and the role of each series ({st.iso3.nunique()} economies, {len(st)} series; "
      f"{int(st.evaluation.sum())} evaluation series from {n_eval_c} economies).",
      ["Economy", "ISO3", "Gasoline", "Middle distillates incl. blends"], rows)
not_used = sorted(set(cand.iso3) - set(st.iso3))
para("Candidate economies without a usable monthly series (no modelled series): "
     + ", ".join(f"{names[i]}" for i in not_used) + ".")
h4 = res["H4"]["flag_75"]
strata = pd.read_csv(T / "h4_exploratory_strata.csv")
allrow = strata[strata.stratum == "all"].iloc[0]
table("Table A2. Counts used in the research design and what each describes.", ["Quantity", "Value", "Refers to"], [
    ["Candidate economies", len(cand), "Population screened for data"],
    ["Modelled series (training pool)", len(st), f"{st.iso3.nunique()} economies x up to two products"],
    ["Evaluation series", int(st.evaluation.sum()), f"Series from {n_eval_c} economies meeting the stricter coverage rule"],
    ["Rolling forecast origins", res["meta"]["origins"], "Monthly, January 2023 to July 2026"],
    ["Evaluation series x origins with a forecast", 940, "22 x 43 = 946 less 6 where too few months were visible"],
    ["Observed forecast cases at h = 3", 867, "Single target month observed; used by H2 and the ablations (Table E3)"],
    ["Shortfall forecast cases", h4["cases"], "All three months of the target window observed; used by H4"],
    ["Positive cases (Q/B < 0.75)", h4["positives"], f"Base rate {h4['base_rate']:.3f}; {int(allrow.episodes)} episodes in {int(allrow.series_with_positive)} series"],
])

# ---------------------------------------------------------------- B
out.append("## Appendix B. Feature Dictionary"); out.append("")
para("All features are computed per forecast origin from data visible at that origin. Mass features are log values measured "
     "relative to the series level (the mean log mass of the last 12 visible months).")
table("Table B1. Features used by the learned models.", ["Group", "Feature", "Definition"], [
    ["Own history", "lag0 ... lag17", "Visible log mass in each of the 18 months up to the origin, minus the level; missing if not visible"],
    ["Own history", "last1, last3", "Last visible value and mean of the last three visible values, minus the level"],
    ["Own history", "seas12, seas24", "Value of the target month 12 and 24 months earlier, minus the level"],
    ["Own history", "since_last, n_vis24", "Months since the last visible value; number of visible months in the last 24"],
    ["Own history", "vol12", "Standard deviation of the last 12 visible log values"],
    ["Temporal", "moy_sin, moy_cos", "Month of the target month on the unit circle"],
    ["Task", "h, is_sum3, is_distillate", "Horizon; three-month-total task flag; product flag"],
    ["Supplier", "hhi_12m", "Herfindahl-Hirschman index of partner shares over a trailing 12 months (at least 6 observed)"],
    ["Supplier", "largest_supplier_share, russia_share", "Share of the largest partner and of Russia in the same window"],
    ["Unit value", "uv_asof", "Brent-deflated log unit value of the last visible month minus its median over the previous 12 visible months"],
    ["Economic", "brent_log, brent_chg3, brent_chg12", "Log Brent price and its 3- and 12-month changes, lagged one month"],
    ["Economic", "fx_chg12, cpi_chg12", "12-month change of the exchange rate and consumer prices, lagged two months"],
    ["Geopolitical", "gpr_global, gpr_rus", "Global and Russia geopolitical risk indices, lagged one month"],
    ["Shock", "shock_supply_active, shock_supply_recent, shock_demand_active",
     "Counts of documented supply-shortfall events active at, or announced in the two months before, the origin, and of active demand shocks; an event counts only from its announcement date"],
])

# ---------------------------------------------------------------- C
out.append("## Appendix C. Model Hyperparameters"); out.append("")
m = load_settings()["modeling"]
lg = m["lightgbm"]; nn = m["neural"]
table("Table C1. Model specifications and settings (fixed before the test block).", ["Model", "Specification"], [
    ["Naive", "Last visible value"],
    ["Seasonal naive", "Value of the same calendar month one year earlier"],
    ["12-month mean", "Mean of the last 12 visible months"],
    ["ETS", "Exponential smoothing, additive seasonality (period 12), no trend"],
    ["SARIMA", "(0,1,1)(0,1,1) with period 12"],
    ["LightGBM (local and global)", f"Quantile objective, one model per quantile; {lg['n_estimators']} trees, learning rate {lg['learning_rate']}, "
     f"{lg['num_leaves']} leaves, minimum {lg['min_child_samples']} samples per leaf, row and column subsampling {lg['subsample']}/{lg['colsample_bytree']}; seed 0"],
    ["MLP and GRU (global)", f"Pinball loss over five quantiles; hidden size {nn['hidden']}, country embedding {nn['embedding']}, dropout {nn['dropout']}, "
     f"{nn['epochs']} epochs, batch {nn['batch_size']}, learning rate {nn['learning_rate']}, weight decay {nn['weight_decay']}; "
     f"average over seeds {', '.join(map(str, m['seeds']))}; the GRU reads the {m['n_lags']} own-history lags as a sequence"],
    ["Common", f"Quantiles {', '.join(str(q) for q in m['quantiles'])}; horizons {', '.join(map(str, m['horizons']))} and the three-month total; "
     f"global models refitted every {m['refit_every']} origins on the expanding window; first training origin December 2016"],
    ["Conformal step", f"Window of the {m['conformal']['window']} previous origins, at least {m['conformal']['min_scores']} scores; calibration origins 2021-2022"],
    ["Shortfall label", f"Q/B < {m['shortfall']['threshold']} (sensitivity {', '.join(map(str, m['shortfall']['sensitivity']))}); baseline over {m['shortfall']['baseline_years']} previous years"],
    ["Recalibration (post hoc)", f"Platt scaling on released past outcomes, window {m['recalibration']['window']} origins, at least {m['recalibration']['min_events']} events"],
    ["Alert budget, H3 set", f"{int(m['alert_budget'] * 100)}% of forecast cases; largest-supplier share of at least {m['high_dependence_share']} before 2023"],
])

# ---------------------------------------------------------------- D
out.append("## Appendix D. Additional Forecasting Results"); out.append("")
ext = pd.read_csv(T / "accuracy_extended.csv")
rows = []
for mdl in ORDER:
    r = [NAMES[mdl]]
    for task in ("m1", "m3", "m6", "sum3"):
        x = ext[(ext.model == mdl) & (ext.task == task)]
        r.append(f"{f3(x.MASE.iloc[0])} / {f3(x.CRPS.iloc[0])}" if len(x) else "n/a")
    rows.append(r)
n = {t: int(ext[ext.task == t].n.iloc[0]) for t in ("m1", "m3", "m6", "sum3")}
table(f"Table D1. MASE / scaled CRPS by model and horizon, cases common to all models (n = {n['m1']}, {n['m3']}, {n['m6']}, {n['sum3']}).",
      ["Model", "h = 1", "h = 3", "h = 6", "Three-month total"], rows)
cov = pd.read_csv(T / "coverage_by_horizon.csv")
rows = []
for mdl in ORDER:
    r = [NAMES[mdl]]
    for task in ("m1", "m3", "m6"):
        x = cov[(cov.model == mdl) & (cov.task == task)]
        r.append(f"{f3(x.cover80.iloc[0])} / {f3(x.cover95.iloc[0])}" if len(x) else "n/a")
    rows.append(r)
table("Table D2. Coverage of the conformal 80% / 95% intervals by horizon (nominal 0.80 / 0.95).", ["Model", "h = 1", "h = 3", "h = 6"], rows)
sh = pd.read_csv(T / "accuracy_by_shock_window.csv")
rows = []
for mdl in ORDER:
    a = sh[(sh.model == mdl) & (~sh.shock)]; b = sh[(sh.model == mdl) & (sh.shock)]
    rows.append([NAMES[mdl], f3(a.MASE.iloc[0]), f3(b.MASE.iloc[0]), f3(a.pinball.iloc[0]), f3(b.pinball.iloc[0])])
table(f"Table D3. Normal and shock windows at h = 3 (normal n = {int(sh[~sh.shock].n.iloc[0])}, shock n = {int(sh[sh.shock].n.iloc[0])}).",
      ["Model", "MASE normal", "MASE shock", "Pinball normal", "Pinball shock"], rows)
kg = pd.read_csv(T / "accuracy_kyrgyzstan.csv")
rows = []
for mdl in ORDER:
    r = [NAMES[mdl]]
    for pg in ("gasoline", "middle_incl_blends"):
        x = kg[(kg.model == mdl) & (kg.task == "m3") & (kg.product_group == pg)]
        r.append(f"{f3(x.MASE.iloc[0])} / {f3(x.cover80.iloc[0])}" if len(x) else "n/a")
    rows.append(r)
ng = kg[(kg.task == "m3") & (kg.product_group == "gasoline")].n.max(); nd = kg[(kg.task == "m3") & (kg.product_group == "middle_incl_blends")].n.max()
table(f"Table D4. Kyrgyzstan at h = 3: MASE / 80% coverage (gasoline n = {ng}, distillates n = {nd}).",
      ["Model", "Gasoline", "Middle distillates incl. blends"], rows)

# ---------------------------------------------------------------- E
out.append("## Appendix E. Sensitivity and Robustness Tests"); out.append("")
labels = {"flag_75": "Q/B < 0.75 (main)", "flag_70": "Q/B < 0.70", "flag_80": "Q/B < 0.80", "supply_side": "Supply-side (with unit-value rise)",
          "shock": "Event calendar (not independent)"}
rows = []
for k, lab in labels.items():
    x = res["H4"][k]
    rows.append([lab, f"{x['positives']} / {x['cases']}", f3(x["base_rate"]), f3(x["pr_auc_model"]), f3(x["pr_auc_hhi"]),
                 f"{x['recall_model']:.2f} / {x['recall_hhi']:.2f}", "< 0.001" if x["p_one_sided"] < 0.001 else f"{x['p_one_sided']:.3f}"])
table("Table E1. H4 under alternative shortfall labels (forecast probability against HHI).",
      ["Label", "Positives / cases", "Base rate", "PR-AUC forecast", "PR-AUC HHI", "Recall forecast / HHI", "p (one-sided)"], rows)
rows = []
for k in ("flag_75", "flag_70", "flag_80"):
    x = res["recalibration"][k]
    for v, lab in (("raw", "raw"), ("rc", "rolling"), ("fix", "fixed")):
        rows.append([labels[k], lab, f3(x[f"mean_p_{v}"]), f3(x["base_rate"]), f"{x[f'brier_{v}']:.4f}", f"{x['brier_climatology']:.4f}",
                     f3(x[f"pr_auc_{v}"]), f"{x[f'recall_{v}']:.2f}"])
table("Table E2. Raw and recalibrated shortfall probabilities (post hoc; Platt scaling).",
      ["Label", "Probability", "Mean p", "Base rate", "Brier", "Base-rate Brier", "PR-AUC", "Recall"], rows)
ab = pd.read_csv(T / "ablation.csv")
abl_names = {"abl_own_history": "Own history only", "abl_no_supplier": "No supplier features", "abl_no_shock": "No shock features",
             "abl_no_external": "No economic and geopolitical features", "abl_no_uv": "No unit-value feature",
             "abl_from_2018": "Training data from 2018 only", "abl_local_training": "Local instead of global training",
             "abl_strict_importers": "Strict importers only (scored on strict-importer series)",
             "abl_train_to_2021": "Training stopped before 2022", "abl_without_kgz": "Kyrgyzstan left out of training (scored on Kyrgyz series)",
             "abl_no_conformal": "No conformal step (raw intervals)"}
rows = [[abl_names.get(r.variant, r.variant), "n/a" if pd.isna(r.cases) else int(r.cases), pct(r.mase_change), pct(r.pinball_change), f3(r.cover80)] for r in ab.itertuples()]
table("Table E3. Ablations of global LightGBM at h = 3: change relative to the full model (positive = worse; single run, untested). Cases are observed h = 3 forecast cases (867 for the full evaluation set).",
      ["Variant", "Cases", "MASE change", "Pinball change", "80% coverage"], rows)
paper = (HERE / "paper.md").read_text(encoding="utf-8").splitlines()
i0 = next(i for i, l in enumerate(paper) if l.startswith("Table") and "Bolivian distillates unit error" in l)
blk = [paper[i0].replace(paper[i0].split(".")[0], "Table E4", 1)]
j = i0 + 1
while j < len(paper) and not paper[j].strip():
    j += 1
while j < len(paper) and paper[j].startswith("|"):
    blk.append(paper[j]); j += 1
out.extend(blk); out.append("")

# ---------------------------------------------------------------- F
out.append("## Appendix F. Detailed Statistical Testing"); out.append("")
para("Each primary test compares per-origin mean losses of two models with the Diebold-Mariano statistic and the Harvey-Leybourne-Newbold "
     "small-sample correction for horizon h = 3; p-values are one-sided in the direction of the hypothesis and adjusted by Holm's method "
     "over the four primary tests. Confidence intervals of relative changes are two-sided 95% moving-block bootstrap percentile intervals "
     "over origins (blocks of six, 2,000 resamples).")
h1, h3 = res["H1"], res["H3"]
h2 = {(x["window"], x["metric"]): x for x in res["H2"]}
hol = res["holm"]
rows = [
    ["H1", "LightGBM global vs LightGBM local (best local), Kyrgyz series, MASE", f"{f3(h1['model'])} vs {f3(h1['reference'])}",
     f"{pct(h1['relative_improvement'])} ({pct(h1['ci95'][0])} to {pct(h1['ci95'][1])})", h1["n"], f"{h1['stat']:.2f}", f"{h1['p_one_sided']:.3f}", f"{hol['H1']:.3f}"],
    ["H2 (overall)", "MLP global vs LightGBM global, MASE", f"{f3(h2[('all', 'MASE')]['model'])} vs {f3(h2[('all', 'MASE')]['reference'])}",
     pct(h2[("all", "MASE")]["relative_improvement"]), h2[("all", "MASE")]["n"], f"{h2[('all', 'MASE')]['stat']:.2f}", f"{h2[('all', 'MASE')]['p_one_sided']:.3f}", "not in Holm set"],
    ["H2 (shock)", "MLP global vs LightGBM global, MASE, shock windows", f"{f3(h2[('shock', 'MASE')]['model'])} vs {f3(h2[('shock', 'MASE')]['reference'])}",
     pct(h2[("shock", "MASE")]["relative_improvement"]), h2[("shock", "MASE")]["n"], f"{h2[('shock', 'MASE')]['stat']:.2f}", f"{h2[('shock', 'MASE')]['p_one_sided']:.3f}", f"{hol['H2_shock']:.3f}"],
    ["H3", "LightGBM global vs own-history LightGBM, high-concentration series, pinball", f"{f3(h3['model'])} vs {f3(h3['reference'])}",
     f"{pct(h3['relative_improvement'])} ({pct(h3['ci95'][0])} to {pct(h3['ci95'][1])})", h3["n"], f"{h3['stat']:.2f}", f"{h3['p_one_sided']:.3f}", f"{hol['H3']:.3f}"],
    ["H4", "Forecast probability vs HHI, PR-AUC difference (block bootstrap)", f"{f3(h4['pr_auc_model'])} vs {f3(h4['pr_auc_hhi'])}",
     f"+{h4['pr_auc_model'] - h4['pr_auc_hhi']:.3f} ({h4['diff_ci95'][0]:.3f} to {h4['diff_ci95'][1]:.3f})", h4["cases"], "-",
     "< 0.001", "< 0.001"],
]
table("Table F1. Primary hypothesis tests (h = 3; n = origins for H1-H3, forecast cases for H4).",
      ["Test", "Comparison", "Values", "Relative change (95% CI)", "n", "HLN statistic", "p one-sided", "p Holm"], rows)
para(f"Supplementary to H1: global LightGBM against seasonal naive on the Kyrgyz series gives a one-sided p of {h1['vs_seasonal_naive_p']:.4f} "
     "(not part of the Holm set).")
bm = pd.read_csv(T / "h4_exploratory_benchmarks.csv")
rows = []
for r in bm.itertuples():
    lab = {"all": "All", "import_dominant": "Import-dominant", "other": "Other"}.get(r.stratum, r.stratum)
    rows.append([lab, NAMES.get(r.benchmark, r.benchmark), int(r.cases), int(r.positives), f3(r.pr_auc_lgbm), f3(r.pr_auc_benchmark),
                 f"{r.pr_auc_diff:+.3f} ({r.diff_ci95_lo:+.3f}, {r.diff_ci95_hi:+.3f})", f"{r.p_one_sided:.3f}" if r.p_one_sided >= 0.001 else "< 0.001"])
table("Table F2. Exploratory H4 comparisons (not Holm-adjusted): LightGBM probability against simple forecasts and screens, by stratum.",
      ["Stratum", "Benchmark", "Cases", "Positives", "PR-AUC LightGBM", "PR-AUC benchmark", "Difference (95% CI)", "p (one-sided)"], rows)

(HERE / "appendix.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("written", HERE / "appendix.md", len(out), "lines")
