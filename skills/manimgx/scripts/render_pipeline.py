#!/usr/bin/env python3
"""Validate → inspect → draft render → (final render) → verify → manifest, for one ManimGX scene.

Each stage calls the real `manimgx` CLI; nothing is simulated. Outputs never overwrite an
existing file unless --overwrite is given (a numbered suffix is used instead).

Examples:
    render_pipeline.py scene.py MyScene                      # validate, inspect, 720p30 draft
    render_pipeline.py scene.py MyScene --times 3.5,8,end    # also inspect chosen moments
    render_pipeline.py scene.py MyScene --midpoints          # also inspect the middle of every play
    render_pipeline.py scene.py MyScene --sequence 4:6:6     # 6 frames across 4–6 s (motion)
    render_pipeline.py scene.py MyScene --final              # + 1080p60 final, manifest.json
    render_pipeline.py scene.py MyScene --final --skip-draft --project ./my-animation

With --project DIR the layout is DIR/previews (storyboards, draft) and DIR/output (final),
and the manifest goes to DIR/manifest.json; otherwise files go beside the scene.

Exit status: 0 success; 1 a stage failed (validation error, render error, unplayable MP4);
2 bad arguments. Layout problems are reported, not fatal: the stage is marked [warn] (not
[ok ]), the manifest counts them in problems_total, and an agent must look at the storyboard
and decide (see references/quality-assurance.md).
"""

from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Iterable, Iterator, TypeVar

# Windows consoles default to a legacy code page: never crash on characters like "≥" or "→".
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(errors="replace")

# Child processes (manimgx, ty) print in UTF-8 even on Windows consoles/pipes: ManimGX 0.1.1's
# `inspect` report otherwise crashes on characters such as θ when its output is piped.
os.environ.setdefault("PYTHONUTF8", "1")
os.environ["PYTHONIOENCODING"] = "utf-8"  # we always decode child output as UTF-8

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from validate_scene import find_manimgx  # noqa: E402
MANIFEST_SCHEMA = 1
Frame = TypeVar("Frame")


# --------------------------------------------------------------------------- MP4 probe
def _boxes(data: bytes, start: int, end: int):
    """Yield (type, payload_start, box_end) for the ISO-BMFF boxes in data[start:end]."""
    i = start
    while i + 8 <= end:
        size, kind = struct.unpack(">I4s", data[i : i + 8])
        header = 8
        if size == 1:
            size = struct.unpack(">Q", data[i + 8 : i + 16])[0]
            header = 16
        elif size == 0:
            size = end - i
        if size < header or i + size > end:
            return
        yield kind.decode("latin-1"), i + header, i + size
        i += size


def _find(data: bytes, start: int, end: int, path: list[str]) -> list[tuple[int, int]]:
    found: list[tuple[int, int]] = []
    for kind, s, e in _boxes(data, start, end):
        if kind == path[0]:
            if len(path) == 1:
                found.append((s, e))
            else:
                found.extend(_find(data, s, e, path[1:]))
    return found


def probe_mp4(path: str | os.PathLike[str]) -> dict[str, Any]:
    """Structural check of an MP4 without third-party tools: container boxes, tracks, codec,
    sample counts, duration, size. `ok` is True when the file has a non-empty H.264 video
    track and a positive duration. It does not decode frames (see --decode)."""
    p = Path(path)
    info: dict[str, Any] = {"path": str(p), "ok": False, "problems": []}
    if not p.is_file():
        info["problems"].append("file does not exist")
        return info
    data = p.read_bytes()
    info["bytes"] = len(data)
    top = {k for k, _, _ in _boxes(data, 0, len(data))}
    for needed in ("ftyp", "moov", "mdat"):
        if needed not in top:
            info["problems"].append(f"missing top-level '{needed}' box")
    moov = _find(data, 0, len(data), ["moov"])
    if not moov:
        return info
    ms, me = moov[0]
    mvhd = _find(data, ms, me, ["mvhd"])
    if mvhd:
        s, _ = mvhd[0]
        version = data[s]
        if version == 1:
            timescale, duration = struct.unpack(">IQ", data[s + 20 : s + 32])
        else:
            timescale, duration = struct.unpack(">II", data[s + 12 : s + 20])
        info["duration_s"] = round(duration / timescale, 4) if timescale else 0.0
    tracks = []
    for ts, te in _find(data, ms, me, ["trak"]):
        track: dict[str, Any] = {}
        hdlr = _find(data, ts, te, ["mdia", "hdlr"])
        if hdlr:
            s, _ = hdlr[0]
            track["handler"] = data[s + 8 : s + 12].decode("latin-1")
        tkhd = _find(data, ts, te, ["tkhd"])
        if tkhd:
            s, e = tkhd[0]
            w, h = struct.unpack(">II", data[e - 8 : e])
            track["width"], track["height"] = w >> 16, h >> 16
        stbl = _find(data, ts, te, ["mdia", "minf", "stbl"])
        if stbl:
            ss, se = stbl[0]
            stsd = _find(data, ss, se, ["stsd"])
            if stsd:
                s, _ = stsd[0]
                track["codec"] = data[s + 12 : s + 16].decode("latin-1")
            stsz = _find(data, ss, se, ["stsz"])
            if stsz:
                s, _ = stsz[0]
                track["samples"] = struct.unpack(">I", data[s + 8 : s + 12])[0]
            mdhd = _find(data, ts, te, ["mdia", "mdhd"])
            stts = _find(data, ss, se, ["stts"])
            if mdhd and stts and track.get("handler") == "vide":
                s, _ = mdhd[0]
                scale = struct.unpack(">I", data[s + 20 : s + 24] if data[s] == 1 else data[s + 12 : s + 16])[0]
                s, _ = stts[0]
                n = struct.unpack(">I", data[s + 4 : s + 8])[0]
                deltas = set()
                ticks = 0
                for k in range(n):
                    count, delta = struct.unpack(">II", data[s + 8 + 8 * k : s + 16 + 8 * k])
                    deltas.add(delta)
                    ticks += count * delta
                s, _ = mdhd[0]
                declared = struct.unpack(">Q", data[s + 24 : s + 32])[0] if data[s] == 1 else struct.unpack(">I", data[s + 16 : s + 20])[0]
                # ManimGX writes the video track's timescale = its frame rate (its "timeline")
                track.update(timescale=scale, stts_ticks=ticks, mdhd_ticks=declared)
                if scale and deltas:
                    track["frame_interval_s"] = sorted({round(d / scale, 5) for d in deltas})
        tracks.append(track)
    info["tracks"] = tracks
    video = [t for t in tracks if t.get("handler") == "vide"]
    if not video:
        info["problems"].append("no video track")
    else:
        v = video[0]
        info.update(width=v.get("width"), height=v.get("height"), codec=v.get("codec"), frames=v.get("samples"),
                    timeline_fps=v.get("timescale"))
        if v.get("stts_ticks") is not None and v.get("stts_ticks") != v.get("mdhd_ticks"):
            info["problems"].append(f"sample timing table ({v.get('stts_ticks')} ticks) disagrees with the track duration ({v.get('mdhd_ticks')})")
        if v.get("codec") not in ("avc1", "avc3"):
            info["problems"].append(f"unexpected video codec {v.get('codec')!r}")
        if not v.get("samples"):
            info["problems"].append("video track has no samples")
    info["audio"] = any(t.get("handler") == "soun" for t in tracks)
    if not info.get("duration_s"):
        info["problems"].append("zero duration")
    info["ok"] = not info["problems"]
    return info


def expectation_problems(probe: dict[str, Any], resolution: str, fps: int, duration: float | None) -> list[str]:
    """Does the file match what was asked for? Resolution, ManimGX's timeline rate (the track
    timescale; held frames make the *average* sample rate lower, which is expected) and duration.
    Measured on 0.1.1: the container lasts the scene's duration rounded up to the frame grid, plus
    one closing frame (26.1 s at 12 fps -> 315 frames = 26.25 s)."""
    out = []
    want_w, want_h = (int(x) for x in resolution.lower().split("x"))
    if (probe.get("width"), probe.get("height")) != (want_w, want_h):
        out.append(f"resolution {probe.get('width')}x{probe.get('height')}, expected {resolution}")
    if probe.get("timeline_fps") not in (None, fps):
        out.append(f"timeline {probe.get('timeline_fps')} fps, expected {fps}")
    got = probe.get("duration_s")
    if duration is not None and got is not None:
        expected = (math.ceil(duration * fps - 1e-9) + 1) / fps
        if not (duration - 1e-3 <= got <= expected + 1e-3):
            out.append(f"duration {got} s, expected {duration} s (container up to {expected:.4f} s)")
    return out


def even_resolution(text: str) -> str | None:
    """Why ManimGX would reject this WxH, if it would (its encoder needs even, positive sizes)."""
    m = re.fullmatch(r"(\d+)x(\d+)", text.lower())
    if not m:
        return f"{text!r} is not WIDTHxHEIGHT"
    w, h = int(m.group(1)), int(m.group(2))
    if w <= 0 or h <= 0 or w % 2 or h % 2:
        return f"{text}: width and height must be positive and even"
    return None


_SRT_STAMP = r"(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})"
_SRT_RANGE = re.compile(rf"{_SRT_STAMP}\s+-->\s+{_SRT_STAMP}")


def check_subtitles(path: Path | None, duration_s: float) -> dict[str, Any]:
    """Check the non-overlapping caption lane emitted for this MP4 by ManimGX."""
    problems: list[str] = []
    report = {"ok": False, "cue_count": 0, "video_duration_s": duration_s, "problems": problems}
    if path is None:
        problems.append("render did not write a subtitle file")
        return report
    try:
        text = path.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeError):
        problems.append("could not read the generated subtitle file as UTF-8")
        return report
    if not text:
        problems.append("subtitle file has no cues")
        return report

    def milliseconds(parts: tuple[str, ...]) -> int:
        hours, minutes, seconds, ms = map(int, parts)
        return ((hours * 60 + minutes) * 60 + seconds) * 1000 + ms

    prior_end, prior_cue = 0, 0
    latest_ms = round(duration_s * 1000)
    for number, block in enumerate(re.split(r"\n[^\S\n]*\n", text), 1):
        lines = block.splitlines()
        match = _SRT_RANGE.fullmatch(lines[1].strip()) if len(lines) >= 3 else None
        if match is None or lines[0].strip() != str(number) or not any(line.strip() for line in lines[2:]):
            problems.append(f"cue {number}: invalid index, time range or caption text")
            continue
        start = milliseconds(match.groups()[:4])
        end = milliseconds(match.groups()[4:])
        report["cue_count"] += 1
        if start >= end:
            problems.append(f"cue {number}: end must follow start")
            continue
        if start < prior_end:
            problems.append(f"cue {number}: starts {prior_end - start} ms before cue {prior_cue} ends")
        if end > latest_ms:
            problems.append(f"cue {number}: ends {end - latest_ms} ms after the video")
        if end > prior_end:
            prior_end, prior_cue = end, number
    report["ok"] = not problems
    return report


def decode_check(path: Path) -> dict[str, Any]:
    """Decode every video frame: with a system FFmpeg or GStreamer if present (works offline),
    otherwise with PyAV in a throwaway uv environment (needs network the first time)."""
    if ffmpeg := shutil.which("ffmpeg"):
        cmd = [ffmpeg, "-nostdin", "-v", "error", "-xerror", "-i", str(path), "-map", "0:v:0", "-f", "null", "-"]
    elif gst := shutil.which("gst-launch-1.0"):
        cmd = [gst, "-q", "filesrc", f"location={path}", "!", "qtdemux", "!", "h264parse", "!", "avdec_h264",
               "!", "fakesink", "sync=false"]
    else:
        cmd = None
    if cmd:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        if r.returncode == 0:
            return {"ran": True, "ok": True, "tool": Path(cmd[0]).name}
        # a missing GStreamer plugin is not a broken file: fall through to PyAV
    uv = shutil.which("uv")
    if not uv:
        return {"ran": False, "reason": "no ffmpeg/GStreamer decoder and no uv for PyAV"}
    code = (
        "import av,sys,json;c=av.open(sys.argv[1]);s=c.streams.video[0];"
        "n=sum(1 for _ in c.decode(s));print(json.dumps({'decoded_frames':n,'codec':s.codec_context.name}))"
    )
    r = subprocess.run(
        [uv, "run", "-q", "--no-project", "--python", "3.14", "--with", "av", "python", "-I", "-c", code, str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600,
    )
    if r.returncode != 0:
        return {"ran": True, "ok": False, "stderr": r.stderr[-2000:]}
    out = json.loads(r.stdout.strip().splitlines()[-1])
    out.update(ran=True, ok=out["decoded_frames"] > 0, tool="PyAV")
    return out


def presentation_samples(
    frames: Iterable[tuple[float, Frame]], times: Iterable[float],
) -> Iterator[tuple[float, float, Frame]]:
    """Select the picture displayed at each sorted time, including the final hold."""
    requests = iter(times)
    requested = next(requests, None)
    previous = None
    for pts, frame in frames:
        while requested is not None and requested < pts:
            shown_pts, shown_frame = previous if previous is not None else (pts, frame)
            yield requested, shown_pts, shown_frame
            requested = next(requests, None)
        if requested is None:
            return
        previous = pts, frame
    if previous is not None:
        while requested is not None:
            yield requested, *previous
            requested = next(requests, None)


def contact_sheet(path: Path, out: Path, count: int | None, times: list[float] | None = None) -> dict[str, Any]:
    """Tile pictures from the encoded video using PyAV and Pillow in an optional uv environment."""
    uv = shutil.which("uv")
    if not uv:
        return {"ran": False, "reason": "uv not found"}
    code = r"""
import json, sys, av
from PIL import Image, ImageDraw

sys.path.insert(0, sys.argv[1])
from render_pipeline import presentation_samples

src, dst, count, moments = sys.argv[2:]
with av.open(src) as c:
    s = c.streams.video[0]
    dur = c.duration / av.time_base
    times = json.loads(moments)
    if times is None:
        n = int(count)
        times = [dur * (k + 0.5) / n for k in range(n)]
    if times[-1] > dur + 1e-6:
        sys.exit(f"contact time {times[-1]:g}s exceeds video duration {dur:.6f}s")
    decoded = ((f.time, f) for f in c.decode(s) if f.time is not None)
    frames = [(t, pts, frame.to_image()) for t, pts, frame in presentation_samples(decoded, times)]
if not frames:
    sys.exit("no decoded video frames with timestamps")
w = 640; h = max(1, round(w * frames[0][2].height / frames[0][2].width))
cols = 3; rows = (len(frames) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * (h + 24)), (32, 32, 32))
d = ImageDraw.Draw(sheet)
for i, (t, pts, im) in enumerate(frames):
    x, y = (i % cols) * w, (i // cols) * (h + 24)
    sheet.paste(im.resize((w, h)), (x, y + 24))
    d.text((x + 6, y + 5), f"t={t:.3f}s  (frame PTS {pts:.3f}s)", fill=(230, 230, 230))
sheet.save(dst)
# A picture with almost no tonal range is blank (empty stage, content off camera).
flat = [(lambda e: e[1] - e[0] < 12)(im.convert("L").getextrema()) for _, _, im in frames]
print(json.dumps([{"requested_s": round(t, 6), "frame_pts_s": round(pts, 6), "flat": f}
                  for (t, pts, _), f in zip(frames, flat)]))
"""
    r = subprocess.run(
        [uv, "run", "-q", "--no-project", "--python", "3.14", "--with", "av", "--with", "pillow",
         "python", "-I", "-c", code, str(HERE), str(path), str(out), str(count), json.dumps(times)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600,
    )
    if r.returncode != 0:
        return {"ran": True, "ok": False, "stderr": r.stderr[-1500:]}
    samples = json.loads(r.stdout.strip().splitlines()[-1])
    return {"ran": True, "ok": True, "path": str(out), "frames": len(samples), "samples": samples}


# --------------------------------------------------------------------------- helpers
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def free_path(path: Path, overwrite: bool) -> Path:
    """`path`, or path-2, path-3 … if it exists and overwriting is not allowed."""
    if overwrite or (not path.exists() and not path.is_symlink()):
        return path
    k = 2
    while True:
        candidate = path.with_name(f"{path.stem}-{k}{path.suffix}")
        if not candidate.exists() and not candidate.is_symlink():
            return candidate
        k += 1


def run(cmd: list[str], cwd: Path, timeout: float | None = None) -> dict[str, Any]:
    t0 = time.perf_counter()
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        def text(value: Any) -> str:
            return value.decode("utf-8", "replace") if isinstance(value, bytes) else (value or "")
        return {
            "command": cmd,
            "returncode": 124,
            "seconds": round(time.perf_counter() - t0, 2),
            "stdout": text(exc.stdout),
            "stderr": (text(exc.stderr) + f"\nstopped after --timeout {timeout:g} s").strip(),
            "timed_out": True,
        }
    return {
        "command": cmd,
        "returncode": r.returncode,
        "seconds": round(time.perf_counter() - t0, 2),
        "stdout": r.stdout,
        "stderr": r.stderr,
    }


# Failures the scene code cannot fix: the machine, sandbox or install is the problem.
_ENVIRONMENT_MARKERS = (
    "no gpu adapter",
    "failed to create vulkan",
    "read-only file system",
    "permission denied",
    "command not found",
    "no space left on device",
    "disk quota exceeded",
    "segmentation fault",
    "fatal python error",
)
# Running out of memory: often fixable by lighter settings, so neither "scene" nor "environment".
_RESOURCE_MARKERS = ("memoryerror", "unable to allocate", "out of memory", "cannot allocate memory")
# What to do about each kind; only "scene" means "edit the scene".
FAILURE_ADVICE = {
    "environment": "environment problem: report it, do not edit the scene",
    "resource": "out of memory: lower the resolution, sample counts or surface density, or report it",
    "timeout": "stopped by --timeout: raise it for long renders, or look for runaway updaters",
    "scene": "scene failed to run",
}


def classify_failure(stderr: str, stdout: str = "", returncode: int | None = None, timed_out: bool = False) -> str:
    """'timeout', 'resource' or 'environment' (report; the scene is probably fine) or 'scene' (repair)."""
    if timed_out:
        return "timeout"
    text = f"{stderr}\n{stdout}".lower()
    if any(marker in text for marker in _RESOURCE_MARKERS):
        return "resource"
    if (returncode is not None and returncode < 0) or any(marker in text for marker in _ENVIRONMENT_MARKERS):
        return "environment"  # killed by a signal, or the machine refused
    return "scene"


def failure_kind(result: dict[str, Any]) -> str:
    return classify_failure(result["stderr"], result["stdout"], result.get("returncode"), result.get("timed_out", False))




_PLAY = re.compile(r"\s+#(\d+)\s+([\d.]+)[–-]\s*([\d.]+)s\s+(\S+)\s+(.*)$")


def parse_inspect(stdout: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    m = re.search(r":\s+(\w+),\s+([\d.]+)\s+s,\s+(\d+)\s+plays?", stdout)
    if m:
        out.update(scene=m.group(1), duration_s=float(m.group(2)), plays=int(m.group(3)))
    m = re.search(r"^storyboard:\s+(.+)$", stdout, re.M)
    if m:
        out["storyboards"] = [s.strip() for s in m.group(1).split(",")]
    plays = [
        {"index": int(p[1]), "start_s": float(p[2]), "end_s": float(p[3]), "location": p[4], "action": p[5].strip()}
        for p in map(_PLAY.match, stdout.splitlines()) if p
    ]
    if plays:
        out["timeline"] = plays
    m = re.search(r"^layout:\s+(.+)$", stdout, re.M)
    out["layout_summary"] = m.group(1).strip() if m else None
    out["layout_problems"] = [ln.strip() for ln in stdout.splitlines() if re.match(r"\s+\[\d+", ln)]
    out["layout_notes"] = [ln.strip() for ln in stdout.splitlines() if ln.strip().startswith("note:")]
    return out


def inspect_result(result: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
    report = parse_inspect(result["stdout"])
    # ManimGX 0.1.1 uses exit 1 both for layout findings and for execution errors.
    completed = result["returncode"] in (0, 1) and "duration_s" in report and bool(report["layout_summary"])
    return completed, report


def midpoint_times(timeline: list[dict[str, Any]], *, min_duration: float = 0.05) -> list[str]:
    """The middle of every play that is not a wait: play endings alone miss mid-move collisions."""
    times: list[str] = []
    for play in timeline:
        if play["action"].strip().lower().startswith("wait"):
            continue
        start, end = float(play["start_s"]), float(play["end_s"])
        if end - start >= min_duration:
            mid = f"{(start + end) / 2:.3f}".rstrip("0").rstrip(".")
            if mid not in times:
                times.append(mid)
    return times


def manimgx_version(cli: str) -> str | None:
    r = subprocess.run([cli, "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout.strip().split()[-1] if r.returncode == 0 else None


def parse_seconds(raw: str) -> float:
    """Seconds (`12.5`) or a player's clock (`1:15`, `0:04.5`, `1:02:03`) → seconds."""
    token = raw.strip()
    parts = token.split(":")
    if not token or len(parts) > 3 or any(not part.strip() for part in parts):
        raise ValueError(f"not a time: {raw!r}")
    *whole, last = parts
    seconds = float(last)
    units = [int(part) for part in whole]
    if not math.isfinite(seconds) or seconds < 0 or any(u < 0 for u in units):
        raise ValueError(f"not a time: {raw!r}")
    if units and seconds >= 60 or len(units) == 2 and units[1] >= 60:
        raise ValueError(f"clock field out of range: {raw!r}")
    total = 0.0
    for unit in units:
        total = (total + unit) * 60
    return total + seconds


def parse_inspect_times(raw: str) -> list[str]:
    """`--times` (seconds, M:SS or `end`, comma-separated) → values for `manimgx inspect -t`."""
    out: list[str] = []
    for item in raw.split(","):
        token = item.strip()
        if token == "end":
            out.append("end")
        else:
            out.append(f"{parse_seconds(token):.4f}".rstrip("0").rstrip(".") or "0")
    return out


def sequence_times(spec: str) -> list[str]:
    """'4:6:5' → five evenly spaced times from 4 s to 6 s."""
    a, b, n = spec.split(":")
    start, end, count = float(a), float(b), int(n)
    if count < 2:
        return [f"{start:g}"]
    return [f"{start + (end - start) * k / (count - 1):.3f}".rstrip("0").rstrip(".") for k in range(count)]


# --------------------------------------------------------------------------- pipeline
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("scene", nargs="?", help="scene class (needed if the file has several)")
    ap.add_argument("--project", type=Path, help="project dir: previews/, output/, manifest.json")
    ap.add_argument("--times", help="extra inspect times in seconds or M:SS, e.g. 1.5,1:15,end")
    ap.add_argument("--midpoints", action="store_true", help="also inspect the middle of every play that is not a wait")
    ap.add_argument("--sequence", action="append", default=[], help="START:END:N frames for a motion strip (repeatable)")
    ap.add_argument("--draft-res", default="1280x720")
    ap.add_argument("--draft-fps", type=int, default=30)
    ap.add_argument("--skip-draft", action="store_true")
    ap.add_argument("--final", action="store_true", help="also render the final video")
    ap.add_argument("--final-res", default="1920x1080")
    ap.add_argument("--final-fps", type=int, default=60)
    ap.add_argument("--crf", type=float, help="final quality (x264 CRF, lower is better; default engine's 23)")
    ap.add_argument("--preset", help="x264 preset for the final render")
    ap.add_argument("--no-validate", action="store_true")
    ap.add_argument("--no-types", action="store_true", help="skip the ty type check inside validation")
    ap.add_argument("--expect-duration", type=float, metavar="SECONDS",
                    help="require the inspected scene clock to match within 0.01 s")
    ap.add_argument("--decode", action="store_true", help="require a full decode of the final (or draft) video")
    ap.add_argument("--check-subtitles", action="store_true",
                    help="require a generated SRT with non-overlapping cues within the final (or draft) video")
    contact = ap.add_mutually_exclusive_group()
    contact.add_argument("--contact-sheet", type=int, metavar="N", help="tile N evenly spaced frames from the encoded video")
    contact.add_argument("--contact-times", metavar="TIMES", help="tile encoded frames at comma-separated seconds or M:SS")
    ap.add_argument("--overwrite", action="store_true", help="replace existing outputs instead of numbering")
    ap.add_argument("--manifest", type=Path, help="manifest path (default: project or scene dir)")
    ap.add_argument("--title", help="title recorded in the manifest")
    ap.add_argument("--open", action="store_true", help="open the final (or draft) video when done")
    ap.add_argument("--json", action="store_true", help="print the manifest JSON at the end")
    ap.add_argument("--timeout", type=float, metavar="SECONDS",
                    help="stop any stage that runs longer (default: no limit; renders can be long on CPU)")
    args = ap.parse_args(argv)
    contact_times = None
    if args.contact_times is not None:
        try:
            contact_times = sorted(parse_seconds(t) for t in args.contact_times.split(","))
        except ValueError:
            ap.error("--contact-times needs comma-separated nonnegative seconds or M:SS")
    inspect_times = None
    if args.times:
        try:
            inspect_times = parse_inspect_times(args.times)
        except ValueError:
            ap.error("--times needs comma-separated nonnegative seconds, M:SS or `end`")
    if args.timeout is not None and (not math.isfinite(args.timeout) or args.timeout <= 0):
        ap.error("--timeout needs a positive number of seconds")
    if args.contact_sheet is not None and args.contact_sheet < 1:
        ap.error("--contact-sheet needs a positive frame count")
    if args.skip_draft and not args.final and (args.decode or args.check_subtitles or args.contact_sheet or contact_times):
        ap.error("decode, subtitle checks and contact sheets require a draft or final render")
    if args.expect_duration is not None and (not math.isfinite(args.expect_duration) or args.expect_duration < 0):
        ap.error("--expect-duration needs finite nonnegative seconds")

    scene_file = args.file.resolve()
    if not scene_file.is_file():
        print(f"error: {scene_file} not found", file=sys.stderr)
        return 2
    for res in [args.draft_res] * (not args.skip_draft) + [args.final_res] * args.final:
        if (why := even_resolution(res)):
            print(f"error: {why}", file=sys.stderr)
            return 2
    cli = find_manimgx()
    if not cli:
        print("error: `manimgx` not found (PATH, uv tool bin, ~/.local/bin); run scripts/doctor.py", file=sys.stderr)
        return 1

    base = scene_file.parent
    previews = (args.project / "previews").resolve() if args.project else base
    output = (args.project / "output").resolve() if args.project else base
    previews.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    label = args.scene or scene_file.stem  # refined to the scene class after validation
    target = [str(scene_file)] + ([args.scene] if args.scene else [])

    manifest: dict[str, Any] = {
        "schema_version": MANIFEST_SCHEMA,
        "title": args.title or label,
        "created": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "engine": {"name": "manimgx", "version": manimgx_version(cli), "cli": cli},
        "source": {"file": str(scene_file), "sha256": sha256(scene_file), "scene": args.scene},
        "stages": {},
        "outputs": {},
        "known_limitations": [],
        "reproduce": [],
    }
    failed = False

    def execute(cmd: list[str], cwd: Path) -> dict[str, Any]:
        return run(cmd, cwd) if args.timeout is None else run(cmd, cwd, timeout=args.timeout)

    def stage(name: str, ok: bool, **data: Any) -> None:
        nonlocal failed
        # ok: completed and clean · warn: completed, but layout problems need a look · FAIL: did not complete
        status = "failed" if not ok else ("warn" if data.get("layout_problems") else "ok")
        manifest["stages"][name] = {"ok": ok, "status": status, **data}
        mark = {"failed": "FAIL", "warn": "warn", "ok": "ok "}[status]
        print(f"[{mark}] {name}" + (f" — {data.get('summary')}" if data.get("summary") else ""))
        failed = failed or not ok

    def stage_render(name: str, result: dict[str, Any], path: Path, resolution: str, fps: int) -> None:
        stdout, stderr = result["stdout"], result["stderr"]
        ok = result["returncode"] == 0
        probe = probe_mp4(path) if ok else {"ok": False, "problems": ["render failed"]}
        if ok and (miss := expectation_problems(probe, resolution, fps, manifest.get("duration_s"))):
            probe["problems"] += miss
            probe["ok"] = False
        report = parse_inspect(stdout)
        failure = {} if ok else {"error_kind": failure_kind(result)}
        stage(name, ok and probe["ok"], summary=stdout.strip().splitlines()[0] if stdout.strip() else stderr[-500:],
              command=result["command"], render_seconds=result["seconds"], probe=probe, **report, **failure)
        for problem in report["layout_problems"]:
            print(f"    {name}: {problem}")
        if not ok:
            print(stderr[-3000:])
            return
        if not path.is_file():
            return
        output = {"path": str(path), "sha256": sha256(path), "resolution": resolution, "fps": fps, "probe": probe}
        # In overwrite mode a previous captioned run can leave an SRT beside a silent export.
        srt = path.with_suffix(".srt")
        if f"subtitles: {srt}" in stdout.splitlines() and srt.is_file():
            output["subtitles"] = {"path": str(srt), "sha256": sha256(srt)}
        manifest["outputs"][name] = output
        manifest["reproduce"].append(" ".join(result["command"]))

    # 1. static validation
    if not args.no_validate:
        cmd = [sys.executable, str(HERE / "validate_scene.py"), str(scene_file), "--json"]
        if args.no_types:
            cmd.append("--no-types")
        r = execute(cmd, base)
        try:
            report = json.loads(r["stdout"])
        except json.JSONDecodeError:
            report = {"ok": False, "errors": [r["stderr"][-1500:] or "validator crashed"]}
        summary = f"{len(report.get('errors', []))} errors, {len(report.get('warnings', []))} warnings"
        stage("validate", bool(report.get("ok")), summary=summary, errors=report.get("errors", []),
              warnings=report.get("warnings", []))
        for e in report.get("errors", []):
            print(f"    error: {e}")
        for w in report.get("warnings", []):
            print(f"    warning: {w}")
        if failed:
            return finish(manifest, args, previews, base)
        manifest["scenes"] = report.get("scenes", [])
        if not args.scene and len(report.get("scenes", [])) == 1:
            label = report["scenes"][0]  # name outputs after the scene class

    # 2. native inspection (default sampling)
    sb = free_path(previews / f"{label}.storyboard.png", args.overwrite)
    r = execute([cli, "inspect", *target, "-o", str(sb)], base)
    ok, parsed = inspect_result(r)
    if not ok:
        kind = failure_kind(r)
        stage("inspect", False, error_kind=kind, stderr=r["stderr"][-3000:] or r["stdout"][-3000:],
              summary=FAILURE_ADVICE[kind])
        print(r["stderr"][-3000:] or r["stdout"][-3000:])
        return finish(manifest, args, previews, base)
    stage("inspect", True, summary=parsed.get("layout_summary"), command=r["command"], **parsed)
    print("    " + "\n    ".join(r["stdout"].strip().splitlines()[-12:]))
    manifest["duration_s"] = parsed.get("duration_s")
    if args.expect_duration is not None:
        measured = parsed["duration_s"]
        matches = abs(measured - args.expect_duration) <= 0.01 + 1e-9
        stage("duration", matches, expected_s=args.expect_duration, observed_s=measured,
              tolerance_s=0.01, summary=f"scene {measured:g}s; expected {args.expect_duration:g}s ± 0.01s")
        if not matches:
            return finish(manifest, args, previews, base)

    # 2b. play midpoints, targeted moments and motion strips
    extra: list[tuple[str, list[str]]] = []
    if args.midpoints and (mids := midpoint_times(parsed.get("timeline", []))):
        extra.append(("midpoints", mids))
    if inspect_times:
        extra.append(("moments", inspect_times))
    for k, spec in enumerate(args.sequence):
        extra.append((f"sequence-{k + 1}", sequence_times(spec)))
    for name, times in extra:
        out = free_path(previews / f"{label}.{name}.png", args.overwrite)
        r = execute([cli, "inspect", *target, "-t", ",".join(times), "-o", str(out)], base)
        ok, sub = inspect_result(r)
        summary = sub["layout_summary"] if ok else (r["stderr"] or r["stdout"])[-1000:].strip()
        if not ok:
            sub["error_kind"] = failure_kind(r)
        stage(f"inspect:{name}", ok, summary=summary, times=times, command=r["command"], **sub)
        for problem in sub.get("layout_problems", []):
            print(f"    {name}: {problem}")
    if failed:
        return finish(manifest, args, previews, base)

    # 3. draft render
    if not args.skip_draft:
        draft = free_path(previews / f"{label}.draft.mp4", args.overwrite)
        r = execute([cli, "render", *target, "-r", args.draft_res, "--fps", str(args.draft_fps), "-o", str(draft)], base)
        stage_render("draft", r, draft, args.draft_res, args.draft_fps)

    # 4. final render
    if args.final and not failed:
        final = free_path(output / f"{label}.mp4", args.overwrite)
        cmd = [cli, "render", *target, "-r", args.final_res, "--fps", str(args.final_fps), "-o", str(final)]
        if args.crf is not None:
            cmd += ["--crf", str(args.crf)]
        if args.preset:
            cmd += ["--preset", args.preset]
        r = execute(cmd, base)
        stage_render("final", r, final, args.final_res, args.final_fps)

    # 5. checks requested on the encoded deliverable (the final if there is one)
    video = manifest["outputs"].get("final", manifest["outputs"].get("draft"))
    sidecar = video.get("subtitles") if video else None
    if sidecar:
        manifest["outputs"]["subtitles"] = sidecar["path"]
    if video and not failed:
        if args.check_subtitles:
            checked = check_subtitles(Path(sidecar["path"]) if sidecar else None, video["probe"]["duration_s"])
            summary = "; ".join(checked["problems"]) or f"{checked['cue_count']} cues within the video"
            stage("subtitles", checked.pop("ok"), summary=summary, **checked)
        if args.decode:
            decoded = decode_check(Path(video["path"]))
            video["probe"]["decode"] = decoded
            ok_decode = bool(decoded.get("ok"))
            summary = decoded.get("tool") or decoded.get("reason") or decoded.get("stderr", "")[-300:].strip()
            stage("decode", ok_decode, summary=summary or ("decode completed" if ok_decode else "decode failed"),
                  **{key: value for key, value in decoded.items() if key != "ok"})
        if args.contact_sheet or contact_times:
            sheet = free_path(previews / f"{label}.contact.png", args.overwrite)
            cs = contact_sheet(Path(video["path"]), sheet, args.contact_sheet, contact_times)
            ok_sheet = bool(cs.pop("ok", False))
            summary = cs.get("path") or cs.get("reason") or cs.get("stderr", "")[-300:]
            blank = [s["requested_s"] for s in cs.get("samples", []) if s.get("flat")]
            if blank:
                summary += f" (blank picture at t={blank}s: look at it)"
                manifest["known_limitations"].append(f"Contact sheet shows a blank picture at t={blank}s.")
            stage("contact-sheet", ok_sheet, summary=summary, **cs)
            if ok_sheet:
                manifest["outputs"]["contact_sheet"] = cs["path"]

    return finish(manifest, args, previews, base)


PROJECT_FIELDS = ("planning", "scenes")  # describe the film, not one run: carried to later runs


def previous_manifest(requested: Path) -> dict[str, Any] | None:
    """The newest existing report at `requested` or its numbered siblings (`-2`, `-3`, …)."""
    latest, candidate, k = None, requested, 2
    while candidate.exists():
        latest = candidate
        candidate = requested.with_name(f"{requested.stem}-{k}{requested.suffix}")
        k += 1
    if latest is None:
        return None
    try:
        data = json.loads(latest.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def finish(manifest: dict[str, Any], args: argparse.Namespace, previews: Path, base: Path) -> int:
    ok = all(s["ok"] for s in manifest["stages"].values())
    manifest["status"] = "succeeded" if ok else "failed"
    flagged = {name: len(s.get("layout_problems") or []) for name, s in manifest["stages"].items()}
    flagged = {name: n for name, n in flagged.items() if n}
    manifest["problems_total"] = sum(flagged.values())
    note = "Layout diagnostics are sampled and 2D-only; storyboards must be looked at."
    if note not in manifest["known_limitations"]:
        manifest["known_limitations"].append(note)
    requested = args.manifest or ((args.project / "manifest.json") if args.project else base / f"{manifest['title']}.manifest.json")
    requested.parent.mkdir(parents=True, exist_ok=True)
    # Carry what describes the project (title, planning files, scene list) from the newest
    # earlier report; never its review notes or limitations, which belong to that run.
    if (old := previous_manifest(requested)) is not None:
        for key in PROJECT_FIELDS:
            if key in old:
                manifest.setdefault(key, old[key])
        if not args.title and isinstance(old.get("title"), str):
            manifest["title"] = old["title"]
    report = json.dumps(manifest, indent=2) + "\n"
    while True:
        path = free_path(requested, args.overwrite)
        try:
            with path.open("w" if args.overwrite else "x", encoding="utf-8") as stream:
                stream.write(report)
            break
        except FileExistsError:
            if args.overwrite:
                raise
            # Another run reserved this filename after our availability check.
            continue
    print(f"manifest: {path}")
    if flagged:
        print(f"[warn] {manifest['problems_total']} layout problem(s) in {', '.join(flagged)}: "
              "look at them before delivery (warn is not a pass)")
    for kind in ("final", "draft"):
        if kind in manifest["outputs"]:
            o = manifest["outputs"][kind]
            p = o["probe"]
            print(f"{kind}: {o['path']}  ({p.get('width')}x{p.get('height')}, {p.get('duration_s')} s, {p.get('frames')} frames, {p.get('bytes', 0) / 1e6:.2f} MB)")
    if args.open:
        video = manifest["outputs"].get("final", manifest["outputs"].get("draft"))
        opener = "open" if sys.platform == "darwin" else ("xdg-open" if shutil.which("xdg-open") else None)
        if video and opener:
            subprocess.Popen([opener, video["path"]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif video and sys.platform == "win32":
            os.startfile(video["path"])  # type: ignore[attr-defined]
    if args.json:
        print(json.dumps(manifest, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
