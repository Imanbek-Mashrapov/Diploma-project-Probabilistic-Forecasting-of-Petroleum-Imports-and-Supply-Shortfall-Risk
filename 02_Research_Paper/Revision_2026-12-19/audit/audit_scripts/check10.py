import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np
pd.set_option("display.width", 250)
from Utils.config import DATA, load_settings
from Models import panel as pn, evaluate as E
A = sys.argv[1]
m = pd.read_parquet(DATA / "research" / "petroleum_imports_monthly.parquet")
print("rejected months by product group:", m[m.data_status=="mass_rejected_by_check"].groupby("product_group").size().to_dict(), "total", (m.data_status=="mass_rejected_by_check").sum())
st = load_settings(); ser = pn.series_table(st); mon = pn.monthly_panel(st, ser)
print("rejected in 44 modelled series:", m.merge(ser[["iso3","product_group"]]).data_status.eq("mass_rejected_by_check").sum())
# Table I
ev = ser[ser.evaluation]
x = mon[mon.series_id.isin(ev.series_id)]
x = x[(x.month>="2015-01-01")&(x.month<="2026-08-01")]
for pg,g in x.groupby("product_group"):
    o = g.import_mass_t.dropna()/1000
    print(pg, "series-months", len(g), "observed", len(o), "missing %.1f%%"%(100*(1-len(o)/len(g))), "mean %.2f median %.2f sd %.2f"%(o.mean(),o.median(),o.std()))
for sid in ["KGZ:gasoline","KGZ:middle_incl_blends"]:
    o = mon[(mon.series_id==sid)&(mon.month<="2026-08-01")].import_mass_t
    print(sid, len(o), o.notna().sum(), "mean %.2f median %.2f sd %.2f"%(o.mean()/1000,o.median()/1000,o.std()/1000))
# HHI look-ahead in H4 cases
s = pd.read_parquet(A + "/scored.parquet"); probs = pd.read_parquet(A + "/probs.parquet"); labels = pd.read_parquet(A + "/labels.parquet")
d = s[(s.origin >= "2023-01-01") & s.target.notna()]
h = E.h4_frame(d, probs, labels)
cnt=0; kg=0
for r in h.itertuples():
    g = mon[mon.series_id==r.series_id].set_index("month")
    end = pn.origin_end(r.origin)
    vis = g[(g.available_on<=end)&g.import_mass_t.notna()]
    if vis.empty: continue
    t = vis.index.max()
    w = g.loc[t-pd.DateOffset(months=11):t]
    if (w.import_mass_t.notna() & ~(w.available_on<=end)).any(): cnt+=1; kg+= r.series_id.startswith("KGZ")
print("HHI window holds an unreleased month: %d of %d H4 cases (KGZ %d)"%(cnt,len(h),kg))
ev_ = pd.read_csv("config/shock_events.csv"); print("events", len(ev_), "no announced_date", ev_.announced_date.isna().sum())
print(pd.read_csv("Results/phase3/tables/ablation.csv").round(3).to_string())
