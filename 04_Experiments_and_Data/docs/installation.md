# Installation

Reference runtime: **CPython 3.11 (3.11.5 or later 3.11.x)**, 64-bit. Python 3.12+ is not tested.

| Operating system | Status |
|---|---|
| Windows 11 (PowerShell, Git Bash) | Tested 2026-12-02: clean venv, locked install, all tests, API and dashboard |
| Linux (x86-64, glibc) | Lock resolved for Linux (universal lock); the monitor image is `python:3.11-slim`. Not executed on Linux yet |
| macOS (Apple Silicon / Intel) | Lock resolved for macOS (universal lock). Not executed on macOS |

Every install below uses a new, empty virtual environment inside `04_Experiments_and_Data/` (the project root).

## Which file to install

| File | Use | Contains |
|---|---|---|
| `requirements.lock` | **Reproduction** (recommended) | Exact pins with SHA-256 hashes of the environment that produced the v1.0 results: pipeline, models (LightGBM, PyTorch CPU), monitor, pytest |
| `requirements-extras.lock` | Optional, on top of the above | `pgserver` (embedded PostgreSQL for `tests/db_smoke.py`), Jupyter kernel and nbconvert for `notebooks/01_eda.ipynb` |
| `requirements-monitor.lock` | Monitor only (API + dashboard), used by Docker | pandas, pyarrow, FastAPI, Streamlit; no torch, LightGBM or test tools |
| `requirements*.txt` | Loose declarations the locks are generated from | `>=` lower bounds only; do not use them to reproduce results |

The locks are regenerated with `python tools/lock.py` (uv, universal resolution, constrained to `tools/constraints-research-venv.txt`).

PyTorch is pinned to the CPU build (`torch==2.15.0+cpu` on Windows and Linux, `torch==2.15.0` on macOS). The CPU wheels come from
the PyTorch index, so the install command adds `--extra-index-url https://download.pytorch.org/whl/cpu`. No CUDA packages are installed.

## Windows (PowerShell)

```powershell
cd 04_Experiments_and_Data
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install --require-hashes -r requirements.lock --extra-index-url https://download.pytorch.org/whl/cpu
.venv\Scripts\python -m pip check
Copy-Item .env.example .env
```

Optional extras:

```powershell
.venv\Scripts\python -m pip install --require-hashes -r requirements-extras.lock
```

Windows limits paths to 260 characters unless long paths are enabled. The Jupyter packages in the extras lock install deep paths, so keep
the project in a short folder (for example `C:\Users\<you>\Desktop\petroleum_diploma_project`) or enable long paths
(administrator: `New-ItemProperty -Path HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force`).
The main lock installed without long paths in a 40-character project path.

## Linux / macOS (bash or zsh)

```bash
cd 04_Experiments_and_Data
python3.11 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install --require-hashes -r requirements.lock --extra-index-url https://download.pytorch.org/whl/cpu
.venv/bin/python -m pip check
cp .env.example .env
```

On Linux, LightGBM needs the OpenMP runtime (`libgomp1` on Debian/Ubuntu: `sudo apt-get install libgomp1`). On macOS, `brew install libomp`
if `import lightgbm` fails.

The rest of the docs write `.venv/Scripts/python` (Windows). On Linux and macOS use `.venv/bin/python`.

## Monitor only

```bash
python -m venv .venv-monitor
.venv-monitor/Scripts/python -m pip install --require-hashes -r requirements-monitor.lock      # Windows
.venv-monitor/bin/python -m pip install --require-hashes -r requirements-monitor.lock          # Linux / macOS
```

Tested on Windows: all API endpoints answer from this environment without torch or LightGBM installed.

## Secrets and database (optional)

- `.env` holds `UN_COMTRADE_PRIMARY_KEY` / `UN_COMTRADE_SECONDARY_KEY` (only the online stages need them) and `DATABASE_URL`
  (only `run.py load`). Offline reproduction needs neither.
- PostgreSQL: `run.py load` needs a server with `ETL/sql/schema.sql` applied and `DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/db`.
  The driver (`psycopg2-binary`, `sqlalchemy`) is in the main lock. To test without a server, install the extras lock and run
  `.venv/Scripts/python -m tests.db_smoke` (throwaway embedded PostgreSQL via `pgserver`).

## Check the installation

```bash
.venv/Scripts/python -c "import pandas, pyarrow, torch, lightgbm, fastapi, streamlit; print(pandas.__version__, pyarrow.__version__, torch.__version__)"
.venv/Scripts/python -m pytest -q -m "unit or smoke"
```

Expected: `3.1.0 26.0.0 2.15.0+cpu`, and all selected tests pass on a fresh clone without any data. The next step is getting the data:
[reproducibility.md](reproducibility.md).
