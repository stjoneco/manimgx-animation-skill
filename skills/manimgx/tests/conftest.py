"""Shared fixtures. Run from anywhere: uv run -q --no-project --with pytest --with pyyaml python -m pytest <skill dir>/tests

Integration tests (marked `render`) need a working `manimgx` on PATH and are skipped otherwise.
"""

import os
import shutil
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
EXAMPLES = SKILL / "examples"
sys.path.insert(0, str(SCRIPTS))

os.environ.setdefault("PYTHONUTF8", "1")  # subprocesses print UTF-8 on Windows too
os.environ["PYTHONIOENCODING"] = "utf-8"
HAS_MANIMGX = shutil.which("manimgx") is not None


def pytest_configure(config):
    config.addinivalue_line("markers", "render: needs a working manimgx installation (GPU or lavapipe)")


def pytest_collection_modifyitems(config, items):
    if HAS_MANIMGX:
        return
    skip = pytest.mark.skip(reason="manimgx not on PATH")
    for item in items:
        if "render" in item.keywords:
            item.add_marker(skip)


@pytest.fixture
def skill_dir() -> Path:
    return SKILL
