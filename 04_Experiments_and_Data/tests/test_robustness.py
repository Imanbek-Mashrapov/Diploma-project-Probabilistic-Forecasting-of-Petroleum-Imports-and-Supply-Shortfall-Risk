"""Exploratory robustness and seed modules (decision log 2026-12-19): pure logic on synthetic data."""
import numpy as np
import pandas as pd
import pytest

from Models import evaluate as evl, h4_extra as hx, robustness as rb, seeds

pytestmark = pytest.mark.unit


def _cases(n_series=6, n_origins=20, seed=1):
    rng = np.random.default_rng(seed)
    f = pd.DataFrame([(o, f"S{i}") for o in pd.date_range("2023-01-01", periods=n_origins, freq="MS") for i in range(n_series)], columns=["origin", "series_id"])
    f["y"] = rng.random(len(f)) < 0.2
    f["a"], f["b"] = f.y * 0.5 + rng.random(len(f)), rng.random(len(f))
    return f


def test_origin_scheme_equals_the_h4_bootstrap():
    f = _cases()
    diffs = rb.resample_difference(f.y, f.a, f.b, f.origin.to_numpy(), f.series_id.to_numpy(), "origin", block=6, n_boot=300)
    ci, p, n = hx.paired_bootstrap(f.y.to_numpy(), f.a.to_numpy(), f.b.to_numpy(), hx._origin_index(f), n_boot=300)
    assert len(diffs) == n and np.allclose(np.percentile(diffs, [2.5, 97.5]), ci) and np.mean(diffs <= 0) == p


def test_series_scheme_is_wider_when_one_series_holds_the_signal():
    f = _cases(n_origins=30)
    f["y"] = (f.series_id == "S0") & (f.origin.dt.month % 2 == 0)
    f["a"] = np.where(f.y, 0.9, f.b * 0.5)
    by_origin = rb.resample_difference(f.y, f.a, f.b, f.origin.to_numpy(), f.series_id.to_numpy(), "origin", n_boot=200)
    by_series = rb.resample_difference(f.y, f.a, f.b, f.origin.to_numpy(), f.series_id.to_numpy(), "series", n_boot=200)
    assert len(by_series) < 200  # resamples without the only positive series carry no information and are dropped
    assert len(by_origin) == 200


def test_seed_average_needs_identical_cases():
    base = pd.DataFrame({"model": "lgbm_global", "origin": pd.Timestamp("2023-01-01"), "series_id": ["A", "B"], "task": "m3", **{c: [0.0, 1.0] for c in seeds.QC}})
    other = base.assign(**{c: base[c] + 2 for c in seeds.QC})
    assert np.allclose(seeds.average([base, other])[seeds.QC], [[1.0] * 5, [2.0] * 5])
    with pytest.raises(ValueError):
        seeds.average([base, other.iloc[:1]])


def test_tables_use_only_the_models_a_run_contains():
    """aze_mask has no GRU: the common case set must not become empty because of the missing model."""
    models = [m for m in evl.MAIN if m != "gru_global"]
    base = pd.DataFrame({"origin": pd.date_range("2023-01-01", periods=4, freq="MS"), "series_id": "A", "task": "m3", "level": 5.0, "scale": 10.0, "actual_t": 150.0,
                         "ase": 1.0, "pinball": 0.3, "cover80": 1.0, "cover95": 1.0, "width80": 2.0, **{c: v for cols in (rb.QC, rb.CC) for c, v in zip(cols, [-0.4, -0.2, 0.0, 0.2, 0.4])}})
    ev_ = pd.concat([base.assign(model=m) for m in models], ignore_index=True)
    assert rb.present(ev_) == models
    by_level, sets = rb.pinball_by_level(ev_), rb.case_sets(ev_)
    assert set(by_level.model) == set(models) and (by_level.cases == 4).all() and by_level.pinball_mean.notna().all()
    assert (sets.n == 4).all() and sets.case_set.iloc[0] == f"all {len(models)} models of this run"


def test_available_case_bases_count_and_fill_as_described():
    """ETS misses one of four cases: common drops it for everyone, own keeps it for the others, filled gives ETS the 12-month-mean error there."""
    origins = pd.date_range("2023-01-01", periods=4, freq="MS")
    frames = []
    for m, err in (("mean12", 1.0), ("ets", 0.5), ("lgbm_global", 0.8)):
        for task in rb.TASK_LIST:
            f = pd.DataFrame({"origin": origins, "series_id": "A", "task": task, "model": m, "ase": err, "pinball": err / 2})
            frames.append(f.iloc[1:] if m == "ets" else f)
    ev_ = pd.concat(frames, ignore_index=True)
    t = rb.available_cases(ev_).set_index(["basis", "task", "model"])
    assert t.cases["common", "m3", "lgbm_global"] == 3 and t.cases["own", "m3", "lgbm_global"] == 4 and t.cases["own", "m3", "ets"] == 3
    assert t.cases["filled", "m3", "ets"] == 4 and np.isclose(t.MASE["filled", "m3", "ets"], (3 * 0.5 + 1.0) / 4) and t["rank"]["filled", "m3", "ets"] == 1
    d = rb.dropped_cases(ev_).set_index(["task", "model"])
    assert d.dropped_cases["m3", "mean12"] == 1 and d.MASE_dropped["m3", "lgbm_global"] == 0.8
