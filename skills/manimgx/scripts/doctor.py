#!/usr/bin/env python3
"""Check that ManimGX can actually make videos here, and say exactly what is wrong if not.

Checks, in order:
  1. `manimgx` on PATH and its version
  2. the interpreter the CLI runs scenes with, its Python version, and that `import manimgx`
     there gives the same version as the CLI
  3. the GPU adapter the engine brings up (Vulkan/Metal/D3D12, or lavapipe on the CPU)
  4. (--render) a 2D scene with MathTex and a 3D scene with a surface: inspect, render, and
     a structural probe of each MP4 — the only proof that installation works
  5. optional tools: uv/uvx (ty type checks, sympy/PyAV in throwaway envs), an opener
  6. (--online) whether PyPI has a newer ManimGX than the installed one

Usage: doctor.py [--render] [--online] [--keep DIR] [--json]
Exit status 0 when every check that ran passed.
"""

from __future__ import annotations

import argparse
import os
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from render_pipeline import probe_mp4  # noqa: E402
from validate_scene import find_manimgx, manimgx_python  # noqa: E402

# Windows consoles default to a legacy code page: never crash on characters like "≥" or "→".
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(errors="replace")

# Child processes (manimgx, ty) print in UTF-8 even on Windows consoles/pipes: ManimGX 0.1.1's
# `inspect` report otherwise crashes on characters such as θ when its output is piped.
os.environ.setdefault("PYTHONUTF8", "1")
os.environ["PYTHONIOENCODING"] = "utf-8"  # we always decode child output as UTF-8

SMOKE = '''import numpy as np

import manimgx as m



class Smoke2D(m.Scene):
    def construct(self) -> None:
        square = m.Square(side_length=2.5, color=m.BLUE, fill_opacity=0.4)
        formula = m.MathTex(r"e^{i\\pi} + 1 = 0").to_edge(m.UP)
        self.play(m.Create(square), m.Write(formula))
        self.play(m.Transform(square, m.Circle(radius=1.4, color=m.PINK, fill_opacity=0.4)))


class Smoke3D(m.ThreeDScene):
    def construct(self) -> None:
        self.set_camera_orientation(phi=65 * m.DEGREES, theta=-45 * m.DEGREES)
        axes = m.ThreeDAxes()
        surface = m.Surface(
            lambda u, v: axes.c2p(u, v, 0.5 * np.sin(u) * np.cos(v)), u_range=[-3, 3], v_range=[-3, 3]
        )
        self.add(axes)
        self.play(m.Create(surface))
        self.move_camera(theta=20 * m.DEGREES, run_time=1)
'''


def check(results: list[dict], name: str, ok: bool, detail: str = "", fix: str = "") -> bool:
    results.append({"check": name, "ok": ok, "detail": detail, "fix": fix})
    return ok


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--render", action="store_true", help="render 2D and 3D smoke scenes (proves video export)")
    ap.add_argument("--online", action="store_true", help="compare with the latest version on PyPI")
    ap.add_argument("--keep", type=Path, help="keep smoke outputs in this directory")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    results: list[dict] = []
    facts: dict = {"platform": sys.platform}

    cli = find_manimgx()
    on_path = bool(shutil.which("manimgx"))
    version = None
    if check(results, "manimgx found", bool(cli), (cli or "") + ("" if on_path or not cli else " (not on PATH: add its folder to PATH)"),
             "uv tool install --python 3.14 manimgx   (then open a new shell, or add ~/.local/bin to PATH)"):
        r = subprocess.run([cli, "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        version = r.stdout.strip().split()[-1] if r.returncode == 0 else None
        check(results, "CLI version", bool(version), r.stdout.strip() or r.stderr.strip())
    facts["cli"], facts["cli_version"] = cli, version

    py = manimgx_python(None)
    facts["python"] = py
    if check(results, "scene interpreter", bool(py), py or "", "reinstall: uv tool install --force --python 3.14 manimgx"):
        code = (
            "import sys,json,numpy,manimgx;"
            "from importlib.metadata import version as v;"
            "print(json.dumps({'python':sys.version.split()[0],'manimgx':v('manimgx'),'numpy':numpy.__version__}))"
        )
        r = subprocess.run([py, "-I", "-c", code], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if check(results, "import manimgx", r.returncode == 0, (r.stdout or r.stderr).strip()[-400:]):
            env = json.loads(r.stdout)
            facts.update(env_python=env["python"], package_version=env["manimgx"], numpy=env["numpy"])
            check(results, "CLI and package versions match", env["manimgx"] == version,
                  f"cli {version}, package {env['manimgx']}", "uv tool install --force --python 3.14 manimgx")
            major_minor = tuple(int(x) for x in env["python"].split(".")[:2])
            check(results, "Python ≥ 3.13", major_minor >= (3, 13), env["python"])
        r = subprocess.run([py, "-I", "-c", "import json; from manimgx import _engine; print(json.dumps(_engine.adapter_info()))"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        if r.returncode == 0:
            adapter = json.loads(r.stdout.strip().splitlines()[-1])
            facts["adapter"] = adapter
            cpu = adapter.get("device_type") == "Cpu" or "llvmpipe" in adapter.get("name", "").lower() or "lavapipe" in adapter.get("driver", "").lower()
            check(results, "GPU adapter", True,
                  f"{adapter.get('name')} via {adapter.get('backend')} ({adapter.get('device_type')}, {adapter.get('driver')} {adapter.get('driver_info')})"
                  + (" — CPU fallback: renders work but are slower" if cpu else ""))
        else:
            err = (r.stderr or r.stdout).strip()[-600:]
            check(results, "GPU adapter", False, err,
                  "`no GPU adapter` usually means a sandbox hides the GPU: run outside the sandbox. "
                  "On Linux the wheel's lavapipe should otherwise draw on the CPU.")

    if args.render and cli:
        work = args.keep.resolve() if args.keep else Path(tempfile.mkdtemp(prefix="manimgx-doctor-"))
        work.mkdir(parents=True, exist_ok=True)
        scene = work / "smoke.py"
        scene.write_text(SMOKE, encoding="utf-8")
        for name in ("Smoke2D", "Smoke3D"):
            r = subprocess.run([cli, "inspect", str(scene), name, "-o", str(work / f"{name}.storyboard.png")],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=work)
            check(results, f"inspect {name}", r.returncode == 0, (r.stdout.strip().splitlines() or [r.stderr.strip()])[-1])
            out = work / f"{name}.mp4"
            r = subprocess.run([cli, "render", str(scene), name, "-r", "640x360", "--fps", "30", "-o", str(out)],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=work)
            probe = probe_mp4(out) if r.returncode == 0 else {"ok": False, "problems": [r.stderr.strip()[-500:]]}
            detail = (f"{out} {probe.get('width')}x{probe.get('height')} {probe.get('duration_s')} s {probe.get('frames')} frames"
                      if probe["ok"] else "; ".join(probe["problems"]))
            check(results, f"render {name} → playable MP4", probe["ok"], detail)
        facts["smoke_dir"] = str(work)
        if not args.keep:
            shutil.rmtree(work, ignore_errors=True)
            facts["smoke_dir"] += " (deleted)"

    for tool, why in (("uv", "throwaway envs for sympy/PyAV"), ("uvx", "ty type checks in validate_scene.py")):
        check(results, f"optional: {tool}", True, (shutil.which(tool) or "missing") + f" — {why}")
    opener = "open" if sys.platform == "darwin" else ("xdg-open" if shutil.which("xdg-open") else None)
    facts["opener"] = opener

    if args.online and version:
        try:
            with urllib.request.urlopen("https://pypi.org/pypi/manimgx/json", timeout=10) as resp:
                latest = json.load(resp)["info"]["version"]
            newer = latest != version
            check(results, "latest on PyPI", True, f"{latest}" + (" — newer than installed: revalidate the skill's references after upgrading" if newer else " (installed)"))
            facts["pypi_latest"] = latest
        except OSError as exc:
            check(results, "latest on PyPI", True, f"not checked ({exc})")

    ok = all(r["ok"] for r in results)
    if args.json:
        print(json.dumps({"ok": ok, "facts": facts, "results": results}, indent=2))
    else:
        for r in results:
            print(f"[{'ok ' if r['ok'] else 'FAIL'}] {r['check']}: {r['detail']}")
            if not r["ok"] and r["fix"]:
                print(f"       fix: {r['fix']}")
        print("ManimGX is ready." if ok else "ManimGX is NOT ready: see FAIL lines.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
