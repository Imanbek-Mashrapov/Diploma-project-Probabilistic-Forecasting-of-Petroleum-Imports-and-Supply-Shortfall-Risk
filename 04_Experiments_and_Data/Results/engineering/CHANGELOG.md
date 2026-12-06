# Engineering changelog

## 2026-12-06: folder layout

Paths only. No rule, threshold, model, result or source data file was changed; `rules_version` stays `1.0`. The project root moved
from `petroleum-import-risk/` to `04_Experiments_and_Data/`:

| Before | After |
|---|---|
| `data/`, `dist/` | `Datasets/`, `Datasets/bundles/` |
| `src/ingestion`, `src/preprocessing`, `src/research`, `src/database`, `sql/` | `ETL/…` (package `ETL`) |
| `src/modeling`, `src/monitor`, `src/utils` | `Models/`, `Monitor/`, `Utils/` (packages) |
| `reports/` | `Results/` |
| `reports/<run>/figures/` | `Figures/<run>/` (report links point there) |

- `Utils/config.py` defines `DATA`, `REPORTS` and the new `FIGURES`; `figure_link()` rewrites report image links. `Models/panel.py` has
  `figure_dir()`, overridden by `reproduce` like `MODELING` and `REPORTS`.
- `Results/engineering/artifact_checksums.json`: keys renamed to the new paths; hashes unchanged.
- `tools/data_bundle.py restore` also accepts bundles packed before this change (members under `data/` go to `Datasets/`).
- Checked: 134 tests pass, `verify_data` unchanged (PASS_WITH_WARNINGS), `reproduce` PASS (see `reproduction_check.md`).

## 2026-12-02: reproducibility and engineering hardening

Technical changes only. No hypothesis, target definition, threshold (0.75 baseline ratio), train/test period, rolling-origin rule,
model, ranking, result or source data file was changed. `config/settings.yaml` is unchanged; `rules_version` stays `1.0`; no decision-log
entry is needed. `run.py reproduce` confirms the tracked Phase 3 results are reproduced bit-for-bit from the frozen inputs.

### Environment and dependencies
- `requirements.lock`, `requirements-extras.lock`, `requirements-monitor.lock`: universal (Windows/Linux/macOS), Python ≥ 3.11.5,
  SHA-256 hashes, pinned to the `pip freeze` of the environment that produced v1.0 (`tools/constraints-research-venv.txt`); PyTorch CPU build, no CUDA.
- `tools/lock.py` regenerates the locks with uv.
- Notebook and embedded-PostgreSQL packages moved from `requirements.txt` to `requirements-extras.txt` (they broke the whole install on
  Windows without long paths).

### Data integrity
- `python run.py verify_data` (`ETL/research/verify.py`): VERSION.json, raw manifests of every snapshot, NSC files, modelling artifact
  checksums, the no-zero rule; statuses `eol_only` and `duplicate_record` as warnings; exit 1 on critical failure; `--scope`, `--json`.
- `.gitattributes`: `Datasets/research/*.csv` and `VERSION.json` stored byte-exact (`-text`), fixing the checksum mismatch on fresh clones.
- `Results/engineering/artifact_checksums.json`: checksums of the frozen modelling and analytical artifacts, recorded after reproduction.
- `tools/data_bundle.py pack|restore`: checksummed bundle of the git-ignored data; restore never overwrites differing files.
- `ComtradeClient`: exclusive per-snapshot lock, preventing the concurrent double downloads found in the 2026-11-25 vintage.

### Pipeline
- `run.py`: stage contract (inputs, outputs, network), clear exit-2 errors for missing inputs, `--offline`, `stages`, run log
  `logs/stage_runs.jsonl` (duration, exit code, snapshot, rules version, commit, platform), proper process exit codes.
- `run.py reproduce` (`Models/reproduce.py`): sandbox re-run of features (+ optional model fits) and evaluate, compared with the
  frozen artifacts at rtol = atol = 1e-9.

### Tests
- `pytest.ini` markers: unit, smoke, api, data, integration.
- `tests/fixtures/synthetic_monitor.py`: deterministic, clearly labelled synthetic monitor data.
- `tests/test_monitor_api.py` (29 tests on the fixture), `tests/test_verify.py`, `tests/test_cli_smoke.py`, snapshot-lock test.
- `tests/test_monitor.py` → `tests/test_monitor_integration.py`: fails with the missing file named instead of skipping.
- `tests/test_research.py`: explicit prerequisite check.

### Monitor
- API: 503 with missing artifacts and their producing stage, 422 for impossible months, JSON 500 handler, `/live`, Pydantic response
  schemas, dataset/snapshot/rules version and `synthetic` flag in `/health`.
- Dashboard: separate country and product selection, 503 diagnostics, synthetic banner, limitations panel separating import-shortfall
  signal, physical shortage, supplier concentration and forecast uncertainty.

### Docker
- Image installs `requirements-monitor.lock` with hashes; API healthcheck on `/live`; dashboard healthcheck. Not yet built (Docker engine
  does not start on the author's machine).

### Documentation
- New: `docs/installation.md`, `docs/reproducibility.md`, `docs/data_integrity.md`, `docs/testing.md`, `docs/system_architecture.md`,
  `docs/demo_guide.md`; `Results/engineering/` (audit, status report, reproduction check, demo checklist, this changelog). README updated.
