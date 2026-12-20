# Revision of 2026-12-20 (current version of the paper)

Closes the five comments that were still open after the revision of 2026-12-19: C14, C22, C37, C40, C42.

| File | Content |
|---|---|
| `revised_manuscript.docx` / `.pdf` / `.tex` | The paper. The LaTeX version was not compiled (no TeX on this machine); `revised_manuscript_Overleaf.zip` holds it with vector figures |
| `revised_supplementary_material.docx` / `.pdf` | Supplement |
| `response_to_reviewers.md` | Answers to all 46 comments; the five remaining ones first |
| `reference_check.md` | Check of the 44 references and the 91 event links |
| `manuscript/` | Sources: `content_main.py`, `content_supp.py` (text), `results.py` (reads the result files), `refs.bib`, `build.py`, `build_tex.py`, `make_figures.py`, `check_numbers.py` |

The audit of the reviewed draft is in `../Revision_2026-12-19/audit/`.

## What is new against 2026-12-19

| Comment | Change |
|---|---|
| C14 | Criteria for including, classifying and dating events; full calendar with dates and all source addresses |
| C22 | Model ranking on common, own and completed case sets |
| C37 | Bolivian masses corrected from the source records, all models rebuilt; excluding, masking and correcting compared |
| C40 | Exporter records for Kyrgyzstan compared; the crisis months of 2026 described |
| C42 | References and links rechecked |

## Rebuild

New results, from `04_Experiments_and_Data/` (decision log, 2026-12-20):

    python run.py features --sensitivity <data_corrected|bol_corrected>      then backtest and evaluate with the same option
    python run.py evaluate --sensitivity problem_drop_eval
    python run.py robustness [--sensitivity <data_corrected|problem_drop_eval>]
    python run.py mirror_kgz_pull        (needs the Comtrade key; the snapshot is stored)
    python run.py mirror_kgz

Paper, from `manuscript/` (edit only `content_main.py` and `content_supp.py`, never the DOCX):

    ../../../04_Experiments_and_Data/.venv/Scripts/python make_figures.py
    "C:/Program Files/Python311/python.exe" check_numbers.py
    "C:/Program Files/Python311/python.exe" build.py
    "C:/Program Files/Python311/python.exe" build_tex.py

## Still open

Red placeholders (supervisor, e-mails, repository and archive DOI), the supervisor's view on the H4 finding, rewriting of the prose in the author's own words, AI-use log.
