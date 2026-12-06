# 04 Experiments and Data: petroleum import pipeline

Reproducible collection and validation of monthly refined petroleum import data for Kyrgyzstan and other landlocked economies. Phases 1-2 collect and validate the data; Phase 3 forecasts imports and shortfall risk and serves the results through the Fuel Import Risk Monitor.

Start with [Results/phase2/research_feasibility_report.md](Results/phase2/research_feasibility_report.md). It supersedes the Phase 1 [data feasibility assessment](Results/data_feasibility_assessment.md), which is kept as a record.

For modelling, use `Datasets/research/`, described in [docs/data_dictionary.md](docs/data_dictionary.md). Method and rules are in [docs/methodology.md](docs/methodology.md), [docs/missing_data_policy.md](docs/missing_data_policy.md) and [docs/data_sources.md](docs/data_sources.md). Terms and abbreviations are in [docs/glossary.md](docs/glossary.md).

## Quick start (offline reproduction)

```mermaid
flowchart LR
    S[Data sources] --> I[Ingestion] --> V[Validation] --> A[Analytical dataset] --> F[Feature engineering]
    F --> M[Forecasting] --> E[Evaluation] --> API[FastAPI] --> UI[Streamlit]
```

Python 3.11 (≥ 3.11.5). Windows PowerShell shown; on Linux/macOS use `.venv/bin/python`. Details: [docs/installation.md](docs/installation.md).

```bash
python -m venv .venv
.venv/Scripts/python -m pip install --require-hashes -r requirements.lock --extra-index-url https://download.pytorch.org/whl/cpu
.venv/Scripts/python tools/data_bundle.py restore path/to/pir-data-2026-11-02-v1.0.0.zip   # git-ignored data, checksummed
.venv/Scripts/python run.py verify_data          # integrity of the frozen snapshot; exit 1 on failure
.venv/Scripts/python run.py reproduce            # re-runs features + evaluation in a sandbox, compares with frozen results
.venv/Scripts/python -m pytest -q                # or -m unit / -m smoke / -m integration
```

| Guide | Contents |
|---|---|
| [docs/installation.md](docs/installation.md) | clean install on Windows, Linux, macOS; lock files; optional extras and PostgreSQL |
| [docs/reproducibility.md](docs/reproducibility.md) | offline vs online mode, data bundle, stage inputs/outputs, reproduction tolerances |
| [docs/data_integrity.md](docs/data_integrity.md) | checksums, provenance, `verify_data`, missing vs zero |
| [docs/testing.md](docs/testing.md) | test markers, synthetic fixture, required checks |
| [docs/system_architecture.md](docs/system_architecture.md) | modules, data flow, API, deployment |
| [docs/demo_guide.md](docs/demo_guide.md) | 5-7 minute pre-defence demonstration |
| [Results/engineering/](Results/engineering/) | audit, status report, reproduction check, demo checklist, engineering changelog |

Online stages need a Comtrade key: copy `.env.example` to `.env` and add your keys from <https://comtradedeveloper.un.org> (product
`comtrade - v1`, free tier). Without a key the pipeline falls back to the keyless preview endpoint, which is limited to 500 records a call
and throttled. The panel needs about 324 calls with a key, or about 3,780 without one. `--offline` refuses every stage that calls an
external API; `python run.py stages` lists each stage's inputs and outputs.

## Running

Each stage resumes from its checkpoint, so it is safe to rerun.

```bash
.venv/Scripts/python run.py refs
```
```bash
.venv/Scripts/python run.py availability
```
```bash
.venv/Scripts/python run.py pilot
```
```bash
.venv/Scripts/python run.py audit
```
```bash
.venv/Scripts/python run.py external
```
```bash
.venv/Scripts/python run.py process
```
```bash
.venv/Scripts/python run.py panel
```
```bash
.venv/Scripts/python run.py process
```
```bash
.venv/Scripts/python run.py reports
```

Phase 2 follows, and writes only to `Datasets/research/`, `docs/` and `Results/phase2/`:

```bash
.venv/Scripts/python run.py validation_pull
```
```bash
.venv/Scripts/python run.py phase2
```

Then compare the sourced shock-event calendar in `config/shock_events.csv` with the shortfall labels. See [docs/shock_events.md](docs/shock_events.md); results go to `Results/phase2/event_validation.md`:

```bash
.venv/Scripts/python run.py events
```

Phase 3 builds the as-of feature store, runs the rolling-origin backtest for every model, then calibrates, evaluates and writes
`Results/phase3/results.md`. Rules are frozen in `config/settings.yaml` (`modeling`) and explained in
[docs/decision_log.md](docs/decision_log.md). Outputs in `Datasets/modeling/` are git-ignored and regenerable.

```bash
.venv/Scripts/python run.py features
```
```bash
.venv/Scripts/python run.py backtest
```
```bash
.venv/Scripts/python run.py evaluate
```

`backtest --only lgbm_global,snaive` reruns selected models and keeps the others in the archive. The full backtest takes
about 15-30 minutes on 12 cores; SARIMA and the neural models take longest.

### Risk monitor

```bash
.venv/Scripts/python -m uvicorn Monitor.api:app --port 8000
```
```bash
.venv/Scripts/python -m streamlit run Monitor/dashboard.py
```

The API documents itself at <http://localhost:8000/docs>. `docker compose up --build` runs both services from the same image,
with `Datasets/` and `Results/` mounted read-only (prepared, not yet verified: see `Results/engineering/status_report.md`).

`process` runs before `panel` because the panel reporter list comes from the coverage report. `run.py load` needs `DATABASE_URL` and a database with `ETL/sql/schema.sql` applied.

To take a new data vintage, change `snapshot_id` in `config/settings.yaml`. Older snapshots stay untouched.

## Tests

```bash
.venv/Scripts/python -m pytest -q
```
```bash
.venv/Scripts/python -m pytest -q -m "not data and not integration"
```
```bash
.venv/Scripts/python -m tests.db_smoke
```

The second command runs on a fresh clone without data (unit, smoke and API tests on a synthetic fixture). Tests that need the built
data fail with the missing file named; they are never skipped silently. `db_smoke` applies the schema and loads all data into a
throwaway embedded PostgreSQL (needs `requirements-extras.lock`). See [docs/testing.md](docs/testing.md).

## Layout

This folder is the project root: run every command from `04_Experiments_and_Data/`.

| Path | Contents |
|---|---|
| `Datasets/` | All data. `raw/` (unmodified responses + JSONL manifest per snapshot), `processed/`, `analytical/` (Phase 1 parquet), `research/` (versioned modelling input, VERSION.json), `modeling/` (features, forecast archive), `reproduction/` (sandboxes), `pilot/`, `bundles/` (checksummed data bundle) |
| `ETL/` | Python package: `ingestion/` (Comtrade client, plans, external sources), `preprocessing/` (cleaning, Datasets A-D, validation), `research/` (Phase 2 research datasets, EDA, events, integrity), `database/` + `sql/` (PostgreSQL schema and loader) |
| `Models/` | Python package: as-of feature store, baselines, learners, backtest, calibration, evaluation, reproduction check |
| `Monitor/` | FastAPI service and Streamlit dashboard |
| `Utils/` | Paths (`config.py`), logging, retry |
| `Results/` | Generated reports and tables: Phase 1 (top level), `phase2/`, `phase2_5/`, `phase3/` (+ `sensitivity/`), `engineering/`, `eda_notebook/` |
| `Figures/` | Generated figures, mirroring `Results/`: `phase2/`, `phase3/` (+ `sensitivity/<run>/`), `eda_notebook/` |
| `Pilot_Evidence/` | Frozen 1 Nov 2026 pilot scripts and outputs (record only; do not rerun) |
| `config/` | Settings, HS code dictionary, candidate countries, shock calendar |
| `docs/` | Methodology, data rules, decision log, installation, reproducibility, testing |
| `notebooks/` | EDA notebook |
| `tests/` | pytest suite (markers in `pytest.ini`), synthetic monitor fixture in `tests/fixtures/` |
| `tools/` | `lock.py` (dependency locks), `data_bundle.py` (frozen data pack/restore) |

Data flows forward: `Datasets/raw` → `ETL` → `Datasets/analytical` → `Datasets/research` → `Models` → `Datasets/modeling`, `Results/`, `Figures/` → `Monitor`.

Notebooks from the original plan were replaced by `run.py` stages and generated reports, which rerun without manual steps.

The exception is [notebooks/01_eda.ipynb](notebooks/01_eda.ipynb), an exploratory data analysis of `Datasets/research/` with written observations and modelling implications. It is saved with its outputs; an HTML copy is in `Results/eda_notebook/`, its figures in `Figures/eda_notebook/`. To rerun it:

```bash
.venv/Scripts/python -m jupyter nbconvert --to notebook --execute --inplace notebooks/01_eda.ipynb
```

## Outputs

| File in `Datasets/analytical/` | Grain |
|---|---|
| `dataset_a_bilateral` | Reporter x HS6 x partner x flow x month |
| `dataset_b_monthly` | Reporter x product group x flow x month |
| `supplier_concentration` | Reporter x product group x month, imports only |
| `dataset_c_global_monthly` | Global x month |
| `dataset_c_country_monthly` | Country x month |
| `dataset_c_country_annual` | Country x year; annual values, never interpolated |
| `dataset_d_integrated` | Eligible series x month, from 2015, joined to supplier and external data |

Dataset D holds same-month values on one calendar. Lag every feature to its release date before modelling, or the results will leak future information. Annual covariates are left out for the same reason.

`Results/series_eligibility.csv` states which series may be used. `eligible` is the full panel; `core` also drops transit or export markets and 271019 series that miss blended diesel.

## Key `dataset_b_monthly` columns

| Column | Meaning |
|---|---|
| `mass_t` | Clean mass in tonnes. Use this one |
| `mass_t_reported` | Before the unit-value check |
| `mass_t_incl_volume_estimate` | Adds rejected rows at litres times observed density. For annual comparison only |
| `total_source` | `partner_sum`, or `world_row` where partner rows are not available |
| `month_status` | `usable`, `unit_value_rejected`, `value_without_mass`, `published_product_absent`, `not_published` |
| `flag_uv_low`, `flag_uv_high` | Unit value checks. Low removes mass; high only flags |
| `first_released` | First Comtrade release, for as-of replay |

Absent months stay absent. Nothing is interpolated and no month is filled with zero.

## Security

Keys are read from the environment only, sent as a header rather than in URLs, and masked in logs. `.env` is git-ignored.
