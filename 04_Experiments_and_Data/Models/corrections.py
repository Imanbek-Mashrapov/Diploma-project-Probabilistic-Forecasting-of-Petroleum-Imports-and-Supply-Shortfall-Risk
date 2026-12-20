"""Source-based data corrections for exploratory sensitivities (decision log 2026-12-20, E7).

`source_quantity`: the mass of some customs rows is read from another quantity field of the same row, because the field labelled net weight does not hold a
reported mass. The corrected number is always one the reporter supplied; nothing is estimated, scaled or filled. Raw and research files are read, never written.
"""
import logging

import pandas as pd

from ETL.preprocessing import cleaning
from ETL.research import datasets
from Utils.config import DATA, load_settings

log = logging.getLogger(__name__)
PARTS = {"middle_incl_blends": ["middle_heavy", "biodiesel_blend"], "gasoline": ["gasoline"]}
FIELDS = ("altQty", "grossWgt")
COLUMNS = ["import_mass_t", "unit_value_usd_t", "hhi_12m", "largest_supplier_share", "russia_share"]
_CACHE = {}


def period(text):
    return int(str(text).replace("-", ""))


def rule_rows(raw, iso3, hs_code, rule):
    """Partner rows of one reporter, HS line and rule window with the mass (t) from the named field."""
    if rule["field"] not in FIELDS:
        raise ValueError(f"unknown quantity field {rule['field']!r}")
    r = raw[(raw.reporterISO == iso3) & (raw.flowCode == "M") & (raw.partnerCode != 0) & (raw.cmdCode.astype(str) == str(hs_code)) & raw.period.astype(int).between(period(rule["start"]), period(rule["end"]))]
    kg = pd.to_numeric(r[rule["field"]], errors="coerce")
    if r.empty or (kg > 0).mean() < 0.99:
        raise ValueError(f"{iso3} {hs_code}: field {rule['field']} is not reported in every row")
    return pd.DataFrame({"partner_code": r.partnerCode, "period": r.period.astype(int), "mass_t": (kg / 1000).where(kg > 0)})


def correct_series(spec, series_id, raw, bilateral, bands):
    """Corrected monthly columns of one series. Mass and unit value for the corrected months; supplier columns also for the eleven months after them (12-month HHI)."""
    iso3, product = series_id.split(":")
    hs = str(spec["hs_codes"][product])
    rows = pd.concat([rule_rows(raw, iso3, hs, rule) for rule in spec["rules"]], ignore_index=True)
    b = bilateral[(bilateral.iso3 == iso3) & bilateral.product_group.isin(PARTS[product])].copy()
    start, end = rows.period.min(), rows.period.max()
    fix = b.period.between(start, end) & (b.hs_codes == hs)
    merged = b.loc[fix, ["partner_code", "period"]].merge(rows, how="left", on=["partner_code", "period"], validate="one_to_one", indicator=True)
    if fix.sum() != len(rows) or not (merged._merge == "both").all():
        raise ValueError(f"{series_id}: raw and research partner rows do not match")
    b.loc[fix, "import_mass_t"] = merged.mass_t.to_numpy()
    total = b[b.period.between(start, end)].groupby("period").agg(import_mass_t=("import_mass_t", lambda s: s.sum(min_count=1)), value=("import_value_usd", "sum"))
    total["unit_value_usd_t"] = total.value / total.import_mass_t
    low, high = bands[product]
    if not total.unit_value_usd_t.between(low, high).all():
        raise ValueError(f"{series_id}: corrected unit values leave the plausible band {low}-{high}")
    conc = datasets.supplier_concentration(b)
    conc = conc[conc.product_group == product].set_index("period")[["hhi_12m", "largest_supplier_share", "russia_share"]]
    last = int((pd.Period(str(end), "M") + 11).strftime("%Y%m"))
    out = conc[(conc.index >= start) & (conc.index <= last)].join(total[["import_mass_t", "unit_value_usd_t"]], how="outer")
    out.index = pd.to_datetime(out.index.astype(str), format="%Y%m").astype("datetime64[ns]")
    log.info("%s: %d partner rows, %d months corrected, unit value USD %.0f-%.0f per tonne", series_id, len(rows), len(total), total.unit_value_usd_t.min(), total.unit_value_usd_t.max())
    return out[COLUMNS]


def corrected(spec):
    """{series_id: corrected monthly columns indexed by month} for a source_quantity specification."""
    if spec["name"] not in _CACHE:
        raw = cleaning.load_deduped_bilateral()
        bilateral = pd.read_parquet(DATA / "research" / "petroleum_imports_bilateral.parquet")
        bands = load_settings()["quality"]["unit_value_usd_per_t"]
        _CACHE[spec["name"]] = {sid: correct_series(spec, sid, raw, bilateral, bands) for sid in spec["series"]}
    return _CACHE[spec["name"]]


PEERS = ["CHE", "LUX", "MDA", "MKD", "PRY"]  # evaluation economies whose net weights are reported, for a plausible unit-value level


def evidence(spec, start=2015):
    """Unit value (USD per tonne) implied by each quantity field of the corrected rows, by product and year, next to importers that report their net weight."""
    raw = cleaning.load_deduped_bilateral()
    raw = raw[(raw.flowCode == "M") & (raw.partnerCode != 0)].assign(year=lambda d: d.period.astype(int) // 100, cmd=lambda d: d.cmdCode.astype(str))
    raw = raw[raw.year >= start]
    out = []
    for product, hs in spec["hs_codes"].items():
        iso3 = spec["series"][0].split(":")[0]
        g = raw[(raw.reporterISO == iso3) & (raw.cmd == str(hs))]
        peers = raw[raw.reporterISO.isin(PEERS) & (raw.cmd == str(hs)) & (raw.netWgt > 0) & ~raw.isNetWgtEstimated.fillna(False).astype(bool)]
        level = peers.groupby(["reporterISO", "year"]).agg(v=("primaryValue", "sum"), kg=("netWgt", "sum")).eval("v / kg * 1000").groupby("year").median()
        for year, x in g.groupby("year"):
            v = x.primaryValue.sum()
            uv = lambda kg: v / kg * 1000 if kg > 0 else float("nan")  # noqa: E731
            field = next((r["field"] for r in spec["rules"] if int(str(r["start"])[:4]) <= year <= int(str(r["end"])[:4])), "netWgt")
            est = x.isNetWgtEstimated.fillna(False).astype(bool)
            out.append({"product_group": product, "year": year, "value_usd_m": v / 1e6, "share_value_net_weight_estimated": x.primaryValue[est].sum() / v, "uv_quantity_used_in_v1": uv(x.qty.where(x.netWgt.fillna(0) <= 0, x.netWgt).sum()),
                        "uv_altqty_as_kg": uv(x.altQty.fillna(0).sum()) if field == "altQty" else float("nan"), "uv_gross_weight": uv(x.grossWgt.fillna(0).sum()), "uv_peers_reported": level.get(year), "field_used": field,
                        "corrected_kt": (x[field].sum() if field != "netWgt" else float("nan")) / 1e6})
    return pd.DataFrame(out)
