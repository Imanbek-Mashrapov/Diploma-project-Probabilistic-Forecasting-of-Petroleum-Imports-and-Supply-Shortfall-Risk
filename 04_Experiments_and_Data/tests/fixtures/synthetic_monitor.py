"""SYNTHETIC test fixture for the risk monitor. Not research data and never a research result.

`build(root)` writes a small, deterministic (seeded) copy of every file the monitor reads, with the same
columns and types as the real Phase 2/3 outputs:

    root/data/research/VERSION.json                     dataset_version "SYNTHETIC-TEST", synthetic: true
    root/data/research/petroleum_imports_monthly.parquet
    root/data/research/petroleum_imports_bilateral.parquet
    root/data/research/country_product_coverage.csv
    root/data/modeling/forecasts.parquet                 quantiles q025<=q100<=q500<=q900<=q975, p_shortfall in [0, 1]
    root/data/modeling/features.parquet
    root/reports/series_eligibility.csv
    root/reports/phase3/tables/accuracy.csv

Country names carry the prefix "SYNTHETIC". The series include absent months (NaN mass, never 0), a month
released after the origin (to test as-of visibility) and a series without any shortfall probability.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

MODEL = "lgbm_global"
TASKS = {"m1": 1, "m3": 3, "m6": 6, "sum3": 3}
SERIES = [  # iso3, product_group, tier, level (t/month), country
    ("KGZ", "gasoline", "Tier 1", 30000.0, "SYNTHETIC Kyrgyzstan"),
    ("KGZ", "middle_incl_blends", "Tier 1", 45000.0, "SYNTHETIC Kyrgyzstan"),
    ("ARM", "gasoline", "Tier 1", 20000.0, "SYNTHETIC Armenia"),
    ("KAZ", "gasoline", "Tier 2", 90000.0, "SYNTHETIC Kazakhstan"),
]
MONTHS = pd.date_range("2019-01-01", "2026-08-01", freq="MS")
ORIGINS = pd.date_range("2024-01-01", "2026-09-01", freq="MS")
GAP = (pd.Timestamp("2022-04-01"), pd.Timestamp("2022-06-01"))    # KGZ gasoline: reporting interruption
NO_PROB_SERIES = "KAZ:gasoline"                                      # p_shortfall all NaN -> status "unknown"
RELEASE_LAG_DAYS = 60


def _monthly(rng):
    rows = []
    for iso3, pg, _, level, _ in SERIES:
        season = 1 + 0.15 * np.sin(2 * np.pi * (MONTHS.month - 4) / 12)
        mass = level * season * np.exp(rng.normal(0, 0.08, len(MONTHS)))
        for m, x in zip(MONTHS, mass):
            gap = iso3 == "KGZ" and pg == "gasoline" and GAP[0] <= m <= GAP[1]
            end = m + pd.offsets.MonthEnd(0)
            rows.append({"iso3": iso3, "product_group": pg, "month": m, "period": m.year * 100 + m.month,
                         "import_mass_t": np.nan if gap else float(x),
                         "first_released": pd.NaT if gap else end + pd.Timedelta(days=RELEASE_LAG_DAYS),
                         "uv_relative": float(rng.normal(1, 0.05)), "hhi_12m": 0.85 if iso3 == "KGZ" else 0.4,
                         "largest_supplier_share": 0.92 if iso3 == "KGZ" else 0.55,
                         "russia_share": 0.92 if iso3 == "KGZ" else 0.3,
                         "data_status": "reporting_interruption" if gap else "observed"})
    m = pd.DataFrame(rows)
    m["first_released"] = pd.to_datetime(m.first_released).astype("datetime64[ns]")
    return m


def _bilateral(monthly):
    shares = {"KGZ": [("RUS", "Russian Federation", 0.92), ("KAZ", "Kazakhstan", 0.06), ("BLR", "Belarus", 0.02)],
              "ARM": [("RUS", "Russian Federation", 0.6), ("GEO", "Georgia", 0.4)],
              "KAZ": [("RUS", "Russian Federation", 0.55), ("BLR", "Belarus", 0.45)]}
    groups = {"gasoline": ["gasoline"], "middle_incl_blends": ["middle_heavy", "biodiesel_blend"]}
    rows = []
    for r in monthly[monthly.import_mass_t.notna()].itertuples():
        for g in groups[r.product_group]:
            part = 1.0 if len(groups[r.product_group]) == 1 else (0.8 if g == "middle_heavy" else 0.2)
            for iso, name, s in shares[r.iso3]:
                rows.append({"iso3": r.iso3, "product_group": g, "partner_iso": iso, "partner_name": name,
                             "import_mass_t": r.import_mass_t * part * s, "month": r.month})
    return pd.DataFrame(rows)


def _forecasts(rng, monthly):
    rows, feats = [], []
    for iso3, pg, _, level, _ in SERIES:
        sid = f"{iso3}:{pg}"
        hist = monthly[(monthly.iso3 == iso3) & (monthly.product_group == pg)].set_index("month").import_mass_t
        for o in ORIGINS:
            end = o + pd.offsets.MonthEnd(0)
            visible = hist[(hist.index + pd.offsets.MonthEnd(0) + pd.Timedelta(days=RELEASE_LAG_DAYS) <= end) & hist.notna()]
            base = float(visible.tail(12).mean())
            for task, h in TASKS.items():
                med = base * (3 if task == "sum3" else 1) * float(np.exp(rng.normal(0, 0.05)))
                spread = np.sort(rng.uniform(0.05, 0.4, 2))
                q = [med * np.exp(-spread[1] * 1.6), med * np.exp(-spread[0] * 1.3), med, med * np.exp(spread[0] * 1.3), med * np.exp(spread[1] * 1.6)]
                p = np.nan if sid == NO_PROB_SERIES or task != "sum3" else float(rng.uniform(0, 1))
                rc = np.nan if np.isnan(p) or o.month % 4 == 0 else float(np.clip(p * 0.6, 0, 1))  # some origins lack the recalibrated value
                rows.append({"origin": o, "series_id": sid, "task": task, "model": MODEL, "target_month": o + pd.DateOffset(months=h),
                             "q025_t": q[0], "q100_t": q[1], "q500_t": q[2], "q900_t": q[3], "q975_t": q[4],
                             "p_short_75": p, "p_short_70": np.nan if np.isnan(p) else p * 0.8, "p_short_80": np.nan if np.isnan(p) else min(1.0, p * 1.2),
                             "p_short_75_rc": rc, "p_short_70_rc": np.nan if np.isnan(rc) else rc * 0.8, "p_short_80_rc": np.nan if np.isnan(rc) else min(1.0, rc * 1.2),
                             "conformal_ok": bool(o >= pd.Timestamp("2025-01-01")), "rules_version": "SYNTHETIC"})
                last_seen = visible.index.max()
                feats.append({"origin": o, "series_id": sid, "task": task, "baseline_asof": base * 3,
                              "hhi_12m": 0.85 if iso3 == "KGZ" else 0.4, "largest_supplier_share": 0.92 if iso3 == "KGZ" else 0.55,
                              "since_last": int((o.year - last_seen.year) * 12 + o.month - last_seen.month)})
    return pd.DataFrame(rows), pd.DataFrame(feats)


def build(root, seed=0):
    """Write the synthetic tree under root and return the paths (a dict). Deterministic for a given seed."""
    root = Path(root)
    research, modeling, reports = root / "data" / "research", root / "data" / "modeling", root / "reports"
    for d in (research, modeling, reports / "phase3" / "tables"):
        d.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    monthly = _monthly(rng)
    monthly.to_parquet(research / "petroleum_imports_monthly.parquet", index=False)
    _bilateral(monthly).to_parquet(research / "petroleum_imports_bilateral.parquet", index=False)
    cov = pd.DataFrame([{"iso3": i, "country": c, "product_group": pg, "quality_tier": t, "median_lag_days_2021_on": RELEASE_LAG_DAYS}
                        for i, pg, t, _, c in SERIES])
    cov.to_csv(research / "country_product_coverage.csv", index=False)
    pd.DataFrame([{"iso3": i, "product_group": pg, "importer_type_provisional": "import_dependent", "eligible": True, "core": True}
                  for i, pg, _, _, _ in SERIES]).to_csv(reports / "series_eligibility.csv", index=False)
    fc, feats = _forecasts(rng, monthly)
    fc.to_parquet(modeling / "forecasts.parquet", index=False)
    feats.to_parquet(modeling / "features.parquet", index=False)
    pd.DataFrame([{"task": t, "model": mdl, "MASE": float(rng.uniform(0.7, 1.3)), "pinball": float(rng.uniform(0.2, 0.4)),
                   "cover80": 0.8, "cover95": 0.95, "width80": 5.0, "n": 100}
                  for t in TASKS for mdl in (MODEL, "snaive", "ets")]).to_csv(reports / "phase3" / "tables" / "accuracy.csv", index=False)
    (research / "VERSION.json").write_text(json.dumps({
        "dataset_version": "SYNTHETIC-TEST", "comtrade_snapshot": "SYNTHETIC", "synthetic": True,
        "note": "Synthetic monitor test fixture (tests/fixtures/synthetic_monitor.py). Not research data."}, indent=1), encoding="utf-8")
    return {"root": root, "research": research, "modeling": modeling, "reports": reports}
