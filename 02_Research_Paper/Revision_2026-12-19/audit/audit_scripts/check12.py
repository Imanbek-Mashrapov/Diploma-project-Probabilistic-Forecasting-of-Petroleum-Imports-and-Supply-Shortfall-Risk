import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np
from Utils.config import load_settings
from Models import panel as pn, evaluate as E
A = sys.argv[1]
st = load_settings(); ser = pn.series_table(st)
lag = ser.groupby("iso3").median_lag_days_2021_on.median()
print("countries", len(lag), ">=200 days:", (lag>=200).sum(), sorted(lag[lag>=200].round(0).items(), key=lambda x:-x[1]))
print("KGZ lag", lag.get("KGZ"), " panel median", lag.median())
s = pd.read_parquet(A + "/scored.parquet"); probs = pd.read_parquet(A + "/probs.parquet"); labels = pd.read_parquet(A + "/labels.parquet")
d = s[(s.origin >= "2023-01-01") & s.target.notna()]
h = E.h4_frame(d, probs, labels)
print("HHI distinct values", h.hhi_12m.round(6).nunique(), "of", len(h), "; p distinct", h.p_short_75.round(6).nunique())
ev = d[d.evaluation]
mods = [m for m in E.MAIN if m != "ets"]
t = E.accuracy_table(ev, mods); print("MASE on common cases without ETS:"); print(t.pivot(index="model", columns="task", values="MASE").round(3), t.groupby("task").n.first().to_dict())
mods2 = [m for m in E.MAIN if m not in ("ets","lgbm_local")]
t = E.accuracy_table(ev, mods2); print("without ETS and local LGBM:"); print(t.pivot(index="model", columns="task", values="MASE").round(3), t.groupby("task").n.first().to_dict())
