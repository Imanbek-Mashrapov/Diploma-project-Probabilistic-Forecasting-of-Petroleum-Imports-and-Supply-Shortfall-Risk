"""Shared fixtures and the prerequisite check.

Markers (pytest.ini): unit, data, api, integration, smoke. A test that needs built data or model outputs calls
`require_artifacts`; when a file is absent the test FAILS and names the file and the stage that writes it.
Deselect such tests explicitly instead, e.g. `pytest -m "not data and not integration"` on a fresh clone.
"""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def require_artifacts(*items):
    """items: (relative path, producing command). Fails, never skips, when a prerequisite is missing."""
    missing = [f"{rel}  <- {how}" for rel, how in items if not (ROOT / rel).exists()]
    if missing:
        pytest.fail("missing test prerequisite(s):\n  " + "\n  ".join(missing)
                    + "\nBuild or restore them (docs/reproducibility.md), or deselect with -m 'not data and not integration'.",
                    pytrace=False)


@pytest.fixture(scope="module")
def synthetic_monitor(tmp_path_factory):
    """Point the monitor at the SYNTHETIC fixture tree for one test module; restores the real paths afterwards."""
    from src.modeling import panel as pn
    from src.monitor import service as svc
    from tests.fixtures import synthetic_monitor as syn

    paths = syn.build(tmp_path_factory.mktemp("synthetic_monitor"))
    mp = pytest.MonkeyPatch()
    mp.setattr(pn, "RESEARCH", paths["research"])
    mp.setattr(pn, "MODELING", paths["modeling"])
    mp.setattr(pn, "REPORTS", paths["reports"])
    mp.setattr(svc, "REPORTS", paths["reports"])
    svc.clear_caches()
    yield paths
    mp.undo()
    svc.clear_caches()


@pytest.fixture()
def api(synthetic_monitor):
    from fastapi.testclient import TestClient
    from src.monitor.api import app
    return TestClient(app)
