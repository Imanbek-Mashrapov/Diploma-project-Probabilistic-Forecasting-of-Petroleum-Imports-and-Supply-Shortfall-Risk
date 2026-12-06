"""Integrity checker (ETL/research/verify.py) on small synthetic trees: every status and the exit code."""
import hashlib
import json

import pandas as pd
import pytest

from ETL.research import verify as vf

pytestmark = pytest.mark.unit
SETTINGS = {"snapshot_id": "2099-01-01", "modeling": {"rules_version": "T"}}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def make_tree(tmp_path, csv=b"a,b\r\n1,2\r\n", zeros=False):
    research, raw = tmp_path / "research", tmp_path / "raw"
    snap = raw / "un_comtrade" / SETTINGS["snapshot_id"]
    (snap / "bilateral").mkdir(parents=True)
    research.mkdir()
    (research / "table.csv").write_bytes(csv)
    pd.DataFrame({"import_mass_t": [1.0, None, 0.0 if zeros else 3.0], "data_status": ["observed", "reporting_interruption", "observed"]}
                 ).to_parquet(research / "petroleum_imports_monthly.parquet")
    body = b'{"data": [1]}'
    (snap / "bilateral" / "t1.json").write_bytes(body)
    (snap / "bilateral" / "t2.json").write_bytes(b'{"data": []}')
    recs = [{"task": "t1", "dataset": "bilateral", "status": "ok", "rows": 1, "sha256": sha(body), "file": "bilateral/t1.json"},
            {"task": "t2", "dataset": "bilateral", "status": "empty", "rows": 0, "sha256": sha(b'{"data": []}'), "file": "bilateral/t2.json"}]
    (snap / "manifest.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs), encoding="utf-8")
    files = {n: {"bytes": (research / n).stat().st_size, "sha256": sha((research / n).read_bytes())}
             for n in ("table.csv", "petroleum_imports_monthly.parquet")}
    (research / "VERSION.json").write_text(json.dumps({"dataset_version": "9.9", "comtrade_snapshot": SETTINGS["snapshot_id"],
                                                       "raw_manifest_sha256": sha((snap / "manifest.jsonl").read_bytes()), "files": files}))
    return research, raw, snap


def run(tmp_path, research, raw, scope="all"):
    out = tmp_path / "out.json"
    code = vf.run(SETTINGS, scope=scope, json_path=out, research=research, raw=raw, modeling=tmp_path / "none", record=tmp_path / "none.json")
    return code, json.loads(out.read_text())


def test_intact_tree_passes(tmp_path):
    research, raw, _ = make_tree(tmp_path)
    code, s = run(tmp_path, research, raw, scope="research")
    assert code == 0 and s["status"] == "PASS" and s["valid"] == s["files_checked"] == 2
    code, s = run(tmp_path, research, raw, scope="raw")
    assert code == 0 and s["sections"]["raw"]["statuses"] == {"ok": 3}


def test_empty_response_is_counted_apart_from_missing(tmp_path):
    research, raw, _ = make_tree(tmp_path)
    _, s = run(tmp_path, research, raw, scope="raw")
    assert any("1 stored empty answers" in n for n in s["sections"]["raw"]["notes"]) and s["missing"] == 0


def test_modified_file_is_a_critical_mismatch(tmp_path):
    research, raw, _ = make_tree(tmp_path)
    (research / "table.csv").write_bytes(b"a,b\r\n1,3\r\n")
    code, s = run(tmp_path, research, raw, scope="research")
    assert code == 1 and s["checksum_mismatches"] == 1 and s["status"] == "FAIL"


def test_line_ending_only_difference_is_a_warning(tmp_path):
    research, raw, _ = make_tree(tmp_path)
    (research / "table.csv").write_bytes(b"a,b\n1,2\n")       # what a git checkout with eol=lf produces
    code, s = run(tmp_path, research, raw, scope="research")
    assert code == 0 and s["eol_only"] == 1 and s["status"] == "PASS_WITH_WARNINGS"


def test_missing_file_and_missing_snapshot_fail(tmp_path):
    research, raw, snap = make_tree(tmp_path)
    (research / "petroleum_imports_monthly.parquet").unlink()
    code, s = run(tmp_path, research, raw, scope="research")
    assert code == 1 and s["missing"] == 1
    (snap / "manifest.jsonl").rename(snap / "manifest.bak")
    code, s = run(tmp_path, research, raw, scope="raw")
    assert code == 1 and any("not present" in n for n in s["sections"]["raw"]["notes"])


def test_raw_response_changed_on_disk_fails(tmp_path):
    research, raw, snap = make_tree(tmp_path)
    (snap / "bilateral" / "t1.json").write_bytes(b'{"data": [2]}')
    code, s = run(tmp_path, research, raw, scope="raw")
    assert code == 1 and s["checksum_mismatches"] == 1


def test_duplicate_manifest_record_is_a_warning(tmp_path):
    research, raw, snap = make_tree(tmp_path)
    m = snap / "manifest.jsonl"
    first = json.loads(m.read_text().splitlines()[0])
    with m.open("a") as f:   # a concurrent run downloaded t1 again; its bytes differ (e.g. elapsedTime), the stored file is the first
        f.write(json.dumps({**first, "sha256": sha(b"other bytes")}) + "\n")
    v = json.loads((research / "VERSION.json").read_text())
    (research / "VERSION.json").write_text(json.dumps({**v, "raw_manifest_sha256": sha(m.read_bytes())}))
    code, s = run(tmp_path, research, raw, scope="raw")
    assert code == 0 and s["duplicate_records"] == 1


def test_snapshot_mismatch_is_critical(tmp_path):
    research, raw, _ = make_tree(tmp_path)
    code = vf.run({**SETTINGS, "snapshot_id": "2099-02-02"}, scope="research", research=research, raw=raw)
    assert code == 1


def test_zero_mass_violates_missing_data_policy(tmp_path):
    research, raw, _ = make_tree(tmp_path, zeros=True)
    code, s = run(tmp_path, research, raw, scope="content")
    assert code == 1 and s["sections"]["content"]["statuses"] == {"violation": 1}


def test_verify_never_writes_into_the_checked_tree(tmp_path):
    research, raw, _ = make_tree(tmp_path)
    before = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    vf.run(SETTINGS, research=research, raw=raw, modeling=tmp_path / "none", record=tmp_path / "none.json")
    assert {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()} == before
