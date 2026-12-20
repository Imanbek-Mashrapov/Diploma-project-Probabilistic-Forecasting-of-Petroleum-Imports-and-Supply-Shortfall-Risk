import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
from Models import evaluate as E, metrics as mt
A = sys.argv[1]
s = pd.read_parquet(A + "/scored.parquet")
d = s[(s.origin >= "2023-01-01") & s.target.notna()]
ev = d[d.evaluation]
c = E.common(ev[ev.task=="m3"], E.MAIN)
QC = ["q025","q100","q500","q900","q975"]
rows=[]
for mdl,g in c.groupby("model"):
    t = np.expm1(g[[q+"_c" for q in QC]].to_numpy()+g.level.to_numpy()[:,None]).clip(min=0)
    diff=g.actual_t.to_numpy()[:,None]-t
    L = np.maximum(mt.LEVELS*diff,(mt.LEVELS-1)*diff)/g.scale.to_numpy()[:,None]
    rows.append([mdl,*L.mean(axis=0).round(3), round(L.mean(),3)])
print(pd.DataFrame(rows,columns=["model","l025","l100","l500","l900","l975","pinball"]))
# per-series pinball for naive, snaive, ets, lgbm_global
p = c.pivot_table(index="series_id", columns="model", values="pinball", aggfunc="mean")[["naive","snaive","mean12","ets","lgbm_global"]]
p["n"] = c[c.model=="naive"].groupby("series_id").size()
print(p.sort_values("snaive", ascending=False).round(3))
# share of total naive pinball from top 2 series
tot = c[c.model=="snaive"].groupby("series_id").pinball.sum().sort_values(ascending=False)
print("snaive share top1/top2:", (tot.iloc[:1].sum()/tot.sum()).round(3), (tot.iloc[:2].sum()/tot.sum()).round(3))
# excluding BOL distillates
cc = c[c.series_id!="BOL:middle_incl_blends"]
print(cc.groupby("model")[["pinball","width80","ase"]].mean().round(3))
# naive width80 example rows: largest width
g = c[c.model=="snaive"].nlargest(5,"width80")[["origin","series_id","actual_t","scale","width80","pinball","level"]]
print(g)
