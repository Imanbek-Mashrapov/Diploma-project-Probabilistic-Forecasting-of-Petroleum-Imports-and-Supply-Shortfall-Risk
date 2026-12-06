"""Offline reproduction check: `python run.py reproduce [--only snaive,ets]`.

Re-runs the Phase 3 stages from the frozen inputs inside a sandbox (Datasets/reproduction/<UTC stamp>/) and compares
every output with the frozen artifacts. The frozen files in Datasets/modeling/ and Results/phase3/ are never written.

1. features  : rebuilt from Datasets/research/ and compared with Datasets/modeling/features.parquet.
2. backtest  : only the models named in --only are re-fitted (the full backtest takes 15-30 min); the frozen
               archive supplies the others. Re-fitted rows are compared with the frozen rows of the same model.
3. evaluate  : conformal step, shortfall probability, recalibration and every results table, compared with
               Results/phase3/tables/*.csv, results.json and Datasets/modeling/forecasts.parquet.

Numeric columns must agree within TOLERANCE (relative 1e-9, absolute 1e-9); identifiers and labels exactly.
Figures (PNG) are compared byte-for-byte for information only. The report goes to Results/engineering/reproduction_check.md.
"""
import json
import logging
import shutil
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from Models import panel as pn
from Utils.config import DATA, REPORTS, ROOT

log = logging.getLogger("reproduce")
RTOL = ATOL = 1e-9
TOLERANCE = f"rtol={RTOL}, atol={ATOL}"
OUT = REPORTS / "engineering" / "reproduction_check.md"


def compare_frames(a, b, keys=None):
    """(status, detail, max_abs, max_rel) for two tables: same columns, same rows, numbers within tolerance."""
    if list(a.columns) != list(b.columns):
        return "differs", f"columns differ: {sorted(set(a.columns) ^ set(b.columns))}", np.nan, np.nan
    if len(a) != len(b):
        return "differs", f"row count {len(a)} vs {len(b)}", np.nan, np.nan
    if keys:
        a, b = a.sort_values(keys).reset_index(drop=True), b.sort_values(keys).reset_index(drop=True)
    max_abs = max_rel = 0.0
    for c in a.columns:
        x, y = a[c], b[c]
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y) and not pd.api.types.is_bool_dtype(x):
            xv, yv = x.to_numpy(float), y.to_numpy(float)
            if not np.array_equal(np.isnan(xv), np.isnan(yv)):
                return "differs", f"missing values differ in {c}", np.nan, np.nan
            m = ~np.isnan(xv)
            if m.any():
                d = np.abs(xv[m] - yv[m])
                max_abs = max(max_abs, float(d.max()))
                max_rel = max(max_rel, float((d / np.maximum(np.abs(yv[m]), 1e-300)).max()))
                if not np.allclose(xv[m], yv[m], rtol=RTOL, atol=ATOL):
                    return "differs", f"{c} outside tolerance", max_abs, max_rel
        elif not x.astype(str).equals(y.astype(str)):
            return "differs", f"values differ in {c}", max_abs, max_rel
    return ("identical" if max_abs == 0 else "within_tolerance"), "", max_abs, max_rel


def _flatten(obj, prefix=""):
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            out.update(_flatten(v, f"{prefix}{k}."))
        return out
    if isinstance(obj, list):
        out = {}
        for i, v in enumerate(obj):
            out.update(_flatten(v, f"{prefix}{i}."))
        return out
    return {prefix.rstrip("."): obj}


def compare_json(a, b):
    fa, fb = _flatten(a), _flatten(b)
    if set(fa) != set(fb):
        return "differs", f"keys differ: {sorted(set(fa) ^ set(fb))[:5]}", np.nan, np.nan
    max_abs = max_rel = 0.0
    for k in fa:
        x, y = fa[k], fb[k]
        if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool):
            if np.isnan(x) and np.isnan(y):
                continue
            d = abs(x - y)
            max_abs, max_rel = max(max_abs, d), max(max_rel, d / max(abs(y), 1e-300))
            if not np.isclose(x, y, rtol=RTOL, atol=ATOL):
                return "differs", f"{k}: {x} vs {y}", max_abs, max_rel
        elif x != y:
            return "differs", f"{k}: {x!r} vs {y!r}", max_abs, max_rel
    return ("identical" if max_abs == 0 else "within_tolerance"), "", max_abs, max_rel


def run(settings, live_origin, models=None):
    from Models import backtest, evaluate, features

    frozen_modeling, frozen_reports = pn.MODELING, pn.REPORTS / "phase3"
    for p in (frozen_modeling / "forecasts_raw.parquet", frozen_modeling / "features.parquet", frozen_modeling / "forecasts.parquet",
              frozen_reports / "results.json"):
        if not p.exists():
            raise SystemExit(f"frozen artifact missing: {p.relative_to(ROOT)}; restore the frozen data bundle first")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    box = DATA / "reproduction" / stamp
    modeling, reports = box / "modeling", box / "reports"
    modeling.mkdir(parents=True)
    (reports / "phase3").mkdir(parents=True)
    shutil.copy2(pn.REPORTS / "series_eligibility.csv", reports / "series_eligibility.csv")
    shutil.copy2(frozen_modeling / "forecasts_raw.parquet", modeling / "forecasts_raw.parquet")
    timings, rows = {}, []
    frozen_figs = pn.FIGURES / "phase3"
    saved = (pn.MODELING, pn.REPORTS, pn.FIGURES)
    pn.MODELING, pn.REPORTS, pn.FIGURES = modeling, reports, box / "figures"
    try:
        t = time.perf_counter()
        features.store(settings, last_origin=live_origin)
        timings["features"] = time.perf_counter() - t
        if models:
            t = time.perf_counter()
            backtest.run(settings, live_origin, set(models))
            timings[f"backtest ({','.join(models)})"] = time.perf_counter() - t
        t = time.perf_counter()
        evaluate.run(settings)
        timings["evaluate"] = time.perf_counter() - t
    finally:
        pn.MODELING, pn.REPORTS, pn.FIGURES = saved

    def add(name, result):
        status, detail, a, r = result
        rows.append({"artifact": name, "status": status, "max_abs_diff": a, "max_rel_diff": r, "detail": detail})

    keys = ["origin", "series_id", "task"]
    add("Datasets/modeling/features.parquet", compare_frames(pd.read_parquet(modeling / "features.parquet"),
                                                         pd.read_parquet(frozen_modeling / "features.parquet"), keys))
    if models:
        new, old = pd.read_parquet(modeling / "forecasts_raw.parquet"), pd.read_parquet(frozen_modeling / "forecasts_raw.parquet")
        for mdl in models:
            add(f"forecasts_raw.parquet [{mdl}]", compare_frames(new[new.model == mdl].reset_index(drop=True),
                                                                old[old.model == mdl].reset_index(drop=True), keys))
    add("Datasets/modeling/forecasts.parquet", compare_frames(pd.read_parquet(modeling / "forecasts.parquet"),
                                                          pd.read_parquet(frozen_modeling / "forecasts.parquet"), ["model"] + keys))
    add("Results/phase3/results.json", compare_json(json.loads((reports / "phase3" / "results.json").read_text(encoding="utf-8")),
                                                    json.loads((frozen_reports / "results.json").read_text(encoding="utf-8"))))
    for f in sorted((frozen_reports / "tables").glob("*.csv")):
        new = reports / "phase3" / "tables" / f.name
        if not new.exists():
            rows.append({"artifact": f"Results/phase3/tables/{f.name}", "status": "not_regenerated", "max_abs_diff": np.nan,
                         "max_rel_diff": np.nan, "detail": "written by another stage (e.g. vintage); not part of evaluate"})
            continue
        add(f"Results/phase3/tables/{f.name}", compare_frames(pd.read_csv(new), pd.read_csv(f)))
    figs = sorted(frozen_figs.glob("*.png"))
    same_figs = sum((box / "figures" / "phase3" / f.name).exists() and
                    (box / "figures" / "phase3" / f.name).read_bytes() == f.read_bytes() for f in figs)

    t = pd.DataFrame(rows)
    failed = t[t.status == "differs"]
    lines = [
        "# Reproduction check", "",
        f"Generated by `python run.py reproduce{' --only ' + ','.join(models) if models else ''}` on {stamp} (UTC). "
        f"Snapshot `{settings['snapshot_id']}`, rules `{settings['modeling']['rules_version']}`, last origin {live_origin:%Y-%m}.", "",
        f"Sandbox: `{box.relative_to(ROOT).as_posix()}` (git-ignored). Frozen artifacts in `Datasets/modeling/` and `Results/phase3/` were not written.", "",
        f"Tolerance for numeric columns: {TOLERANCE}. Labels and identifiers must match exactly.", "",
        "| Stage | Seconds |", "|---|---|", *[f"| {k} | {v:.1f} |" for k, v in timings.items()], "",
        "| Artifact | Status | Max abs diff | Max rel diff | Detail |", "|---|---|---|---|---|",
        *[f"| `{r.artifact}` | {r.status} | {r.max_abs_diff:.3g} | {r.max_rel_diff:.3g} | {r.detail} |" for r in t.itertuples()], "",
        f"Figures: {same_figs} of {len(figs)} PNG files are byte-identical (informational; rendering may differ across platforms).", "",
        f"**Result: {'FAIL' if len(failed) else 'PASS'}** ({len(t) - len(failed)} of {len(t)} artifacts reproduced).",
    ]
    if not models:
        lines += ["", "The model fits were not re-run (no `--only`): this check reproduces features, calibration and evaluation from the "
                  "frozen forecast archive. Re-fit selected models with `--only` (see docs/reproducibility.md)."]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return 1 if len(failed) else 0
