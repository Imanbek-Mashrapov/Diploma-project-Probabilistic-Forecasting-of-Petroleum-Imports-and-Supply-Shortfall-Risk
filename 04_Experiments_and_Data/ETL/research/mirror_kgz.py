"""Independent check of Kyrgyz fuel imports with exporter records (decision log 2026-12-20, E9; reviewer comment C40).

`pull` stores a small raw snapshot of its own (settings `mirror_kgz`): exports to Kyrgyzstan reported by every Comtrade reporter, and the Kyrgyz imports of the most recent years.
`run` compares them. Validation only: nothing here enters a dataset, forecast, label or test, and the analysis snapshot is not touched. Absent months stay absent.
"""
import json
import logging

import pandas as pd

from ETL.ingestion import plans
from ETL.ingestion.comtrade_client import ComtradeClient, QuotaExhausted
from ETL.preprocessing import cleaning
from Utils.config import DATA, RAW, REPORTS, months_between

log = logging.getLogger(__name__)
OUT = REPORTS / "phase3" / "mirror_kgz"
KGZ = 417
EXPORTERS = {643: "RUS", 398: "KAZ", 112: "BLR", 860: "UZB", 795: "TKM", 31: "AZE", 156: "CHN"}
GROUPS = {"271011": "gasoline", "271012": "gasoline", "271019": "diesel_fuel_oil", "271020": "diesel_fuel_oil"}


def pull(settings):
    """Download the snapshot. Resumes from its manifest; a quota stop is logged and the stage is rerun."""
    v = settings["mirror_kgz"]
    client = ComtradeClient({**settings, "snapshot_id": v["snapshot_id"]})
    if client.mode != "keyed":
        raise SystemExit("mirror_kgz_pull needs UN_COMTRADE_PRIMARY_KEY in .env")
    codes = ",".join(str(c) for c in v["hs_codes"])
    periods = lambda w: plans._chunks(months_between(w["start"], w["end"]), client.limits["periods_per_call"])  # noqa: E731
    tasks = [("exports_to_kgz", {"period": ",".join(map(str, p)), "cmdCode": codes, "flowCode": "X", "partnerCode": KGZ, **plans.TOTAL_FILTERS}) for p in periods(v["exports_window"])]
    tasks += [("kgz_imports", {"reporterCode": KGZ, "period": ",".join(map(str, p)), "cmdCode": codes, "flowCode": "M", **plans.TOTAL_FILTERS}) for p in periods(v["imports_window"])]
    counts = {}
    for dataset, params in tasks:
        try:
            status = client.fetch(dataset, params)
        except QuotaExhausted as e:
            log.error("stopped on quota: %s. Rerun to resume.", str(e)[:160])
            break
        counts[(dataset, status)] = counts.get((dataset, status), 0) + 1
    folder = client.root / "availability"
    folder.mkdir(exist_ok=True)
    for code, iso in {KGZ: "KGZ", **EXPORTERS}.items():
        f = folder / f"{iso}.json"
        if not f.exists():
            f.write_text(json.dumps(client.availability(code)), encoding="utf-8")
    log.info("mirror_kgz pull finished: %s, %d calls", counts, client.calls)
    return counts


def last_months(snapshot):
    """Newest month each exporter has published on Comtrade (any product), from the availability listings."""
    rows = []
    for f in sorted((RAW / "un_comtrade" / snapshot / "availability").glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8")).get("data") or []
        periods = sorted(int(d["period"]) for d in data)
        rows.append({"iso3": f.stem, "months_published": len(periods), "last_month": periods[-1] if periods else None,
                     "published_2026_05_to_09": ", ".join(str(p) for p in periods if 202605 <= p <= 202609)})
    return pd.DataFrame(rows)


def masses(snapshot, dataset):
    raw = cleaning.load_snapshot(snapshot, dataset)
    raw = raw[raw.partnerCode != 0]
    raw, _ = cleaning.drop_exact_duplicates(raw)
    d = cleaning.resolve_mass(cleaning.add_product_group(raw))
    d["product"] = d.cmdCode.map(GROUPS)
    return d


def crisis_2026(recent):
    """Kyrgyz shortfall ratio for 2026 with the months published after the analysis snapshot, next to the stored forecast probability for the same window.

    Descriptive: the analysis data, labels and forecasts are unchanged. The forecast for a window was issued three months before its last month.
    """
    monthly = pd.read_parquet(DATA / "research" / "petroleum_imports_monthly.parquet")
    fc = pd.read_parquet(DATA / "modeling" / "forecasts.parquet", columns=["origin", "task", "model", "series_id", "target_month", "p_short_75", "p_short_75_rc"])
    rows = []
    for product, name in (("gasoline", "gasoline"), ("middle_incl_blends", "diesel_fuel_oil")):
        s = monthly[(monthly.iso3 == "KGZ") & (monthly.product_group == product)].set_index("month").import_mass_t.astype(float)
        new = recent[recent["product"] == name].set_index(pd.to_datetime(recent[recent["product"] == name].period.astype(str), format="%Y%m")).pull_2026_12_20_kt * 1000
        s = s.reindex(pd.date_range(s.index.min(), max(s.index.max(), new.index.max()), freq="MS"))
        added = s.isna() & s.index.isin(new.dropna().index)
        s[added] = new.reindex(s.index)[added]
        q = s.rolling(3, min_periods=3).mean()
        ratio = q / pd.concat([q.shift(k) for k in (12, 24, 36)], axis=1).mean(axis=1)
        f = fc[(fc.series_id == f"KGZ:{product}") & (fc.task == "sum3") & (fc.model == "lgbm_global")].set_index("target_month")
        for m in pd.date_range("2025-09-01", s.index.max(), freq="MS"):
            rows.append({"product": name, "window_end": m.strftime("%Y-%m"), "import_kt": s[m] / 1000, "published_after_snapshot": bool(added[m]), "ratio": ratio[m], "signal": bool(ratio[m] < 0.75) if pd.notna(ratio[m]) else None,
                         "forecast_origin": f.origin.get(m, pd.NaT), "p_forecast": f.p_short_75.get(m), "p_recalibrated": f.p_short_75_rc.get(m)})
    return pd.DataFrame(rows)


def run(settings):
    v = settings["mirror_kgz"]
    OUT.mkdir(parents=True, exist_ok=True)
    x = masses(v["snapshot_id"], "exports_to_kgz").rename(columns={"reporterISO": "exporter"})
    new = masses(v["snapshot_id"], "kgz_imports").rename(columns={"partnerISO": "exporter"})
    old = masses(settings["snapshot_id"], "bilateral")
    old = old[(old.reporterCode == KGZ) & (old.flowCode == "M") & old["product"].notna() & (old.period >= 201501)].rename(columns={"partnerISO": "exporter"})
    keys = ["exporter", "product", "period"]
    total = lambda d: d.groupby(keys).agg(t=("mass_t", lambda s: s.sum(min_count=1)), usd=("value_usd", "sum"))  # noqa: E731
    m = total(x).join(total(old), how="outer", lsuffix="_export", rsuffix="_import").reset_index()
    m["year"] = m.period // 100
    m.to_csv(OUT / "monthly_pairs.csv", index=False)
    # annual comparison on the months that both sides report
    both = m[m.t_export.notna() & m.t_import.notna()]
    annual = both.groupby(["exporter", "product", "year"]).agg(months=("period", "size"), export_kt=("t_export", lambda s: s.sum() / 1000), import_kt=("t_import", lambda s: s.sum() / 1000)).reset_index()
    annual["ratio"] = annual.import_kt / annual.export_kt
    annual.to_csv(OUT / "annual_ratio.csv", index=False)
    # how much of the Kyrgyz record has an exporter record next to it
    k = m[m.t_import.notna()].assign(has=lambda d: d.t_import.where(d.t_export.notna()))
    cover = k.groupby(["product", "year"]).agg(import_kt=("t_import", lambda s: s.sum() / 1000), with_exporter_kt=("has", lambda s: s.sum() / 1000)).reset_index()
    cover["share"] = cover.with_exporter_kt / cover.import_kt
    cover.to_csv(OUT / "coverage.csv", index=False)
    last = last_months(v["snapshot_id"])
    last.to_csv(OUT / "last_published_month.csv", index=False)
    # Kyrgyz imports in the new pull, next to the analysis snapshot
    a = new[new["product"].notna()].groupby(["product", "period"]).mass_t.sum(min_count=1) / 1000
    b = old.groupby(["product", "period"]).mass_t.sum(min_count=1) / 1000
    recent = pd.concat([a.rename("pull_2026_12_20_kt"), b[b.index.get_level_values("period") >= v["imports_window"]["start"]].rename("analysis_snapshot_kt")], axis=1).reset_index()
    recent.to_csv(OUT / "kgz_imports_recent.csv", index=False)
    crisis = crisis_2026(recent)
    crisis.to_csv(OUT / "crisis_2026.csv", index=False)
    log.info("mirror_kgz tables written to %s", OUT)
    return {"monthly": m, "annual": annual, "coverage": cover, "last": last, "recent": recent, "crisis": crisis}
