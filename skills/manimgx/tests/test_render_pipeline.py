"""Pipeline helpers (unit) and the real pipeline on every example (integration)."""

import json
import struct
import subprocess
import sys
from pathlib import Path

import pytest

import render_pipeline as pipeline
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


@pytest.mark.parametrize("overwrite", [False, True])
def test_manifests_keep_review_with_its_run(tmp_path, monkeypatch, overwrite):
    scene = tmp_path / "scene.py"
    scene.write_text("# revised scene\n", encoding="utf-8")
    manifest_path = tmp_path / "review.json"
    old = {"source": {"sha256": "old"}, "title": "Old title", "planning": {"storyboard": "planning/storyboard.md"},
           "validation_notes": {"evidence": ["old render"]}, "known_limitations": ["old blank frame"]}
    manifest_path.write_text(json.dumps(old), encoding="utf-8")
    monkeypatch.setattr(pipeline, "find_manimgx", lambda: "manimgx")
    monkeypatch.setattr(pipeline, "manimgx_version", lambda _: "0.1.1")
    monkeypatch.setattr(pipeline, "run", lambda cmd, _: {
        "returncode": 0, "command": cmd, "stderr": "",
        "stdout": "scene.py: Demo, 1.00 s, 1 play\nlayout: no problems in 1 sample\n",
    })

    options = ["--overwrite"] if overwrite else []
    assert pipeline.main([str(scene), "--no-validate", "--skip-draft", "--manifest", str(manifest_path),
                          *options]) == 0
    newest = manifest_path if overwrite else tmp_path / "review-2.json"
    if not overwrite:
        assert json.loads(manifest_path.read_text(encoding="utf-8")) == old
    report = json.loads(newest.read_text(encoding="utf-8"))
    # project-level fields follow the project; run-level review does not
    assert report["title"] == "Old title"
    assert report["planning"] == {"storyboard": "planning/storyboard.md"}
    assert report["source"]["sha256"] == pipeline.sha256(scene)
    assert "validation_notes" not in report
    assert "old blank frame" not in report["known_limitations"]



def test_project_fields_come_from_the_newest_earlier_report(tmp_path, monkeypatch):
    scene = tmp_path / "scene.py"
    scene.write_text("# scene\n", encoding="utf-8")
    first, second = tmp_path / "review.json", tmp_path / "review-2.json"
    first.write_text(json.dumps({"title": "First", "planning": {"storyboard": "a.md"}}), encoding="utf-8")
    second.write_text(json.dumps({"title": "Second", "planning": {"storyboard": "b.md"}, "scenes": ["Demo"],
                                  "validation_notes": {"evidence": ["second run"]}}), encoding="utf-8")
    monkeypatch.setattr(pipeline, "find_manimgx", lambda: "manimgx")
    monkeypatch.setattr(pipeline, "manimgx_version", lambda _: "0.1.1")
    monkeypatch.setattr(pipeline, "run", lambda cmd, _: {
        "returncode": 0, "command": cmd, "stderr": "",
        "stdout": "scene.py: Demo, 1.00 s, 1 play\nlayout: no problems in 1 sample\n",
    })
    assert pipeline.main([str(scene), "--no-validate", "--skip-draft", "--manifest", str(first)]) == 0
    report = json.loads((tmp_path / "review-3.json").read_text(encoding="utf-8"))
    assert (report["title"], report["planning"], report["scenes"]) == ("Second", {"storyboard": "b.md"}, ["Demo"])
    assert "validation_notes" not in report

def test_presentation_samples_use_the_held_frame_and_keep_the_tail():
    frames = iter([(0.0, "A"), (1.0, "B"), (2.5, "C")])
    assert list(pipeline.presentation_samples(frames, [0.5, 1.0, 2.3, 2.8, 3.0])) == [
        (0.5, 0.0, "A"), (1.0, 1.0, "B"), (2.3, 1.0, "B"), (2.8, 2.5, "C"), (3.0, 2.5, "C"),
    ]


@pytest.mark.parametrize("kind", ["draft", "final"])
def test_render_layout_evidence_stays_separate_from_inspection(tmp_path, monkeypatch, capsys, kind):
    scene = tmp_path / "scene.py"
    scene.touch()
    monkeypatch.setattr(pipeline, "find_manimgx", lambda: "manimgx")
    monkeypatch.setattr(pipeline, "manimgx_version", lambda _: "0.1.1")

    def run(cmd, _):
        if cmd[1] == "inspect":
            stdout = "scene.py: Demo, 1.00 s, 1 play\nlayout: no problems in 1 sample\n"
        else:
            Path(cmd[cmd.index("-o") + 1]).write_bytes(b"video")
            stdout = ("portrait.mp4  1.00 s, 216x384 at 20 fps\n"
                      "storyboard: portrait.storyboard.png\nlayout: 1 problem\n"
                      "  [1] t=1s (scene.py:7) Text: past the right edge\n")
        return {"returncode": 0, "stdout": stdout, "stderr": "", "command": cmd, "seconds": 0}

    monkeypatch.setattr(pipeline, "run", run)
    monkeypatch.setattr(pipeline, "probe_mp4", lambda _: {"ok": True})
    monkeypatch.setattr(pipeline, "expectation_problems", lambda *_: [])
    options = ["--skip-draft", "--final"] if kind == "final" else []
    assert pipeline.main([str(scene), "--no-validate", "--project", str(tmp_path), *options]) == 0
    manifest = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    assert not manifest["stages"]["inspect"]["layout_problems"]
    render = manifest["stages"][kind]
    assert render["storyboards"] == ["portrait.storyboard.png"]
    assert render["layout_summary"] == "1 problem"
    assert "past the right edge" in render["layout_problems"][0]
    assert render["status"] == "warn" and manifest["stages"]["inspect"]["status"] == "ok"
    assert manifest["problems_total"] == 1
    out = capsys.readouterr().out
    assert "past the right edge" in out and f"[warn] {kind}" in out


@pytest.mark.parametrize("targeted", [False, True])
def test_pipeline_stops_when_inspect_does_not_finish(tmp_path, monkeypatch, targeted):
    scene = tmp_path / "scene.py"
    scene.touch()
    monkeypatch.setattr(pipeline, "find_manimgx", lambda: "manimgx")
    monkeypatch.setattr(pipeline, "manimgx_version", lambda _: "0.1.1")

    def run(cmd, _):
        assert cmd[1] == "inspect"
        if targeted and "-t" not in cmd:
            return {"returncode": 1, "stdout": "scene.py: Demo, 2.50 s, 1 play\nlayout: 1 problem\n",
                    "stderr": "", "command": cmd}
        return {"returncode": 1, "stdout": "", "stderr": "RuntimeError: invalid scene", "command": cmd}

    monkeypatch.setattr(pipeline, "run", run)
    args = [str(scene), "--no-validate", "--project", str(tmp_path)]
    assert pipeline.main(args + (["--times", "end"] if targeted else [])) == 1
    report = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    assert report["status"] == "failed"
    assert report["stages"]["inspect"]["ok"] is targeted
    assert report["stages"]["inspect:moments" if targeted else "inspect"]["ok"] is False
    assert "draft" not in report["stages"]


@pytest.mark.parametrize("expected, decode, render, code", [
    ("2.489", {"ran": True, "ok": True}, False, 1),
    ("2.49", {"ran": True, "ok": True}, True, 0),
    ("2.5", {"ran": True, "ok": False, "stderr": "broken"}, True, 1),
    ("2.5", {"ran": False, "reason": "no decoder"}, True, 1),
])
def test_duration_and_decode_are_delivery_gates(tmp_path, monkeypatch, expected, decode, render, code):
    scene = tmp_path / "scene.py"
    scene.touch()
    monkeypatch.setattr(pipeline, "find_manimgx", lambda: "manimgx")
    monkeypatch.setattr(pipeline, "manimgx_version", lambda _: "0.1.1")

    def run(cmd, _):
        if cmd[1] == "inspect":
            stdout = "scene.py: Demo, 2.50 s, 1 play\nlayout: no problems in 1 sample\n"
        else:
            assert render and cmd[1] == "render"
            Path(cmd[-1]).write_bytes(synthetic_mp4())
            stdout = "rendered\n"
        return {"returncode": 0, "stdout": stdout, "stderr": "", "command": cmd, "seconds": 0}

    monkeypatch.setattr(pipeline, "run", run)
    monkeypatch.setattr(pipeline, "decode_check", lambda path: decode if path.name.endswith(".draft.mp4") else pytest.fail("wrong video"))
    assert pipeline.main([str(scene), "--no-validate", "--project", str(tmp_path),
                          "--expect-duration", expected, "--draft-res", "64x32", "--decode"]) == code
    report = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    assert report["stages"]["duration"]["ok"] is render
    if render:
        assert report["stages"]["decode"]["ok"] is (code == 0)
        assert report["outputs"]["draft"]["probe"]["decode"] == decode
    else:
        assert not report["outputs"]


@pytest.mark.parametrize("text, expected", [
    ("1\n00:00:00,000 --> 00:00:01,050\nCafé\n\n", []),
    ("1\n00:00:00,300 --> 00:00:00,300\nZero\n\n", ["end must follow start"]),
    ("1\n00:01:60,000 --> 00:01:01,000\nInvalid\n\n", ["invalid index"]),
    ("1\n-1:59:59,800 --> 00:00:00,500\nNegative\n\n", ["invalid index"]),
    ("1\n00:00:00,000 --> 00:00:00,800\nA\n\n"
     "2\n00:00:00,500 --> 00:00:01,500\nB\n\n", ["300 ms before", "450 ms after"]),
    ("", ["no cues"]),
])
def test_check_subtitles_matches_emitted_lane(tmp_path, text, expected):
    path = tmp_path / "video.srt"
    path.write_text(text, encoding="utf-8-sig", newline="\r\n")
    report = pipeline.check_subtitles(path, 1.05)
    assert report["ok"] is (not expected)
    assert len(report["problems"]) == len(expected)
    assert all(want in got for want, got in zip(expected, report["problems"]))


@pytest.mark.parametrize("fresh", [False, True])
def test_requested_subtitle_check_uses_fresh_draft_sidecar(tmp_path, monkeypatch, fresh):
    scene = tmp_path / "scene.py"
    scene.touch()
    destination = tmp_path / "scene.draft.srt"
    destination.write_text("1\n00:00:00,000 --> 00:00:02,500\nCaption\n\n", encoding="utf-8")
    monkeypatch.setattr(pipeline, "find_manimgx", lambda: "manimgx")
    monkeypatch.setattr(pipeline, "manimgx_version", lambda _: "0.1.1")

    def run(cmd, _):
        if cmd[1] == "inspect":
            stdout = "scene.py: Demo, 2.50 s, 1 play\nlayout: no problems in 1 sample\n"
        else:
            path = Path(cmd[cmd.index("-o") + 1])
            path.write_bytes(synthetic_mp4())
            assert path.with_suffix(".srt") == destination
            stdout = f"rendered\nsubtitles: {destination}\n" if fresh else "rendered\n"
        return {"returncode": 0, "stdout": stdout, "stderr": "", "command": cmd, "seconds": 0}

    monkeypatch.setattr(pipeline, "run", run)
    assert pipeline.main([str(scene), "--no-validate", "--overwrite", "--draft-res", "64x32",
                          "--check-subtitles"]) == (0 if fresh else 1)
    manifest = json.loads((tmp_path / "scene.manifest.json").read_text(encoding="utf-8"))
    assert manifest["stages"]["subtitles"]["ok"] is fresh
    assert ("subtitles" in manifest["outputs"]["draft"]) is fresh
    if fresh:
        assert manifest["outputs"]["draft"]["subtitles"]["sha256"] == pipeline.sha256(destination)


@pytest.mark.parametrize("args", [
    ["--expect-duration", "nan"], ["--contact-times", "1,-2"], ["--contact-times", "1,"],
    ["--contact-times", "1:75"], ["--times", "bad"], ["--times", "1:2:3:4"], ["--timeout", "-5"], ["--timeout", "0"],
    ["--contact-sheet", "0"], ["--skip-draft", "--decode"], ["--skip-draft", "--check-subtitles"],
])
def test_pipeline_rejects_invalid_review_options(args):
    with pytest.raises(SystemExit) as error:
        pipeline.main(["unused.py", *args])
    assert error.value.code == 2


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
    original_report = (proj / "manifest.json").read_bytes()
    r2 = subprocess.run([sys.executable, str(SCRIPTS / "render_pipeline.py"), str(scene), "--project", str(proj),
                         "--no-types", "--no-validate", "--draft-res", "320x180", "--draft-fps", "12"],
                        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    assert r2.returncode == 0, r2.stdout + r2.stderr
    assert (proj / "manifest.json").read_bytes() == original_report
    assert (proj / "manifest-2.json").is_file()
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


def test_parse_inspect_timeline_and_midpoints():
    from render_pipeline import classify_failure, midpoint_times

    out = """scene.py: Demo, 4.50 s, 3 plays
storyboard: Demo.storyboard.png
  #0   0.00– 2.00s  scene.py:8  Create(Square)
  #1   2.00– 3.00s  scene.py:9  wait
  #2   3.00– 4.50s  scene.py:10  Transform(Square)
layout: no problems in 3 samples
"""
    p = parse_inspect(out)
    assert len(p["timeline"]) == 3
    assert midpoint_times(p["timeline"]) == ["1", "3.75"]
    assert classify_failure("error: no GPU adapter found") == "environment"
    assert classify_failure("NameError: name 'foo' is not defined") == "scene"
    assert classify_failure("OSError: [Errno 28] No space left on device") == "environment"
    assert classify_failure("", "", returncode=-9) == "environment"
    assert classify_failure("numpy.core._exceptions.MemoryError: Unable to allocate 80 GiB") == "resource"
    assert classify_failure("anything", timed_out=True) == "timeout"
    assert classify_failure("NameError: name 'foo' is not defined", returncode=1) == "scene"


def test_clock_times_and_timeouts(tmp_path):
    from render_pipeline import parse_inspect_times, parse_seconds, run

    assert parse_seconds("12.5") == 12.5
    assert parse_seconds("1:15") == 75.0
    assert parse_seconds("0:04.5") == 4.5
    assert parse_seconds("1:02:03") == 3723.0
    assert parse_inspect_times("0:30, 1:15.5, end") == ["30", "75.5", "end"]
    for bad in ("", "-1", "1:60", "1:60:00", "1:2:3:4", "nan", "a:10"):
        with pytest.raises(ValueError):
            parse_seconds(bad)
    r = run([sys.executable, "-c", "import time; time.sleep(5)"], tmp_path, timeout=0.2)
    assert r["returncode"] == 124 and r["timed_out"] is True and "--timeout" in r["stderr"]


def test_a_timed_out_stage_is_not_reported_as_a_scene_defect(tmp_path, monkeypatch):
    scene = tmp_path / "scene.py"
    scene.touch()
    monkeypatch.setattr(pipeline, "find_manimgx", lambda: "manimgx")
    monkeypatch.setattr(pipeline, "manimgx_version", lambda _: "0.1.1")
    seen = []

    def run(cmd, cwd, timeout=None):
        seen.append(timeout)
        return {"returncode": 124, "command": cmd, "seconds": 3.0, "stdout": "", "timed_out": True,
                "stderr": "stopped after --timeout 3 s"}

    monkeypatch.setattr(pipeline, "run", run)
    proj = tmp_path / "proj"
    assert pipeline.main([str(scene), "--no-validate", "--skip-draft", "--timeout", "3",
                          "--project", str(proj)]) == 1
    stage = json.loads((proj / "manifest.json").read_text(encoding="utf-8"))["stages"]["inspect"]
    assert seen == [3.0]
    assert stage["error_kind"] == "timeout" and "--timeout" in stage["summary"]
