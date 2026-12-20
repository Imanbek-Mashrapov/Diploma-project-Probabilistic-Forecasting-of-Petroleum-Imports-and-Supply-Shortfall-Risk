# Submission to the International Journal of Oil, Gas and Coal Technology (IJOGCT)

Checked on 20 December 2026 against `author_mp.pdf` (Inderscience author guidelines, 2026), the Inderscience author pages and the journal page.

## The journal

| Item | Value |
|---|---|
| Publisher, ISSN | Inderscience; 1753-3309 (print), 1753-3317 (online) |
| Impact factor | JIF 0.9 (2025, Clarivate), stated on the journal page; Science Citation Index Expanded, Scopus. Above zero, so it fits the faculty's main route. Save your own evidence from Clarivate JCR: the faculty does not accept a figure shown only on the journal's site |
| Fit | The scope lists "fuel prices and forecasting" and business and trade regulation. Most articles are engineering, so a rejection for scope is possible |
| Cost | No charge. Open access is optional: EUR 2,200 (2026 rate) |
| Review | Double-blind, 2–3 reviewers. The time to a decision is not published |
| Submit at | https://www.indersciencesubmissions.com/ |

## Files to upload

| File | Use |
|---|---|
| `Manuscript_anonymous.pdf` | **Main file. The system asks for a PDF.** |
| `Supplementary_anonymous.pdf` | Supplementary file (39 tables, 3 figures) |
| `Submission_form_data.md` | Text to paste into the online form. **Do not upload: it contains names.** Kept only on the author's computer, not in git |

`Manuscript_anonymous.docx`, `.tex` and `_Overleaf.zip` are the editable versions. The LaTeX version was not compiled, because this machine has no TeX; compile it in Overleaf before you use it.

## Requirements and status

| Requirement | Status |
|---|---|
| 5,000–7,000 words without tables, figures and references | Done: about 6,300 |
| Short title without uncommon abbreviations | Done: shortened, subtitle removed |
| Abstract under 150 words | Done: 148 (was 241) |
| 10–15 keywords | Done: 15 |
| UK English | Spelling converted; **a fluent speaker should still read the text** |
| Harvard references, alphabetical, with DOI; long URLs shortened | Done: 44 references |
| Figures in black and white, at the end | Done: both redrawn |
| SI units, currency identified | Done: tonnes, kt, US$ |
| No author names in the text or file properties | Done and checked by script, also for links, repository and commit numbers |
| Conflicts of interest declaration | Drafted; **all authors must confirm it** |
| AI declaration | Drafted; **must be confirmed, see below** |
| Informed consent | Not needed: no human participants |
| Permissions | Not needed: no third-party figures. Check the terms of use of the data providers once |
| Four suggested expert reviewers | **To do**, candidates in `Submission_form_data.md` |
| Biographical notes, about 100 words per author (maximum 150) | **To do** |

## What you must do before submitting

1. **Publish a new Zenodo version.** Version v1.0.0 (DOI 10.5281/zenodo.25446051) does not hold the analyses of 19–20 December: the corrected Bolivian data, the robustness tables, the five seeds and the exporter records. Table 7 and large parts of Sections 4.3–4.5 cannot be reproduced from it. They were committed on 20 December 2026; make a new GitHub release from that state and use the new DOI. Also correct the creator name on Zenodo, which is now only "Imanbek".
2. **Confirm the AI declaration.** Compare it with your AI-use log, add every other tool you used, and delete the red note in the text. Its sentence "verified and revised by the authors" must be true when you submit. You planned to rewrite the prose yourself; do that first.
3. **Agree the author list with both supervisors.** Names and order must be final at submission and cannot change after acceptance. All authors must have read the paper.
4. **Get the supervisors' approval** of the new title, the H4 result and the conflicts of interest statement, which says that the authors are a student and supervisors.
5. **Read the cited papers** that were so far assessed from their abstracts only.
6. **Run the plagiarism check.** Inderscience runs its own.
7. **Choose four expert reviewers.** None may be on an Inderscience editorial board or at your university, and at least two must be from outside Kyrgyzstan.
8. Do not submit the paper anywhere else while it is under review.

## Risks to discuss with the supervisors

- **Time.** The faculty counts only a *published* article, and the defence is on 1–5 June 2027. Inderscience gives no decision time, so publication by then is not certain. Backup: an arXiv preprint, which Inderscience allows (non-commercial server, CC BY licence) and the faculty accepts. Reviewers could then find your name, and the publisher accepts this.
- **Anonymity.** The public GitHub repository and the Zenodo record carry your name and the old title. The article does not point to them, but a search could find them.
- **Copyright.** Without open access you assign copyright to Inderscience. Ask how the thesis may reuse the text before you sign.
- **Findings.** H1–H3 are not supported and H4 depends on three series. The text says so plainly. Expect questions about what is new for the oil industry.

## Changes against the version of 20 December

- Title, abstract, keywords, section numbering, citation style and figures follow Inderscience.
- Two tables were cut because the supplement already has them: the common-case filter (S15) and the pinball loss by data treatment (S34).
- Terms that an oil and gas reader may not know are explained: LightGBM, pinball loss, ETS, SARIMA, HS.
- Commit numbers, the GitHub and Zenodo links and the author block were removed. Declarations were added.
- **No result changed.**

A paper in this journal that may be worth citing, if it fits after you have read it: Chiroma, Abubakar and Herawan (2017), "Soft computing approach for predicting OPEC countries' oil consumption", Vol. 15, No. 3. It was found by a search and has not been read or added.

## Rebuild

Edit only `manuscript/content_ijogct.py`, then run from `manuscript/`:

    ../../../04_Experiments_and_Data/.venv/Scripts/python make_figures_ijogct.py
    "C:/Program Files/Python311/python.exe" check_numbers_ijogct.py
    "C:/Program Files/Python311/python.exe" build_ijogct.py

The build reports the word counts, open placeholders and any identifying text. It uses the result files, `refs.bib` and helper scripts of `../Revision_2026-12-20/manuscript/`, so keep that folder.
