"""Source-based corrections (decision log 2026-12-20, E7): the mass comes from another reported field of the same row, never from an estimate."""
import pandas as pd
import pytest

from Models import corrections as co, panel as pn

pytestmark = pytest.mark.unit
RULE = {"start": "2020-01", "end": "2020-02", "field": "altQty"}


def _raw(alt=(850000.0, 1700000.0)):
    return pd.DataFrame({"reporterISO": "BOL", "flowCode": "M", "partnerCode": [32, 32], "cmdCode": "271019", "period": [202001, 202002], "netWgt": [1000.0, 2000.0], "altQty": alt,
                         "grossWgt": 0.0, "primaryValue": [6e5, 1.2e6]})


def test_mass_is_read_from_the_named_field_and_not_scaled():
    r = co.rule_rows(_raw(), "BOL", "271019", RULE)
    assert r.mass_t.tolist() == [850.0, 1700.0] and r.period.tolist() == [202001, 202002]


def test_a_field_that_is_not_reported_is_refused():
    with pytest.raises(ValueError):
        co.rule_rows(_raw(), "BOL", "271019", {**RULE, "field": "grossWgt"})
    with pytest.raises(ValueError):
        co.rule_rows(_raw(), "BOL", "271019", {**RULE, "field": "primaryValue"})  # value is never a source of mass


def test_combined_change_corrects_one_series_and_masks_another(monkeypatch):
    months = pd.date_range("2020-01-01", periods=3, freq="MS")
    new = pd.DataFrame({"import_mass_t": [850.0, 1700.0, None], "unit_value_usd_t": [700.0, 700.0, None], "hhi_12m": 0.2, "largest_supplier_share": 0.4, "russia_share": 0.0}, index=months)
    monkeypatch.setattr(co, "corrected", lambda spec: {"BOL:middle_incl_blends": new})
    m = pd.concat([pd.DataFrame({"series_id": s, "month": months, "import_mass_t": [1.0, None, 3.0], "first_released": "2020-06-01", "available_on": pd.Timestamp("2020-06-01"), "hhi_12m": 0.9,
                                 "largest_supplier_share": 0.9, "russia_share": 0.0, "flag_uv_high": [True, False, False]}) for s in ("BOL:middle_incl_blends", "AZE:gasoline")], ignore_index=True)
    spec = {"name": "x", "kind": "combine", "series": ["BOL:middle_incl_blends", "AZE:gasoline"],
            "parts": [{"name": "a", "kind": "source_quantity", "series": ["BOL:middle_incl_blends"]}, {"name": "b", "kind": "mask_flagged", "series": ["AZE:gasoline"], "flag": "flag_uv_high"}]}
    out = pn.apply_mask(m, spec)
    bol, aze = (out[out.series_id == s].reset_index(drop=True) for s in ("BOL:middle_incl_blends", "AZE:gasoline"))
    assert bol.import_mass_t.tolist() == [850.0, 1700.0, 3.0] and bol.available_on.notna().all() and (bol.hhi_12m == 0.2).all()
    assert pd.isna(aze.import_mass_t[0]) and pd.isna(aze.available_on[0]) and aze.import_mass_t[2] == 3.0
    assert m.import_mass_t[0] == 1.0  # the input frame is not changed
    assert pn.corrected_unit_values(spec, "BOL:middle_incl_blends").tolist() == [700.0, 700.0] and pn.corrected_unit_values(spec, "AZE:gasoline") is None
