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
2 bad arguments. Layout problems from inspect are reported, not fatal: an agent must look
at the storyboard and decide (see references/quality-assurance.md).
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
    if overwrite or not path.exists():
        return path
    k = 2
    while True:
        candidate = path.with_name(f"{path.stem}-{k}{path.suffix}")
        if not candidate.exists():
            return candidate
        k += 1


STAGE_TIMEOUT: float | None = 600.0


def run(cmd: list[str], cwd: Path, *, timeout: float | None = -1.0) -> dict[str, Any]:
    effective = STAGE_TIMEOUT if timeout == -1.0 else timeout
    t0 = time.perf_counter()
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=effective)
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        err = exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        msg = f"timed out after {effective:g}s (check for an infinite loop or heavy per-frame rebuild)"
        return {
            "command": cmd,
            "returncode": 124,
            "seconds": round(time.perf_counter() - t0, 2),
            "stdout": out,
            "stderr": f"{err}\n{msg}".strip() if err else msg,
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
    "out of memory",
    "cannot allocate memory",
    "memoryerror",
    "segmentation fault",
    "sigsegv",
    "sigkill",
)


def classify_failure(stderr: str, stdout: str = "", returncode: int | None = None) -> str:
    """'environment' (report it; editing the scene will not help) or 'scene' (repairable)."""
    if returncode is not None and returncode < 0:
        return "environment"
    text = f"{stderr}\n{stdout}".lower()
    return "environment" if any(marker in text for marker in _ENVIRONMENT_MARKERS) else "scene"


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
    """Parse seconds (`12.5`) or clock timestamps (`1:15`, `0:04.5`, `1:02:03`) into seconds."""
    token = raw.strip()
    if not token:
        raise ValueError("empty timestamp")
    if ":" not in token:
        val = float(token)
        if not math.isfinite(val) or val < 0:
            raise ValueError(f"invalid seconds: {raw!r}")
        return val
    parts = token.split(":")
    if len(parts) not in (2, 3) or any(not p.strip() for p in parts):
        raise ValueError(f"invalid clock timestamp: {raw!r}")
    if len(parts) == 2:
        mins = int(parts[0])
        secs = float(parts[1])
        hours = 0
    else:
        hours = int(parts[0])
        mins = int(parts[1])
        secs = float(parts[2])
        if mins < 0 or mins >= 60:
            raise ValueError(f"minutes out of range in {raw!r}")
    if hours < 0 or mins < 0 or not math.isfinite(secs) or secs < 0 or secs >= 60:
        raise ValueError(f"clock timestamp out of range: {raw!r}")
    return hours * 3600 + mins * 60 + secs


def parse_inspect_times(raw: str) -> list[str]:
    """Normalize comma-separated `--times` (seconds, `M:SS`, or `end`) for `manimgx inspect -t`."""
    out: list[str] = []
    for item in raw.split(","):
        tok = item.strip()
        if not tok:
            raise ValueError("empty entry in --times")
        if tok == "end":
            out.append("end")
        else:
            secs = parse_seconds(tok)
            out.append(f"{secs:.4f}".rstrip("0").rstrip(".") or "0")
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
    ap.add_argument("--times", help="extra inspect times in seconds, M:SS, or `end`, e.g. 1.5,1:15,end")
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
    ap.add_argument("--timeout", type=float, default=600.0, metavar="SECONDS",
                    help="per-stage subprocess timeout in seconds (0 disables; default 600)")
    ap.add_argument("--decode", action="store_true", help="require a full decode of the final (or draft) video")
    contact = ap.add_mutually_exclusive_group()
    contact.add_argument("--contact-sheet", type=int, metavar="N", help="tile N evenly spaced frames from the encoded video")
    contact.add_argument("--contact-times", metavar="TIMES", help="tile encoded frames at comma-separated seconds or M:SS")
    ap.add_argument("--overwrite", action="store_true", help="replace existing outputs instead of numbering")
    ap.add_argument("--manifest", type=Path, help="manifest path (default: project or scene dir)")
    ap.add_argument("--title", help="title recorded in the manifest")
    ap.add_argument("--open", action="store_true", help="open the final (or draft) video when done")
    ap.add_argument("--json", action="store_true", help="print the manifest JSON at the end")
    args = ap.parse_args(argv)
    contact_times = None
    if args.contact_times is not None:
        try:
            contact_times = sorted(parse_seconds(t) for t in args.contact_times.split(","))
        except ValueError:
            ap.error("--contact-times needs comma-separated finite nonnegative seconds or M:SS")
    inspect_times = None
    if args.times is not None:
        try:
            inspect_times = parse_inspect_times(args.times)
        except ValueError:
            ap.error("--times needs comma-separated finite nonnegative seconds, M:SS, or `end`")
    if args.timeout is not None and (not math.isfinite(args.timeout) or args.timeout < 0):
        ap.error("--timeout needs finite nonnegative seconds")
    if args.contact_sheet is not None and args.contact_sheet < 1:
        ap.error("--contact-sheet needs a positive frame count")
    if args.skip_draft and not args.final and (args.decode or args.contact_sheet or contact_times):
        ap.error("decode and contact sheets require a draft or final render")
    if args.expect_duration is not None and (not math.isfinite(args.expect_duration) or args.expect_duration < 0):
        ap.error("--expect-duration needs finite nonnegative seconds")
    global STAGE_TIMEOUT
    prev_timeout = STAGE_TIMEOUT
    STAGE_TIMEOUT = None if args.timeout == 0 else args.timeout
    try:
        return _run_pipeline(args, contact_times, inspect_times)
    finally:
        STAGE_TIMEOUT = prev_timeout


def _run_pipeline(
    args: argparse.Namespace,
    contact_times: list[float] | None,
    inspect_times: list[str] | None,
) -> int:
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

    def stage(name: str, ok: bool, **data: Any) -> None:
        nonlocal failed
        manifest["stages"][name] = {"ok": ok, **data}
        mark = "ok " if ok else "FAIL"
        print(f"[{mark}] {name}" + (f" — {data.get('summary')}" if data.get("summary") else ""))
        failed = failed or not ok

    # 1. static validation
    if not args.no_validate:
        cmd = [sys.executable, str(HERE / "validate_scene.py"), str(scene_file), "--json"]
        if args.no_types:
            cmd.append("--no-types")
        r = run(cmd, base)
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
    r = run([cli, "inspect", *target, "-o", str(sb)], base)
    ok, parsed = inspect_result(r)
    if not ok:
        kind = classify_failure(r["stderr"], r["stdout"], r["returncode"])
        stage("inspect", False, error_kind=kind, stderr=r["stderr"][-3000:] or r["stdout"][-3000:],
              summary="environment problem: report it, do not edit the scene" if kind == "environment" else ("inspect timed out" if r.get("timed_out") else "scene failed to run"))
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
        r = run([cli, "inspect", *target, "-t", ",".join(times), "-o", str(out)], base)
        ok, sub = inspect_result(r)
        summary = sub["layout_summary"] if ok else (r["stderr"] or r["stdout"])[-1000:].strip()
        if not ok:
            sub["error_kind"] = classify_failure(r["stderr"], r["stdout"], r["returncode"])
        stage(f"inspect:{name}", ok, summary=summary, times=times, command=r["command"], **sub)
        for problem in sub.get("layout_problems", []):
            print(f"    {name}: {problem}")
    if failed:
        return finish(manifest, args, previews, base)

    # 3. draft render
    if not args.skip_draft:
        draft = free_path(previews / f"{label}.draft.mp4", args.overwrite)
        r = run([cli, "render", *target, "-r", args.draft_res, "--fps", str(args.draft_fps), "-o", str(draft)], base)
        probe = probe_mp4(draft) if r["returncode"] == 0 else {"ok": False, "problems": ["render failed"]}
        if r["returncode"] == 0 and (miss := expectation_problems(probe, args.draft_res, args.draft_fps, manifest.get("duration_s"))):
            probe["problems"] += miss
            probe["ok"] = False
        why = {"error_kind": classify_failure(r["stderr"], r["stdout"], r["returncode"])} if r["returncode"] else {}
        stage("draft", r["returncode"] == 0 and probe["ok"], summary=r["stdout"].strip().splitlines()[0] if r["stdout"].strip() else r["stderr"][-500:],
              command=r["command"], render_seconds=r["seconds"], probe=probe, **why)
        if r["returncode"] == 0:
            manifest["outputs"]["draft"] = {"path": str(draft), "sha256": sha256(draft), "resolution": args.draft_res, "fps": args.draft_fps, "probe": probe}
            manifest["reproduce"].append(" ".join(r["command"]))
        else:
            print(r["stderr"][-3000:])

    # 4. final render
    if args.final and not failed:
        final = free_path(output / f"{label}.mp4", args.overwrite)
        cmd = [cli, "render", *target, "-r", args.final_res, "--fps", str(args.final_fps), "-o", str(final)]
        if args.crf is not None:
            cmd += ["--crf", str(args.crf)]
        if args.preset:
            cmd += ["--preset", args.preset]
        r = run(cmd, base)
        probe = probe_mp4(final) if r["returncode"] == 0 else {"ok": False, "problems": ["render failed"]}
        if r["returncode"] == 0 and (miss := expectation_problems(probe, args.final_res, args.final_fps, manifest.get("duration_s"))):
            probe["problems"] += miss
            probe["ok"] = False
        why = {"error_kind": classify_failure(r["stderr"], r["stdout"], r["returncode"])} if r["returncode"] else {}
        stage("final", r["returncode"] == 0 and probe["ok"], summary=r["stdout"].strip().splitlines()[0] if r["stdout"].strip() else r["stderr"][-500:],
              command=cmd, render_seconds=r["seconds"], probe=probe, **why)
        if r["returncode"] == 0:
            manifest["outputs"]["final"] = {"path": str(final), "sha256": sha256(final), "resolution": args.final_res, "fps": args.final_fps, "probe": probe}
            srt = final.with_suffix(".srt")
            if srt.exists():
                manifest["outputs"]["subtitles"] = str(srt)
            manifest["reproduce"].append(" ".join(cmd))
        else:
            print(r["stderr"][-3000:])

    # 5. checks requested on the encoded deliverable (the final if there is one)
    video = manifest["outputs"].get("final", manifest["outputs"].get("draft"))
    if video and not failed:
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


def finish(manifest: dict[str, Any], args: argparse.Namespace, previews: Path, base: Path) -> int:
    ok = all(s["ok"] for s in manifest["stages"].values())
    manifest["status"] = "succeeded" if ok else "failed"
    note = "Layout diagnostics are sampled and 2D-only; storyboards must be looked at."
    if note not in manifest["known_limitations"]:
        manifest["known_limitations"].append(note)
    path = args.manifest or ((args.project / "manifest.json") if args.project else base / f"{manifest['title']}.manifest.json")
    path = Path(path)
    if path.exists() and not args.overwrite:
        try:  # keep fields a human or agent added (title, limitations, validation notes)
            old = json.loads(path.read_text(encoding="utf-8"))
            for key in ("validation_notes", "scenes", "planning"):
                if key in old:
                    manifest.setdefault(key, old[key])
            if not args.title and "title" in old:
                manifest["title"] = old["title"]
            manifest["known_limitations"] = sorted(set(old.get("known_limitations", [])) | set(manifest["known_limitations"]))
        except (json.JSONDecodeError, OSError):
            path = free_path(path, False)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"manifest: {path}")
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
