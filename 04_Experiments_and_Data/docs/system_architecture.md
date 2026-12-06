# System architecture

Fuel Import Risk Monitor: a public-data pipeline that forecasts monthly refined-fuel imports (tonnes) with quantiles and derives an
import-shortfall signal, served through an API and a dashboard. Data flow strictly forward; each layer reads only earlier ones.

```mermaid
flowchart LR
    S[Data sources<br/>UN Comtrade, EIA, GPR, BIS, IMF,<br/>World Bank, NSC Kyrgyzstan] --> I[Ingestion<br/>ETL/ingestion<br/>raw + manifest + SHA-256]
    I --> V[Validation<br/>ETL/preprocessing<br/>cleaning, harmonisation, reports]
    V --> A[Analytical dataset<br/>ETL/research<br/>Datasets/research v1.0.0 + VERSION.json]
    A --> F[Feature engineering<br/>Models/features.py<br/>as-of, lagged to release date]
    F --> M[Forecasting<br/>baselines, LightGBM, MLP/GRU<br/>quantiles 0.025..0.975]
    M --> E[Evaluation<br/>calibrate.py, evaluate.py<br/>conformal, shortfall p, H1-H4]
    E --> API[FastAPI<br/>Monitor/api.py]
    API --> UI[Streamlit<br/>Monitor/dashboard.py]
    A -. integrity .-> VD[verify_data]
    E -. sandbox re-run .-> RP[reproduce]
```

## Modules

| Layer | Module | Responsibility | Output |
|---|---|---|---|
| Config | `Utils/config.py`, `config/settings.yaml` | paths, thresholds, frozen modelling rules (`modeling`, `rules_version`) | – |
| Ingestion | `ETL/ingestion/comtrade_client.py`, `plans.py`, `external_data_client.py`, `oil_price_client.py` | API calls (key in header, masked in logs), retries, quota handling, resumable manifest, per-snapshot lock | `Datasets/raw/` |
| Preprocessing | `ETL/preprocessing/cleaning.py`, `harmonization.py`, `validation.py` | mass rules, unit-value checks, partner sums, Datasets A-D, Phase 1 reports | `Datasets/processed/`, `Datasets/analytical/`, `Results/` |
| Research | `ETL/research/pipeline.py`, `datasets.py`, `kyrgyz.py`, `integrity.py`, `coverage.py`, `eda.py`, `docs.py`, `events.py`, `vintage.py` | versioned research datasets, validation against national sources, issue register, shock calendar, revision measurement | `Datasets/research/`, `Results/phase2/`, generated `docs/` |
| Integrity | `ETL/research/verify.py` | read-only checks of VERSION.json, raw manifests, artifact checksums, the no-zero rule | console / JSON |
| Modelling | `Models/panel.py`, `features.py`, `baselines.py`, `learners.py`, `backtest.py`, `calibrate.py`, `metrics.py`, `evaluate.py`, `report.py`, `h4_extra.py` | as-of feature store, rolling-origin backtest, conformal step, shortfall probability and recalibration, tests of H1-H4 | `Datasets/modeling/`, `Results/phase3/` |
| Reproduction | `Models/reproduce.py` | sandbox re-run and comparison with frozen outputs | `Datasets/reproduction/`, `Results/engineering/reproduction_check.md` |
| Monitor | `Monitor/service.py` (read-only data access), `api.py` (FastAPI), `dashboard.py` (Streamlit, API only) | serve stored model output | HTTP |
| Database (optional) | `ETL/database/`, `ETL/sql/schema.sql` | PostgreSQL raw / staging / analytics / metadata schemas | PostgreSQL |
| CLI | `run.py` | stage dispatch, input contract, `--offline`, run log | `logs/stage_runs.jsonl` |
| Tools | `tools/lock.py`, `tools/data_bundle.py` | dependency locks; frozen data bundle | lock files; zip + sha256 |

## Monitor API

| Endpoint | Returns | Errors |
|---|---|---|
| `GET /live` | process alive (no data read) | – |
| `GET /health` | latest origin, model, dataset version, snapshot, rules version, `synthetic` flag | 503 + list of missing artifacts |
| `GET /series` | modelled series with tier and evaluation flag | 503 |
| `GET /risk?origin=YYYY-MM` | import-shortfall signal for every series at an origin, sorted | 404 unknown origin, 422 invalid month, 503 |
| `GET /forecast/{iso3}/{product}?origin=` | history (with `public_at_origin`) and quantile forecasts | 404, 422, 503 |
| `GET /suppliers/{iso3}/{product}?months=` | supplier mass shares | 404, 422 |
| `GET /events/{iso3}` | sourced shock events | 422 |
| `GET /performance` | backtest accuracy table | 503 |

Response schemas are Pydantic models and appear in the OpenAPI document at `/docs`. The monitor shows only stored model output
(`monitor.model` in settings, `lgbm_global`); nothing is computed or hard-coded in the application.

Signals the dashboard keeps apart: the **import-shortfall signal** (probability that imports fall below 75% of the seasonal baseline),
**physical fuel shortage** (not observed and not claimed), **supplier concentration** (backward-looking HHI and shares) and **forecast
uncertainty** (80%/95% intervals).

## Dependencies

| Group | Packages (pinned in the locks) |
|---|---|
| Data | pandas 3.1, numpy 2.4, pyarrow 26, pyyaml, openpyxl, xlrd, requests |
| Statistics / ML | scipy, statsmodels, ruptures, scikit-learn, LightGBM 4.7, PyTorch 2.15 (CPU), joblib |
| Monitor | FastAPI 0.165, uvicorn, Streamlit 1.67, plotly |
| Storage | SQLAlchemy, psycopg2-binary; pgserver (extras) |
| Tests | pytest 9, httpx |

## Deployment

`Dockerfile` builds one image from `requirements-monitor.lock`; `docker-compose.yml` runs `api` (port 8000) and `dashboard` (8501) from it,
with `Datasets/` and `Results/` mounted read-only and the dashboard talking to `http://api:8000`. Healthchecks: `/live` for the API,
`/_stcore/health` for the dashboard. Model outputs are not baked into the image. Status: not yet executed (see
[../reports/engineering/status_report.md](../reports/engineering/status_report.md)).
