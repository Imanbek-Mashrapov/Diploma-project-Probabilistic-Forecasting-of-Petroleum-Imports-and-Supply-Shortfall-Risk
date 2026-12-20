import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_rows", 200)
from Models import evaluate as E, metrics as mt
A = sys.argv[1]
s = pd.read_parquet(A + "/scored.parquet"); conf = pd.read_parquet(A + "/conf.parquet")
d = s[(s.origin >= "2023-01-01") & s.target.notna()]
ev = d[d.evaluation & (d.task=="m3")]
c = E.common(ev, E.MAIN)
cov = c.pivot_table(index="series_id", columns="model", values="cover80")[["lgbm_global","ets","mlp_global","snaive"]]
print("80% conformal coverage by series (h=3, 738 common):"); print(cov.round(2).sort_values("lgbm_global").to_string())
print("series with lgbm_global cov80 < 0.70:", (cov.lgbm_global<0.70).sum(), " >0.95:", (cov.lgbm_global>0.95).sum())
print(c.groupby(["product_group","model"]).cover80.mean().unstack(0).round(3))
# Kyrgyz coverage all lgbm cases (not common)
kg = ev[(ev.iso3=="KGZ")&(ev.model.isin(["lgbm_global","lgbm_local","ets"]))].groupby(["series_id","model"]).agg(cov80=("cover80","mean"),cov95=("cover95","mean"),n=("cover80","size"))
print(kg.round(3))
# conformal shift sign: share of origins where q (adjustment) negative, per model at m3
cm = conf[(conf.task=="m3")&(conf.origin>="2023-01-01")&conf.conformal_ok]
cm = cm.assign(adj80=(cm.q100-cm.q100_c))  # positive=widening (before sorting may differ)
g = cm.groupby("model").adj80.agg(lambda x: (x<0).mean()).round(3)
print("share of m3 forecasts where conformal NARROWS the 80% interval:"); print(g)
# Kyrgyz accuracy without ETS in common set
kk = d[(d.iso3=="KGZ")&(d.task=="m3")]
mods = [m for m in E.MAIN if m!="ets"]
t = E.accuracy_table(kk, mods, by=("product_group","task"))
print(t.pivot(index="model", columns="product_group", values="MASE").round(3), t.groupby("product_group").n.first())
t2 = E.accuracy_table(kk, E.MAIN, by=("product_group","task")); print("with ETS:"); print(t2.pivot(index="model", columns="product_group", values="MASE").round(3))
