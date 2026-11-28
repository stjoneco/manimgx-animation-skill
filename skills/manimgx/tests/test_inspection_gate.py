"""Native inspection is sampled: a collision between play endings passes default inspection
and is caught only at the right moment (`manimgx inspect -t`)."""

import subprocess
from pathlib import Path

import pytest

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
