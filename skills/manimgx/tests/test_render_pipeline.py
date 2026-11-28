"""Pipeline helpers (unit) and the real pipeline on every example (integration)."""

import json
import struct
import subprocess
import sys

import pytest

from conftest import EXAMPLES, SCRIPTS
from render_pipeline import free_path, parse_inspect, probe_mp4, sequence_times


def box(kind: str, payload: bytes) -> bytes:
    return struct.pack(">I4s", 8 + len(payload), kind.encode()) + payload


def synthetic_mp4(frames: int = 3, width: int = 64, height: int = 32, codec: str = "avc1") -> bytes:
    mvhd = box("mvhd", bytes(4) + bytes(8) + struct.pack(">II", 1000, 2500) + bytes(80))
    tkhd = box("tkhd", bytes(76) + struct.pack(">II", width << 16, height << 16))
    hdlr = box("hdlr", bytes(8) + b"vide" + bytes(12))
    mdhd = box("mdhd", bytes(12) + struct.pack(">II", 30, 75) + bytes(4))
    stsd = box("stsd", bytes(8) + struct.pack(">I", 16) + codec.encode() + bytes(8))
    stsz = box("stsz", bytes(8) + struct.pack(">I", frames))
    stts = box("stts", bytes(4) + struct.pack(">III", 1, frames, 25))  # 3 x 25 ticks = mdhd duration 75
    stbl = box("stbl", stsd + stts + stsz)
    mdia = box("mdia", mdhd + hdlr + box("minf", stbl))
    moov = box("moov", mvhd + box("trak", tkhd + mdia))
    return box("ftyp", b"isom" + bytes(4)) + moov + box("mdat", b"\x00" * 16)


def test_probe_valid(tmp_path):
    p = tmp_path / "v.mp4"
    p.write_bytes(synthetic_mp4())
    info = probe_mp4(p)
    assert info["ok"], info["problems"]
    assert (info["width"], info["height"], info["frames"], info["codec"]) == (64, 32, 3, "avc1")
    assert info["duration_s"] == 2.5 and info["audio"] is False


def test_probe_rejects_bad_files(tmp_path):
    assert not probe_mp4(tmp_path / "missing.mp4")["ok"]
    junk = tmp_path / "junk.mp4"
    junk.write_bytes(b"not a video at all")
    assert not probe_mp4(junk)["ok"]
    empty = tmp_path / "empty.mp4"
    empty.write_bytes(synthetic_mp4(frames=0))
    assert "video track has no samples" in probe_mp4(empty)["problems"]
    wrong = tmp_path / "wrong.mp4"
    wrong.write_bytes(synthetic_mp4(codec="mp4v"))
    assert not probe_mp4(wrong)["ok"]


def test_sequence_times():
    assert sequence_times("4:6:5") == ["4", "4.5", "5", "5.5", "6"]
    assert sequence_times("1:2:1") == ["1"]


def test_free_path(tmp_path):
    a = tmp_path / "out.mp4"
    assert free_path(a, False) == a
    a.write_text("x", encoding="utf-8")
    assert free_path(a, False).name == "out-2.mp4"
    assert free_path(a, True) == a


def test_parse_inspect():
    out = """scene.py: Demo, 3.50 s, 2 plays
storyboard: Demo.storyboard.png, Demo.storyboard-2.png
  #0   0.00– 1.00s  scene.py:8  Create(Square)
layout: 1 problem, 1 note (likely meant)
  [1] t=2s (scene.py:9)  a (Text 'x') and b (Text 'y'): texts overlap
  note: t=1s (scene.py:8)  line (Line): 0.3 past the left edge
"""
    p = parse_inspect(out)
    assert p["scene"] == "Demo" and p["duration_s"] == 3.5 and p["plays"] == 2
    assert p["storyboards"] == ["Demo.storyboard.png", "Demo.storyboard-2.png"]
    assert len(p["layout_problems"]) == 1 and len(p["layout_notes"]) == 1


@pytest.mark.render
@pytest.mark.parametrize("example", sorted(p.name for p in EXAMPLES.glob("*.py")))
def test_examples_inspect_clean(example, tmp_path):
    """Every shipped example runs and has zero layout problems (exit 0)."""
    r = subprocess.run(["manimgx", "inspect", str(EXAMPLES / example), "-o", str(tmp_path / "sb.png")],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stdout + r.stderr
    assert (tmp_path / "sb.png").exists()


@pytest.mark.render
def test_pipeline_end_to_end(tmp_path):
    scene = tmp_path / "scene.py"
    scene.write_text((EXAMPLES / "equation_derivation.py").read_text(encoding="utf-8"), encoding="utf-8")
    proj = tmp_path / "proj"
    r = subprocess.run(
        [sys.executable, str(SCRIPTS / "render_pipeline.py"), str(scene), "--project", str(proj), "--no-types",
         "--final", "--final-res", "640x360", "--final-fps", "24", "--draft-res", "320x180", "--draft-fps", "12",
         "--sequence", "9:12:3"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600,
    )
    assert r.returncode == 0, r.stdout + r.stderr
    man = json.loads((proj / "manifest.json").read_text(encoding="utf-8"))
    assert man["status"] == "succeeded" and man["scenes"] == ["GeometricSeries"]
    final = man["outputs"]["final"]
    assert final["probe"]["ok"] and final["probe"]["width"] == 640
    assert (proj / "output" / "GeometricSeries.mp4").exists()
    assert (proj / "previews" / "GeometricSeries.sequence-1.png").exists()
    # a second run must not overwrite
    r2 = subprocess.run([sys.executable, str(SCRIPTS / "render_pipeline.py"), str(scene), "--project", str(proj),
                         "--no-types", "--no-validate", "--draft-res", "320x180", "--draft-fps", "12"],
                        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    assert r2.returncode == 0, r2.stdout + r2.stderr
    assert (proj / "previews" / "scene.draft-2.mp4").exists() or (proj / "previews" / "scene.draft.mp4").exists()


@pytest.mark.render
def test_doctor_render(tmp_path):
    r = subprocess.run([sys.executable, str(SCRIPTS / "doctor.py"), "--render", "--json", "--keep", str(tmp_path)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    report = json.loads(r.stdout)
    assert report["ok"], json.dumps(report["results"], indent=1)
    assert (tmp_path / "Smoke3D.mp4").exists() and (tmp_path / "Smoke2D.mp4").exists()


def test_even_resolution():
    from render_pipeline import even_resolution
    assert even_resolution("1920x1080") is None
    assert "even" in even_resolution("641x360")
    assert even_resolution("hd") is not None


def test_expectation_problems():
    from render_pipeline import expectation_problems
    good = {"width": 1920, "height": 1080, "timeline_fps": 60, "duration_s": 10.0167}
    assert expectation_problems(good, "1920x1080", 60, 10.0) == []  # one closing frame is fine
    # measured: 26.1 s at 12 fps -> ceil(313.2) + 1 = 315 frames = 26.25 s
    low = {"width": 320, "height": 180, "timeline_fps": 12, "duration_s": 26.25}
    assert expectation_problems(low, "320x180", 12, 26.1) == []
    assert expectation_problems(dict(low, duration_s=26.34), "320x180", 12, 26.1)
    bad = dict(good, width=1280, timeline_fps=30, duration_s=12.0)
    assert len(expectation_problems(bad, "1920x1080", 60, 10.0)) == 3


def test_probe_reports_timeline(tmp_path):
    p = tmp_path / "v.mp4"
    p.write_bytes(synthetic_mp4())
    info = probe_mp4(p)
    assert info["timeline_fps"] == 30 and info["ok"]
