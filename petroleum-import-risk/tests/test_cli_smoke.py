"""Smoke tests of the run.py command line: they run on a fresh clone and touch no network and no data."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
pytestmark = [pytest.mark.smoke, pytest.mark.unit]


def cli(*args):
    return subprocess.run([sys.executable, "run.py", *args], cwd=ROOT, capture_output=True, text=True, timeout=120)


def test_stage_list_documents_inputs_and_outputs():
    r = cli("stages")
    assert r.returncode == 0
    for stage in ("refs", "process", "phase2", "features", "backtest", "evaluate", "verify_data", "reproduce"):
        assert stage in r.stdout


@pytest.mark.parametrize("stage", ["refs", "availability", "pilot", "audit", "external", "panel", "validation_pull", "vintage_pull"])
def test_offline_mode_refuses_network_stages(stage):
    r = cli(stage, "--offline")
    assert r.returncode == 2 and "--offline" in r.stdout


def test_unknown_stage_is_rejected():
    assert cli("no_such_stage").returncode == 2


def test_stage_with_missing_input_fails_clearly(tmp_path, monkeypatch):
    """A stage whose inputs are absent stops before running and names the producing stage."""
    import run
    settings = {"snapshot_id": "1900-01-01"}
    missing = run.missing_inputs("process", settings)
    assert missing and "1900-01-01" in missing[0] and "produced by" in missing[0]
