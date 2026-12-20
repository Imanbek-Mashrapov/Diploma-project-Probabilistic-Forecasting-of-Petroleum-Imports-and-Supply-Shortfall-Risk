# Reference check (second pass, 2026-12-20)

Bibliography: `manuscript/refs.bib`, 44 entries, all cited. This pass repeats and extends the check of 2026-12-19. For every entry we opened the link. For every DOI we also asked the DOI registry where it points and compared title, authors, journal, volume, issue, pages or
article number and year with the Crossref record.

## Result

| Check | Result |
|---|---|
| DOIs registered and pointing to the article | 27 of 27 |
| Metadata equal to Crossref | 25 of 27; the two differences are explained below and the bibliography is right |
| Entries without a DOI (17) | 14 pages open; `eia_brent` and `spglobal2025` refuse automated access; `ke2017` is cited without a link, its pages (3146–3154) match the NeurIPS record |
| Retraction or correction notices at Crossref | none |

A publisher that answers a script with "403" (Wiley, Taylor & Francis, Oxford, AEA, AMS) still has a registered DOI that leads to the article; the pages open in a browser.

## Publications of 2026

| Key | Journal record (Crossref, 2026-12-20) | DOI leads to | Status |
|---|---|---|---|
| `kwon2026` | M. Kwon, D. Jeong. Frontiers in Marine Science, vol. 13, article 1956773, published 23 Sept. 2026 | frontiersin.org, full text opens | Confirmed. The two statements we take from it are in its abstract: the learned rankings captured 31% of evaluable onset events, and the concentration ranking was below the base rate |
| `chinn2026` | M. Chinn, B. Meunier, S. Stumpner. Journal of Forecasting, vol. 45, no. 6, pp. 2954–2968, Sept. 2026 | onlinelibrary.wiley.com | Confirmed |
| `yolusever2026` | A. Yolusever. Forecasting, vol. 8, no. 5, article 89, 18 Sept. 2026 | mdpi.com | Confirmed |
| `sizza2026` | H. Sizza, A. Nyangarika, T. Kivevele. Quality & Quantity, vol. 60, no. 1, pp. 995–1021; online 23 July 2025 | link.springer.com | Confirmed. Crossref gives only the online year 2025; volume 60 is the 2026 volume (volume 59, no. 6 is dated December 2025) |
| `intarasat2026` | U. Intarasat, N. Bootwisas, P. Marupanthorn. Research Square preprint, posted 7 July 2026 | researchsquare.com, version 1 | DOI works. The page shows "Under Review" and no published version, so it is cited as a preprint |

## Differences from Crossref

| Key | Crossref | Bibliography | Why the bibliography is right |
|---|---|---|---|
| `veselinovic2020` | issue 1, p. 343, 2021, no volume | vol. 17, no. 4, pp. 343–356, 2020 | First page of the article: "Vol. 17, No 4, 2020, pp. 343 - 356" |
| `sizza2026` | 2025 (online) | 2026 (volume) | See above |

## Sources of the event calendar

All 91 links of the calendar were opened by script: 54 opened, 35 were refused or timed out for a script (S&P Global, Bloomberg, The Moscow Times, RFE/RL, Euronews and others), and 2 no longer existed. Both were replaced in `config/shock_events.csv`:
the Kpler article by its English version, the NewsDay article by its archived copy. No event, date or role changed.

## Limits

- The check covers bibliographic data. Only for Kwon and Jeong did we also compare our statements with the text. Several other papers were read as abstracts only in the literature review; the author still has to read them.
- The links refused to a script should be opened once in a browser before submission.

Corrections made in the first pass (NeurIPS, ICML and ICLR versions instead of arXiv, the Serbian article, the Brent series) are listed in `../Revision_2026-12-19/reference_check.md`.
