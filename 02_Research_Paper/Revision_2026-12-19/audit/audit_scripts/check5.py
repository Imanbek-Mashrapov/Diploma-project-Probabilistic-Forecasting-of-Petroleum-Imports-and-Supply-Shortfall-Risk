import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_rows", 200)
from Models import evaluate as E, metrics as mt, h4_extra as HX
A = sys.argv[1]
s = pd.read_parquet(A + "/scored.parquet"); probs = pd.read_parquet(A + "/probs.parquet"); labels = pd.read_parquet(A + "/labels.parquet")
probs_rq = pd.read_parquet(A + "/probs_rawq.parquet")
d = s[(s.origin >= "2023-01-01") & s.target.notna()]
h = E.h4_frame(d, probs, labels)
y = h.flag_75.astype(bool).to_numpy(); p = h.p_short_75.to_numpy(); hh = h.hhi_12m.to_numpy()
print("cases", len(h), "pos", y.sum(), "PR", round(mt.pr_auc(y,p),4), round(mt.pr_auc(y,hh),4), "hhi NaN", np.isnan(hh).sum())
groups = HX._origin_index(h)
for b in (1,3,6,12):
    ci, pv, n = HX.paired_bootstrap(y, p, hh, groups, block=b)
    print(f"block {b}: CI {np.round(ci,3)} p={pv:.4f}")
# series cluster bootstrap
rng = np.random.default_rng(0); sids = h.series_id.unique(); idx = {k: np.flatnonzero(h.series_id.to_numpy()==k) for k in sids}
diffs=[]
for _ in range(2000):
    pick = rng.choice(sids, len(sids), replace=True); ix = np.concatenate([idx[k] for k in pick])
    if y[ix].any(): diffs.append(mt.pr_auc(y[ix],p[ix])-mt.pr_auc(y[ix],hh[ix]))
diffs=np.array(diffs); print("series-cluster: CI", np.round(np.percentile(diffs,[2.5,97.5]),3), "p", np.mean(diffs<=0).round(4))
# two-way: series x origin-block
diffs=[]
for _ in range(2000):
    pick = set(rng.choice(sids, len(sids), replace=True)); 
    pk = rng.choice(sids, len(sids), replace=True)
    n=len(groups); picks=[]
    while len(picks)<n:
        st=rng.integers(0,n-6+1); picks.extend(range(st,st+6))
    orows = np.concatenate([groups[i] for i in picks[:n]])
    # combine: rows in resampled origins whose series is in resampled series (with multiplicity)
    cnt = pd.Series(pk).value_counts()
    sub = h.iloc[orows]; mult = sub.series_id.map(cnt).fillna(0).astype(int).to_numpy()
    ix = np.repeat(orows, mult)
    if y[ix].any(): diffs.append(mt.pr_auc(y[ix],p[ix])-mt.pr_auc(y[ix],hh[ix]))
diffs=np.array(diffs); print("two-way series x origin-block: CI", np.round(np.percentile(diffs,[2.5,97.5]),3), "p", np.mean(diffs<=0).round(4))
# episode-level: episodes of consecutive positive origins in a series; leave-one-series-out influence
rows=[]
for k in sids:
    m = h.series_id!=k
    rows.append([k, int(y[h.series_id==k].sum()), round(mt.pr_auc(y[m],p[m]),3), round(mt.pr_auc(y[m],hh[m]),3)])
lo = pd.DataFrame(rows, columns=["dropped","pos","pr_model","pr_hhi"]).sort_values("pr_model"); print(lo.to_string(index=False))
# per-series positives and top-ranked
print(h[y].groupby("series_id").size().sort_values(ascending=False))
# raw-quantile probabilities vs conformal
hr = E.h4_frame(d, probs_rq, labels)
yr = hr.flag_75.astype(bool).to_numpy()
print("raw-quantile p: PR", round(mt.pr_auc(yr,hr.p_short_75),4), "Brier", round(mt.brier(yr,hr.p_short_75),4), "mean p", hr.p_short_75.mean().round(3), "| conformal: Brier", round(mt.brier(y,p),4), "mean", p.mean().round(3))
# where does the cut fall?
sum3 = s[(s.model=="lgbm_global")&(s.task=="sum3")][["origin","series_id","q025_c","q100_c","q500_c","q900_c","q975_c"]]
f = pd.read_parquet("Datasets/modeling/features.parquet", columns=["origin","series_id","task","level","baseline_asof","baseline_final"])
f = f[f.task=="sum3"]
z = h[["origin","series_id"]].merge(sum3,on=["origin","series_id"]).merge(f,on=["origin","series_id"])
cut = np.log1p(0.75*z.baseline_asof)-z.level
Q = z[["q025_c","q100_c","q500_c","q900_c","q975_c"]].to_numpy()
pos = np.select([cut<=Q[:,0], cut<=Q[:,1], cut<=Q[:,2], cut<=Q[:,3], cut<=Q[:,4]],["<q025 (normal tail)","q025-q100","q100-q500","q500-q900","q900-q975"],">q975 (normal tail)")
print(pd.Series(pos).value_counts())
print("baseline asof vs final differ (>1%):", (np.abs(z.baseline_asof/z.baseline_final-1)>0.01).sum(), "of", len(z), "; asof NaN:", z.baseline_asof.isna().sum())
