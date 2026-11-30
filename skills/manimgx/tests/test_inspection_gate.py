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


MID_PLAY_ASSERT = '''import numpy as np

import manimgx as m

L = 2.0


class RodBug(m.Scene):
    def construct(self) -> None:
        theta = m.ValueTracker(0.0)

        def rod() -> m.Line:
            a = theta.get_value()
            r = L * (0.7 if 0.5 < a < 1.0 else 1.0)  # wrong only in the middle of the sweep
            line = m.Line(m.ORIGIN, np.array([r * np.cos(a), r * np.sin(a), 0.0]))
            assert abs(line.get_length() - L) < 1e-6, f"rod length {line.get_length():.3f}"
            return line

        self.add(m.always_redraw(rod))
        self.play(theta.animate.set_value(np.pi / 2), run_time=2, rate_func=m.linear)
'''


@pytest.mark.render
def test_default_inspect_runs_builder_asserts_at_every_frame(tmp_path):
    """The skill tells agents to assert invariants inside always_redraw builders because
    `manimgx inspect` executes scene code at every frame (only layout checks are sampled).
    If a ManimGX upgrade stops doing that, this fails and the guidance must change."""
    scene = tmp_path / "rod.py"
    scene.write_text(MID_PLAY_ASSERT, encoding="utf-8")
    r = subprocess.run(["manimgx", "inspect", str(scene), "-o", str(tmp_path / "sb.png")],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "AssertionError: rod length 1.400" in r.stdout + r.stderr
