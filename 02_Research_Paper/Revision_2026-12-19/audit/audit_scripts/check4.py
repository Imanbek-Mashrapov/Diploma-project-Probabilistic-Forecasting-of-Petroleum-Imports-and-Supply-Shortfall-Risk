import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_rows", 200)
from Models import evaluate as E
A = sys.argv[1]
s = pd.read_parquet(A + "/scored.parquet")
d = s[(s.origin >= "2023-01-01") & s.target.notna()]
# --- Kyrgyz case counts at m3 by model
k = d[(d.iso3=="KGZ") & (d.task=="m3")]
print(k.groupby(["product_group","model"]).size().unstack(0))
allk = s[(s.iso3=="KGZ")&(s.task=="m3")&(s.origin>="2023-01-01")&(s.model=="lgbm_global")]
print("KGZ origins with feature rows:", allk.groupby("product_group").size().to_dict(), " with target:", allk[allk.target.notna()].groupby("product_group").size().to_dict())
# which target months missing for distillates
kd = allk[allk.product_group=="middle_incl_blends"]
print("KGZ distillates m3 target months missing:", sorted(kd[kd.target.isna()].target_month.dt.strftime("%Y-%m").tolist()))
ets_kd = d[(d.series_id=="KGZ:middle_incl_blends")&(d.task=="m3")&(d.model=="ets")]
print("ETS KGZ dist origins:", sorted(ets_kd.origin.dt.strftime("%Y-%m")))
# --- Panel common-case loss: which model limits the 738
ev = d[d.evaluation & (d.task=="m3")]
print(ev.groupby("model").size())
c = E.common(ev, E.MAIN); print("common m3", len(c)//9)
c8 = E.common(ev, [m for m in E.MAIN if m!="ets"]); print("common without ETS", len(c8)//8)
# --- H2 shock count
c2 = E.common(ev, ["mlp_global","lgbm_global"]); print("H2 pair common", len(c2)//2, "shock", c2.shock.sum()//2)
print("all-9 common shock", c.shock.sum()//9)
