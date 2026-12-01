"""Monitor API on the SYNTHETIC fixture (tests/fixtures/synthetic_monitor.py). Runs on a fresh clone, no model training.

The numbers here are synthetic and say nothing about the research results.
"""
import pandas as pd
import pytest

pytestmark = [pytest.mark.api, pytest.mark.unit]


def test_health_is_ok_and_flags_synthetic_data(api):
    r = api.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok" and body["latest_origin"] == "2026-09" and body["model"] == "lgbm_global"
    assert body["synthetic"] is True and body["dataset_version"] == "SYNTHETIC-TEST"


def test_live_needs_no_data(api):
    assert api.get("/live").json() == {"status": "alive"}


def test_series_listing(api):
    s = api.get("/series").json()
    assert {(x["iso3"], x["product"]) for x in s} == {("KGZ", "gasoline"), ("KGZ", "distillates"), ("ARM", "gasoline"), ("KAZ", "gasoline")}
    assert all(x["country"].startswith("SYNTHETIC") for x in s)
    assert {x["iso3"]: x["evaluated"] for x in s if x["product"] == "gasoline"} == {"KGZ": True, "ARM": True, "KAZ": False}


def test_risk_probabilities_in_unit_interval_sorted_and_banded(api):
    body = api.get("/risk").json()
    rows = body["rows"]
    assert body["origin"] == "2026-09" and len(rows) == 4
    p = [x["p_shortfall"] for x in rows if x["p_shortfall"] is not None]
    assert p and all(0 <= v <= 1 for v in p) and p == sorted(p, reverse=True)
    for x in rows:
        for k in ("p_shortfall_raw", "p_shortfall_70", "p_shortfall_80"):
            assert x[k] is None or 0 <= x[k] <= 1
        assert x["low80_t"] <= x["median_t"] <= x["high80_t"]
    assert {x["status"] for x in rows} <= {"green", "amber", "red", "unknown"}


def test_risk_bands_follow_settings(api):
    from src.monitor import service as svc
    b = svc.settings()["monitor"]["risk_bands"]
    for x in api.get("/risk").json()["rows"]:
        p = x["p_shortfall"]
        want = "unknown" if p is None else "red" if p >= b["red"] else "amber" if p >= b["amber"] else "green"
        assert x["status"] == want


def test_missing_probability_is_unknown_not_zero(api):
    kaz = next(x for x in api.get("/risk").json()["rows"] if x["iso3"] == "KAZ")
    assert kaz["p_shortfall"] is None and kaz["status"] == "unknown"


def test_raw_probability_used_when_recalibrated_is_missing(api):
    # origin 2024-04: month % 4 == 0, so the fixture has no recalibrated value there
    rows = api.get("/risk", params={"origin": "2024-04"}).json()["rows"]
    kgz = next(x for x in rows if x["iso3"] == "KGZ" and x["product"] == "gasoline")
    assert kgz["recalibrated"] is False and kgz["p_shortfall"] == kgz["p_shortfall_raw"]


def test_forecast_quantiles_ordered(api):
    body = api.get("/forecast/KGZ/gasoline").json()
    assert {f["task"] for f in body["forecasts"]} == {"m1", "m3", "m6", "sum3"}
    for f in body["forecasts"]:
        assert f["q025_t"] <= f["q100_t"] <= f["q500_t"] <= f["q900_t"] <= f["q975_t"]
        assert (f["p_shortfall"] is None) == (f["task"] != "sum3")


def test_forecast_targets_are_after_origin(api):
    body = api.get("/forecast/KGZ/distillates", params={"origin": "2025-02"}).json()
    assert body["origin"] == "2025-02"
    assert all(f["target_month"] > body["origin"] for f in body["forecasts"])


def test_history_respects_release_dates_no_future_leakage(api):
    """A month is public at the origin only if it was released by the origin's month end."""
    from tests.fixtures.synthetic_monitor import RELEASE_LAG_DAYS
    body = api.get("/forecast/ARM/gasoline", params={"origin": "2024-03"}).json()
    end = pd.Timestamp("2024-03-31 23:59:59")
    for h in body["history"]:
        released = pd.Timestamp(h["month"] + "-01") + pd.offsets.MonthEnd(0) + pd.Timedelta(days=RELEASE_LAG_DAYS)
        assert h["public_at_origin"] == (released <= end)
    assert any(not h["public_at_origin"] for h in body["history"]), "months released after the origin must be marked"
    assert all(h["month"] <= "2024-03" for h in body["history"] if h["public_at_origin"])


def test_missing_months_stay_missing(api):
    body = api.get("/forecast/KGZ/gasoline", params={"origin": "2024-01"}).json()
    gap = {h["month"]: h for h in body["history"] if "2022-04" <= h["month"] <= "2022-06"}
    assert set(gap) == {"2022-04", "2022-05", "2022-06"}
    assert all(h["mass_t"] is None and not h["public_at_origin"] for h in gap.values())
    assert all(h["mass_t"] is None or h["mass_t"] > 0 for h in body["history"])


def test_supplier_shares(api):
    body = api.get("/suppliers/KGZ/gasoline").json()
    s = body["suppliers"]
    assert abs(sum(x["share"] for x in s) - 1) < 1e-9 and s[0]["iso3"] == "RUS"
    assert s == sorted(s, key=lambda x: -x["share"])
    assert body["window"] == "2025-09 to 2026-08"


def test_distillate_suppliers_pool_both_hs_groups(api):
    s = api.get("/suppliers/KGZ/distillates", params={"months": 3}).json()["suppliers"]
    assert abs(sum(x["share"] for x in s) - 1) < 1e-9


def test_events_come_from_the_sourced_calendar(api):
    ev = api.get("/events/KGZ").json()
    assert "KGZ_2026_SUPPLY_CRISIS" in {e["event_id"] for e in ev}
    assert [e["start"] for e in ev] == sorted(e["start"] for e in ev)


def test_performance_table(api):
    rows = api.get("/performance").json()
    assert {r["model"] for r in rows} == {"lgbm_global", "snaive", "ets"} and all(r["MASE"] > 0 for r in rows)


@pytest.mark.parametrize("path", ["/forecast/XXX/gasoline", "/forecast/KGZ/gasoline?origin=1999-01", "/suppliers/ZZZ/gasoline",
                                  "/risk?origin=2030-01"])
def test_unknown_inputs_return_404(api, path):
    r = api.get(path)
    assert r.status_code == 404 and "detail" in r.json()


@pytest.mark.parametrize("path", ["/forecast/KGZ/diesel", "/forecast/KG/gasoline", "/risk?origin=2024-3", "/risk?origin=2024-13",
                                  "/suppliers/KGZ/gasoline?months=0", "/suppliers/KGZ/gasoline?months=61", "/events/K1Z"])
def test_invalid_inputs_return_422(api, path):
    assert api.get(path).status_code == 422


def test_missing_artifact_returns_503_with_diagnostics(synthetic_monitor, monkeypatch, tmp_path):
    from fastapi.testclient import TestClient
    from src.modeling import panel as pn
    from src.monitor import service as svc
    from src.monitor.api import app
    monkeypatch.setattr(pn, "MODELING", tmp_path)   # an empty directory: no forecasts, no features
    svc.clear_caches()
    try:
        c = TestClient(app)
        for path in ("/health", "/risk", "/forecast/KGZ/gasoline"):
            r = c.get(path)
            assert r.status_code == 503, path
            body = r.json()
            assert any(m["artifact"] == "forecasts" and m["produced_by"] for m in body["missing"])
        assert c.get("/live").status_code == 200
    finally:
        svc.clear_caches()


@pytest.mark.smoke
def test_openapi_documents_every_endpoint(api):
    paths = set(api.get("/openapi.json").json()["paths"])
    assert {"/health", "/live", "/series", "/risk", "/forecast/{iso3}/{product}", "/suppliers/{iso3}/{product}",
            "/events/{iso3}", "/performance"} <= paths


@pytest.mark.smoke
def test_api_integration_flow(api):
    """The dashboard's call sequence: health -> risk -> series -> forecast/suppliers/events for the top series."""
    assert api.get("/health").status_code == 200
    top = api.get("/risk").json()["rows"][0]
    product = top["product"]
    assert any(s["iso3"] == top["iso3"] and s["product"] == product for s in api.get("/series").json())
    for path in (f"/forecast/{top['iso3']}/{product}", f"/suppliers/{top['iso3']}/{product}", f"/events/{top['iso3']}"):
        assert api.get(path).status_code == 200, path
