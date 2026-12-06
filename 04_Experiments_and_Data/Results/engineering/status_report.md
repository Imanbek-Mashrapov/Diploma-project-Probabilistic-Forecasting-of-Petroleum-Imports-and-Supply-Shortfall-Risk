# Technical status report

Date: 2026-12-02. Machine: Windows 11 Pro, CPython 3.11.5. Snapshot `2026-11-02`, dataset `v1.0.0`, rules `v1.0`.
Every row states what was **executed**; nothing is claimed from reading code alone.

## Component status

| Component | Status | Evidence (executed 2026-12-02) |
|---|---|---|
| Locked install, Windows, clean venv | **Works** | Fresh clone, new venv, `pip install --require-hashes -r requirements.lock --extra-index-url …/whl/cpu`: exit 0 in 184 s; `pip check`: no broken requirements; `torch 2.15.0+cpu`, CUDA not available |
| Locked install, monitor only | **Works** | New venv from `requirements-monitor.lock` (no torch, no LightGBM): uvicorn starts, all endpoints answer |
| Locked install, Linux / macOS | Not executed | Lock is universal (resolved for all three platforms); no Linux or macOS machine run |
| Data bundle | **Works** | `pack`: 1,020 files, 853 MB → 177 MB zip. `restore` into the fresh clone: archive and member checksums ok, 1,020 written, 0 conflicts |
| `verify_data`, author's checkout | **PASS_WITH_WARNINGS** | 1,181 files: 1,108 valid, 0 missing, 0 mismatches, 73 `duplicate_record` warnings (vintage snapshot, finding A6). JSON: `verify_data_2026-12-02.json` |
| `verify_data`, fresh clone + bundle | **PASS** | 917 files valid (active snapshot only), 0 missing, 0 mismatches, 0 line-ending warnings |
| `verify_data`, fresh clone without bundle | **FAIL, as intended** | exit 1; lists the 5 missing parquet files, the absent raw snapshot, the 3 modelling artifacts, and 3 `eol_only` CSVs (A1, before the `.gitattributes` fix is committed) |
| Offline reproduction (`run.py reproduce`) | **PASS, bit-identical** | Author's checkout and fresh clone: features, `forecasts.parquet`, `results.json` and 14 evaluate tables identical (max diff 0); 7/7 figures byte-identical. Timings: features 42 s, evaluate 173-384 s. Report: `reproduction_check.md` |
| Full backtest re-fit | Not executed | 15-30 min; `reproduce --only <models>` re-fits selected models and compares them |
| Stage contract / `--offline` | **Works** | `features` without data: exit 2 naming both missing inputs and their producer; `panel --offline`: refused, exit 2 |
| Tests, author's checkout | **134 passed** | unit 108, smoke 13, api 29, data 13, integration 14 (markers overlap) |
| Tests, fresh clone + bundle | **133 passed** | all markers pass (run before the snapshot-lock test was added) |
| Tests, fresh clone without data | **106 passed, 26 fail explicitly** | `-m "not data and not integration"` passes; the 26 data/integration tests fail with "missing test prerequisite" and the file named |
| FastAPI | **Works** | Started with uvicorn (port 8000); `/docs` Swagger renders; `/health` 200 with dataset 1.0.0; invalid input 422; missing artifacts 503 (test) |
| Streamlit dashboard | **Works** | Started with Streamlit (port 8501), opened in a browser: Kyrgyzstan/gasoline selected by default, fan chart with 80%/95% bands, signal AMBER 31% (recalibrated), supplier mix (HHI 0.82), events, switch to distillates (GREEN 11%); no console errors |
| Docker | **Blocked, not verified** | Docker Desktop 4.55.0 does not start its WSL engine on this machine (error dialog, engine stopped). Image and compose files updated but never built |
| PostgreSQL (`tests.db_smoke`) | Not re-run | Needs the extras lock; unchanged code |

## Test report

Author's checkout, `pytest -q`: **134 passed in 11.9 s**, 0 skipped, 0 failed.

| Marker | Passed | Notes |
|---|---|---|
| unit | 108 | runs on a fresh clone |
| smoke | 13 | CLI and API flow |
| api | 29 | synthetic fixture, every endpoint, 404/422/503 |
| data | 13 | needs restored data |
| integration | 14 | real v1.0 model outputs |

Before the changes: 83 passed in the author's checkout; 6 collection errors on a fresh clone; monitor tests skipped without model outputs.

## Remaining limitations

1. **Docker unverified.** Start Docker Desktop (it currently shows an error on start), then run `docker compose up --build` and check
   <http://localhost:8000/health> and <http://localhost:8501>. Until then, Docker is not part of the demo.
2. **Linux and macOS installs not executed.** The lock resolves for them; an actual install (for example in the Docker image or CI) is still to do.
3. **The data bundle is local.** `Datasets/bundles/pir-data-2026-11-02-v1.0.0.zip` exists on the author's machine only. A clone cannot reproduce
   results until the bundle is shared (GitHub Release asset or committee share; check UN Comtrade terms for public redistribution).
4. **`.gitattributes` fix takes effect on commit.** Until the research CSVs are committed byte-exact, clones show 3 `eol_only` warnings.
5. **Learned models not re-fitted** in the reproduction check; seeded, but cross-CPU bit-identity is not guaranteed and not claimed.
6. **No CI.** All runs above were manual.

## Readiness

For the December first pre-defence the system can be demonstrated end-to-end offline on the author's machine: integrity check,
bit-identical reproduction of the reported results from frozen inputs, tests, API and dashboard. Reproducibility on another machine is
shown for Windows (fresh clone + locked install + data bundle). It is **not** shown for Docker, Linux or macOS, and it depends on the
data bundle being shared. This is not 100% reproducibility.
