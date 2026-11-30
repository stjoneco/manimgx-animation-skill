"""Native inspection is sampled: a collision between play endings passes default inspection
and is caught only at the right moment (`manimgx inspect -t`)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import SCRIPTS

FIXTURE = Path(__file__).parent / "fixtures" / "midway_collision.py"


def inspect(tmp_path: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(["manimgx", "inspect", str(FIXTURE), *extra, "-o", str(tmp_path / "sb.png")],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


@pytest.mark.render
def test_default_sampling_misses_midway_collision(tmp_path):
    r = inspect(tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr


@pytest.mark.render
def test_targeted_moment_catches_it(tmp_path):
    r = inspect(tmp_path, "-t", "1.0")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "overlap" in r.stdout


@pytest.mark.render
def test_pipeline_midpoints_catches_midway_collision(tmp_path):
    proj = tmp_path / "proj"
    r = subprocess.run(
        [sys.executable, str(SCRIPTS / "render_pipeline.py"), str(FIXTURE),
         "--project", str(proj), "--midpoints", "--skip-draft", "--no-validate"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
    )
    assert r.returncode == 0, r.stdout + r.stderr
    man = json.loads((proj / "manifest.json").read_text(encoding="utf-8"))
    mids = man["stages"]["inspect:midpoints"]
    assert "1" in mids["times"]
    assert any("overlap" in prob for prob in mids["layout_problems"])
    # found problems are not reported as a clean pass
    assert mids["status"] == "warn" and man["stages"]["inspect"]["status"] == "ok"
    assert man["problems_total"] == 1
    assert "[warn] inspect:midpoints" in r.stdout and "warn is not a pass" in r.stdout
