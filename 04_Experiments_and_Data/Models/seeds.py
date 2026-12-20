"""LightGBM seed variability (`python run.py lgbm_seeds`; decision log 2026-12-19, E3; exploratory).

v1.x fits LightGBM with seed 0 only. Here the global, local and own-history models are refitted with seeds 1-4 and H1-H4 are evaluated for
each seed with the same seed on both sides of H1 and H3. `mean_0_4` averages the five seeds' quantiles, as the networks do. The v1.1 archive is read,
never written; new forecasts go to Datasets/modeling/sensitivity/lgbm_seeds/.
"""
import logging

import numpy as np
import pandas as pd

from Models import backtest as bt, calibrate, evaluate as evl, features as ft, h4_extra as hx, metrics as mt, panel as pn

log = logging.getLogger(__name__)
MODELS = ["lgbm_global", "lgbm_local", "abl_own_history"]
SEEDS = [0, 1, 2, 3, 4]
KEY = ["model", "origin", "series_id", "task"]
QC = calibrate.QCOLS


def average(frames):
    """Mean of each quantile over the seeds; every seed must have produced exactly the same cases."""
    a = pd.concat(frames, ignore_index=True)
    n = a.groupby(KEY).size()
    if (n != len(frames)).any():
        raise ValueError(f"{int((n != len(frames)).sum())} cases are not covered by every seed")
    return a.groupby(KEY, as_index=False)[QC].mean()


def refit(settings, live_origin, seed, path):
    if path.exists():
        return pd.read_parquet(path)
    feats, series = ft.load(), pn.series_table(settings)
    origins = bt.origins(settings, live_origin)
    feats = feats[feats.origin <= origins[-1]]
    specs = bt.variants(settings, seed)
    out = pd.concat([bt.run_learned(settings, feats, series, m, specs[m], origins) for m in MODELS], ignore_index=True)
    out.to_parquet(path, index=False)
    return out


def evaluate(settings, raw, shared):
    """H1-H4 and h = 3 panel accuracy for one archive, with the v1.1 functions."""
    m, feats, labels, cells = settings["modeling"], shared["feats"], shared["labels"], shared["cells"]
    conf = calibrate.conformalise(raw, feats, m["conformal"]["window"], m["conformal"]["min_scores"])
    probs = calibrate.shortfall_probability(conf[conf.model == "lgbm_global"], feats)
    scored = evl.score(settings, conf, feats, cells)
    d = scored[(scored.origin >= pd.Timestamp(str(m["evaluation_start"]) + "01")) & scored.target.notna()]
    h1 = evl.h1(d, m)
    h2 = {(r["window"], r["metric"]): r for r in evl.h2(d, "mlp_global")}
    h3 = evl.h3(d, evl.high_dependence(scored, settings))
    s = evl.h4_frame(d, probs, labels)
    y, p, hhi = s.flag_75.astype(bool).to_numpy(), s.p_short_75.to_numpy(), s.hhi_12m.to_numpy()
    ci, p4, _ = hx.paired_bootstrap(y, p, hhi, hx._origin_index(s))
    holm = mt.holm([h1["p_one_sided"], h2[("shock", "MASE")]["p_one_sided"], h3["p_one_sided"], p4])
    g = d[d.evaluation & (d.task == "m3") & (d.model == "lgbm_global")]
    return {"h1": h1["relative_improvement"], "h1_best_local": h1["best_local"], "h1_holm": holm[0], "h2_all": h2[("all", "MASE")]["relative_improvement"],
            "h2_shock": h2[("shock", "MASE")]["relative_improvement"], "h2_holm": holm[1], "h3": h3["relative_improvement"], "h3_lo": h3["ci95"][0], "h3_hi": h3["ci95"][1],
            "h3_p": h3["p_one_sided"], "h3_holm": holm[2], "pr_auc_model": mt.pr_auc(y, p), "pr_auc_hhi": mt.pr_auc(y, hhi), "h4_lo": ci[0], "h4_hi": ci[1], "h4_p": p4, "h4_holm": holm[3],
            "brier": mt.brier(y, p), "mase_m3_global": g.ase.mean(), "pinball_m3_global": g.pinball.mean(), "cases_m3": len(g)}


def run(settings, live_origin):
    data, out = pn.MODELING / "sensitivity" / "lgbm_seeds", pn.REPORTS / "phase3" / "sensitivity" / "lgbm_seeds"
    data.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    archive = pd.read_parquet(pn.MODELING / "forecasts_raw.parquet")
    rest = archive[archive.model.isin([m for m in evl.MAIN if m not in MODELS])][KEY + QC]
    frames = {0: archive[archive.model.isin(MODELS)][KEY + QC]}
    for seed in SEEDS[1:]:
        frames[seed] = refit(settings, live_origin, seed, data / f"forecasts_seed{seed}.parquet")[KEY + QC]
    runs = {f"seed_{k}": v for k, v in frames.items()} | {"mean_0_4": average(list(frames.values()))}
    series = pn.series_table(settings)
    monthly = pn.monthly_panel(settings, series)
    shared = {"feats": ft.load(), "labels": evl.realised_labels(monthly, series), "cells": evl.shock_cells(settings, monthly)}
    rows = []
    for name, f in runs.items():
        rows.append({"run": name, **evaluate(settings, pd.concat([rest, f], ignore_index=True), shared)})
        log.info("%s: %s", name, {k: round(v, 4) for k, v in rows[-1].items() if isinstance(v, (float, np.floating))})
    t = pd.DataFrame(rows)
    t.to_csv(out / "seed_variability.csv", index=False)
    return t
