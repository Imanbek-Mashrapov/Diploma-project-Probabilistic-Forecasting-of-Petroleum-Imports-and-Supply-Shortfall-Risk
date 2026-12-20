# Testing

Run from `04_Experiments_and_Data/` with the project venv. Markers are registered in `pytest.ini`.

| Marker | What | Needs | Command |
|---|---|---|---|
| `unit` | pure logic: cleaning, mass rules, events, feature leakage rules, calibration, metrics, integrity checker, CLI, monitor API on synthetic data | nothing (fresh clone) | `pytest -m unit` |
| `smoke` | fast end-to-end: `run.py stages`, `--offline` refusal, missing-input errors, OpenAPI, the dashboard's API call sequence | nothing | `pytest -m smoke` |
| `api` | every monitor endpoint on the SYNTHETIC fixture | nothing | `pytest -m api` |
| `data` | research datasets and the raw snapshot: keys, no filling, partner sums, HHI, raw and VERSION hashes | restored data | `pytest -m data` |
| `integration` | monitor API on the real v1.0 model outputs | restored data and model outputs | `pytest -m integration` |

```bash
.venv/Scripts/python -m pytest -q                                   # everything
.venv/Scripts/python -m pytest -q -m unit
.venv/Scripts/python -m pytest -q -m integration
.venv/Scripts/python -m pytest -q -m smoke
.venv/Scripts/python -m pytest -q -m "not data and not integration" # fresh clone without the data bundle
.venv/Scripts/python -m tests.db_smoke                              # PostgreSQL schema + load (extras lock)
.venv/Scripts/python run.py reproduce                               # result reproduction (not a pytest test; ~4-7 min)
```

## Missing prerequisites fail, they are not skipped

`data` and `integration` tests call `require_artifacts` (`tests/conftest.py`). If a file is absent, the test **fails** with
`missing test prerequisite(s)`, the file and the command that produces it. Nothing important is skipped silently; deselect such tests
explicitly with `-m` when the data are not available.

Exploratory stages `run.py robustness [--sensitivity <name>]` (tables from stored forecasts, ~6 min) and `run.py lgbm_seeds` (refits, ~20 min with 4 workers) are covered by
`tests/test_robustness.py`, `tests/test_corrections.py` (unit) and the sensitivity and CDF tests in `tests/test_modeling.py`.

## Synthetic fixture

`tests/fixtures/synthetic_monitor.py` writes, into a temporary directory, every file the monitor reads, with the real schema: four series
(KGZ gasoline and distillates, ARM gasoline at Tier 1; KAZ gasoline at Tier 2), monthly history 2019-01 to 2026-08 with a three-month
reporting gap, a 60-day release lag, origins 2024-01 to 2026-09, five quantiles per task, shortfall probabilities in [0, 1] (one series without
any), supplier rows and an accuracy table. It is seeded (deterministic), labelled `SYNTHETIC` everywhere, and `/health` reports
`"synthetic": true`. The `synthetic_monitor` fixture points the monitor's paths at it for one test module and restores them afterwards.

## Required checks and where they are

| # | Check | Test |
|---|---|---|
| 1 | Health endpoint | `test_monitor_api.py::test_health_is_ok_and_flags_synthetic_data`, `test_live_needs_no_data`; integration `test_health_reports_latest_origin` |
| 2 | Series listing | `test_series_listing` |
| 3 | Risk endpoint | `test_risk_probabilities_in_unit_interval_sorted_and_banded`, `test_risk_bands_follow_settings` |
| 4 | Forecast endpoint | `test_forecast_quantiles_ordered`, `test_forecast_targets_are_after_origin` |
| 5 | Supplier endpoint | `test_supplier_shares`, `test_distillate_suppliers_pool_both_hs_groups` |
| 6 | Events endpoint | `test_events_come_from_the_sourced_calendar` |
| 7 | Performance endpoint | `test_performance_table` |
| 8 | Invalid requests | `test_unknown_inputs_return_404`, `test_invalid_inputs_return_422`, `test_missing_artifact_returns_503_with_diagnostics` |
| 9 | Quantile ordering | `test_forecast_quantiles_ordered` (synthetic), `test_forecast_quantiles_are_ordered_and_history_respects_release` (real) |
| 10 | Risk probability range | `test_risk_probabilities_in_unit_interval_sorted_and_banded`, `test_risk_table_probabilities_are_valid_and_sorted` (real) |
| 11 | Missing-data handling | `test_missing_months_stay_missing`, `test_missing_probability_is_unknown_not_zero`, `test_research.py::test_target_is_never_filled`, `test_no_zero_substituted_for_missing`, `test_verify.py::test_zero_mass_violates_missing_data_policy` |
| 12 | No future leakage | `test_history_respects_release_dates_no_future_leakage`; `test_modeling.py::test_training_rows_never_include_unreleased_targets`, `test_recalibration_uses_only_released_outcomes_and_keeps_order` |
| 13 | Snapshot integrity | `test_verify.py` (every status and exit code), `test_research.py::test_raw_responses_are_unchanged`, `test_version_hashes_match` |
| 14 | API integration | `test_api_integration_flow`, `test_openapi_documents_every_endpoint`, `test_monitor_integration.py` |

## Results

Latest results are in [../Results/engineering/status_report.md](../Results/engineering/status_report.md).
