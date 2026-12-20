"""Reads the stored result files of 04_Experiments_and_Data so that table cells are never typed by hand."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3] / "04_Experiments_and_Data"
P3 = ROOT / "Results" / "phase3"
T, ROB, SENS = P3 / "tables", P3 / "robustness", P3 / "sensitivity"
MODELS = {"naive": "Naive", "snaive": "Seasonal naive", "mean12": "12-month mean", "ets": "ETS", "sarima": "SARIMA", "lgbm_local": "LightGBM, local",
          "lgbm_global": "LightGBM, global", "mlp_global": "MLP, global", "gru_global": "GRU, global"}
PROD = {"gasoline": "gasoline", "middle_incl_blends": "diesel/fuel oil"}
R = json.loads((P3 / "results.json").read_text(encoding="utf-8"))


def csv(path):
    return pd.read_csv(path)


def f3(v):
    return "–" if pd.isna(v) else f"{v:.3f}"


def f2(v):
    return "–" if pd.isna(v) else f"{v:.2f}"


def pct(v, digits=1):
    return "–" if pd.isna(v) else f"{v * 100:+.{digits}f}%".replace("-", "−")


def sg(v, digits=3):
    return "–" if pd.isna(v) else f"{v:+.{digits}f}".replace("-", "−")


def pval(v):
    return "–" if pd.isna(v) else ("< 0.001" if v < 0.0005 else f"{v:.3f}")


def bold_min(values, fmt=f3):
    lo = min(v for v in values if not pd.isna(v))
    return [f"**{fmt(v)}**" if fmt(v) == fmt(lo) else fmt(v) for v in values]


def series_name(sid):
    iso, prod = sid.split(":")
    return f"{iso} {PROD[prod]}"
