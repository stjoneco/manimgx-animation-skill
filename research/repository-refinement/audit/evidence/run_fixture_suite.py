#!/usr/bin/env python3
"""Run one skill version's deterministic checks over the audit's seeded-defect fixtures.

Usage:
    python3 run_fixture_suite.py --skill-dir <checkout>/skills/manimgx --out results.json [--label NAME]

For every fixture in ./fixtures it records:
  * validate_scene.py (with ty): exit code, error and warning lines;
  * `manimgx inspect` at default sampling: exit code, scene error, layout-problem count;
  * render_pipeline.py --midpoints --skip-draft --no-validate: exit code (mid-play layout checks).

The fixtures and their expected outcomes were written before the experimental branches were
read (see ../01-independent-research.md, Part A). Standard library only; renders nothing to MP4.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"
ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}


def run(cmd: list[str], cwd: Path, timeout: int = 600) -> tuple[int, str, float]:
    start = time.monotonic()
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=ENV, timeout=timeout)
    out = (proc.stdout + proc.stderr).replace(str(cwd), "<work>").replace(str(Path.home()), "~")
    return proc.returncode, out, round(time.monotonic() - start, 2)


def scene_name(path: Path) -> str:
    match = re.search(r"^class (\w+)\(", path.read_text(encoding="utf-8"), re.M)
    assert match, path
    return match.group(1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--label", default="")
    args = ap.parse_args()
    scripts = args.skill_dir.resolve() / "scripts"
    manimgx = shutil.which("manimgx") or str(Path.home() / ".local/bin/manimgx")
    results = []
    for fixture in sorted(FIXTURES.glob("f*.py")):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            scene_file = work / fixture.name
            shutil.copy(fixture, scene_file)
            name = scene_name(fixture)
            v_code, v_out, v_time = run([sys.executable, str(scripts / "validate_scene.py"), str(scene_file)], work)
            i_code, i_out, i_time = run([manimgx, "inspect", str(scene_file), name, "-o", str(work / "sb.png")], work)
            p_code, p_out, p_time = run([sys.executable, str(scripts / "render_pipeline.py"), str(scene_file), name,
                                         "--midpoints", "--skip-draft", "--no-validate",
                                         "--project", str(work / "proj")], work)
        results.append({
            "fixture": fixture.name,
            "validator": {"exit": v_code, "seconds": v_time,
                          "errors": [line.strip() for line in v_out.splitlines() if line.strip().startswith("error")],
                          "warnings": [line.strip() for line in v_out.splitlines() if line.strip().startswith("warning")]},
            "inspect": {"exit": i_code, "seconds": i_time,
                        "scene_error": ("Traceback" in i_out or "Error" in i_out.splitlines()[-1] if i_out.strip() else False),
                        "layout": next((line.strip() for line in i_out.splitlines() if line.startswith("layout")), None),
                        "tail": i_out.strip().splitlines()[-1:] if i_out.strip() else []},
            "pipeline_midpoints": {"exit": p_code, "seconds": p_time,
                                   "tail": p_out.strip().splitlines()[-2:] if p_out.strip() else []},
        })
        print(f"{fixture.name}: validate={v_code} inspect={i_code} midpoints={p_code}", flush=True)
    args.out.write_text(json.dumps({"label": args.label, "skill_dir": args.skill_dir.name,
                                    "results": results}, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
