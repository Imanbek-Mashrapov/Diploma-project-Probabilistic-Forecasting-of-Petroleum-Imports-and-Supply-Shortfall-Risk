# Reference check (2026-12-19)

Bibliography: `manuscript/refs.bib`, 44 entries, all cited. Every DOI was resolved through the Crossref API and the authors, title, journal, volume, issue, pages and year were compared. Entries without a DOI were checked on the publisher's page.

## Corrected

| Key | Draft | Now | Evidence |
|---|---|---|---|
| `grinsztajn2022` | arXiv; "... on tabular data?" | NeurIPS 35, Datasets and Benchmarks Track, pp. 507–520, doi 10.52202/068431-0037; title "... on typical tabular data?" | papers.nips.cc record |
| `romano2019` | arXiv | NeurIPS 32, pp. 3543–3553 | NeurIPS record and metadata |
| `zaffran2022` | arXiv; author order of the preprint | ICML 2022, PMLR 162, pp. 25834–25866; author order of the published paper | proceedings.mlr.press |
| `oreshkin2019` | arXiv, 2019 | ICLR 2020 | iclr.cc poster page |
| `veselinovic2020` | p. 343, 2021 | vol. 17, no. 4, pp. 343–356, 2020 | first page of the article PDF (Crossref has no volume and lists the online date, 2021) |
| `sizza2026` | 2025 | 2026 | Crossref: vol. 60 no. 1; issue 59(6) is dated December 2025 |
| `eia_brent` | daily series, "n.d." | monthly series, accessed Nov. 2, 2026 | the code reads `RBRTEm.xls`, file dated 2026-11-02 |
| `unsd_energy` | link returned an error | link to the UNdata explorer page | opened |
| `economistkg2026` | source of the 95% Russian share | removed; the share is computed from Comtrade | – |

## Added

| Key | Use |
|---|---|
| `ohrlls` | UN list of landlocked developing countries |
| `meduza2025` | Russian gasoline export ban from August 2025 (already in the event calendar) |
| `spglobal2025` | Kyrgyz price warning of October 2025 (already in the event calendar) |

## Confirmed without change

24 entries with a DOI match Crossref, among them the 2026 papers questioned by the reviewer: `kwon2026` (Frontiers in Marine Science 13, art. 1956773), `chinn2026` (Journal of Forecasting 45(6), 2954–2968), `yolusever2026` (Forecasting 8(5), 89). `intarasat2026` is a
Research Square preprint; a search found no journal version. `ke2017` pages 3146–3154 match the NeurIPS metadata.

## Limits of this check

- It covers bibliographic data, not whether each source supports the sentence that cites it. Several sources were read only as abstracts in the literature review (see `Literature_Review/`).
- `nsc2026` (stat.gov.kg) and `eia_brent` (eia.gov) could not be opened by the automated check on this date (time-out, access refused). Both files are stored in `04_Experiments_and_Data/Datasets/raw/`.
- `spglobal2025` refused automated access; title, date and content were seen through a search engine only. `holm1979` (JSTOR) and the OpenReview page of `oreshkin2019` open a browser check.
