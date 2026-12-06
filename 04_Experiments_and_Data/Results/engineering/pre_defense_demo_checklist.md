# Pre-defence demo checklist (December 2026)

Script: [../../docs/demo_guide.md](../../docs/demo_guide.md). Tick each item on the demo laptop.

## The day before

- [ ] `git status` clean; latest commit pushed; the repository page opens.
- [ ] `.venv\Scripts\python -m pip check` → no broken requirements.
- [ ] `.venv\Scripts\python run.py verify_data` → `PASS` or `PASS_WITH_WARNINGS` (73 known vintage duplicates only). Exit code 0.
- [ ] `.venv\Scripts\python run.py reproduce` → `Result: PASS` (4-7 min). Keep `Results\engineering\reproduction_check.md` open in a tab.
- [ ] `.venv\Scripts\python -m pytest -q` → all passed. Note the count for the slide.
- [ ] Ports 8000 and 8501 free: `Get-NetTCPConnection -LocalPort 8000,8501 -ErrorAction SilentlyContinue` returns nothing.
- [ ] Start API and dashboard once; Kyrgyzstan / gasoline loads; fan chart, signal, supplier mix, events and performance table appear.
- [ ] Screenshots of every step saved as a fallback.
- [ ] Data bundle and its `.sha256` copied to a USB stick (in case the committee wants to reproduce).
- [ ] Laptop on power; notifications off; terminal font large; browser zoom 125%.

## Before the session

- [ ] Two PowerShell windows in `04_Experiments_and_Data\` (API, dashboard) and one for commands.
- [ ] Browser tabs: `README.md`, `Results\phase3\results.md`, `reproduction_check.md`, `http://localhost:8000/docs`, `http://localhost:8501`.
- [ ] Wi-Fi not needed: everything runs offline.

## Live (5-7 min)

1. [ ] Repository structure and architecture diagram
2. [ ] Python version and pinned packages
3. [ ] `run.py verify_data`
4. [ ] `run.py stages`, `run.py panel --offline`, reproduction report
5. [ ] Evaluation results (H1-H4)
6. [ ] Start FastAPI
7. [ ] Swagger `/docs`: `/health`, `/forecast/KGZ/gasoline`
8. [ ] Start Streamlit
9. [ ] Kyrgyzstan + gasoline
10. [ ] History and 80%/95% intervals
11. [ ] Import-shortfall signal and watch-list
12. [ ] Limitations panel

## Say clearly

- The signal is the probability that **recorded imports** fall below 75% of the seasonal baseline; it is **not** a probability of a physical
  fuel shortage.
- H1-H3 are not supported; H4 is; the recalibrated probability has no Brier skill over the base rate.
- Customs data arrive with a 2-4 month lag: early warning, not a live feed.
- Docker is prepared but not yet verified on this machine.
