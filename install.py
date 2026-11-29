#!/usr/bin/env python3
"""Install the `manimgx` agent skill into a skills directory.

Usage:
    python3 install.py                               # ~/.claude/skills/manimgx (Claude Code, personal)
    python3 install.py --project                     # ./.claude/skills/manimgx (current project only)
    python3 install.py --agent antigravity           # ~/.gemini/config/skills/manimgx (Antigravity, global)
    python3 install.py --agent antigravity --project # ./.agents/skills/manimgx (Antigravity, workspace)
    python3 install.py --agent codex                 # ~/.agents/skills/manimgx (Codex, personal)
    python3 install.py --dest <skills-dir>           # any agent that reads <dir>/<skill>/SKILL.md
    python3 install.py --link                        # symlink instead of copy (follows `git pull`)
    python3 install.py --check                       # only check the environment (manimgx, uv)

An existing installation is never replaced unless you pass --force (it is moved to
`<skills dir>/../skill-backups/manimgx-<timestamp>` first, outside the skills directory). Pure standard library; Python 3.10+; Linux, macOS, Windows.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

# Windows consoles default to a legacy code page: never crash on characters like "≥" or "→".
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(errors="replace")


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "skills" / "manimgx"
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache")

# Agent presets: name -> (global path parts under ~, project path parts under cwd)
AGENT_DIRS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "claude": ((".claude", "skills"), (".claude", "skills")),
    "codex": ((".agents", "skills"), (".agents", "skills")),
    "antigravity": ((".gemini", "config", "skills"), (".agents", "skills")),
}


def check() -> bool:
    ok = True
    cli = shutil.which("manimgx")
    if cli:
        r = subprocess.run([cli, "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        print(f"[ok ] manimgx: {r.stdout.strip() or r.stderr.strip()}")
    else:
        ok = False
        print("[!! ] manimgx not found. Install it with:\n        uv tool install --python 3.14 manimgx")
    if shutil.which("uv"):
        print("[ok ] uv found (used for optional type checks, sympy and decode checks)")
    else:
        print("[ ? ] uv not found (optional): https://docs.astral.sh/uv/getting-started/installation/")
    return ok


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    where = ap.add_mutually_exclusive_group()
    where.add_argument("--dest", type=Path, help="skills directory (the skill goes in DEST/manimgx)")
    where.add_argument(
        "--agent",
        choices=tuple(AGENT_DIRS),
        help="target agent preset: claude (default), codex, or antigravity",
    )
    ap.add_argument(
        "--project",
        action="store_true",
        help="install into the current project's skills dir (./.claude/skills for claude; ./.agents/skills for antigravity/codex)",
    )
    ap.add_argument("--link", action="store_true", help="symlink the skill instead of copying it")
    ap.add_argument("--force", action="store_true", help="replace an existing installation (backed up first)")
    ap.add_argument("--check", action="store_true", help="only check the environment")
    args = ap.parse_args(argv)

    if args.dest and args.project:
        ap.error("argument --project: not allowed with argument --dest")

    if not (SOURCE / "SKILL.md").is_file():
        print(f"error: {SOURCE / 'SKILL.md'} not found; run this from a checkout of the repository", file=sys.stderr)
        return 2
    if args.check:
        return 0 if check() else 1

    agent = args.agent or "claude"
    if args.dest:
        base = args.dest.expanduser()
    else:
        global_parts, project_parts = AGENT_DIRS[agent]
        base = Path.cwd().joinpath(*project_parts) if args.project else Path.home().joinpath(*global_parts)
    target = base / "manimgx"
    base.mkdir(parents=True, exist_ok=True)
    if target.exists() or target.is_symlink():
        if target.is_symlink() and target.resolve() == SOURCE:
            print(f"already linked: {target} -> {SOURCE}")
            check()
            return 0
        if not args.force:
            print(f"error: {target} already exists. Re-run with --force to replace it (a backup is kept).", file=sys.stderr)
            return 1
        # keep the backup OUTSIDE the skills directory: agents load every folder in it as a skill
        backups = base.parent / "skill-backups"
        backups.mkdir(parents=True, exist_ok=True)
        backup = backups / f"manimgx-{time.strftime('%Y%m%d-%H%M%S')}"
        shutil.move(str(target), str(backup))
        print(f"moved the existing installation to {backup}")

    if args.link:
        try:
            target.symlink_to(SOURCE, target_is_directory=True)
        except OSError as exc:  # Windows without developer mode
            print(f"error: cannot create a symlink ({exc}); install without --link", file=sys.stderr)
            return 1
        print(f"linked {target} -> {SOURCE}")
    else:
        shutil.copytree(SOURCE, target, ignore=IGNORE)
        print(f"installed {target}")
    check()
    if agent == "antigravity":
        print("Start a new Antigravity conversation (or run /skills reload in Antigravity CLI), then try:\n"
              "    /manimgx Animate why the derivative of sin(x) is cos(x).")
    elif agent == "codex":
        print("Start a new Codex session, then try:\n"
              "    $manimgx Animate why the derivative of sin(x) is cos(x).")
    else:
        print("Start a new agent session (or run /reload-skills in Claude Code), then try:\n"
              "    /manimgx Animate why the derivative of sin(x) is cos(x).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
