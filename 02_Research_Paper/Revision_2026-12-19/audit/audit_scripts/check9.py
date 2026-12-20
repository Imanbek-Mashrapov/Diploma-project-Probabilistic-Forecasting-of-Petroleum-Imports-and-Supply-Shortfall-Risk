"""Pre-2023 analogue of the Tier-1 rules; unit-value flags; KGZ facts."""
import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 80)
from Utils.config import DATA
from ETL.preprocessing.harmonization import _longest_gap
m = pd.read_parquet(DATA / "research" / "petroleum_imports_monthly.parquet")
m = m[m.product_group.isin(["gasoline","middle_incl_blends"])]
cov = pd.read_csv(DATA / "research" / "country_product_coverage.csv")
cov = cov[cov.product_group.isin(["gasoline","middle_incl_blends"])]
now = set((cov[cov.quality_tier=="Tier 1"].iso3+":"+cov[cov.quality_tier=="Tier 1"].product_group))
def tier1(m, start, end, last_rule, scale, visible_by=None):
    w = m[(m.period>=start)&(m.period<=end)].copy()
    if visible_by is not None:
        w.loc[pd.to_datetime(w.first_released) > pd.Timestamp(visible_by), "data_status"] = "not_yet_released"
    nmon = len(pd.period_range(pd.Period(str(start),"M") if False else f"{str(start)[:4]}-{str(start)[4:]}", f"{str(end)[:4]}-{str(end)[4:]}", freq="M"))
    out=[]
    for (iso,pg), s in w.groupby(["iso3","product_group"]):
        ob = s[s.data_status=="observed"]; n=len(ob)
        if n==0: continue
        gap = _longest_gap(ob.period, ob.period.min(), ob.period.max())
        ex = s.export_mass_t.sum()/ob.import_mass_t.sum() if ob.import_mass_t.sum() else np.nan
        flag = s.classification_flag.iloc[0]
        ok = (n >= np.ceil(120*scale)) and (100*n/nmon >= 85) and (gap <= 6) and (ob.period.max() >= last_rule) \
             and (s.active_suppliers.notna().sum() >= np.ceil(84*scale)) and (ob.import_mass_t.median() >= 100) and ((0 if np.isnan(ex) else ex) < 0.5) and (flag in ("", None) or pd.isna(flag))
        out.append((f"{iso}:{pg}", ok))
    return {k for k,v in out if v}
full = tier1(m, 201501, 202608, 202506, 1.0)
print("full-window rule reproduces Tier1 (target products):", len(full), full==now, sorted(full ^ now))
pre = tier1(m, 201501, 202212, 202110, 96/140)
print("pre-2023 analogue:", len(pre), "dropped:", sorted(now-pre), "added:", sorted(pre-now))
pre_v = tier1(m, 201501, 202212, 202110, 96/140, visible_by="2022-12-31")
print("pre-2023 analogue, released by 2022-12-31:", len(pre_v), "dropped:", sorted(now-pre_v), "added:", sorted(pre_v-now))
# unit-value flags (asymmetric rule)
e = m.merge(pd.DataFrame({"sid":sorted(now)}).assign(iso3=lambda x:x.sid.str[:3], product_group=lambda x:x.sid.str[4:]), on=["iso3","product_group"])
print("eval series: rejected (low uv) months:", (e.data_status=="mass_rejected_by_check").sum(), " high-uv flagged months kept:", int(e.flag_uv_high.fillna(False).sum()), " low flagged:", int(e.flag_uv_low.fillna(False).sum()))
print(e[e.flag_uv_high.fillna(False).astype(bool)].groupby(["iso3","product_group"]).size().sort_values(ascending=False).head(12))
allm = m
print("all target series: rejected months:", (allm.data_status=="mass_rejected_by_check").sum())
# KGZ facts
k = m[m.iso3=="KGZ"].copy(); k["year"]=k.period//100
print(k.groupby(["product_group","year"]).import_mass_t.sum().unstack(0).div(1000).round(1))
print("KGZ median publication lag days (2021+):", k[k.period>=202101].groupby("product_group").publication_lag_days.median().to_dict(), " all:", k.groupby("product_group").publication_lag_days.median().to_dict())
r = k[(k.period>=201801)].groupby(["product_group"]).russia_share.median(); print("KGZ median Russia share 2018+:", r.round(3).to_dict())
kk = k.groupby(["product_group","year"]).russia_share.median().unstack(0).round(3); print(kk)
