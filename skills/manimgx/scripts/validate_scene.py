#!/usr/bin/env python3
"""Static checks for a ManimGX scene file, before anything is run.

Errors (exit 1):
  - syntax errors and compile-time errors (e.g. `return` outside a function); no Scene subclass
  - `m.Name` that the installed ManimGX does not export (offline check, no network needed)
  - unbalanced braces, missing command arguments (\\frac, \\sqrt, …), mismatched
    \\begin/\\end environments, or unclosed `$` in Tex strings
  - imports of other Manim engines (manim, manimlib, manim_voiceover, manim_slides, …)
  - imports the manimgx environment cannot satisfy (e.g. scipy when it is not installed there)
  - non-positive run_time / wait durations given as literals
  - mismatched or nested `[...]` spans in `self.say(...)` scripts
  - asset files (images, SVGs, sounds) named by literal paths that do not exist
  - type errors reported by `ty` against the installed ManimGX (unknown names, keywords,
    `.animate` methods, wrong argument types) — the strongest API check available
Warnings:
  - keywords the installed ManimGX documents as "accepted … ignored" (read from its docstrings,
    so the list follows the installed version), e.g. Surface(surface_piece_config=…)
  - `{{…}}` parts that contain braces: ManimGX 0.1.1 splits them wrongly
  - `MathTypst("$…$")` wrapped in `$` (exits math mode and renders literal text)
  - `DecimalNumber`/`Integer` animated with `.animate.set_value(…)` (morphs glyphs instead of counting)
  - bracketless `self.say(…)` stretching a discrete reveal/emphasis animation across a long line
  - Manim CE / ManimGL idioms with a different ManimGX spelling (ShowCreation, MovingCameraScene,
    get_width(), set_width(), fix_in_frame(), self.voiceover, next_slide, TexTemplate, \\usepackage, …)
  - MathTex/Tex with a non-raw string containing a backslash
  - unseeded randomness (np.random or Python's random: non-deterministic films),
    network/process modules in a scene
  - points written with two numbers (`m.Dot((1, 2))`): ManimGX points are 3D
  (a missing `m.X` error suggests the nearest installed names)
  - `import manimgx` used without the `m` alias convention

Usage: validate_scene.py scene.py [--json] [--no-types] [--python PATH]
"""

from __future__ import annotations

import argparse
import ast
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

# Windows consoles default to a legacy code page: never crash on characters like "≥" or "→".
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(errors="replace")

# Child processes (manimgx, ty) print in UTF-8 even on Windows consoles/pipes: ManimGX 0.1.1's
# `inspect` report otherwise crashes on characters such as θ when its output is piped.
os.environ.setdefault("PYTHONUTF8", "1")
os.environ["PYTHONIOENCODING"] = "utf-8"  # we always decode child output as UTF-8


TY_SPEC = os.environ.get("MANIMGX_TY", "ty@0.0.112")  # pinned: tested with ManimGX 0.1.1

OTHER_ENGINES = {"manim", "manimlib", "manimce", "manimgl", "manim_voiceover", "manim_slides", "manim_physics", "manim_ml"}
NETWORK_OR_PROCESS = {"subprocess", "socket", "requests", "urllib", "httpx", "http", "ftplib", "smtplib"}
SCENE_BASES = {"Scene", "ThreeDScene", "MovingCameraScene", "ZoomedScene", "VectorScene", "LinearTransformationScene"}
ASSET_CALLS = {"ImageMobject": 0, "SVGMobject": 0, "Sound": 0, "add_sound": 0, "EnvironmentLight": 0, "Code": None}
CE_IDIOMS = {
    # name used as attribute of the module or bare: (message)
    "ShowCreation": "ShowCreation is Create in ManimGX",
    "TexTemplate": "LaTeX templates do not exist: Tex/MathTex are converted to Typst (no \\usepackage)",
    "MovingCameraScene": "MovingCameraScene is Scene in ManimGX (every scene's camera moves)",
    "ApplyMethod": "ApplyMethod is deprecated: use mob.animate.method(...)",
    "ScaleInPlace": "ScaleInPlace is deprecated: use mob.animate.scale(k)",
    "FadeToColor": "FadeToColor is deprecated: use mob.animate.set_color(c)",
    "PGroup": "PGroup is Group in ManimGX",
}
CE_METHODS = {
    "voiceover": "manim-voiceover's `with self.voiceover(...)` is `self.say(\"... [words] ...\", anim)` in ManimGX",
    "next_slide": "next_slide is next_section in ManimGX (manimgx present shows sections as slides)",
    "get_width": "getters are properties in ManimGX: .width",
    "get_height": "getters are properties in ManimGX: .height",
    "get_color": "getters are properties in ManimGX: .color",
    "arrange_submobjects": "arrange_submobjects is arrange",
    "rotate_about_origin": "rotate_about_origin(a) is rotate(a, about_point=m.ORIGIN)",
    "get_edge_center": "get_edge_center(m.UP) is get_top() (and friends)",
    "add_foreground_mobject": "use add_foreground_mobjects (plural)",
    "set_width": "set_width does not exist in ManimGX: assign `.width = …` or call `.scale_to_fit_width(…)`",
    "set_height": "set_height does not exist in ManimGX: assign `.height = …` or call `.scale_to_fit_height(…)`",
    "fix_in_frame": "fix_in_frame is ManimGL: use self.add_fixed_in_frame_mobjects(mob) in ThreeDScene",
    "set_backstroke": "set_backstroke is ManimGL: place a BackgroundRectangle(mob, color=BG, fill_opacity=0.9) behind text",
    "reorient": "reorient is ManimGL: use self.set_camera_orientation(phi=…, theta=…) or self.move_camera(…)",
}
# Calls whose literal point arguments must have three coordinates on 0.1.1 (Vector accepts 2D directions).
POINT_CALLS = {"Dot", "Line", "Arrow", "DashedLine", "Polygon", "Dot3D", "move_to"}
DISCRETE_SAY_ANIMS = {"FadeIn", "FadeOut", "Indicate", "Circumscribe", "Flash", "ShowPassingFlash", "Wiggle"}
LATEX_UNSUPPORTED = [r"\usepackage", r"\def", r"\newcommand", r"\documentclass"]

# Required-argument counts for common LaTeX commands (adapted from Math-To-Manim scene_checks).
TEX_COMMAND_ARITY: dict[str, int] = {
    "frac": 2, "dfrac": 2, "tfrac": 2, "binom": 2, "overset": 2, "underset": 2,
    "sqrt": 1, "overline": 1, "underline": 1, "widehat": 1, "widetilde": 1,
    "hat": 1, "tilde": 1, "bar": 1, "vec": 1, "dot": 1, "ddot": 1,
    "mathbf": 1, "mathrm": 1, "mathit": 1, "mathsf": 1, "mathtt": 1,
    "mathbb": 1, "mathcal": 1, "text": 1, "operatorname": 1,
}


def find_manimgx() -> str | None:
    """The `manimgx` CLI: on PATH, else uv's tool bin directory, else ~/.local/bin (agent shells
    often start without the login PATH)."""
    cli = shutil.which("manimgx")
    if cli:
        return cli
    dirs = []
    uv = shutil.which("uv")
    if uv:
        r = subprocess.run([uv, "tool", "dir", "--bin"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode == 0 and r.stdout.strip():
            dirs.append(r.stdout.strip())
    dirs.append(str(Path.home() / ".local" / "bin"))
    return shutil.which("manimgx", path=os.pathsep.join(dirs))


def manimgx_python(explicit: str | None) -> str | None:
    """The interpreter the `manimgx` CLI runs scenes with.

    Order: explicit argument, $MANIMGX_PYTHON, the CLI script's shebang (POSIX), a Python next
    to the CLI (a virtualenv's bin/ or Scripts/), then uv's tool directory (both layouts).
    """
    if explicit:
        return explicit
    env = os.environ.get("MANIMGX_PYTHON")
    if env:
        return env
    cli = find_manimgx()
    if cli:
        try:
            first = Path(cli).read_bytes()[:256].decode("utf-8", "replace").splitlines()[0]
            if first.startswith("#!") and "python" in first:
                cand = first[2:].strip().split()[0]
                if Path(cand).exists():
                    return cand
        except (OSError, IndexError):
            pass
        for name in ("python.exe", "python3", "python"):
            sibling = Path(cli).resolve().parent / name
            if sibling.exists():
                return str(sibling)
    uv = shutil.which("uv")
    if uv:
        r = subprocess.run([uv, "tool", "dir"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        base = Path(r.stdout.strip()) / "manimgx"
        for cand in (base / "bin" / "python", base / "Scripts" / "python.exe"):
            if cand.exists():
                return str(cand)
    return None


def missing_modules(python: str, modules: list[str]) -> list[str]:
    if not modules:
        return []
    code = "import importlib.util,sys,json;print(json.dumps([m for m in sys.argv[1:] if importlib.util.find_spec(m) is None]))"
    r = subprocess.run([python, "-I", "-c", code, *modules], capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return []


_FACTS = r"""
import inspect, json, re, sys
import manimgx as m
pat = re.compile(r"^\s*(\w+):\s+(?:Accepted for (?:Manim|compatibility)[^.;]*[;,]\s*)?ignored\b", re.I | re.M)
ignored = {}
def scan(owner, obj):
    doc = re.sub(r";\s*\n\s*", "; ", inspect.getdoc(obj) or "")
    for mt in pat.finditer(doc):
        ignored.setdefault(owner, set()).add(mt.group(1))
for name in dir(m):
    if name.startswith("_"):
        continue
    obj = getattr(m, name)
    if inspect.isclass(obj):
        scan(name, obj)
        scan(name, obj.__init__)
        for attr, fn in inspect.getmembers(obj, inspect.isfunction):
            if not attr.startswith("_"):
                scan(attr, fn)
    elif callable(obj):
        scan(name, obj)
print(json.dumps({"exports": sorted(n for n in dir(m) if not n.startswith("_")),
                  "ignored": {k: sorted(v) for k, v in ignored.items()}}))
"""


def engine_facts(python: str) -> dict | None:
    """Public names of the installed ManimGX and the keywords its docstrings call ignored."""
    r = subprocess.run([python, "-I", "-c", _FACTS], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=120)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else None
    except (json.JSONDecodeError, IndexError):
        return None


def tex_brace_problem(tex: str) -> str | None:
    """Why a MathTex part would not stand on its own, if it would not."""
    depth = 0
    i = 0
    while i < len(tex):
        ch = tex[i]
        if ch == "\\":
            i += 2  # \{ \} and other escapes
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                return "a `}` closes nothing"
        i += 1
    return f"{depth} unclosed `{{`" if depth else None


def _tokenize_tex(tex: str) -> list[tuple[str, str]]:
    """Minimal LaTeX tokenizer for structural checks (comments, braces, commands, math)."""
    tokens: list[tuple[str, str]] = []
    i, n = 0, len(tex)
    while i < n:
        ch = tex[i]
        if ch == "%":
            nl = tex.find("\n", i)
            i = n if nl == -1 else nl + 1
            continue
        if ch.isspace():
            j = i + 1
            while j < n and tex[j].isspace():
                j += 1
            tokens.append(("WS", tex[i:j]))
            i = j
            continue
        if ch == "\\":
            if i + 1 < n and tex[i + 1].isalpha():
                j = i + 1
                while j < n and tex[j].isalpha():
                    j += 1
                tokens.append(("CMD", tex[i + 1 : j]))
                i = j
            elif i + 1 < n:
                tokens.append(("ESC", tex[i : i + 2]))
                i += 2
            else:
                tokens.append(("ESC", "\\"))
                i += 1
            continue
        if ch in "{}[]":
            tokens.append((ch, ch))
            i += 1
            continue
        if ch == "$":
            if i + 1 < n and tex[i + 1] == "$":
                tokens.append(("$$", "$$"))
                i += 2
            else:
                tokens.append(("$", "$"))
                i += 1
            continue
        tokens.append(("CHAR", ch))
        i += 1
    return tokens


def tex_structure_issues(tex: str, *, text_mode: bool = False) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for LaTeX structure: braces, command arity, empty args,
    \\begin/\\end balance, and unclosed $ in Tex mode."""
    errs: list[str] = []
    warns: list[str] = []
    brace = tex_brace_problem(tex)
    if brace:
        errs.append(brace)
        return errs, warns  # broken braces make arity/env parsing noisy

    toks = _tokenize_tex(tex)
    n = len(toks)

    def skip_ws(idx: int) -> int:
        while idx < n and toks[idx][0] == "WS":
            idx += 1
        return idx

    def consume_group(idx: int) -> tuple[int, str, bool]:
        """Consume a braced {…} group starting at idx; returns (next_idx, inner_text, is_empty)."""
        depth = 1
        idx += 1
        parts: list[str] = []
        non_ws = False
        while idx < n and depth > 0:
            kind, val = toks[idx]
            if kind == "{":
                depth += 1
            elif kind == "}":
                depth -= 1
                if depth == 0:
                    idx += 1
                    break
            if kind != "WS":
                non_ws = True
            parts.append(val)
            idx += 1
        return idx, "".join(parts).strip(), not non_ws

    envs: list[str] = []
    dollar_single = 0
    dollar_double = 0
    i = 0
    while i < n:
        kind, val = toks[i]
        if kind == "$":
            dollar_single += 1
        elif kind == "$$":
            dollar_double += 1
        elif kind == "CMD":
            if val in ("begin", "end"):
                j = skip_ws(i + 1)
                if j < n and toks[j][0] == "{":
                    j, env_name, is_empty = consume_group(j)
                    if is_empty:
                        errs.append(f"\\{val}{{}} has an empty environment name")
                    elif val == "begin":
                        envs.append(env_name)
                    else:
                        if not envs:
                            errs.append(f"\\end{{{env_name}}} closes no open \\begin")
                        elif envs[-1] != env_name:
                            errs.append(f"\\end{{{env_name}}} does not match \\begin{{{envs[-1]}}}")
                            envs.pop()
                        else:
                            envs.pop()
                    i = j
                    continue
                errs.append(f"\\{val} is missing its {{environment}} name")
            elif val in TEX_COMMAND_ARITY:
                need = TEX_COMMAND_ARITY[val]
                j = skip_ws(i + 1)
                # optional [...] argument (e.g. \sqrt[3]{x})
                if j < n and toks[j][0] == "[":
                    depth = 1
                    j += 1
                    while j < n and depth > 0:
                        if toks[j][0] == "[":
                            depth += 1
                        elif toks[j][0] == "]":
                            depth -= 1
                        j += 1
                    if depth > 0:
                        errs.append(f"\\{val} has an unclosed `[` optional argument")
                for arg_k in range(need):
                    j = skip_ws(j)
                    if j >= n or toks[j][0] in ("}", "]"):
                        errs.append(f"\\{val} expects {need} argument(s); argument {arg_k + 1} is missing")
                        break
                    if toks[j][0] == "{":
                        j, _, is_empty = consume_group(j)
                        if is_empty:
                            warns.append(f"\\{val} argument {arg_k + 1} is empty (`{{}}`); mitex renders a blank slot")
                    else:
                        # single-token argument, e.g. \tfrac14, \hat\imath, \ddot\theta
                        j += 1
        i += 1

    for unclosed in envs:
        errs.append(f"\\begin{{{unclosed}}} has no matching \\end{{{unclosed}}}")
    if text_mode:
        if dollar_single % 2:
            errs.append("unclosed `$` math delimiter in Tex")
        if dollar_double % 2:
            errs.append("unclosed `$$` math delimiter in Tex")
    return errs, warns


def say_issues(script: str, anim_args: list[ast.expr]) -> tuple[list[str], list[str]]:
    """Static checks for Scene.say(script, *animations) matching ManimGX 0.1.1's span parser."""
    errs: list[str] = []
    warns: list[str] = []
    depth = 0
    bad_brackets = False
    for ch in script:
        if ch == "[":
            depth += 1
            if depth > 1:
                bad_brackets = True
        elif ch == "]":
            depth -= 1
            if depth < 0:
                bad_brackets = True
    if bad_brackets or depth != 0:
        errs.append("self.say() has nested or unbalanced `[` / `]` brackets")
        return errs, warns
    if any(isinstance(a, ast.Starred) for a in anim_args):
        return errs, warns
    spans = re.findall(r"\[([^\[\]]*)\]", script)
    if spans and len(spans) != len(anim_args):
        errs.append(f"self.say() has {len(spans)} bracketed span(s) for {len(anim_args)} animation(s)")
    elif not spans and len(script.split()) >= 4:
        for arg in anim_args:
            if isinstance(arg, ast.Call):
                aname = call_name(arg.func)
                if aname in DISCRETE_SAY_ANIMS:
                    warns.append(
                        f"self.say() without brackets stretches `{aname}` across the entire sentence; "
                        f"put `[]` at the trigger word so `{aname}` keeps its own run_time"
                    )
    return errs, warns


def _target_key(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "self":
        return f"self.{node.attr}"
    return None


def _constructed_type(node: ast.AST | None) -> str | None:
    """Walk chained method calls like `m.DecimalNumber(0).shift(m.UP)` back to `DecimalNumber`."""
    cur = node
    while isinstance(cur, ast.Call):
        name = call_name(cur.func)
        if name in ("DecimalNumber", "Integer"):
            return name
        if isinstance(cur.func, ast.Attribute):
            cur = cur.func.value
        else:
            break
    return None


def call_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def number(node: ast.AST) -> float | None:
    """A literal int/float, including a negated one (`-1` is a UnaryOp in the AST)."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        inner = number(node.operand)
        if inner is not None:
            return -inner if isinstance(node.op, ast.USub) else inner
    return None


def run_ty(path: Path, python: str) -> tuple[list[str], str | None]:
    uvx = shutil.which("uvx")
    if not uvx:
        return [], "uvx not found: type check skipped"
    r = subprocess.run(
        [uvx, "-q", TY_SPEC, "check", "--python", python, "--output-format", "concise", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300,
    )
    if r.returncode not in (0, 1):
        return [], f"ty could not run: {(r.stderr or r.stdout).strip()[-400:]}"
    lines = [ln.strip().replace(str(path), path.name) for ln in r.stdout.splitlines() if re.search(r":\d+:\d+: ", ln)]
    return lines, None


def validate(path: Path, *, python: str | None, types: bool) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    info: dict = {"file": str(path)}
    source = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(source, filename=str(path))
        compile(tree, str(path), "exec")  # also catches e.g. `return` outside a function
    except SyntaxError as exc:
        return {"ok": False, "errors": [f"L{exc.lineno}: syntax error: {exc.msg}"], "warnings": [], **info}

    # imports
    imported: list[str] = []
    alias_ok = False
    aliases: set[str] = set()  # names bound to the manimgx module
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                imported.append(a.name.split(".")[0])
                if a.name == "manimgx":
                    aliases.add(a.asname or "manimgx")
                if a.name == "manimgx" and a.asname == "m":
                    alias_ok = True
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            imported.append(node.module.split(".")[0])
            if node.module.startswith("manimgx."):
                warnings.append(f"L{node.lineno}: every name is on the package: `m.{node.names[0].name}`, not `from {node.module} import …`")
    for mod in sorted(set(imported)):
        if mod in OTHER_ENGINES:
            errors.append(f"imports `{mod}`: scenes must use `import manimgx as m` only (no other Manim engine)")
        if mod in NETWORK_OR_PROCESS:
            warnings.append(f"imports `{mod}`: a scene should not need the network or subprocesses")
    if "manimgx" not in imported:
        errors.append("does not import manimgx")
    elif not alias_ok:
        warnings.append("convention: `import manimgx as m`")

    py = manimgx_python(python)
    info["python"] = py
    local = {p.stem for p in path.parent.glob("*.py")}
    third_party = [m for m in set(imported) if m not in sys.stdlib_module_names and m not in local and m not in OTHER_ENGINES]
    if py:
        for mod in missing_modules(py, sorted(third_party)):
            errors.append(
                f"`{mod}` is not installed where manimgx runs scenes ({py}); "
                f"add it with `uv tool install --python 3.14 manimgx --with {mod}` or compute without it"
            )
    else:
        warnings.append("could not locate the manimgx interpreter: environment checks skipped")

    # scenes
    # scenes, including subclasses of local scene classes (class Lesson(MyBaseScene))
    classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    scene_names: set[str] = set()
    changed = True
    while changed:
        changed = False
        for node in classes:
            if node.name in scene_names:
                continue
            for b in node.bases:
                n = call_name(b)
                if n in SCENE_BASES or n in scene_names or (n and n.endswith("Scene")):
                    scene_names.add(node.name)
                    changed = True
                    break
    scenes = [c.name for c in classes if c.name in scene_names]
    for node in classes:
        if node.name in scene_names and not any(isinstance(x, ast.FunctionDef) and x.name == "construct" for x in node.body):
            warnings.append(f"class {node.name} has no construct() (fine only for a base class)")
    info["scenes"] = scenes
    if not scenes:
        errors.append("no Scene subclass found")

    facts = engine_facts(py) if py else None
    info["exports_checked"] = facts is not None
    exports = set(facts["exports"]) if facts else None
    ignored: dict[str, list[str]] = facts["ignored"] if facts else {}
    unknown: set[str] = set()
    for node in ast.walk(tree):
        if (exports is not None and isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
                and node.value.id in aliases and node.attr not in exports):
            hint = CE_IDIOMS.get(node.attr, "")
            if not hint and (close := difflib.get_close_matches(node.attr, sorted(exports), n=3, cutoff=0.6)):
                hint = "did you mean " + ", ".join(f"`{node.value.id}.{c}`" for c in close) + "?"
            errors.append(f"L{node.lineno}: installed ManimGX has no `{node.value.id}.{node.attr}`" + (f" ({hint})" if hint else ""))
            unknown.add(node.attr)
        if (exports is not None and isinstance(node, ast.ImportFrom) and node.module == "manimgx"):
            for a in node.names:
                if a.name != "*" and a.name not in exports:
                    errors.append(f"L{node.lineno}: installed ManimGX has no `{a.name}`")
                    unknown.add(a.name)
        if (isinstance(node, ast.Attribute) and node.attr == "animate" and isinstance(node.value, ast.Attribute)
                and node.value.attr == "camera"):
            warnings.append(f"L{node.lineno}: animate `self.camera.frame` (2D) or use move_camera (3D), not `self.camera`")

    seeded = bool(re.search(r"(np\.random\.seed|default_rng\(\s*\d|random\.seed\()", source))
    random_modules = {a.asname or a.name for n in ast.walk(tree) if isinstance(n, ast.Import)
                      for a in n.names if a.name == "random"}
    decimal_vars: set[str] = set()
    for node in ast.walk(tree):
        rhs = node.value if isinstance(node, (ast.Assign, ast.AnnAssign)) else None
        if _constructed_type(rhs) in ("DecimalNumber", "Integer"):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for tgt in targets:
                if (key := _target_key(tgt)):
                    decimal_vars.add(key)

    for node in ast.walk(tree):
        # CE idioms
        if isinstance(node, (ast.Name, ast.Attribute)):
            n = call_name(node)
            if n in CE_IDIOMS and isinstance(getattr(node, "ctx", None), ast.Load):
                warnings.append(f"L{node.lineno}: {CE_IDIOMS[n]}")
        if isinstance(node, ast.Call):
            fname = call_name(node.func)
            if isinstance(node.func, ast.Attribute) and fname in CE_METHODS:
                warnings.append(f"L{node.lineno}: {CE_METHODS[fname]}")
            # DecimalNumber / Integer animated via .animate.set_value(...) morphs glyphs instead of counting
            if (fname == "set_value" and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Attribute) and node.func.value.attr == "animate"):
                key = _target_key(node.func.value.value)
                if key and key in decimal_vars:
                    warnings.append(
                        f"L{node.lineno}: `{key}.animate.set_value(...)` morphs glyph shapes instead of counting; "
                        f"use `m.ChangeDecimalToValue({key}, target)` or a `ValueTracker` + updater"
                    )
            # MathTex / Tex / MathTypst strings
            # keywords the installed version documents as ignored
            for kw in node.keywords:
                if kw.arg and fname and kw.arg in ignored.get(fname, ()):
                    warnings.append(f"L{node.lineno}: `{fname}({kw.arg}=…)` is accepted but ignored by the installed ManimGX")
            if fname == "MathTypst" and node.args:
                a0 = node.args[0]
                if isinstance(a0, ast.Constant) and isinstance(a0.value, str):
                    stripped = a0.value.strip()
                    if len(stripped) >= 2 and stripped.startswith("$") and stripped.endswith("$"):
                        warnings.append(
                            f"L{a0.lineno}: MathTypst wraps `$...$` automatically; outer `$` exits math mode "
                            "and renders literal text (e.g. `x^2`). Remove `$` or use `Typst` for prose with inline math"
                        )
            if fname == "say" and isinstance(node.func, ast.Attribute) and node.args:
                s0 = node.args[0]
                if isinstance(s0, ast.Constant) and isinstance(s0.value, str):
                    say_errs, say_warns = say_issues(s0.value, node.args[1:])
                    for problem in say_errs:
                        errors.append(f"L{node.lineno}: {problem}")
                    for problem in say_warns:
                        warnings.append(f"L{node.lineno}: {problem}")
            if fname in ("MathTex", "Tex", "SingleStringMathTex"):
                for arg in node.args:
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                        tex_errs, tex_warns = tex_structure_issues(arg.value, text_mode=(fname == "Tex"))
                        for problem in tex_errs:
                            errors.append(f"L{arg.lineno}: {fname} part {arg.value!r}: {problem}")
                        for problem in tex_warns:
                            warnings.append(f"L{arg.lineno}: {fname} part {arg.value!r}: {problem}")
                        for part in re.findall(r"\{\{(.*?)\}\}", arg.value):
                            if "{" in part:
                                warnings.append(
                                    f"L{arg.lineno}: `{{{{{part}…}}}}` holds braces; ManimGX 0.1.1 splits such parts wrongly. "
                                    "Pass separate strings instead: MathTex(r\"\\frac{a}{b}\", \"+ c\")")
                        seg = ast.get_source_segment(source, arg) or ""
                        if "\\" in arg.value and not seg.lstrip().lower().startswith(("r", "rf", "fr")):
                            warnings.append(f"L{arg.lineno}: {fname} string with a backslash is not raw (r\"...\")")
                        for bad in LATEX_UNSUPPORTED:
                            if bad in arg.value:
                                errors.append(f"L{arg.lineno}: `{bad}` is not supported (LaTeX is converted to Typst)")
            # literal durations
            for kw in node.keywords:
                if kw.arg == "run_time" and (v := number(kw.value)) is not None and v <= 0:
                    errors.append(f"L{node.lineno}: run_time must be positive")
            if fname == "wait" and node.args and (v := number(node.args[0])) is not None and v <= 0:
                errors.append(f"L{node.lineno}: wait duration must be positive")
            # assets
            if fname in ASSET_CALLS and node.args:
                a0 = node.args[0]
                if isinstance(a0, ast.Constant) and isinstance(a0.value, str) and re.search(r"\.\w{2,5}$", a0.value):
                    p = Path(a0.value)
                    p = p if p.is_absolute() else path.parent / p
                    if not p.exists():
                        errors.append(f"L{node.lineno}: asset not found: {a0.value} (resolved {p})")
            # randomness
            if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Attribute):
                if node.func.value.attr == "random" and not seeded and node.func.attr not in ("seed", "default_rng"):
                    warnings.append(f"L{node.lineno}: unseeded np.random.{node.func.attr}: use np.random.default_rng(<seed>) for a reproducible film")
            if isinstance(node.func, ast.Attribute) and node.func.attr == "default_rng" and not node.args:
                warnings.append(f"L{node.lineno}: default_rng() without a seed")
            if (isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name)
                    and node.func.value.id in random_modules and not seeded
                    and node.func.attr not in ("seed", "Random", "SystemRandom", "getstate", "setstate")):
                warnings.append(f"L{node.lineno}: unseeded random.{node.func.attr}: call random.seed(<n>) first "
                                "(or use np.random.default_rng(<seed>)) for a reproducible film")
            # two-number points: ManimGX points are (x, y, z); (x, y) raises a NumPy broadcast error at run time
            if fname in POINT_CALLS:
                point_args = list(node.args) + [kw.value for kw in node.keywords if kw.arg in ("point", "start", "end")]
                for arg in point_args:
                    if isinstance(arg, (ast.Tuple, ast.List)) and len(arg.elts) == 2 and not any(
                            isinstance(e, ast.Starred) for e in arg.elts):
                        warnings.append(f"L{node.lineno}: `{fname}` gets a two-number point; ManimGX points are "
                                        "3D, so write (x, y, 0)")
                        break

    # dedupe while keeping order
    errors = list(dict.fromkeys(errors))
    warnings = list(dict.fromkeys(warnings))

    if types and py:
        ty_lines, why = run_ty(path, py)
        if why:
            warnings.append(why)
        for ln in ty_lines:
            mt = re.search(r"has no member `(\w+)`", ln)
            if mt and mt.group(1) in unknown:
                continue  # already reported by the offline export check
            (errors if " error[" in ln or ": error" in ln or "error[" in ln else warnings).append(f"ty: {ln}")
        info["types_checked"] = why is None
    else:
        info["types_checked"] = False
    return {"ok": not errors, "errors": errors, "warnings": warnings, **info}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-types", action="store_true", help="skip the ty type check")
    ap.add_argument("--python", help="interpreter that runs scenes (default: the manimgx CLI's)")
    args = ap.parse_args(argv)
    if not args.file.is_file():
        print(f"error: {args.file} not found", file=sys.stderr)
        return 2
    report = validate(args.file.resolve(), python=args.python, types=not args.no_types)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"{args.file}: scenes {', '.join(report.get('scenes', [])) or '—'}; types checked: {report.get('types_checked')}")
        for e in report["errors"]:
            print(f"  error: {e}")
        for w in report["warnings"]:
            print(f"  warning: {w}")
        print("  OK" if report["ok"] else f"  FAILED ({len(report['errors'])} errors)")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
