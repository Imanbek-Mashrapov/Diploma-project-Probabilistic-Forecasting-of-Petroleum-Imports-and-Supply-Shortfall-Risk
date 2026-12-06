# Reproducibility audit

Audit date: 2026-12-02. Commit audited: `4b41cc4` (main, clean working tree). Snapshot `2026-11-02`, research dataset `v1.0.0`, rules `v1.0`.
Machine: Windows 11 Pro, Python 3.11.5 (`.venv`), Docker Desktop 4.55.0 installed.

This report records the state **before** the engineering changes and what was found. What was changed and the evidence
after the change are in [status_report.md](status_report.md) and [CHANGELOG.md](CHANGELOG.md). No scientific data, rule,
target, threshold, split or result was changed during the audit.

## How the baseline was measured

1. Existing checkout: `pytest -q tests` with the author's `.venv`.
2. Fresh clone: `git clone` of the repository into a new directory, new `venv` from the system Python 3.11.5,
   `pip install -r requirements.txt`, `pytest -q tests`.
3. File hashes: every file in `Datasets/research/VERSION.json`, the raw manifests of both Comtrade snapshots and
   `Datasets/raw/official_kg/manifest.json`, recomputed with SHA-256; the git blobs of the tracked research CSVs compared with the records.
4. Docker: `docker version` and `docker compose up --build`.

| Check | Existing checkout | Fresh clone |
|---|---|---|
| `pip install -r requirements.txt` | already installed | **failed** (see A2); pandas not installed |
| `pytest -q tests` | 83 passed | **6 collection errors** (`No module named 'pandas'`) |
| Monitor tests (`test_monitor.py`) | 9 run, pass | would be **skipped** without `Datasets/modeling/forecasts.parquet` |
| `Datasets/research/VERSION.json` hashes | 8/8 match | 3 CSV **mismatch**, 5 parquet **missing** |
| Raw snapshot `2026-11-02` | 878/878 responses match | **absent** (git-ignored) |
| Raw snapshot `2026-11-25` (vintage) | 73 manifest records do not match their file | absent |
| Docker | daemon does not start (WSL engine error) | not tested |

## Findings

| ID | Problem | Root cause | Severity | Affected files | Recommended fix | Verification |
|---|---|---|---|---|---|---|
| A1 | SHA-256 mismatch of `country_product_coverage.csv`, `data_quality_report.csv`, `transformation_log.csv` against `VERSION.json` on a fresh clone | Files were written on Windows with CRLF line endings and hashed as written. `.gitattributes` sets `*.csv text eol=lf`, so Git stores LF and checks out LF: the bytes differ (52,011 vs 52,313 bytes) although the content is identical. The git blob converted back to CRLF reproduces the recorded hash exactly | High (integrity check fails on every clone) | `.gitattributes`, `Datasets/research/*.csv`, `Datasets/research/VERSION.json` | Store these files byte-exact (`-text`) instead of regenerating VERSION.json; report an LF/CRLF-only difference as its own status | `verify_data` on a clone; the LF blob → CRLF hash equals the record |
| A2 | `pip install -r requirements.txt` fails on a fresh Windows clone in a deep path | Notebook dependencies (`ipykernel` → `ipython` → `jedi`) install files with paths over 260 characters; without Windows long-path support pip aborts the whole install | High | `requirements.txt` | Move notebook and embedded-PostgreSQL dependencies to an optional extras file; document long paths | Fresh-clone install from the lock |
| A3 | No reproducible environment: only `>=` lower bounds | No lock file; a new install resolves to whatever is newest (the fresh clone resolved pyarrow 26.0.1 vs 26.0.0 used for the results) | High | `requirements*.txt` | Universal lock with hashes, pinned to the `pip freeze` of the environment that produced v1.0 | Locked install + `pip check` + full test run on a clean venv |
| A4 | PyTorch CPU install is only a comment | `torch>=2.2` on Linux pulls the CUDA build (several GB) | Medium | `requirements.txt` | Resolve torch against the PyTorch CPU index in the lock | Lock contains `torch==2.15.0+cpu`, no `nvidia-*` |
| A5 | Raw Comtrade snapshot and built parquet files absent on a clone | By design they are git-ignored (~700 MB raw, ~250 MB built). There is no documented way to move them; a re-download is a different data vintage and must not reuse `snapshot_id` | High (no offline reproduction from a clone) | `Datasets/raw/un_comtrade/`, `Datasets/research/*.parquet`, `Datasets/modeling/` | Checksummed data bundle (pack/restore) that never overwrites differing files | Restore into a fresh clone, then `verify_data` and all tests |
| A6 | 73 records of the vintage snapshot `2026-11-25` do not match their file | The same 73 tasks were downloaded twice by two concurrent `vintage_pull` runs (manifest timestamps interleave). The stored file matches one of its two records; the responses differ only in Comtrade's `elapsedTime` field; row counts agree. `vintage.monthly_totals` drops the repeated rows (`drop_exact_duplicates`), so the vintage comparison is unaffected | Medium | `Datasets/raw/un_comtrade/2026-11-25/manifest.jsonl` | Report as `duplicate_record` (warning) instead of hiding or deleting records; prevent concurrent pulls in future | `verify_data` classifies 73 duplicates, 0 mismatches |
| A7 | Monitor tests skipped when `forecasts.parquet` is missing | `skipif` on the real artifact; no fixture | High | `tests/test_monitor.py` | Deterministic synthetic fixture for API tests; real-artifact tests fail (not skip) with the missing file named | `pytest -m api` on a fresh clone |
| A8 | Missing artifacts crash the API with a traceback (HTTP 500) | `pd.read_parquet` on an absent file inside the request | Medium | `Monitor/service.py`, `api.py` | 503 with the missing files and the producing stage; `/live` liveness endpoint | API test with an empty model directory |
| A9 | Invalid month such as `origin=2024-13` returns 500 | The regex accepts it; `pd.Timestamp` raises `ValueError` | Low | `Monitor/service.py` | Return 422 | API test |
| A10 | No integrity command; hash checks only inside two tests | — | Medium | — | `python run.py verify_data` with non-zero exit on critical failure | Unit tests for every status |
| A11 | Stages fail with tracebacks when an input is missing; no record of runs | No input contract | Medium | `run.py` | Stage contract (inputs/outputs), clear error naming the producing stage, `--offline`, run log with duration and configuration | CLI smoke tests |
| A12 | No evidence that frozen inputs reproduce the reported results | — | High | `Results/phase3/` | Sandbox re-run of features + evaluate (+ selected model fits) compared with the frozen outputs | `run.py reproduce` |
| A13 | Docker setup never verified; healthcheck depends on data; dashboard has no healthcheck | `/health` reads model output, so a missing artifact keeps the dashboard from starting | Medium | `Dockerfile`, `docker-compose.yml` | Install from the monitor lock, liveness healthcheck, dashboard healthcheck | `docker compose up --build` (blocked here, see below) |
| A14 | Research CSVs are written with OS-dependent line endings | `pandas.to_csv` and `Path.write_text` use the platform newline; a rebuild on Linux gives different bytes and hashes than on Windows | Low (content identical) | `ETL/research/docs.py`, `ETL/research/*.py` | Not changed now: it would change the hashes of the frozen v1.0.0 files on the next rebuild. Write LF explicitly when the next dataset version is built | Documented in `docs/data_integrity.md` |

## Not a problem

- Missing PyArrow: the existing `.venv` has pyarrow 26.0.0 and all parquet reads work; the fresh clone failed only because the whole
  install aborted (A2). The lock pins pyarrow and the tests read parquet.
- Active raw snapshot `2026-11-02`: 878 stored responses, all matching their hashes (799 with records, 79 stored empty answers).
- Content rule: `import_mass_t` is never 0 in `petroleum_imports_monthly` (19,874 months with mass, 22,266 missing, each with a recorded reason).

## Remaining limitation found during the audit

Docker Desktop 4.55.0 does not start its WSL engine on this machine (the log ends in an error dialog and an engine stop). The Docker
build and compose run could not be executed; see [status_report.md](status_report.md).
