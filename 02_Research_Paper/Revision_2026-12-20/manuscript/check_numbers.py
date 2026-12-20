"""Check the numbers in the prose of the revised paper against the stored result files.

usage: "C:/Program Files/Python311/python.exe" check_numbers.py      (exit code 1 if a phrase is missing or a value differs)
Each entry is a phrase that must occur literally in the paper, built from values recomputed here. Table cells need no check: they are read from the same files.
"""
import sys

import pandas as pd

import content_main as CM
import content_supp as CS
from results import MODELS, P3, R, ROB, ROOT, SENS, T, csv, f3, pct, sg

text = CM.ABSTRACT + " " + " ".join(x for b in CM.BLOCKS if b[0] in ("p", "list") for x in ([b[1]] if b[0] == "p" else b[1]))
P = []
add = lambda *phrases: P.extend(phrases)  # noqa: E731
rng = lambda a, b, d=3: f"{sg(a, d)} to {sg(b, d)}"  # noqa: E731

acc = csv(T / "accuracy.csv").set_index(["task", "model"])
m3 = acc.loc["m3"].MASE
add(f"{f3(m3.lgbm_global)}, {f3(m3.lgbm_local)}, {f3(m3.ets)} and {f3(m3.mean12)} for global LightGBM", f"these are {int(acc.loc['m3'].n.iloc[0])} of 867 cases")
seeds = csv(SENS / "lgbm_seeds" / "seed_variability.csv").iloc[:5]
add(f"between {f3(seeds.mase_m3_global.min())} and {f3(seeds.mase_m3_global.max())}", f"H1 {pct(seeds.h1.max())} to {pct(seeds.h1.min())}", f"H2 in shock windows {pct(seeds.h2_shock.max())} to {pct(seeds.h2_shock.min())}",
    f"H3 {pct(seeds.h3.min())} to {pct(seeds.h3.max())}", f"H4 PR-AUC {f3(seeds.pr_auc_model.min())} to {f3(seeds.pr_auc_model.max())}")
assert all(acc.loc[k].MASE[m] > acc.loc[k].MASE["mean12"] for k in ("m1", "m3", "m6", "sum3") for m in ("mlp_global", "gru_global")) and acc.loc["m6"].MASE.idxmin() == "ets"
k = csv(ROB / "kyrgyz_accuracy.csv").set_index(["task", "product_group", "model"]).loc["m3"]
g, d = k.loc["gasoline"], k.loc["middle_incl_blends"]
assert g.drop("ets").MASE.idxmin() == d.drop("ets").MASE.idxmin() == "lgbm_local" and set(g.drop("ets").n) == set(d.drop("ets").n) == {39}
add(f"({f3(g.MASE.lgbm_local)} and {f3(d.MASE.lgbm_local)})", f"worse for gasoline ({f3(g.MASE.lgbm_global)})", f"diesel/fuel oil ({f3(d.MASE.lgbm_global)})", f"ETS has only {int(g.n.ets)} and {int(d.n.ets)}")
c = csv(T / "coverage_by_horizon.csv").set_index(["task", "model"]).loc["m3"]
learn = ["lgbm_local", "lgbm_global", "mlp_global", "gru_global"]
add(f"only {c.cover80_raw[learn].min():.2f} to {c.cover80_raw[learn].max():.2f} of outcomes", f"{f3(c.cover80.min())}–{f3(c.cover80.max())} at the 80% level", f"{f3(c.cover95.min())}–{f3(c.cover95.max())} at the 95% level",
    f"{f3(c.cover80_raw.ets)} before, {f3(c.cover80.ets)} after")
s = csv(ROB / "coverage_by_series.csv").set_index(["model", "series_id"]).loc["lgbm_global"].cover80
assert s.idxmin() == "SRB:middle_incl_blends"
add(f"from {s.min():.2f} (Serbian diesel/fuel oil) to {s.max():.2f}", f"with {s['KGZ:gasoline']:.2f} for Kyrgyz gasoline and {s['KGZ:middle_incl_blends']:.2f} for Kyrgyz")
pin = csv(ROB / "pinball_by_level.csv").set_index(["subset", "quantiles", "model"])
allc, two = pin.loc[("all", "conformal")], pin.loc[(CS.TWO, "conformal")]
share = 1 - two.pinball_mean.snaive * two.cases.snaive / (allc.pinball_mean.snaive * allc.cases.snaive)
add(f"scores {f3(allc.pinball_mean.snaive)}", f"produce {share:.0%} of the total", f"same score is {f3(two.pinball_mean.snaive)}", f"pinball loss ({f3(allc.pinball_mean.lgbm_global)})")
sh = csv(T / "accuracy_by_shock_window.csv").pivot(index="model", columns="shock", values="MASE")
add(f"MASE {sh.loc['lgbm_global', True] - sh.loc['lgbm_global', False]:+.2f} against {sh.loc['ets', True] - sh.loc['ets', False]:+.2f}")
pool = {n: csv(f).set_index(["subset", "reference", "metric"]) for n, f in (("v", ROB / "panel_pooling.csv"), ("e", SENS / "data_corrected" / "robustness" / "panel_pooling.csv"))}
q = lambda v: f"{v * 100:.1f}%".replace("-", "−")  # noqa: E731
a, b, e = pool["v"].loc[("all", "ets", "pinball")], pool["v"].loc[(CS.TWO, "ets", "pinball")], pool["e"].loc[("all", "ets", "pinball")]
add(f"from {q(a.relative_improvement)} to {q(b.relative_improvement)} (95% interval {q(b.ci95_lo)} to {q(b.ci95_hi)})", f"corrected data it is {q(e.relative_improvement)} ({q(e.ci95_lo)} to {q(e.ci95_hi)})")
a, b = pool["v"].loc[("all", "lgbm_local", "pinball")], pool["e"].loc[("all", "lgbm_local", "pinball")]
add(f"stable: {q(a.relative_improvement)} ({q(a.ci95_lo)} to {q(a.ci95_hi)}), and {q(b.relative_improvement)} ({q(b.ci95_lo)} to {q(b.ci95_hi)})")
a = pool["v"].loc[("all", "lgbm_local", "MASE")]
add(f"changed MASE by {pct(a.relative_improvement)} ({pct(a.ci95_lo)} to {pct(a.ci95_hi)}")
h4 = R["H4"]["flag_75"]
add(f"was {abs(R['H1']['relative_improvement']) * 100:.1f}% worse", f"on {R['H1']['n']} origins", f"Of {h4['cases']} cases, {h4['positives']} ({h4['base_rate']:.1%}) were signals", f"{f3(h4['pr_auc_model'])} against {f3(h4['pr_auc_hhi'])}", f"base rate of {f3(h4['base_rate'])}",
    f"{f3(h4['pr_auc_top_share'])} for the largest-supplier share", f"contain {h4['recall_model']:.0%} of the", f"against {h4['recall_hhi']:.0%} for the HHI", f"H3 estimate of {pct(R['H3']['relative_improvement'])}")
be = csv(T / "h4_exploratory_benchmarks.csv").set_index(["stratum", "benchmark"])
al = be.loc["all"]
simple = al.loc[["naive", "snaive", "mean12", "sarima"]]
assert (simple.diff_ci95_lo < 0).all() and (simple.diff_ci95_hi > 0).all()
add(f"by {f3(simple.pr_auc_diff.min())} to {f3(simple.pr_auc_diff.max())} in PR-AUC", f"the {al.cases.ets} cases", f"({f3(al.pr_auc_benchmark.ets)} against {f3(al.pr_auc_lgbm.ets)}")
hhi = [x for x in be.loc["all"].index if x.startswith("hhi")][0]
for st, word in (("import_dominant", "for import-dominant"), ("other", "for the others")):
    r = be.loc[(st, hhi)]
    add(f"{sg(r.pr_auc_diff)} ({rng(r.diff_ci95_lo, r.diff_ci95_hi)}) {word}")
rs = csv(ROB / "h4_resampling.csv").set_index("scheme")
add(f"{rng(rs.ci95_lo['series'], rs.ci95_hi['series'])}, and {rng(rs.ci95_lo['both'], rs.ci95_hi['both'])}")
lo = csv(ROB / "h4_leave_one_series_out.csv").set_index("dropped").drop("none")
assert (lo.pr_auc_model > lo.pr_auc_hhi).all()
add(f"between {f3(lo.pr_auc_model.min())} and {f3(lo.pr_auc_model.max())}, always above", f"and {lo.positives_dropped['AZE:gasoline']} belong to Azerbaijani gasoline", f"in {(lo.positives_dropped > 0).sum()} series")
pc = csv(ROB / "probability_construction.csv").set_index(["quantiles", "cdf"])
cf = pc.loc["conformal"]
raw = pc.loc[("raw", "linear_normal")]
add(f"(mean {f3(cf.mean_p.linear_normal)})", f"({cf.brier.linear_normal:.4f} against {raw.brier_base_rate:.4f})", f"the mean is {f3(raw.mean_p)} and the Brier score {raw.brier:.4f}", f"({f3(cf.pr_auc.min())}–{f3(cf.pr_auc.max())}")
assert pc.brier.min() > raw.brier_base_rate
add(f"(one-sided *p* = {f3(R['H4']['supply_side']['p_one_sided'])}")
ev = csv(ROB / "event_label_check.csv")
import json  # noqa: E402
nt = json.loads((ROB / "notes.json").read_text(encoding="utf-8"))["event_label_check"]
kg = ev[ev.iso3 == "KGZ"]
add(f"fired in {nt['fired']} of {nt['pairs']} documented supply events", f"by chance ({nt['expected_independent']:.1f})", f"of them ({nt['fired'] / nt['pairs']:.0%})", f"with probability {nt['p_at_least_independent']:.2f}", f"expected number is {nt['expected_shared_window']:.1f}",
    f"against {kg.chance.sum():.1f} expected")
assert len(kg) == 6 and (kg.outcome == "label_fired").sum() == 1
ep = csv(ROOT / "Results" / "phase2" / "tables" / "label_episodes_vs_events.csv")
print("episode table columns:", list(ep.columns), len(ep))
unexplained = int((ep.explained_by.fillna('none') == 'none').sum())
add(f"{unexplained} of {len(ep)} signal episodes")
sc = csv(ROB / "sensitivity_comparison.csv").set_index("run")
dz = json.loads((SENS / "aze_drop_eval" / "results.json").read_text(encoding="utf-8"))
runs = ["aze_drop_eval", "problem_drop_eval", "bol_excl_2019_21", "uv_symmetric", "bol_corrected", "data_corrected"]
allruns = [x for x in sc.index if not x.startswith("v1")]
assert (sc.loc[allruns, ["h1_holm", "h2_holm", "h3_holm"]] > 0.05).all().all() and list(sc.loc[allruns].index[sc.loc[allruns, "h4_holm"] >= 0.05]) == ["problem_drop_eval"]
js = {n: json.loads((SENS / n / "results.json").read_text(encoding="utf-8")) for n in runs}
D, X = js["data_corrected"], js["problem_drop_eval"]
h = X["H4"]["flag_75"]
add(f"(PR-AUC {f3(sc.pr_auc_model['data_corrected'])} against {f3(sc.pr_auc_hhi['data_corrected'])}, Holm *p* < 0.001)", f"excluded: {h['positives']} signals remain", f"({f3(h['pr_auc_model'])} against {f3(h['pr_auc_hhi'])})", f"{rng(*h['diff_ci95'])} and the Holm *p*-value {f3(X['holm']['H4'])}",
    f"alone gives a Holm *p* of {f3(sc.h4_holm['aze_drop_eval'])}", f"between {pct(min(sc.h3['data_corrected'], sc.h3['bol_corrected']))} and {pct(max(sc.h3['data_corrected'], sc.h3['bol_corrected']))} when")
assert D["holm"]["H4"] < 0.001
se = csv(SENS / "data_corrected" / "robustness" / "h4_resampling.csv").set_index("scheme").loc["series"]
add(f"({rng(se.ci95_lo, se.ci95_hi)})")
pr = CM._pr
g_ = [pr[k].pinball_mean["lgbm_global"] for k, _ in CM.APPROACH]
add(f"from {f3(pr['v1.1 (primary)'].pinball_mean.snaive)} to {f3(pr['problem_drop_eval'].pinball_mean.snaive)} and {f3(pr['data_corrected'].pinball_mean.snaive)}", f"({f3(min(g_))} to {f3(max(g_))})", f"({f3(pr['uv_symmetric'].pinball_mean.ets)} against {f3(pr['uv_symmetric'].pinball_mean.lgbm_global)})",
    f"({f3(pr['data_corrected'].MASE.lgbm_global)} against {f3(pr['data_corrected'].MASE.ets)} for ETS)")
assert [CM._lo[k] for k, _ in CM.APPROACH] == ["lgbm_global", "lgbm_global", "ets", "lgbm_global"] and all(pr[k].pinball_median.idxmin() == "ets" for k, _ in CM.APPROACH)
assert pr["data_corrected"].MASE.idxmin() == "lgbm_global" and all(pr[k].MASE.idxmin() == "ets" for k in ("problem_drop_eval", "uv_symmetric")) and sc.loc["bol_excl_2019_21", [c for c in sc.columns if c.startswith("mase_")]].astype(float).idxmin() == "mase_ets"
sh_ = {x["metric"]: x for x in D["H2"] if x["window"] == "shock"}
add(f"the MLP is {sh_['MASE']['relative_improvement'] * 100:.1f}% better", f"no support (one-sided *p* = {sh_['MASE']['p_one_sided']:.2f})", f"the MLP is {-sh_['pinball']['relative_improvement'] * 100:.1f}% worse in pinball loss", f"about {pool['e'].loc[('all', 'ets', 'pinball')].relative_improvement * 100:.0f}%, not {pool['v'].loc[('all', 'ets', 'pinball')].relative_improvement * 100:.0f}%")
add(f"from 64 to {int(sc.h4_positives['bol_excl_2019_21'])} and the PR-AUC to {f3(sc.pr_auc_model['bol_excl_2019_21'])}", f"there are {int(sc.h4_positives['data_corrected'])} signals and the PR-AUC is {f3(sc.pr_auc_model['data_corrected'])} to {f3(sc.pr_auc_model['bol_corrected'])}")
assert sc.h4_positives["bol_corrected"] == sc.h4_positives["data_corrected"]
qf = csv(ROB / "quantity_fields.csv"); u = {"altQty": qf.uv_altqty_as_kg, "grossWgt": qf.uv_gross_weight}
ratio = pd.concat([(u[f][qf.field_used == f] / qf.uv_peers_reported[qf.field_used == f]) for f in u]); pub = qf[(qf["product_group"] == "middle_incl_blends") & (qf.year >= 2022)]; pub = pub.uv_quantity_used_in_v1 / pub.uv_peers_reported; old = qf[qf.year <= 2017]; old = old.uv_quantity_used_in_v1 / old.uv_peers_reported
add(f"is {ratio.min():.1f} to {ratio.max():.1f} times that of other importers", f"it was {pub.min():.1f} to {pub.max():.1f}")
assert 1.15 < old.min() and old.max() < 1.45
ab = csv(T / "ablation.csv")
add(f"change MASE by {pct(ab.mase_change.min())} to {pct(ab.mase_change.max())}")
vin = csv(T / "vintage_comparison_summary.csv").iloc[0]
add(f"revised {vin.share_mass_changed:.2%} of the months")
fc = pd.read_parquet(ROOT / "Datasets" / "modeling" / "forecasts.parquet", columns=["origin", "task", "model", "series_id", "p_short_75", "p_short_75_rc"])
w = fc[(fc.origin == "2026-10-01") & (fc.task == "sum3") & (fc.model == "lgbm_global")].sort_values("p_short_75", ascending=False).reset_index(drop=True)
r = w[w.series_id == "KGZ:gasoline"].iloc[0]
assert r.name == 1
add(f"ranks second of the {len(w)} modelled series", f"probability of {r.p_short_75:.2f} before and {r.p_short_75_rc:.2f} after recalibration")
dep = csv(ROOT / "Results" / "phase2" / "tables" / "kyrgyz_import_dependency.csv").set_index(["fuel", "year"])
ga = dep.loc["gasoline"]
ps = ga.production / (ga.production + ga.imports)
add(f"net imports covered {ga.net_import_dependency[2024]:.2f} of gasoline use and {dep.loc[('diesel', 2024)].net_import_dependency:.2f} of diesel", f"supplied {ps.loc[2020:2023].min() * 100:.0f}–{ps.loc[2020:2023].max():.0%} of gasoline",
    f"but {ps[2024]:.0%} in 2024", f"equalled {ga.stock_cover_months[2022]:.1f} months of use in 2022")
mon = CS._m[(CS._m.iso3 == "KGZ") & (CS._m.period >= 201801)]
rs_ = mon.groupby("product_group").russia_share.median()
y25 = mon[mon.period // 100 == 2025].groupby("product_group").russia_share.median()
add(f"median of {rs_.gasoline:.0%} of monthly Kyrgyz gasoline imports and {rs_.middle_incl_blends:.0%}", f"fell to {y25.middle_incl_blends:.0%} in 2025")
yr = mon[mon.product_group == "middle_incl_blends"].groupby(mon.period // 100).import_mass_t.sum() / 1000
add(f"from {yr[2023]:.1f} kt a year in 2023 to {yr[2024]:.1f} kt in 2024 and {yr[2025]:,.1f} kt in 2025")
rec = csv(ROOT / "Results" / "phase2" / "tables" / "kyrgyz_reconciliation.csv").set_index("year")
add(f"about {(rec.fuel_oil_teb_kt[2024] - rec.fuel_oil_teb_kt[2023]) / (yr[2024] - yr[2023]):.0%} of the rise")
full = rec[(rec.index >= 2018) & (rec.mid_months_observed == 12)].mid_to_diesel_plus_fuel_oil.dropna()
fg = rec[(rec.index >= 2018) & (rec.gas_months_observed == 12)].gas_mass_ratio.dropna()
add(f"is {full.min():.2f}–{full.max():.2f} in complete years, a mean absolute difference of about {(full - 1).abs().mean():.0%}", f"within {(fg - 1).abs().mean():.1%} on average")
lag = CS._lag["50%"]
add(f"publication lag since 2021 is {lag.median():.1f} days", f"a median lag of {lag.xs('KGZ', level='iso3').iloc[0]:.1f} days")

# ------------------------------------------------------------------ additions of 2026-12-20: events, case filter, exporter records
roles = CS._roles
add(f"*supply shortfall* ({roles['supply_shortfall']} events)", "A *demand shock* (one event", "An *import surge* (two)", "are *context* (ten)", f"all {len(CS.SOURCE_ROWS)} source links")
assert (roles["demand_shock"], roles["import_surge"], roles["context"]) == (1, 2, 10) and (CS._ev.announced_date == "").sum() == 9
av = csv(ROB / "available_cases.csv").set_index(["basis", "task", "model"])
for k in ("m1", "m3", "m6", "sum3"):
    assert len({av.loc[(b, k)].MASE.idxmin() for b in ("common", "own", "filled")}) == 1
ranks = {b: av.loc[(b, "m3")]["rank"] for b in ("common", "own", "filled")}
assert {m for m in MODELS if len({ranks[b][m] for b in ranks}) > 1} == {"ets", "lgbm_local"}
dr = csv(ROB / "dropped_cases.csv").set_index(["task", "model"])
add(f"({f3(dr.MASE_dropped['m3', 'lgbm_global'])} against {f3(dr.MASE_common['m3', 'lgbm_global'])})")
assert all((dr.loc[k].MASE_dropped > dr.loc[k].MASE_common)[["naive", "snaive", "mlp_global", "gru_global"]].all() and dr.loc[k].MASE_dropped.sarima < dr.loc[k].MASE_common.sarima for k in ("m1", "m3", "m6", "sum3"))
mi = csv(ROB / "missing_by_series.csv").set_index("series_id")
add(f"it misses {mi.missing_ets.sum()} cases, {mi.missing_ets['KGZ:middle_incl_blends']} of them for Kyrgyz", f"it misses {mi.missing_lgbm_local.sum()} cases, all for Andorra")
assert mi.missing_lgbm_local[mi.missing_lgbm_local > 0].index.str.startswith("AND").all()
an = csv(P3 / "mirror_kgz" / "annual_ratio.csv")
ru = an[(an.exporter == "RUS") & (an.year <= 2021)].groupby("product").ratio.agg(["min", "max"]).round(2)
add(f"was {ru.loc['gasoline', 'min']:.2f}–{ru.loc['gasoline', 'max']:.2f} for gasoline and {ru.loc['diesel_fuel_oil', 'min']:.2f}–{ru.loc['diesel_fuel_oil', 'max']:.2f} for diesel/fuel oil")
cv = csv(P3 / "mirror_kgz" / "coverage.csv"); cv = cv[cv.year >= 2022].groupby("product").share.agg(["min", "max"])
add(f"only {cv.loc['gasoline', 'min'] * 100:.0f}–{cv.loc['gasoline', 'max']:.0%} of the recorded gasoline and {cv.loc['diesel_fuel_oil', 'min'] * 100:.0f}–{cv.loc['diesel_fuel_oil', 'max']:.0%} of the diesel/fuel oil")
cr = csv(P3 / "mirror_kgz" / "crisis_2026.csv").set_index(["product", "window_end"]); g = cr.loc["gasoline"]; d = cr.loc["diesel_fuel_oil"]; W = ["2026-06", "2026-07", "2026-08", "2026-09"]
assert g.signal[W].astype(str).eq("True").all() and d.signal[W].astype(str).eq("False").all()
add(f"from {g.import_kt['2026-05']:.1f} kt in May to {g.import_kt['2026-07']:.1f} kt in July", f"({g.ratio[W].min():.2f} to {g.ratio[W].max():.2f} of the baseline)", f"baseline ({d.ratio[W].min():.2f} to {d.ratio[W].max():.2f})",
    f"gasoline windows was {g.p_forecast[W[0]]:.2f}, {g.p_forecast[W[1]]:.2f}, {g.p_forecast[W[2]]:.2f} and {g.p_forecast[W[3]]:.2f}")
mp = csv(P3 / "mirror_kgz" / "monthly_pairs.csv"); ka = mp[(mp.exporter == "KAZ") & (mp["product"] == "diesel_fuel_oil") & (mp.period == 202608)].iloc[0]
add(f"({ka.t_export / 1000:.1f} kt against {ka.t_import / 1000:.1f} kt recorded)")

plain = text.replace("\n", " ")
missing = [p for p in P if p not in plain]
print(f"{len(P) - len(missing)} of {len(P)} phrases confirmed")
for p in missing:
    print("NOT FOUND:", p)
words = len(CM.ABSTRACT.split())
print("abstract words:", words, "| models:", len(MODELS))
sys.exit(1 if missing else 0)
