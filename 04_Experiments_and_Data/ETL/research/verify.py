"""Data-integrity verification: `python run.py verify_data [--scope all|research|raw|modeling] [--json PATH]`.

Read-only. Nothing here rewrites VERSION.json, a manifest or a data file: a mismatch is reported, never repaired.

Checks
- research: every file listed in Datasets/research/VERSION.json exists, has the recorded size and SHA-256;
  unlisted files are reported as unexpected; the dataset snapshot equals `snapshot_id` in settings.yaml.
- raw: the SHA-256 of Datasets/raw/un_comtrade/<snapshot>/manifest.jsonl equals VERSION.json `raw_manifest_sha256`,
  and every response named in each snapshot manifest exists with its recorded SHA-256. Responses with zero
  rows (`status: empty`) are counted apart: they are stored API answers with no records, not missing files.
- modeling: Datasets/modeling artifacts against Results/engineering/artifact_checksums.json, if that record exists.
- content: the research target is never zero (absent months stay NaN, never filled with 0).

A file whose bytes differ from the record only by CRLF/LF line endings is reported as `eol_only`, a warning:
the content is identical but the bytes, and so the SHA-256, are not. Every other mismatch is critical and makes
the command exit with status 1. A raw file listed twice in its manifest (the same task downloaded twice by
concurrent runs) is `duplicate_record`, a warning, when the stored file matches one record and the row counts agree.
"""
import hashlib
import json
import logging
from dataclasses import dataclass, field
from pathlib import Path

from Utils.config import DATA, RAW, REPORTS, ROOT

log = logging.getLogger("verify")

RESEARCH = DATA / "research"
MODELING = DATA / "modeling"
CHECKSUMS = REPORTS / "engineering" / "artifact_checksums.json"
SCOPES = ("research", "raw", "modeling", "content")
CRITICAL = {"missing", "size_mismatch", "sha_mismatch", "violation"}


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def _eol_variants(path):
    """SHA-256 of the file with all line endings as LF and as CRLF (text files only)."""
    b = path.read_bytes()
    lf = b.replace(b"\r\n", b"\n")
    return {hashlib.sha256(lf).hexdigest(), hashlib.sha256(lf.replace(b"\n", b"\r\n")).hexdigest()}


def check_file(path, expected_sha, expected_bytes=None, text=False):
    """Status of one file against its record: ok, missing, eol_only, size_mismatch or sha_mismatch."""
    if not path.exists():
        return "missing"
    actual = sha256(path)
    if actual == expected_sha:
        return "ok" if expected_bytes is None or path.stat().st_size == expected_bytes else "size_mismatch"
    if text and expected_sha in _eol_variants(path):
        return "eol_only"
    if expected_bytes is not None and path.stat().st_size != expected_bytes:
        return "size_mismatch"
    return "sha_mismatch"


@dataclass
class Section:
    name: str
    checked: int = 0
    statuses: dict = field(default_factory=dict)
    problems: list = field(default_factory=list)   # (path, status, note)
    notes: list = field(default_factory=list)
    critical: bool = False
    extra: dict = field(default_factory=dict)

    def add(self, path, status, note=""):
        self.checked += 1
        self.statuses[status] = self.statuses.get(status, 0) + 1
        if status != "ok":
            self.problems.append((str(path), status, note))
        if status in CRITICAL:
            self.critical = True

    def fail(self, note):
        self.critical = True
        self.notes.append("CRITICAL: " + note)

    def as_dict(self):
        return {"checked": self.checked, "statuses": self.statuses, "critical": self.critical, "notes": self.notes,
                "problems": [{"path": p, "status": s, "note": n} for p, s, n in self.problems]}


def _rel(p):
    try:
        return Path(p).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(p)


def load_version(research=RESEARCH):
    p = research / "VERSION.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def verify_research(version, settings, research=RESEARCH):
    s = Section("research")
    if version is None:
        s.fail(f"{_rel(research / 'VERSION.json')} is missing; the research dataset cannot be identified")
        return s
    if version.get("comtrade_snapshot") != settings["snapshot_id"]:
        s.fail(f"dataset snapshot {version.get('comtrade_snapshot')} differs from settings snapshot_id {settings['snapshot_id']}: "
               "data from different snapshots must not be mixed")
    for name, meta in sorted(version["files"].items()):
        p = research / name
        status = check_file(p, meta["sha256"], meta["bytes"], text=p.suffix in {".csv", ".json", ".md"})
        note = {"missing": "git-ignored parquet: restore the frozen data bundle or run `python run.py phase2`",
                "eol_only": "content identical, line endings differ (CRLF vs LF); see docs/data_integrity.md"}.get(status, "")
        if status == "missing" and p.suffix == ".csv":
            note = "tracked in git: check out the file again"
        s.add(_rel(p), status, note)
    listed = set(version["files"]) | {"VERSION.json"}
    for p in sorted(research.glob("*")):
        if p.is_file() and p.name not in listed:
            s.notes.append(f"unexpected file not in VERSION.json: {_rel(p)}")
    return s


def verify_raw(version, settings, raw=RAW):
    s = Section("raw")
    root = raw / "un_comtrade"
    snapshot = settings["snapshot_id"]
    snapshots = sorted(p.name for p in root.glob("*") if (p / "manifest.jsonl").exists()) if root.exists() else []
    if snapshot not in snapshots:
        s.fail(f"raw snapshot {snapshot} is not present under {_rel(root)} (git-ignored, ~700 MB); provenance of the research "
               "dataset cannot be checked. Restore the frozen data bundle (docs/data_integrity.md); never re-download it under the same snapshot_id")
    for snap in snapshots:
        manifest = root / snap / "manifest.jsonl"
        if snap == snapshot and version is not None:
            ok = sha256(manifest) == version.get("raw_manifest_sha256")
            s.add(_rel(manifest), "ok" if ok else "sha_mismatch", "" if ok else "manifest differs from VERSION.json raw_manifest_sha256")
        counts = {"records": 0, "files": 0, "ok_rows": 0, "empty_rows": 0, "duplicate_records": 0}
        by_file = {}
        for line in manifest.open(encoding="utf-8"):
            rec = json.loads(line)
            counts["records"] += 1
            if rec.get("sha256") and rec.get("file"):
                by_file.setdefault(rec["file"], []).append(rec)
            elif rec.get("status") in ("ok", "empty"):
                s.notes.append(f"{snap}: manifest record {rec.get('task')} has no file hash (status {rec.get('status')})")
        for rel, recs in by_file.items():
            counts["files"] += 1
            counts["empty_rows" if recs[-1].get("status") == "empty" or recs[-1].get("rows") == 0 else "ok_rows"] += 1
            p = root / snap / rel
            statuses = [check_file(p, r["sha256"]) for r in recs]
            if len(recs) == 1 or "missing" in statuses:
                s.add(_rel(p), statuses[0])
            elif "ok" in statuses and len({r.get("rows") for r in recs}) == 1:
                # The same task was downloaded more than once (two runs at the same time). The stored file matches one
                # record; the others describe an overwritten download with the same row count. Readers drop the repeated rows.
                counts["duplicate_records"] += len(recs) - 1
                s.add(_rel(p), "duplicate_record", f"{len(recs)} manifest records, file matches one, equal row counts")
            else:
                s.add(_rel(p), "sha_mismatch", f"{len(recs)} manifest records; file matches none, or row counts differ")
        s.extra[snap] = counts
        s.notes.append(f"snapshot {snap}{' (active)' if snap == snapshot else ' (other vintage, read-only)'}: "
                       f"{counts['files']} stored responses ({counts['records']} manifest records), {counts['ok_rows']} with records, "
                       f"{counts['empty_rows']} stored empty answers (zero records returned, not missing data)"
                       + (f", {counts['duplicate_records']} duplicate manifest records from concurrent downloads" if counts["duplicate_records"] else ""))
    official = raw / "official_kg" / "manifest.json"
    if official.exists():
        for rec in json.loads(official.read_text(encoding="utf-8")):
            s.add(_rel(raw / "official_kg" / rec["file"]), check_file(raw / "official_kg" / rec["file"], rec["sha256"]))
    return s


def verify_modeling(modeling=MODELING, record=CHECKSUMS):
    s = Section("modeling")
    if not record.exists():
        s.notes.append(f"no checksum record at {_rel(record)}; modelling artifacts only checked for presence")
        for name in ("features.parquet", "forecasts_raw.parquet", "forecasts.parquet"):
            s.add(_rel(modeling / name), "ok" if (modeling / name).exists() else "missing")
        return s
    rec = json.loads(record.read_text(encoding="utf-8"))
    s.notes.append(f"record: rules_version {rec.get('rules_version')}, recorded {rec.get('recorded_on')}")
    for rel, meta in sorted(rec["files"].items()):
        p = ROOT / rel
        status = check_file(p, meta["sha256"], meta["bytes"], text=p.suffix in {".csv", ".json", ".md"})
        note = "git-ignored model output: restore the frozen data bundle or run features/backtest/evaluate" if status == "missing" else ""
        s.add(rel, status, note)
    return s


def verify_content(research=RESEARCH):
    """Missing stays missing: the target mass is NaN for absent months and never 0."""
    s = Section("content")
    p = research / "petroleum_imports_monthly.parquet"
    if not p.exists():
        s.notes.append(f"{_rel(p)} absent; content checks skipped (reported under research)")
        return s
    import pandas as pd
    m = pd.read_parquet(p, columns=["import_mass_t", "data_status"])
    zeros = int((m.import_mass_t == 0).sum())
    s.add("rule: import_mass_t is never 0", "ok" if zeros == 0 else "violation",
          f"{zeros} months hold 0; the missing-data policy forbids zero-filling")
    na = m[m.import_mass_t.isna()].data_status.value_counts().to_dict()
    s.notes.append(f"{len(m)} series-months: {int(m.import_mass_t.notna().sum())} with mass, {int(m.import_mass_t.isna().sum())} missing "
                   f"(by reason: {', '.join(f'{k} {v}' for k, v in na.items())}); zero values: {zeros}")
    return s


def run(settings, scope="all", json_path=None, research=RESEARCH, raw=RAW, modeling=MODELING, record=CHECKSUMS):
    """Run the checks, print a summary and return the process exit code (0 pass, 1 critical failure)."""
    scopes = SCOPES if scope == "all" else (scope,)
    version = load_version(research)
    sections = []
    if "research" in scopes:
        sections.append(verify_research(version, settings, research))
    if "raw" in scopes:
        sections.append(verify_raw(version, settings, raw))
    if "modeling" in scopes:
        sections.append(verify_modeling(modeling, record))
    if "content" in scopes:
        sections.append(verify_content(research))

    files = [st for sec in sections if sec.name != "content" for st in [sec.statuses]]
    total = sum(sum(x.values()) for x in files)
    ok = sum(x.get("ok", 0) for x in files)
    missing = sum(x.get("missing", 0) for x in files)
    mism = sum(x.get("sha_mismatch", 0) + x.get("size_mismatch", 0) for x in files)
    eol = sum(x.get("eol_only", 0) for x in files)
    critical = any(sec.critical for sec in sections)
    dup = sum(x.get("duplicate_record", 0) for x in files)
    status = "FAIL" if critical else ("PASS_WITH_WARNINGS" if eol or dup or any(sec.problems or any(n.startswith("unexpected") for n in sec.notes) for sec in sections) else "PASS")
    summary = {"dataset_version": version and version.get("dataset_version"), "snapshot_id": settings["snapshot_id"],
               "dataset_snapshot": version and version.get("comtrade_snapshot"), "built_on": version and version.get("built_on"),
               "rules_version": settings.get("modeling", {}).get("rules_version"), "scope": scope,
               "files_checked": total, "valid": ok, "missing": missing, "checksum_mismatches": mism, "eol_only": eol, "duplicate_records": dup, "status": status,
               "sections": {sec.name: sec.as_dict() for sec in sections}}

    print(f"Dataset version   : {summary['dataset_version']}  (built {summary['built_on']})")
    print(f"Snapshot ID       : {summary['snapshot_id']}  (dataset records {summary['dataset_snapshot']})")
    print(f"Rules version     : {summary['rules_version']}")
    print(f"Files checked     : {total}")
    print(f"Valid             : {ok}")
    print(f"Missing           : {missing}")
    print(f"Checksum mismatch : {mism}")
    print(f"Line-ending only  : {eol}  (warning: content identical, bytes differ)")
    print(f"Duplicate records : {dup}  (warning: file stored once, listed twice in its manifest)")
    for sec in sections:
        print(f"\n[{sec.name}] {sec.checked} checked {sec.statuses}{'  CRITICAL' if sec.critical else ''}")
        for n in sec.notes:
            print("  - " + n)
        for p, st, note in sec.problems[:15]:
            print(f"  ! {st:<13} {p}{'  (' + note + ')' if note else ''}")
        if len(sec.problems) > 15:
            print(f"  ... {len(sec.problems) - 15} more problems (see --json)")
    print(f"\nOverall integrity : {status}")
    if json_path:
        Path(json_path).parent.mkdir(parents=True, exist_ok=True)
        Path(json_path).write_text(json.dumps(summary, indent=1), encoding="utf-8")
    return 1 if critical else 0


def record_modeling(settings, paths, record=CHECKSUMS):
    """Write the checksum record of frozen modelling artifacts. Used once, after the reproduction check confirmed them."""
    files = {}
    for p in paths:
        p = Path(p)
        files[_rel(p)] = {"bytes": p.stat().st_size, "sha256": sha256(p)}
    import datetime as dt
    rec = {"rules_version": settings["modeling"]["rules_version"], "snapshot_id": settings["snapshot_id"],
           "recorded_on": dt.date.today().isoformat(), "files": files}
    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    return rec
