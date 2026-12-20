"""Tests for the Phase 3 modelling code: leakage rules, calibration and metrics. No built data needed."""
import numpy as np
import pandas as pd
import pytest

from Models import backtest, calibrate, metrics as mt, panel as pn
from Models.features import _baseline, _seasonal_scale, _window_mean

pytestmark = pytest.mark.unit


def test_origin_end_is_last_moment_of_month():
    end = pn.origin_end(pd.Timestamp("2024-02-01"))
    assert end < pd.Timestamp("2024-03-01") and end > pd.Timestamp("2024-02-29 23:59:59")


def test_training_rows_never_include_unreleased_targets():
    feats = pd.DataFrame({
        "origin": pd.to_datetime(["2023-01-01", "2023-02-01", "2023-03-01", "2023-01-01"]),
        "series_id": ["A:g"] * 4, "iso3": ["A"] * 4, "target_month": pd.to_datetime(["2023-04-01"] * 4),
        "target_available_on": pd.to_datetime(["2023-03-15", "2023-06-01", "2023-02-01", pd.NaT]),
        "target": [0.1, 0.2, 0.3, np.nan]})
    rows = backtest.training_rows(feats, pd.Timestamp("2023-03-01"), pd.DataFrame())
    # origin 2023-03 is not before the refit origin; the 2023-02 row is released only in June; NaN targets drop
    assert list(rows.target) == [0.1]


def test_window_mean_and_baseline_skip_missing_years():
    v = np.arange(48, dtype=float)
    v[47 - 12] = np.nan  # break the window one year back
    assert np.isnan(_window_mean(v, 35))
    assert _baseline(v, 47, 3) == pytest.approx(np.mean([_window_mean(v, 23), _window_mean(v, 11)]))


def test_seasonal_scale_needs_enough_pairs():
    assert np.isnan(_seasonal_scale(np.arange(15, dtype=float)))
    assert _seasonal_scale(np.arange(30, dtype=float)) == 12


def test_cdf_is_monotone_and_matches_quantiles():
    q = np.array([[-2, -1, 0, 1, 2]] * 5, dtype=float)
    x = np.array([-3, -1, 0, 1, 3], dtype=float)
    p = calibrate.cdf(q, x)
    assert np.all(np.diff(p) > 0)
    assert p[1] == pytest.approx(0.1) and p[2] == pytest.approx(0.5) and p[3] == pytest.approx(0.9)


def test_conformal_widens_intervals_that_undercover():
    origins = pd.date_range("2021-01-01", periods=30, freq="MS")
    rows = []
    for o in origins:
        for k in range(3):
            rows.append({"model": "m", "task": "m1", "origin": o, "series_id": f"S{k}",
                         "q025": -0.2, "q100": -0.1, "q500": 0.0, "q900": 0.1, "q975": 0.2})
    f = pd.DataFrame(rows)
    feats = f[["origin", "series_id", "task"]].assign(target=np.tile([0.5, -0.5, 0.0], 30), target_available_on=f.origin)
    out = calibrate.conformalise(f, feats, window=24, min_scores=30)
    last = out[out.origin == origins[-1]].iloc[0]
    assert last.conformal_ok and last.q900_c >= 0.5 and last.q100_c <= -0.5
    first = out[out.origin == origins[0]].iloc[0]
    assert not first.conformal_ok and first.q900_c == 0.1


def test_hln_detects_a_clear_improvement():
    rng = np.random.default_rng(0)
    d = -0.5 + rng.normal(0, 0.3, 60)
    assert mt.hln_test(d, 3)["p_one_sided"] < 0.01
    assert mt.hln_test(-d, 3)["p_one_sided"] > 0.99


def test_holm_adjusts_in_order():
    adj = mt.holm([0.01, 0.04, 0.03, 0.5])
    assert adj[0] == pytest.approx(0.04) and adj[2] == pytest.approx(0.09) and adj[1] == pytest.approx(0.09) and adj[3] == 0.5


def test_recall_at_budget_and_pinball():
    y = np.array([1, 0, 0, 1, 0, 0, 0, 0, 0, 0])
    s = np.array([0.9, 0.8, 0.1, 0.2, 0, 0, 0, 0, 0, 0])
    assert mt.recall_at_budget(y, s, 0.2) == 0.5
    loss = mt.scaled_pinball(np.array([10.0]), np.array([[10.0] * 5]), np.array([2.0]))
    assert loss[0] == 0


def test_recalibration_uses_only_released_outcomes_and_keeps_order():
    origins = pd.date_range("2021-01-01", periods=30, freq="MS")
    rng = np.random.default_rng(0)
    rows, labels, feats = [], [], []
    for o in origins:
        for k in range(20):
            p = float(rng.uniform(0.05, 0.9))
            sid, tm = f"S{k}", o + pd.DateOffset(months=3)
            rows.append({"model": "m", "origin": o, "series_id": sid, "task": "sum3", "p_short_75": p, "p_short_70": p, "p_short_80": p})
            y = bool(rng.uniform() < p / 3)  # true risk is a third of the stated probability
            labels.append({"series_id": sid, "target_month": tm, "ratio": 0.5 if y else 1.0, "flag_75": y, "flag_70": y, "flag_80": y})
            # outcomes of the last 6 origins are released only far in the future
            avail = tm + pd.DateOffset(months=1) if o < origins[-6] else pd.Timestamp("2030-01-01")
            feats.append({"origin": o, "series_id": sid, "task": "sum3", "target_month": tm, "target_available_on": avail})
    out = calibrate.recalibrate(pd.DataFrame(rows), pd.DataFrame(feats), pd.DataFrame(labels), window=24, min_events=10,
                                freeze_at=origins[12])
    last = out[out.origin == origins[-1]].sort_values("p_short_75")
    assert last.p_short_75_rc.notna().all() and last.p_short_75_rc.is_monotonic_increasing
    assert last.p_short_75_rc.mean() < last.p_short_75.mean()  # overstated risk is pulled down
    assert out[out.origin < origins[12]].p_short_75_rcfix.isna().all()
    first = out[out.origin == origins[0]]
    assert first.p_short_75_rc.isna().all()  # no released outcomes yet -> no recalibrated value


def test_quantile_weights_sum_to_one_and_crps_matches_gaussian():
    from scipy.stats import norm
    w = mt.quantile_weights()
    assert w.sum() == pytest.approx(1.0) and np.all(w > 0)
    rng = np.random.default_rng(1)
    y = rng.normal(0, 1, 4000)
    q = np.tile(norm.ppf(mt.LEVELS), (len(y), 1))
    approx = mt.crps_from_quantiles(y, q).mean()
    exact = (y * (2 * norm.cdf(y) - 1) + 2 * norm.pdf(y) - 1 / np.sqrt(np.pi)).mean()  # closed-form N(0,1) CRPS
    # five levels leave the tails coarse: the approximation runs about 11% below the exact CRPS (good for ranking models, not for absolute levels)
    assert 0.85 * exact < approx < exact


def test_crps_is_zero_for_a_point_mass_and_grows_with_error():
    q = np.array([[5.0] * 5, [5.0] * 5])
    assert mt.crps_from_quantiles(np.array([5.0, 8.0]), q)[0] == 0
    # point mass at 5, outcome 8: pinball_i = tau_i * 3 at every level, so CRPS = 2 * 3 * sum(w * tau)
    assert mt.crps_from_quantiles(np.array([8.0]), q[:1])[0] == pytest.approx(2 * 3 * (mt.quantile_weights() * mt.LEVELS).sum())


def test_crossing_rate_and_hit_rates():
    q = np.array([[0, 1, 2, 3, 4], [0, 2, 1, 3, 4], [np.nan] * 5], dtype=float)
    assert mt.crossing_rate(q) == 0.5
    hits = mt.quantile_hit_rates(np.array([2.5, 2.5]), np.array([[0, 1, 2, 3, 4], [0, 1, 2, 3, 4]], dtype=float))
    assert list(hits) == [0, 0, 0, 1, 1]


def test_pit_of_calibrated_forecasts_is_roughly_uniform():
    from scipy.stats import norm
    rng = np.random.default_rng(2)
    y = rng.normal(0, 1, 5000)
    q = np.tile(norm.ppf(mt.LEVELS), (len(y), 1))
    share = mt.pit_counts(calibrate.cdf(q, y), 10)
    assert share.sum() == pytest.approx(1.0)
    assert share[0] + share[-1] == pytest.approx(0.2, abs=0.05)
    too_narrow = mt.pit_counts(calibrate.cdf(q, 3 * y), 10)  # outcomes spread wider than forecast: U shape
    assert too_narrow[0] + too_narrow[-1] > 0.3


def test_point_errors_and_wape():
    e = mt.point_errors(np.array([10.0, 20.0]), np.array([8.0, 26.0]), np.array([2.0, 3.0]))
    assert list(e["abs_err"]) == [2.0, 6.0] and list(e["sq_err"]) == [4.0, 36.0] and list(e["sq_scaled"]) == [1.0, 4.0]
    assert e["abs_err"].sum() / 30.0 == pytest.approx(8 / 30)


def test_learners_record_crossing_before_sorting():
    from Models.learners import _sorted

    class L:
        pass
    raw = np.array([[0, 1, 2, 3, 4], [0, 2, 1, 3, 4]], dtype=float)
    learner = L()
    out = _sorted(learner, raw)
    assert list(learner.crossed) == [False, True] and np.all(np.diff(out, axis=1) >= 0)


def test_conformalise_flags_crossing_after_shift():
    origins = pd.date_range("2021-01-01", periods=30, freq="MS")
    f = pd.DataFrame([{"model": "m", "task": "m1", "origin": o, "series_id": f"S{k}", "q025": -0.2, "q100": -0.1, "q500": 0.0, "q900": 0.1, "q975": 0.2}
                      for o in origins for k in range(3)])
    # outcomes far inside the interval -> negative conformal scores -> the 80% pair shrinks past the median
    feats = f[["origin", "series_id", "task"]].assign(target=0.0, target_available_on=f.origin)
    out = calibrate.conformalise(f, feats, window=24, min_scores=30)
    assert "crossed_c" in out and not out[out.origin == origins[0]].crossed_c.any()
    assert (np.diff(out[[c + "_c" for c in calibrate.QCOLS]].to_numpy(), axis=1) >= 0).all()


# ---- BOL sensitivities (decision log 2026-11-27)
SENS = {"modeling": {"sensitivities": {
    "mask": {"kind": "mask_months", "series": ["BOL:d"], "start": "2019-01", "end": "2021-12"},
    "drop": {"kind": "drop_evaluation", "series": ["BOL:d"]}}}}


def _toy_monthly():
    months = pd.date_range("2018-10-01", "2022-02-01", freq="MS")
    rows = []
    for sid in ("BOL:d", "BOL:g"):
        for i, mth in enumerate(months):
            rows.append({"series_id": sid, "month": mth, "import_mass_t": float(100 + i), "available_on": mth + pd.Timedelta(days=60),
                         "hhi_12m": 0.5, "largest_supplier_share": 0.6, "russia_share": 0.0})
    m = pd.DataFrame(rows)
    m.loc[(m.series_id == "BOL:d") & (m.month == "2020-05-01"), ["import_mass_t", "available_on"]] = [np.nan, pd.NaT]  # already missing
    return m


def test_mask_removes_exactly_the_specified_months_and_keeps_missing_missing():
    m = _toy_monthly()
    spec = pn.sensitivity_spec(SENS, "mask")
    out = pn.apply_mask(m, spec)
    inside = (out.series_id == "BOL:d") & (out.month >= "2019-01-01") & (out.month <= "2021-12-01")
    assert out[inside].import_mass_t.isna().all() and out[inside].available_on.isna().all()
    assert inside.sum() == 36
    # every other row is untouched, including the other series and months just outside the window
    pd.testing.assert_frame_equal(out[~inside].reset_index(drop=True), m[~inside].reset_index(drop=True))
    # no filling: the month missing before the mask is still missing, and nothing outside the window changed from NaN to a number
    assert out.import_mass_t.isna().sum() == m.import_mass_t.isna().sum() + int((inside & m.import_mass_t.notna()).sum())
    assert pn.masked_range(spec, "BOL:g") is None
    assert pn.apply_mask(m, None) is m


def test_drop_evaluation_only_flips_the_flag():
    f = pd.DataFrame({"series_id": ["BOL:d", "BOL:g", "KGZ:d"], "evaluation": [True, True, True], "x": [1, 2, 3]})
    out = pn.drop_from_evaluation(f, pn.sensitivity_spec(SENS, "drop"))
    assert list(out.evaluation) == [False, True, True] and list(out.x) == [1, 2, 3]
    assert f.evaluation.all()  # input not modified


def test_sensitivity_paths_never_equal_v10_paths():
    assert pn.data_dir(None) == pn.MODELING and pn.report_dir(None) == pn.REPORTS / "phase3"
    for name in ("mask", "drop", "bol_excl_2019_21"):
        d, r = pn.data_dir(name), pn.report_dir(name)
        assert d != pn.MODELING and r != pn.REPORTS / "phase3"
        assert pn.MODELING in d.parents and (pn.REPORTS / "phase3") in r.parents
    with pytest.raises(KeyError):
        pn.sensitivity_spec(SENS, "nope")


def test_default_run_uses_v10_inputs_and_settings_define_both_variants():
    from Utils.config import load_settings
    s = load_settings()
    assert pn.sensitivity_spec(s, None) is None and pn.input_dir(s, None) == pn.MODELING
    assert pn.input_dir(s, "bol_drop_eval") == pn.MODELING  # reuses v1.0 inputs, writes elsewhere
    assert pn.input_dir(s, "bol_excl_2019_21") == pn.data_dir("bol_excl_2019_21")
    assert s["modeling"]["rules_version"] == "1.1"  # 1.1 (2026-12-13): sourced importer types only, see decision log
    spec = pn.sensitivity_spec(s, "bol_excl_2019_21")
    assert spec["series"] == ["BOL:middle_incl_blends"] and (spec["start"], spec["end"]) == ("2019-01", "2021-12")


def test_run_defaults_are_unchanged():
    import inspect
    from Models import backtest as bt, evaluate as evl, features as ftr
    for fn in (ftr.store, ftr.build, bt.run, evl.run, pn.monthly_panel):
        assert inspect.signature(fn).parameters["sensitivity"].default is None
    assert inspect.signature(ftr.load).parameters["directory"].default is None


# ---- article revision sensitivities (decision log 2026-12-19)
def test_flag_mask_removes_flagged_and_tiny_observed_months_only():
    m = _toy_monthly()
    m["flag_uv_high"] = False
    m.loc[(m.month == "2019-03-01") | (m.month == "2020-05-01"), "flag_uv_high"] = True
    everywhere = pn.apply_mask(m, {"kind": "mask_flagged", "series": "all", "flag": "flag_uv_high"})
    hit = (m.month == "2019-03-01") | ((m.month == "2020-05-01") & (m.series_id == "BOL:g"))
    assert everywhere[hit].import_mass_t.isna().all() and everywhere[hit].available_on.isna().all()
    pd.testing.assert_frame_equal(everywhere[~hit], m[~hit])  # BOL:d 2020-05 was missing before and stays missing
    one = pn.apply_mask(m, {"kind": "mask_flagged", "series": ["BOL:d"], "flag": "flag_uv_high", "min_tonnes": 102})
    changed = one.import_mass_t.isna() & m.import_mass_t.notna()
    assert set(m[changed].series_id) == {"BOL:d"}
    assert set(m[changed].month.dt.strftime("%Y-%m")) == {"2018-10", "2018-11", "2019-03"}  # 100 t, 101 t and the flagged month


def test_tier_variant_reads_the_base_run_and_its_mask():
    from Utils.config import load_settings
    s = load_settings()
    assert pn.input_dir(s, "uv_symmetric_tiers") == pn.data_dir("uv_symmetric")
    assert pn.mask_spec(s, "uv_symmetric_tiers")["name"] == "uv_symmetric"
    assert pn.mask_spec(s, "aze_drop_eval") is None and pn.mask_spec(s, None) is None
    assert pn.input_dir(s, "aze_drop_eval") == pn.MODELING


@pytest.mark.parametrize("method", calibrate.CDF_METHODS)
def test_cdf_methods_hit_the_stored_levels_and_are_monotone(method):
    q = np.array([-1.5, -0.6, 0.1, 0.5, 1.4])
    at = calibrate.cdf(np.tile(q, (5, 1)), q, method)
    assert np.allclose(at, calibrate.LEVELS)
    grid = np.linspace(-4, 4, 161)
    p = calibrate.cdf(np.tile(q, (161, 1)), grid, method)
    assert (np.diff(p) >= -1e-12).all() and p.min() >= 0 and p.max() <= 1
    assert np.isnan(calibrate.cdf(np.array([[np.nan] * 5]), np.array([0.0]), method)).all()


def test_lightgbm_seed_defaults_to_the_frozen_seed():
    from Utils.config import load_settings
    from Models import backtest as bt
    s = load_settings()
    for name in ("lgbm_global", "lgbm_local", "abl_own_history"):
        assert bt.variants(s)[name]["make"]().seed == 0 and bt.variants(s, 3)[name]["make"]().seed == 3
