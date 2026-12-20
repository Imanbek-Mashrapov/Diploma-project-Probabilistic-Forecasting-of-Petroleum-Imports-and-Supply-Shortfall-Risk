"""Event check: reproduce 13/33 and add an exact chance reference (Poisson-binomial over matched same-length windows per series)."""
import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np
from Utils.config import DATA, REPORTS
from ETL.research import events as ev
monthly = pd.read_parquet(DATA / "research" / "petroleum_imports_monthly.parquet")
elig = pd.read_csv(REPORTS / "series_eligibility.csv")
events, by_event, by_ep, summ = ev.run(monthly, elig, write=False)
sup = by_event[(by_event.role=="supply_shortfall") & (by_event.outcome!="no_data")].copy()
print("pairs", len(sup), "fired", (sup.outcome=="label_fired").sum())
panel = elig[elig.eligible & elig.product_group.isin(["gasoline","middle_incl_blends"])]
labels = {(r.iso3, r.product_group): ev.label_series(monthly, r.iso3, r.product_group) for r in panel.itertuples()}
probs = []
for r in sup.itertuples():
    lab = labels[(r.iso3, r.product_group)]
    L = len(pd.date_range(r.window_start + "-01", r.window_end + "-01", freq="MS"))
    f = lab.flag.to_numpy(); ok = lab.ratio.notna().to_numpy()
    hits = []; 
    for i in range(0, len(f) - L + 1):
        w = slice(i, i + L)
        if ok[w].any(): hits.append(f[w].any())
    probs.append(np.mean(hits))
probs = np.array(probs)
print("expected by chance", probs.sum().round(2))
# Poisson-binomial distribution
dist = np.array([1.0])
for p in probs: dist = np.convolve(dist, [1 - p, p])
k = int((sup.outcome=="label_fired").sum())
print("P(X >= %d) = %.3f" % (k, dist[k:].sum()), " P(X<=k)=%.3f" % dist[:k+1].sum())
sup["chance_p"] = probs.round(3)
print(sup[["event_id","iso3","product_group","window_start","window_end","evaluable_months","outcome","chance_p"]].to_string(index=False))
# KGZ events
print(by_event[by_event.iso3=="KGZ"][["event_id","product_group","role","window_start","window_end","evaluable_months","flagged_months","min_ratio","outcome"]].to_string(index=False))
