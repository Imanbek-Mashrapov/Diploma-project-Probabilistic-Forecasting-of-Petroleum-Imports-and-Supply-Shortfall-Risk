# Demo guide: first pre-defence (December 2026)

A 5-7 minute technical demonstration. Commands run from `petroleum-import-risk/` in PowerShell. Prepare everything in the checklist
([../reports/engineering/pre_defense_demo_checklist.md](../reports/engineering/pre_defense_demo_checklist.md)) the day before.

The full `run.py reproduce` takes 4-7 minutes, so run it before the session and show its report; the live part runs commands that
finish in seconds.

| Time | Step | Command / action | What to say |
|---|---|---|---|
| 0:00 | 1. Repository | `git log --oneline -5`; open `README.md` (architecture diagram) | One repo: pipeline, models, monitor, tests, docs. Authentic history |
| 0:40 | 2. Environment | `.venv\Scripts\python --version`; `.venv\Scripts\python -m pip list \| Select-String "pandas\|pyarrow\|torch\|lightgbm\|fastapi\|streamlit"` | Python 3.11, pinned lock with hashes, CPU PyTorch |
| 1:10 | 3. Data integrity | `.venv\Scripts\python run.py verify_data --scope research`, then show the full-scope result from the prepared run | Dataset 1.0.0, snapshot 2026-11-02, every file hashed; empty answers are not missing data; no month is set to zero |
| 2:00 | 4. Reproduction | `.venv\Scripts\python run.py stages`; open `reports\engineering\reproduction_check.md` | Frozen inputs → same features, forecasts and H1-H4 tables (max difference 0). Offline mode refuses API stages: `run.py panel --offline` |
| 2:50 | 5. Evaluation | open `reports\phase3\results.md` (hypotheses table) | H1-H3 not supported, H4 supported; nulls reported as prominently as positives |
| 3:40 | 6. Start API | `.venv\Scripts\python -m uvicorn src.monitor.api:app --port 8000` | Read-only service over stored model output |
| 4:00 | 7. Swagger | browser: <http://localhost:8000/docs>; try `/health`, then `/forecast/KGZ/gasoline` | Typed schemas; 404/422/503 handling |
| 4:40 | 8. Start dashboard | second terminal: `.venv\Scripts\python -m streamlit run src\monitor\dashboard.py` | Talks to the API only |
| 5:00 | 9. Select | Country: Kyrgyzstan, Product: gasoline | Default selection |
| 5:20 | 10. History and intervals | fan chart: black = released by origin, bands = 80%/95% | Publication lag: origin 2026-10 sees data to about 2026-08 |
| 5:50 | 11. Signal | status line and watch-list | Probability that imports fall below 75% of the seasonal baseline, recalibrated |
| 6:20 | 12. Limitations | open "How to read this monitor" | Not a physical-shortage probability; no Brier skill over the base rate; first-release data run ~9% low for KGZ; Docker not yet verified |

## Fallbacks

- API port busy: `--port 8001` and `$env:MONITOR_API_URL="http://localhost:8001"` before starting Streamlit.
- Dashboard shows "required data or model artifacts are missing": run `run.py verify_data`; restore the data bundle.
- No network at the venue: everything above is offline; no step calls an external API.
- Backup: screenshots of each step in a folder next to the slides.
