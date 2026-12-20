"""Load the modelling panel from Datasets/research.

Every observation carries the date it became public (`available_on`). An origin is the last
day of a month: at origin month M a value is visible only if `available_on` falls on or before
the end of M. Nothing here fills missing months.
"""
import numpy as np
import pandas as pd

from ETL.research import events as ev
from Utils.config import DATA, FIGURES, REPORTS

RESEARCH = DATA / "research"
MODELING = DATA / "modeling"


def sensitivity_spec(settings, name):
    """Pre-specified sensitivity definition from settings (modeling.sensitivities); None means the v1.0 run."""
    if name is None:
        return None
    specs = settings["modeling"].get("sensitivities", {})
    if name not in specs:
        raise KeyError(f"unknown sensitivity {name!r}; defined: {sorted(specs)}")
    spec = {"name": name, **specs[name]}
    if spec["kind"] == "combine":
        spec["parts"] = [sensitivity_spec(settings, part) for part in spec["parts"]]
    return spec


def parts_of(spec):
    """The elementary data changes of a sensitivity: itself, or the parts of a `combine`."""
    return [] if spec is None else spec["parts"] if spec["kind"] == "combine" else [spec]


def data_dir(name=None):
    """Directory of the modelling parquet files. v1.0 uses Datasets/modeling; a sensitivity never does."""
    return MODELING if name is None else MODELING / "sensitivity" / name


def report_dir(name=None):
    return REPORTS / "phase3" if name is None else REPORTS / "phase3" / "sensitivity" / name


def figure_dir(name=None):
    return FIGURES / "phase3" if name is None else FIGURES / "phase3" / "sensitivity" / name


def input_dir(settings, name=None):
    """Where a stage reads features and the raw forecast archive from. A drop_evaluation variant reuses the v1.0 files, or those of its `base`."""
    spec = sensitivity_spec(settings, name)
    return data_dir(spec.get("base")) if spec is not None and spec["kind"] == "drop_evaluation" else data_dir(name)


def rebuilds(spec):
    """True if the sensitivity changes the monthly data, so features and forecasts must be rebuilt."""
    return spec is not None and spec["kind"] in ("mask_months", "mask_flagged", "source_quantity", "combine")


def mask_spec(settings, name):
    """The data mask that applies to a sensitivity: its own, or that of the `base` it evaluates. None if the data are unchanged."""
    spec = sensitivity_spec(settings, name)
    if spec is not None and spec["kind"] == "drop_evaluation":
        spec = sensitivity_spec(settings, spec.get("base"))
    return spec if rebuilds(spec) else None


def masked_range(spec, series_id):
    """(start, end) months masked for a series under a mask_months sensitivity, else None."""
    if spec is None or spec["kind"] != "mask_months" or series_id not in spec["series"]:
        return None
    return pd.Timestamp(str(spec["start"]) + "-01"), pd.Timestamp(str(spec["end"]) + "-01")


def corrected_unit_values(spec, series_id):
    """Corrected unit values (by month) of a series under a source_quantity correction, else None."""
    for part in parts_of(spec):
        if part["kind"] == "source_quantity" and series_id in part["series"]:
            from Models import corrections
            return corrections.corrected(part)[series_id].unit_value_usd_t.dropna()
    return None


def apply_correction(monthly, spec):
    """Replace mass and supplier columns by their corrected values. A month that had no usable mass becomes visible from its own release date."""
    from Models import corrections
    m = monthly.copy()
    for sid, new in corrections.corrected(spec).items():
        rows = m.index[(m.series_id == sid) & m.month.isin(new.index)]
        values = new.reindex(m.loc[rows, "month"])
        for col in ("hhi_12m", "largest_supplier_share", "russia_share"):
            m.loc[rows, col] = values[col].to_numpy()
        fixed = values.import_mass_t.notna().to_numpy()
        m.loc[rows[fixed], "import_mass_t"] = values.import_mass_t.to_numpy()[fixed]
        m.loc[rows[fixed], "available_on"] = pd.to_datetime(m.loc[rows[fixed], "first_released"]).astype("datetime64[ns]")
    return m


def apply_mask(monthly, spec):
    """Apply a data change. A mask makes months missing (mass NaN, no release date); nothing is imputed. A correction reads the mass from another reported field."""
    if not rebuilds(spec):
        return monthly
    if spec["kind"] == "combine":
        for part in spec["parts"]:
            monthly = apply_mask(monthly, part)
        return monthly
    if spec["kind"] == "source_quantity":
        return apply_correction(monthly, spec)
    m = monthly.copy()
    if spec["kind"] == "mask_flagged":  # every observed month carrying the quality flag, or below min_tonnes
        hit = m[spec["flag"]].fillna(False).astype(bool) | (m.import_mass_t < spec.get("min_tonnes", 0))
        hit &= m.import_mass_t.notna() & (True if spec["series"] == "all" else m.series_id.isin(spec["series"]))
    else:
        hit = pd.Series(False, index=m.index)
        for sid in spec["series"]:
            start, end = masked_range(spec, sid)
            hit |= (m.series_id == sid) & (m.month >= start) & (m.month <= end)
    m.loc[hit, ["import_mass_t", "hhi_12m", "largest_supplier_share", "russia_share"]] = np.nan
    m.loc[hit, "available_on"] = pd.NaT
    return m


def drop_from_evaluation(frame, spec):
    """Variant B: set evaluation False for the named series (frame has series_id and evaluation)."""
    if spec is None or spec["kind"] != "drop_evaluation":
        return frame
    f = frame.copy()
    f.loc[f.series_id.isin(spec["series"]), "evaluation"] = False
    return f


def origin_end(month):
    """Last moment of an origin month."""
    return pd.Timestamp(month) + pd.offsets.MonthBegin(1) - pd.Timedelta(microseconds=1)


def series_table(settings):
    """Target series with tier, importer type and dependence. One row per (iso3, product_group)."""
    m = settings["modeling"]
    cov = pd.read_csv(RESEARCH / "country_product_coverage.csv")
    cov = cov[cov.product_group.isin(m["products"].values()) & cov.quality_tier.isin(m["tiers"]["training"])]
    elig = pd.read_csv(REPORTS / "series_eligibility.csv").drop_duplicates(["iso3", "product_group"])
    out = cov[["iso3", "country", "product_group", "quality_tier", "median_lag_days_2021_on"]].merge(
        elig[["iso3", "product_group", "importer_type_provisional"]], on=["iso3", "product_group"], how="left")
    out["evaluation"] = out.quality_tier.isin(m["tiers"]["evaluation"])
    out["series_id"] = out.iso3 + ":" + out.product_group
    return out.sort_values(["product_group", "iso3"]).reset_index(drop=True)


def monthly_panel(settings, series=None, sensitivity=None):
    """Monthly rows for the target series: mass, release date, supplier structure, unit value."""
    series = series if series is not None else series_table(settings)
    cols = ["iso3", "product_group", "month", "import_mass_t", "first_released", "uv_relative", "hhi_12m",
            "largest_supplier_share", "russia_share", "data_status"]
    mask = mask_spec(settings, sensitivity)
    cols += sorted({part["flag"] for part in parts_of(mask) if "flag" in part})
    m = pd.read_parquet(RESEARCH / "petroleum_imports_monthly.parquet", columns=cols)
    m = m.merge(series[["iso3", "product_group", "series_id"]], on=["iso3", "product_group"])
    m["month"] = pd.to_datetime(m.month).astype("datetime64[ns]")
    m["available_on"] = pd.to_datetime(m.first_released).astype("datetime64[ns]")
    m.loc[m.import_mass_t.isna(), "available_on"] = pd.NaT
    m = m.sort_values(["series_id", "month"]).reset_index(drop=True)
    return apply_mask(m, mask)


def external_panel(settings):
    """Monthly external indicators, wide by (iso3 or global) and month, lagged by their release delay.

    The value stored at month t is what was public at the end of month t.
    """
    lags = settings["modeling"]["external_lag_months"]
    e = pd.read_parquet(RESEARCH / "external_indicators_monthly.parquet")
    e = e[e.indicator.isin(lags)]
    e["month"] = pd.to_datetime(e.month).astype("datetime64[ns]")
    shifted = e.month.dt.to_period("M") + e.indicator.map(lags).astype(int)
    e["month"] = shifted.dt.to_timestamp().astype("datetime64[ns]")
    e["key"] = np.where(e.scope == "global", "GLOBAL", e.iso3)
    return e.pivot_table(index=["key", "month"], columns="indicator", values="value").reset_index()


def event_table(settings, monthly):
    """Shock events touching each modelled series, with the date each became public."""
    events = ev.load_events()
    panel = monthly[["iso3", "product_group"]].drop_duplicates()
    touched = ev.expand(events, monthly.rename(columns={"import_mass_t": "import_mass_t"}), panel)
    cols = ["event_id", "start_date", "end_date", "announced_date", "role", "end_basis"]
    out = touched.merge(events[cols], on=["event_id", "role"])
    out["public_on"] = out.announced_date.fillna(out.start_date)
    return out
