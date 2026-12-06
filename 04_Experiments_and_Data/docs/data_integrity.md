# Data integrity and provenance

## What is recorded

| Record | Covers | Written by |
|---|---|---|
| `Datasets/raw/un_comtrade/<snapshot>/manifest.jsonl` | every Comtrade response: task, parameters, status (`ok`, `empty`, `failed`, ...), rows, retrieval time, SHA-256, file | `ComtradeClient.fetch`, at download time |
| `Datasets/raw/official_kg/manifest.json` | National Statistical Committee files: title, file, SHA-256 | `run.py validation_pull` / `kyrgyz.py` |
| `Datasets/processed/external_manifest.json` | external sources (EIA, GPR, BIS, IMF, World Bank) | `run.py external` |
| `Datasets/research/VERSION.json` | dataset version, snapshot, window, SHA-256 of the raw manifest, size and SHA-256 of every research file | `run.py phase2` |
| `Results/engineering/artifact_checksums.json` | size and SHA-256 of the frozen modelling artifacts (`Datasets/modeling/*.parquet`) and analytical datasets | recorded once on 2026-12-02, after `run.py reproduce` confirmed they reproduce the tracked results |
| `pir-data-<snapshot>-v<version>.zip` + `.sha256` | the git-ignored data of one snapshot, with `BUNDLE_MANIFEST.json` (SHA-256 per file) | `tools/data_bundle.py pack` |

Records are never regenerated to make a check pass. A mismatch is investigated and reported.

## `python run.py verify_data`

Read-only. Options: `--scope all|research|raw|modeling|content`, `--json PATH`.

| Section | Check | Critical when |
|---|---|---|
| research | every file in `VERSION.json` exists with its size and SHA-256; unlisted files reported; dataset snapshot = `snapshot_id` | missing, size or hash mismatch, snapshot mismatch |
| raw | raw manifest hash = `VERSION.json raw_manifest_sha256`; every response in every snapshot manifest matches its hash; official NSC files | active snapshot absent, file missing or changed |
| modeling | files in `artifact_checksums.json` | missing or changed |
| content | `import_mass_t` is never 0 (absent months stay NaN) | any zero |

Statuses: `ok`; `missing`, `size_mismatch`, `sha_mismatch`, `violation` (critical, exit code 1); `eol_only` and `duplicate_record`
(warnings, exit 0, overall `PASS_WITH_WARNINGS`).

The output gives dataset version, snapshot ID, rules version, files checked, valid, missing, checksum mismatches, warnings and the overall status.

### Missing data versus zero observations

- A **stored empty answer** (`status: empty`, `rows: 0`) is an API response with no records: Comtrade published nothing for that
  reporter-period-code. It is a file with a hash, not missing data. Snapshot `2026-11-02`: 878 responses, 799 with records, 79 empty.
- A **missing file** is a response the manifest records but the disk does not have: critical.
- In the research data, a month without usable mass is **NaN with a reason** in `data_status` (`outside_reporting_span`,
  `no_record_in_published_month`, `reporting_interruption`, `mass_rejected_by_check`, `value_reported_mass_missing`). It is never 0:
  Comtrade does not report zero flows, so a true zero cannot be proved. `verify_data` checks this rule.

## Findings and their treatment (2026-12-02)

### Research CSVs: line endings (A1)

`country_product_coverage.csv`, `data_quality_report.csv` and `transformation_log.csv` were written on Windows with CRLF line endings and
hashed as written. `.gitattributes` had `*.csv text eol=lf`, so Git stored and checked out LF: on every fresh clone the bytes, and so the
SHA-256, differed from `VERSION.json`, although the content is identical (the git blob converted back to CRLF reproduces the recorded hash).

Treatment: `VERSION.json` was **not** regenerated. `.gitattributes` now marks `Datasets/research/*.csv` and `Datasets/research/VERSION.json`
as `-text`, so Git stores and checks out the recorded bytes. Stage them with `git add --renormalize Datasets/research` (plain `git add`
does not notice an attribute change) and commit: this stores the CRLF bytes once; clones made after that commit
match `VERSION.json` exactly. `verify_data` reports any remaining LF/CRLF-only difference as `eol_only` (a warning, content identical)
so it is visible but not confused with a changed file.

Known for the next dataset version: pandas and `Path.write_text` write the platform's line ending, so a rebuild on Linux would produce
LF files with different hashes than on Windows. Writing LF explicitly would change the frozen v1.0.0 hashes on the next rebuild, so it
is deferred to the next dataset version.

### Vintage snapshot 2026-11-25: duplicate manifest records (A6)

73 tasks of the second Comtrade pull were downloaded twice by two `vintage_pull` runs at the same time (their manifest timestamps
interleave). Each stored file matches one of its two records; the responses differ in Comtrade's `elapsedTime` field and have equal
row counts. `vintage.monthly_totals` removes the repeated rows with `drop_exact_duplicates`, so the vintage comparison is unaffected.
No record or file was deleted; `verify_data` reports them as `duplicate_record`. `ComtradeClient` now takes an exclusive lock per
snapshot (`Datasets/raw/un_comtrade/.<snapshot>.lock`), so a second concurrent download stops with `SnapshotBusy`.

### Raw snapshot on a fresh clone (A5)

The raw snapshot is git-ignored. On a clone `verify_data` fails with "raw snapshot 2026-11-02 is not present". It can be recovered only from
the frozen data bundle (or the author's machine); re-downloading creates a different vintage. See [reproducibility.md](reproducibility.md).

## Source files are preserved

Nothing in `verify_data`, `reproduce` or `tools/data_bundle.py restore` writes into `Datasets/raw/`, `Datasets/research/` or `Datasets/modeling/`
existing files. `restore` writes only absent files and reports conflicts. A unit test checks that `verify_data` leaves the checked tree unchanged.
