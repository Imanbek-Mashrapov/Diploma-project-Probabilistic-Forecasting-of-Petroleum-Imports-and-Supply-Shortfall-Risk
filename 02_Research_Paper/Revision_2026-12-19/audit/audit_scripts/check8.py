import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 60)
from Utils.config import load_settings
from Models import panel as pn, evaluate as E
A = sys.argv[1]
st = load_settings()
fc = pd.read_parquet("Datasets/modeling/forecasts.parquet")
probs = pd.read_parquet(A + "/probs.parquet")
# B.5 reproducibility: stored p vs recomputed
m = fc[(fc.task=="sum3")][["model","origin","series_id","p_short_75","p_short_75_rc"]].merge(probs[["model","origin","series_id","p_short_75"]], on=["model","origin","series_id"])
print("stored vs recomputed p max abs diff:", np.nanmax(np.abs(m.p_short_75_x-m.p_short_75_y)), len(m))
w = fc[(fc.model=="lgbm_global")&(fc.task=="sum3")]
print("origins available:", w.origin.max())
for o in ["2026-10-01","2026-09-01","2026-08-01"]:
    x = w[w.origin==o][["series_id","p_short_75","p_short_75_rc"]].sort_values("p_short_75",ascending=False).reset_index(drop=True)
    x["rank"]=x.index+1
    print(o, "n series", len(x)); print(x.head(5).round(3).to_string(index=False)); print(x[x.series_id.str.startswith("KGZ")].round(3).to_string(index=False))
# H3 nine series
s = pd.read_parquet(A + "/scored.parquet")
ser = E.high_dependence(s, st)
ev = s[s.evaluation].series_id.unique()
print("H3 high-dependence:", len(ser), "of which evaluation:", sorted(set(ser)&set(ev)), len(set(ser)&set(ev)))
