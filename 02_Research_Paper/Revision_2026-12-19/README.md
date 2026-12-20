# Revision of the research paper (reviewer comments C1–C46), started 2026-12-19

Audit, exploratory runs (E1, E2, E3, E5, E6), reference check and rewrite are done. Open: placeholders in the paper, supervisor review, rewriting of the prose by the author.

| File | Content |
|---|---|
| `revised_manuscript.docx` / `.pdf` / `.tex` | Revised paper (11 pages). The LaTeX version was not compiled (no TeX on this machine); `revised_manuscript_Overleaf.zip` holds it with vector figures |
| `revised_supplementary_material.docx` / `.pdf` | Supplement (14 pages, Tables S1–S29, Figs. S1–S3) |
| `response_to_reviewers.md` | Point-by-point answers to C1–C46 |
| `reference_check.md` | Check of all 44 references |
| `manuscript/` | Sources: `content_main.py`, `content_supp.py` (text), `results.py` (reads the result files), `refs.bib`, `build.py`, `build_tex.py`, `make_figures.py`, `check_numbers.py` |
| `audit/revision_audit.md` | Tracking table for C1–C46: concern, correction, section, verification, resolution, status; extra findings; experiment list |
| `audit/methodology_audit.md` | Statistical and computational audit (pinball, probability, conformal, H1–H4, events, data pipeline); §12 holds the results of the new runs |
| `audit/numerical_consistency_report.md` | Every number of the reviewed PDF: verified, corrected or unverified |
| `audit/audit_scripts/` | Scripts that produced the audit numbers from stored outputs (no model refits) |
| `audit/audit_outputs/` | Their logs |

Re-run the audit (about 5 minutes):

    bash audit/audit_scripts/run_all.sh <temporary folder>

The scripts run from `04_Experiments_and_Data/` with its `.venv`. They read
`Datasets/modeling/{forecasts_raw,features,forecasts}.parquet` and the research datasets, and write only to the
temporary folder and `audit/audit_outputs/`.

Script map: `build_scored.py` rebuilds the scored frame; `check1`–`2` Tables III/IV and pinball decomposition;
`check3` AZE gasoline series; `check4`, `check6`, `check12` case counts, Kyrgyz table, coverage by series, lag claim;
`check5` H4 robustness and probability inputs; `check7` event validation with exact chance reference;
`check8` stored-probability reproduction, watch-list, H3 series; `check9`–`10` data rules, pre-2023 selection,
unit-value flags, Kyrgyz facts, HHI look-ahead; `check11` exploratory panel pooling test.

The new runs live in the project pipeline, from `04_Experiments_and_Data/` (for `<name>` see `config/settings.yaml` → `modeling.sensitivities`):

    python run.py features --sensitivity <name>      # only for uv_symmetric and aze_mask
    python run.py backtest --sensitivity <name>      # only for uv_symmetric and aze_mask
    python run.py evaluate --sensitivity <name>
    python run.py robustness [--sensitivity <name>]
    python run.py lgbm_seeds

Not run: E4 (network tuning), E7 (Kazakh mirror data).

Rebuild the paper (edit only `content_main.py` / `content_supp.py`, never the DOCX), from `manuscript/`:

    ../../../04_Experiments_and_Data/.venv/Scripts/python make_figures.py
    "C:/Program Files/Python311/python.exe" check_numbers.py
    "C:/Program Files/Python311/python.exe" build.py
    "C:/Program Files/Python311/python.exe" build_tex.py
