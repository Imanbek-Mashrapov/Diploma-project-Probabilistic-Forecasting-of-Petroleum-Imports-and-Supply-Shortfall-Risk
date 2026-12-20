# Reproducibility

How to go from `git clone` to the reported results, the API and the dashboard, and what each step proves.

```
git clone → install (installation.md) → restore frozen data → verify_data → reproduce → tests → API → dashboard
```

## Two modes

| Mode | Network | Inputs | Use |
|---|---|---|---|
| **Offline / reproduction** | none | the frozen snapshot `2026-11-02` (data bundle) | reproduce v1.0 results; demo; examination |
| **Online / data refresh** | UN Comtrade API (+ EIA, GPR, BIS, IMF, World Bank, NSC) | a **new** `snapshot_id` | take a new data vintage |

`--offline` makes `run.py` refuse every stage that calls an external API (exit code 2):

```bash
.venv/Scripts/python run.py panel --offline      # refused: panel calls the Comtrade API
.venv/Scripts/python run.py stages               # lists every stage, online/offline, inputs and outputs
```

Data from different snapshots are never mixed: `verify_data`, the bundle tools and `restore` refuse a dataset whose snapshot differs
from `snapshot_id` in `config/settings.yaml`. A refresh uses a new `snapshot_id`; old snapshots are never touched.

## Offline reproduction, step by step

### 1. Restore the frozen data

The repository holds code, configuration, documentation and the tracked reports. The raw Comtrade responses and built datasets are
git-ignored (~850 MB). They travel as one checksummed archive, `pir-data-2026-11-02-v1.0.0.zip` (177 MB, 1,020 files), with
`pir-data-2026-11-02-v1.0.0.zip.sha256` next to it:

```bash
.venv/Scripts/python tools/data_bundle.py restore path/to/pir-data-2026-11-02-v1.0.0.zip
```

`restore` checks the archive hash and every member's hash before writing, writes only under `Datasets/`, and never overwrites a file whose
content differs (it reports a conflict instead). The author creates the archive with `python tools/data_bundle.py pack`.
Where the archive is kept (for example a GitHub Release asset or a committee share) is decided by the author; check the UN Comtrade terms
before publishing raw responses publicly.

Without the bundle, the raw snapshot cannot be recovered: a new download from Comtrade is a different data vintage (Comtrade revises
records) and must get a new `snapshot_id`. The tracked reports in `Results/phase2/` and `Results/phase3/` still document the results.

### 2. Verify integrity

```bash
.venv/Scripts/python run.py verify_data
```

Expected on the restored snapshot: `Overall integrity : PASS`, 917 files valid, 0 missing, 0 mismatches (scope `all`, without the
vintage snapshot). The command exits 1 on any critical failure. See [data_integrity.md](data_integrity.md).

### 3. Reproduce the results from frozen inputs

```bash
.venv/Scripts/python run.py reproduce                      # ~4-7 min: features + calibration + evaluation
.venv/Scripts/python run.py reproduce --only snaive,ets    # also re-fits the named models from the feature store
```

`reproduce` works in a sandbox, `Datasets/reproduction/<UTC stamp>/`, and compares every output with the frozen artifacts; it never writes
`Datasets/modeling/` or `Results/phase3/`. It writes `Results/engineering/reproduction_check.md`.

| What is re-run | Compared with | Tolerance |
|---|---|---|
| `features` (as-of feature store) from `Datasets/research/` | `Datasets/modeling/features.parquet` | rtol = atol = 1e-9 |
| model fits named in `--only` | rows of the same model in `Datasets/modeling/forecasts_raw.parquet` | rtol = atol = 1e-9 |
| `evaluate` (conformal step, shortfall probability, recalibration, H1-H4 tables) | `Datasets/modeling/forecasts.parquet`, `Results/phase3/results.json`, `Results/phase3/tables/*.csv` | rtol = atol = 1e-9 |
| figures | `Figures/phase3/*.png` | byte comparison, informational |

Result on 2026-12-02 (Windows, locked environment): **the feature store, `forecasts.parquet`, `results.json` and all 14 evaluate tables
identical (17 artifacts, max difference 0), 7 of 7 figures byte-identical**, both in the author's checkout and in a fresh clone restored from the bundle.

The full backtest (all models, all origins: `run.py backtest`) takes 15-30 minutes on 12 cores and was not re-run for this check.
LightGBM and PyTorch fits are seeded (`modeling.seeds`), but multi-threaded floating-point summation can differ across CPUs and library
builds; re-fitted learned models are therefore compared within the tolerance above, and any difference is reported, not hidden.

### 4. Tests, API, dashboard

```bash
.venv/Scripts/python -m pytest -q                       # all tests; needs the restored data
.venv/Scripts/python -m uvicorn Monitor.api:app --port 8000
.venv/Scripts/python -m streamlit run Monitor/dashboard.py
```

See [testing.md](testing.md) and [demo_guide.md](demo_guide.md).

## Stage contract

`python run.py stages` prints this table from the code. Before a stage starts, `run.py` checks its inputs and stops with exit code 2,
naming each missing file and the stage that produces it. Every run is appended to `logs/stage_runs.jsonl` with start time, duration,
exit code, arguments, `snapshot_id`, `rules_version`, git commit, Python version and platform.

| Stage | Network | Inputs | Outputs |
|---|---|---|---|
| refs | yes | – | `Datasets/raw/reference/`, `Datasets/processed/{reporter_code_check,hs_edition_check}.csv` |
| availability | yes | – | `Datasets/raw/un_comtrade/<snapshot>/availability/` |
| pilot | yes | – | `Datasets/raw/un_comtrade/<snapshot>/bilateral/` (KGZ) |
| audit | yes | – | `Datasets/raw/un_comtrade/<snapshot>/world_audit/` |
| external | yes | – | `Datasets/raw/{oil_prices,gpr,fx,macroeconomic}/`, `Datasets/processed/ext_*.parquet` |
| process | no | raw manifest | `Datasets/processed/`, `Datasets/analytical/` |
| panel | yes | `Results/country_coverage_report.csv` | `Datasets/raw/un_comtrade/<snapshot>/bilateral/` |
| reports | no | `Datasets/analytical/dataset_b_monthly.parquet` | `Results/*.md`, `Results/series_eligibility.csv` |
| validation_pull | yes (key) | – | `mirror_russia/`, `annual_world/`, `kgz_all_goods/` |
| phase2 | no | `Datasets/analytical/`, `Datasets/processed/raw_bilateral_records.parquet`, eligibility | `Datasets/research/`, generated `docs/*.md`, `Results/phase2/` |
| events | no | research monthly, eligibility, `config/shock_events.csv` | `Results/phase2/event_validation.md` |
| features | no | research monthly + external, coverage, eligibility | `Datasets/modeling/features.parquet` |
| backtest | no | `features.parquet` | `Datasets/modeling/forecasts_raw.parquet` |
| evaluate | no | `forecasts_raw.parquet`, `features.parquet` | `Datasets/modeling/forecasts.parquet`, `Results/phase3/` |
| robustness | no | `forecasts.parquet`, `features.parquet`, research monthly | `Results/phase3/robustness/`; with `--sensitivity <name>`: `Results/phase3/sensitivity/<name>/robustness/` |
| mirror_kgz_pull / mirror_kgz | yes (key) / no | – / snapshots 2026-11-02 and 2026-12-20 | `Datasets/raw/un_comtrade/2026-12-20/` / `Results/phase3/mirror_kgz/` (validation only) |
| lgbm_seeds | no | `features.parquet`, `forecasts_raw.parquet` | `Datasets/modeling/sensitivity/lgbm_seeds/`, `Results/phase3/sensitivity/lgbm_seeds/` |
| vintage_pull / vintage | yes / no | – / raw manifest | second snapshot / `Results/phase3/vintage_comparison.md` |
| load | no | research datasets, `DATABASE_URL` | PostgreSQL |
| verify_data | no | – | console summary, optional `--json` |
| reproduce | no | frozen modelling artifacts | sandbox, `Results/engineering/reproduction_check.md` |

Rerunning is safe: download stages resume from their manifest (a quota stop is logged; rerun the stage), and a lock file prevents two
processes from downloading into one snapshot. `backtest --only` replaces only the named models in the archive.

## Online refresh (new vintage)

1. Set a new `snapshot_id` in `config/settings.yaml` (never reuse one).
2. Run the Phase 1 order in [../README.md](../README.md#running): `refs → availability → pilot → audit → external → process → panel → process → reports`,
   then `validation_pull → phase2 → events`, then `features → backtest → evaluate`.
3. `phase2` writes a new `Datasets/research/VERSION.json`. Bump the dataset version in a decision-log entry if rules changed.

Any change to modelling rules needs a `docs/decision_log.md` entry and a new `rules_version`; engineering changes do not.

## Smoke data

`tests/fixtures/synthetic_monitor.py` builds a small, deterministic (seeded) synthetic copy of every file the monitor reads. It is clearly
marked (`dataset_version: SYNTHETIC-TEST`, `synthetic: true`, country names prefixed "SYNTHETIC"; the dashboard shows a warning banner)
and lives only in temporary test directories. It is never a research result.
