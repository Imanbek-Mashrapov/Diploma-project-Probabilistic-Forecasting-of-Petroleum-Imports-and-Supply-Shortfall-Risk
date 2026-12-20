"""Rebuild the scored evaluation frame from stored outputs (no model refits)."""
import sys, time
sys.path.insert(0, ".")
import pandas as pd, numpy as np
from Utils.config import load_settings
from Models import calibrate, features as ft, panel as pn, evaluate as E
OUT = sys.argv[1]
t0 = time.time()
st = load_settings()
m = st["modeling"]
feats = ft.load()
series = pn.series_table(st)
monthly = pn.monthly_panel(st, series)
raw = pd.read_parquet(pn.MODELING / "forecasts_raw.parquet")
conf = calibrate.conformalise(raw, feats, m["conformal"]["window"], m["conformal"]["min_scores"])
print("conformal", time.time() - t0)
probs = calibrate.shortfall_probability(conf, feats)
probs_raw = calibrate.shortfall_probability(conf, feats, conformal=False)
labels = E.realised_labels(monthly, series)
cells = E.shock_cells(st, monthly)
scored = E.score(st, conf, feats, cells)
scored = scored.drop(columns=["hit", "hit_raw"])
scored.to_parquet(OUT + "/scored.parquet", index=False)
conf.to_parquet(OUT + "/conf.parquet", index=False)
probs.to_parquet(OUT + "/probs.parquet", index=False)
probs_raw.to_parquet(OUT + "/probs_rawq.parquet", index=False)
labels.to_parquet(OUT + "/labels.parquet", index=False)
pd.to_pickle(cells, OUT + "/cells.pkl")
print("done", time.time() - t0, scored.shape)
