"""Exploratory robustness checks for the article revision (`python run.py robustness [--sensitivity <name>]`).

Decision log 2026-12-19, E5 and E6. Reads only stored outputs (forecasts.parquet, features.parquet, the research panel) and fits no
model. Nothing here is a pre-specified test or Holm-adjusted, and no v1.1 file is written: tables and robustness.md go to
Results/phase3/robustness/ (for a sensitivity: Results/phase3/sensitivity/<name>/robustness/).
"""
import json
import logging

import numpy as np
import pandas as pd

from ETL.research import events as ev
from Models import calibrate, corrections, evaluate as evl, features as ft, h4_extra as hx, metrics as mt, panel as pn
from Utils.config import DATA, REPORTS

log = logging.getLogger(__name__)
QC = calibrate.QCOLS
CC = [c + "_c" for c in QC]
TAIL_SERIES = ["AZE:gasoline", "BOL:middle_incl_blends"]  # the two series behind the extreme upper quantiles of the naive rules
N_BOOT = 2000


# ------------------------------------------------------------------ inputs
def load(settings, sensitivity=None):
    """Scored evaluation rows, shortfall probabilities, labels, conformal archive, features and monthly panel from the stored files."""
    spec = pn.sensitivity_spec(settings, sensitivity)
    feats = pn.drop_from_evaluation(ft.load(pn.input_dir(settings, sensitivity)), spec)
    series = pn.drop_from_evaluation(pn.series_table(settings), spec)
    monthly = pn.monthly_panel(settings, series, sensitivity)
    arch = pd.read_parquet(pn.data_dir(sensitivity) / "forecasts.parquet")
    conf = arch[["model", "origin", "series_id", "task", *QC, *CC, "conformal_ok"]]
    probs = arch[arch.task == "sum3"][["model", "origin", "series_id", "task", "p_short_75", "p_short_70", "p_short_80"]]
    labels = evl.realised_labels(monthly, series)
    scored = evl.score(settings, conf, feats, evl.shock_cells(settings, monthly))
    start = pd.Timestamp(str(settings["modeling"]["evaluation_start"]) + "01")
    d = scored[(scored.origin >= start) & scored.target.notna()]
    return {"d": d, "probs": probs, "labels": labels, "conf": conf, "feats": feats, "monthly": monthly, "series": series}


# ------------------------------------------------------------------ H4: resampling schemes and influence
def resample_difference(y, a, b, origin, series, scheme, block=6, n_boot=N_BOOT, seed=0):
    """Bootstrap PR-AUC(a) - PR-AUC(b). scheme: 'origin' (moving blocks of origins), 'series' (whole series) or 'both'."""
    y, a, b = np.asarray(y, bool), np.asarray(a, float), np.asarray(b, float)
    o_groups = [np.flatnonzero(np.asarray(origin) == o) for o in np.unique(origin)]
    names, s_code = np.unique(np.asarray(series), return_inverse=True)
    rng = np.random.default_rng(seed)
    n, block = len(o_groups), min(block, len(o_groups))
    diffs = []
    for _ in range(n_boot):
        if scheme == "series":
            ix = np.arange(len(y))
        else:
            picks = []
            while len(picks) < n:
                st = rng.integers(0, n - block + 1)
                picks.extend(range(st, st + block))
            ix = np.concatenate([o_groups[i] for i in picks[:n]])
        if scheme != "origin":
            times = np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names))
            ix = np.repeat(ix, times[s_code[ix]])
        if len(ix) and y[ix].any():
            diffs.append(mt.pr_auc(y[ix], a[ix]) - mt.pr_auc(y[ix], b[ix]))
    return np.array(diffs)


def h4_resampling(s):
    y, p, h = s.flag_75.astype(bool).to_numpy(), s.p_short_75.to_numpy(), s.hhi_12m.to_numpy()
    point = mt.pr_auc(y, p) - mt.pr_auc(y, h)
    plan = [("origin", b) for b in (1, 3, 6, 12)] + [("series", None), ("both", 6)]
    rows = []
    for scheme, block in plan:
        diffs = resample_difference(y, p, h, s.origin.to_numpy(), s.series_id.to_numpy(), scheme, block or 6)
        lo, hi = np.percentile(diffs, [2.5, 97.5])
        rows.append({"scheme": scheme, "block": block, "pr_auc_diff": point, "ci95_lo": lo, "ci95_hi": hi, "ci90_lo": np.percentile(diffs, 5),
                     "ci90_hi": np.percentile(diffs, 95), "p_one_sided": float(np.mean(diffs <= 0)), "resamples": len(diffs)})
    return pd.DataFrame(rows)


def h4_leave_one_out(s):
    rows = []
    for sid in [None, *sorted(s.series_id.unique())]:
        k = s if sid is None else s[s.series_id != sid]
        y = k.flag_75.astype(bool)
        rows.append({"dropped": sid or "none", "positives_dropped": int(s.flag_75.sum() - y.sum()), "cases": len(k), "base_rate": y.mean(),
                     "pr_auc_model": mt.pr_auc(y, k.p_short_75), "pr_auc_hhi": mt.pr_auc(y, k.hhi_12m)})
    out = pd.DataFrame(rows)
    out["lift_model"] = out.pr_auc_model / out.base_rate
    return out


# ------------------------------------------------------------------ E5: how the probability is read from five quantiles
def probability_construction(x, settings, model="lgbm_global"):
    conf = x["conf"][(x["conf"].model == model) & (x["conf"].task == "sum3")]
    rows = []
    for conformal in (True, False):
        for method in calibrate.CDF_METHODS:
            probs = calibrate.shortfall_probability(conf, x["feats"], thresholds=(0.75, 0.70, 0.80), conformal=conformal, method=method)
            s = evl.h4_frame(x["d"], probs, x["labels"], model)
            y = s.flag_75.astype(bool).to_numpy()
            rows.append({"quantiles": "conformal" if conformal else "raw", "cdf": method, "cases": len(s), "mean_p": s.p_short_75.mean(), "base_rate": y.mean(),
                         "brier": mt.brier(y, s.p_short_75), "brier_base_rate": y.mean() * (1 - y.mean()), "pr_auc": mt.pr_auc(y, s.p_short_75),
                         "pr_auc_hhi": mt.pr_auc(y, s.hhi_12m), "recall_at_budget": mt.recall_at_budget(y, s.p_short_75, settings["modeling"]["alert_budget"])})
    return pd.DataFrame(rows)


def cut_positions(x, model="lgbm_global"):
    """Where the 75% cut falls in the conformal forecast distribution, over the H4 cases."""
    s = evl.h4_frame(x["d"], x["probs"], x["labels"], model)[["origin", "series_id"]]
    f = x["feats"]
    s = s.merge(x["conf"][(x["conf"].model == model) & (x["conf"].task == "sum3")], on=["origin", "series_id"]).merge(
        f[f.task == "sum3"][["origin", "series_id", "level", "baseline_asof", "baseline_final"]], on=["origin", "series_id"])
    cut = (np.log1p(0.75 * s.baseline_asof) - s.level).to_numpy()
    bins = (s[CC].to_numpy() < cut[:, None]).sum(axis=1)
    names = ["below q025 (tail)", "q025-q100", "q100-q500", "q500-q900", "q900-q975", "above q975 (tail)"]
    out = pd.DataFrame({"position": names, "cases": [int((bins == i).sum()) for i in range(6)]})
    out["share"] = out.cases / len(s)
    moved = int(((s.baseline_asof / s.baseline_final - 1).abs() > 0.01).sum())
    return out, {"cases": len(s), "baseline_asof_differs_from_final_by_over_1pct": moved}


# ------------------------------------------------------------------ accuracy, pinball, coverage
def panel_pooling(ev_):
    """Global against local models on the evaluation panel, h = 3 (exploratory companion to H1, which uses the Kyrgyz series only)."""
    rows = []
    for subset, part in (("all", ev_), ("without AZE gasoline and BOL distillates", ev_[~ev_.series_id.isin(TAIL_SERIES)])):
        for ref in ("lgbm_local", "ets", "mean12", "snaive"):
            for col in ("ase", "pinball"):
                c, diff = evl._diff_series(part, "lgbm_global", ref, "m3", col)
                rel, a, b = evl._relative(c, "lgbm_global", ref, col)
                lo, hi = evl._bootstrap_rel(c, "lgbm_global", ref, col)
                rows.append({"subset": subset, "reference": ref, "metric": "MASE" if col == "ase" else "pinball", "cases": len(c) // 2, "global_lgbm": a,
                             "reference_value": b, "relative_improvement": rel, "ci95_lo": lo, "ci95_hi": hi, "p_one_sided": mt.hln_test(diff.to_numpy(), 3)["p_one_sided"]})
    return pd.DataFrame(rows)


def present(d):
    """Main models that this run forecast (a sensitivity may skip some, e.g. aze_mask has no GRU)."""
    have = set(d.model.unique())
    return [m for m in evl.MAIN if m in have]


def pinball_by_level(ev_):
    """Scaled pinball loss per quantile level at h = 3 on the cases every main model has, with the mean over the five levels and the median case."""
    models = present(ev_)
    c = evl.common(ev_[ev_.task == "m3"], models)
    rows = []
    for subset, part in (("all", c), ("without AZE gasoline and BOL distillates", c[~c.series_id.isin(TAIL_SERIES)])):
        for kind, cols in (("conformal", CC), ("raw", QC)):
            for model in models:
                g = part[part.model == model]
                t = np.expm1(g[cols].to_numpy() + g.level.to_numpy()[:, None]).clip(min=0)
                diff = g.actual_t.to_numpy()[:, None] - t
                loss = np.maximum(mt.LEVELS * diff, (mt.LEVELS - 1) * diff) / g.scale.to_numpy()[:, None]
                width = (t[:, 3] - t[:, 1]) / g.scale.to_numpy()
                rows.append({"subset": subset, "quantiles": kind, "model": model, "cases": len(g), **dict(zip([f"loss_{q}" for q in QC], loss.mean(axis=0))),
                             "pinball_mean": loss.mean(), "pinball_median": np.median(loss.mean(axis=1)), "width80_mean": width.mean(), "width80_median": np.median(width),
                             "MASE": g.ase.mean(), "median_scaled_error": g.ase.median()})
    return pd.DataFrame(rows)


def coverage(ev_, by):
    """80% and 95% coverage at h = 3 on every case each model has (no common-case filter)."""
    m3 = ev_[(ev_.task == "m3") & ev_.model.isin(evl.MAIN)]
    return m3.groupby([by, "model"]).agg(cases=("ase", "size"), cover80_raw=("cover80_raw", "mean"), cover80=("cover80", "mean"),
                                         cover95_raw=("cover95_raw", "mean"), cover95=("cover95", "mean")).reset_index()


def case_sets(ev_):
    """MASE on three case sets: every model; without ETS; without ETS and local LightGBM (the two models that skip cases)."""
    rows, models = [], present(ev_)
    for name, skip in (("all nine models" if len(models) == len(evl.MAIN) else f"all {len(models)} models of this run", []), ("without ETS", ["ets"]), ("without ETS and local LightGBM", ["ets", "lgbm_local"])):
        t = evl.accuracy_table(ev_, [m for m in models if m not in skip])
        rows.append(t[["task", "model", "MASE", "pinball", "n"]].assign(case_set=name))
    return pd.concat(rows, ignore_index=True)


TASK_LIST = ["m1", "m3", "m6", "sum3"]
KEY = ["origin", "series_id", "task"]
ALWAYS = ["naive", "snaive", "mean12", "sarima", "lgbm_global", "mlp_global", "gru_global"]  # models that forecast every case


def _ranked(t, by):
    t["rank"] = t.groupby(by).MASE.rank(method="min").astype(int)
    return t


def available_cases(ev_):
    """E8 (decision log 2026-12-20): does the common-case filter favour a model? One row per comparison basis, task and model.

    common: cases every model forecast. own: all cases the model forecast. filled: the gaps of ETS and local LightGBM take the 12-month mean forecast of the same
    case, so every model is scored on every case. The last basis answers what a user would get who falls back to a simple rule when a model has no forecast.
    """
    models = present(ev_)
    d = ev_[ev_.model.isin(models)]
    out = []
    for basis in ("common", "own", "filled"):
        if basis == "common":
            use = pd.concat([evl.common(d[d.task == k], models) for k in TASK_LIST])
        elif basis == "own":
            use = d
        else:
            grid = d[d.model == "lgbm_global"][KEY]
            rule = d[d.model == "mean12"].set_index(KEY)[["ase", "pinball"]]
            parts = []
            for m in models:
                x = grid.merge(d[d.model == m][KEY + ["ase", "pinball"]], how="left", on=KEY)
                gap = x.ase.isna()
                x.loc[gap, ["ase", "pinball"]] = rule.reindex(pd.MultiIndex.from_frame(x.loc[gap, KEY])).to_numpy()
                parts.append(x.assign(model=m))
            use = pd.concat(parts)
        g = use.groupby(["task", "model"]).agg(MASE=("ase", "mean"), pinball=("pinball", "mean"), pinball_median=("pinball", "median"), cases=("ase", "size")).reset_index()
        out.append(_ranked(g.assign(basis=basis), ["task"]))
    return pd.concat(out, ignore_index=True)[["basis", "task", "model", "cases", "MASE", "rank", "pinball", "pinball_median"]]


def pairwise_cases(ev_, ref="lgbm_global"):
    """Each model against global LightGBM on the cases both forecast, with a block-bootstrap interval. Positive = the other model is worse."""
    rows = []
    for task in TASK_LIST:
        for m in present(ev_):
            if m == ref:
                continue
            c, diff = evl._diff_series(ev_, ref, m, task, "ase")
            rel, a, b = evl._relative(c, ref, m, "ase")
            lo, hi = evl._bootstrap_rel(c, ref, m, "ase")
            rows.append({"task": task, "model": m, "cases": len(c) // 2, "MASE_global_lgbm": a, "MASE_model": b, "gain_of_global_lgbm": rel, "ci95_lo": lo, "ci95_hi": hi})
    return pd.DataFrame(rows)


def dropped_cases(ev_):
    """The models that forecast every case, scored on the common cases and on the cases the filter drops."""
    models = present(ev_)
    d = ev_[ev_.model.isin(models)]
    rows = []
    for task in TASK_LIST:
        k = d[d.task == task]
        kept = set(map(tuple, evl.common(k, models)[KEY].drop_duplicates().astype({"origin": str}).to_numpy()))
        flag = [tuple(v) in kept for v in k[KEY].astype({"origin": str}).to_numpy()]
        for m in [x for x in ALWAYS if x in models]:
            x = k.assign(kept=flag)[k.model == m]
            rows.append({"task": task, "model": m, "common_cases": int(x.kept.sum()), "dropped_cases": int((~x.kept).sum()), "MASE_common": x[x.kept].ase.mean(), "MASE_dropped": x[~x.kept].ase.mean()})
    return pd.DataFrame(rows)


def missing_by_series(ev_):
    """Where the dropped cases come from: h = 3 cases without an ETS or a local LightGBM forecast, by series."""
    k = ev_[ev_.task == "m3"]
    n = k[k.model == "lgbm_global"].groupby("series_id").size().rename("cases")
    out = n.to_frame()
    for m in ("ets", "lgbm_local"):
        out[f"missing_{m}"] = (n - k[k.model == m].groupby("series_id").size().reindex(n.index).fillna(0)).astype(int)
    have = k[k.model.isin(["ets", "lgbm_local"])].groupby(["series_id", "origin"]).model.nunique()
    out["missing_either"] = (n - (have == 2).groupby("series_id").sum().reindex(n.index).fillna(0)).astype(int)
    return out.reset_index()


def kyrgyz_accuracy(d):
    """Kyrgyz scores on all cases of the eight models without gaps in their forecasts; ETS is scored separately on its own cases."""
    k = d[d.iso3 == "KGZ"]
    main = evl.accuracy_table(k, [m for m in present(d) if m != "ets"], by=("product_group", "task"))
    ets = evl.accuracy_table(k, ["ets"], by=("product_group", "task"))
    return pd.concat([main, ets], ignore_index=True)


# ------------------------------------------------------------------ labels against documented events
def event_check(n_sim=20000, seed=0):
    """Do shortfall labels fire in documented supply-event windows more often than in other windows of the same length in the same series?

    Reference A treats the pairs as independent (Poisson-binomial). Reference B draws one window start per event and uses it for every series that
    event touches, so the dependence between series hit by one event is kept. Neither is a formal test: events are not placed at random.
    """
    monthly = pd.read_parquet(DATA / "research" / "petroleum_imports_monthly.parquet")
    elig = pd.read_csv(REPORTS / "series_eligibility.csv")
    _, by_event, _, _ = ev.run(monthly, elig, write=False)
    t = by_event[(by_event.role == "supply_shortfall") & (by_event.outcome != "no_data")].reset_index(drop=True)
    fired_at = []  # per pair: 1/0 for each possible start month, NaN where the window has no evaluable month
    for r in t.itertuples():
        lab = ev.label_series(monthly, r.iso3, r.product_group)
        length = len(pd.date_range(r.window_start + "-01", r.window_end + "-01", freq="MS"))
        flag, ok = lab.flag.to_numpy(bool), lab.ratio.notna().to_numpy()
        hit = pd.Series([flag[i:i + length].any() if ok[i:i + length].any() else np.nan for i in range(len(flag) - length + 1)],
                        index=lab.index[:len(flag) - length + 1], dtype=float)
        fired_at.append(hit)
    t["window_months"] = [len(pd.date_range(a + "-01", b + "-01", freq="MS")) for a, b in zip(t.window_start, t.window_end)]
    t["chance"] = [h.mean() for h in fired_at]
    fired = int((t.outcome == "label_fired").sum())
    dist = np.array([1.0])
    for p in t.chance:
        dist = np.convolve(dist, [1 - p, p])
    rng = np.random.default_rng(seed)
    total = np.zeros(n_sim)
    for _, ix in t.groupby("event_id").groups.items():
        grid = pd.concat([fired_at[i] for i in ix], axis=1).dropna()
        total += grid.to_numpy()[rng.integers(0, len(grid), n_sim)].sum(axis=1)
    summary = {"pairs": len(t), "fired": fired, "expected_independent": float(t.chance.sum()), "p_at_least_independent": float(dist[fired:].sum()),
               "expected_shared_window": float(total.mean()), "p_at_least_shared_window": float((total >= fired).mean()), "events": int(t.event_id.nunique())}
    return t[["event_id", "iso3", "product_group", "window_start", "window_end", "window_months", "evaluable_months", "flagged_months", "outcome", "chance"]], summary


# ------------------------------------------------------------------ all sensitivities side by side
def comparison():
    """One row per finished run (v1.1 and every sensitivity) from its own results.json and accuracy.csv."""
    rows = []
    folder = pn.REPORTS / "phase3"
    for name, path in [("v1.1 (primary)", folder), *sorted((p.name, p) for p in (folder / "sensitivity").iterdir() if (p / "results.json").exists())]:
        r = json.loads((path / "results.json").read_text(encoding="utf-8"))
        acc = pd.read_csv(path / "tables" / "accuracy.csv")
        m3 = acc[acc.task == "m3"].set_index("model")
        h4, shock = r["H4"]["flag_75"], next(h for h in r["H2"] if h["window"] == "shock" and h["metric"] == "MASE")
        rows.append({"run": name, "h1": r["H1"]["relative_improvement"], "h1_holm": r["holm"]["H1"], "h2_shock": shock["relative_improvement"], "h2_holm": r["holm"]["H2_shock"],
                     "h3": r["H3"]["relative_improvement"], "h3_lo": r["H3"]["ci95"][0], "h3_hi": r["H3"]["ci95"][1], "h3_holm": r["holm"]["H3"], "h4_cases": h4["cases"],
                     "h4_positives": h4["positives"], "base_rate": h4["base_rate"], "pr_auc_model": h4["pr_auc_model"], "pr_auc_hhi": h4["pr_auc_hhi"],
                     "h4_lo": h4["diff_ci95"][0], "h4_hi": h4["diff_ci95"][1], "h4_holm": r["holm"]["H4"], "lift_model": h4["pr_auc_model"] / h4["base_rate"], "m3_cases": int(m3.n.iloc[0]),
                     **{f"mase_{m}": m3.MASE.get(m, np.nan) for m in evl.MAIN}, **{f"pinball_{m}": m3.pinball.get(m, np.nan) for m in evl.MAIN}})
    return pd.DataFrame(rows)


def _md(t, digits=3):
    t = t.copy()
    for c in t.select_dtypes("float"):
        t[c] = t[c].map(lambda v: "" if pd.isna(v) else f"{v:.{digits}f}")
    return "\n".join(["| " + " | ".join(t.columns) + " |", "|" + "---|" * len(t.columns), *["| " + " | ".join(map(str, r)) + " |" for r in t.fillna("").to_numpy()]])


def run(settings, sensitivity=None):
    out = pn.report_dir(sensitivity) / "robustness"
    out.mkdir(parents=True, exist_ok=True)
    x = load(settings, sensitivity)
    d, ev_ = x["d"], x["d"][x["d"].evaluation]
    s = evl.h4_frame(d, x["probs"], x["labels"])
    cuts, cut_note = cut_positions(x)
    tables = {"h4_resampling": h4_resampling(s), "h4_leave_one_series_out": h4_leave_one_out(s), "probability_construction": probability_construction(x, settings),
              "probability_cut_positions": cuts, "panel_pooling": panel_pooling(ev_), "pinball_by_level": pinball_by_level(ev_), "coverage_by_series": coverage(ev_, "series_id"),
              "coverage_by_product": coverage(ev_, "product_group"), "case_sets": case_sets(ev_), "available_cases": available_cases(ev_), "pairwise_cases": pairwise_cases(ev_),
              "dropped_cases": dropped_cases(ev_), "missing_by_series": missing_by_series(ev_), "kyrgyz_accuracy": kyrgyz_accuracy(d)}
    notes = {"probability_cut_positions": cut_note}
    if sensitivity is None:  # these do not depend on the variant
        tables["event_label_check"], notes["event_label_check"] = event_check()
        tables["sensitivity_comparison"] = comparison()
        tables["quantity_fields"] = corrections.evidence(pn.sensitivity_spec(settings, "bol_corrected"))
    lines = [f"# Exploratory robustness checks{f': {sensitivity}' if sensitivity else ''}", "",
             f"Generated by `python run.py robustness{f' --sensitivity {sensitivity}' if sensitivity else ''}` from stored forecasts (decision log 2026-12-19, E5 and E6; 2026-12-20, E8). "
             "Designed after the v1.1 results were known; not Holm-adjusted.", ""]
    for name, t in tables.items():
        t.to_csv(out / f"{name}.csv", index=False)
        lines += [f"## {name}", ""] + ([", ".join(f"{k}: {v:.3f}" if isinstance(v, float) else f"{k}: {v}" for k, v in notes[name].items()), ""] if name in notes else []) + [_md(t), ""]
    (out / "notes.json").write_text(json.dumps(notes, indent=1, default=float), encoding="utf-8")
    (out / "robustness.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    log.info("robustness tables written to %s", out)
    return tables
