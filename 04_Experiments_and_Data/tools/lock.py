"""Regenerate the pinned lock files with uv (https://docs.astral.sh/uv/). Run from 04_Experiments_and_Data/:

    python -m pip install uv          # once, into any interpreter
    python tools/lock.py

Locks are universal (one file for Windows, Linux and macOS, Python >= 3.11.5) and carry SHA-256 hashes.
Versions are constrained to tools/constraints-research-venv.txt, the `pip freeze` of the environment that
produced the v1.0 results (2026-11-24/27), so a lock refresh does not silently move the research stack.
PyTorch is resolved against the CPU wheel index (`--torch-backend cpu`): no CUDA packages are pulled in.

    requirements.lock          <- requirements.txt            research pipeline, models, monitor, tests
    requirements-extras.lock   <- requirements-extras.txt     embedded PostgreSQL test, EDA notebook (on top of the above)
    requirements-monitor.lock  <- requirements-monitor.txt    monitor runtime only (Docker image)
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONSTRAINTS = "tools/constraints-research-venv.txt"
COMMON = ["--universal", "--python-version", "3.11.5", "--generate-hashes", "--no-header"]


def uv():
    exe = shutil.which("uv")
    if exe:
        return [exe]
    try:
        subprocess.run([sys.executable, "-m", "uv", "--version"], check=True, capture_output=True)
        return [sys.executable, "-m", "uv"]
    except (subprocess.CalledProcessError, FileNotFoundError):
        sys.exit("uv not found: python -m pip install uv")


def compile_lock(src, out, *extra):
    cmd = uv() + ["pip", "compile", src, *COMMON, "-c", CONSTRAINTS, *extra, "-o", out]
    print(" ".join(cmd[len(uv()):]))
    subprocess.run(cmd, cwd=ROOT, check=True)
    body = (ROOT / out).read_text(encoding="utf-8")
    header = (f"# Pinned from {src} by tools/lock.py (uv pip compile {' '.join(COMMON)} -c {CONSTRAINTS} {' '.join(extra)}).\n"
              "# Install: see docs/installation.md. Do not edit by hand.\n")
    (ROOT / out).write_text(header + body, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    compile_lock("requirements.txt", "requirements.lock", "--torch-backend", "cpu")
    compile_lock("requirements-extras.txt", "requirements-extras.lock", "-c", "requirements.lock")
    compile_lock("requirements-monitor.txt", "requirements-monitor.lock")
