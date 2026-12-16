"""The skill folder is well-formed: frontmatter, links, no empty files, examples follow the rules."""

import ast
import json
import re
import subprocess
from pathlib import Path

import pytest
import yaml

from conftest import EXAMPLES, SKILL
from validate_scene import manimgx_python

FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def frontmatter() -> dict:
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    m = FRONT.match(text)
    assert m, "SKILL.md must start with YAML frontmatter"
    return yaml.safe_load(m.group(1))


def test_frontmatter_fields():
    fm = frontmatter()
    assert fm["name"] == "manimgx"
    assert re.fullmatch(r"[a-z0-9-]+", fm["name"])
    # Only the fields of the Agent Skills spec, so strict validators accept the skill and every
    # runtime sees the trigger phrases (they live in `description`, not in a vendor field).
    allowed = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
    assert set(fm) <= allowed, set(fm) - allowed
    desc = fm["description"]
    assert 200 < len(desc) <= 1024, len(desc)
    assert len(fm.get("compatibility", "")) <= 500
    # Some runtimes list only the first ~60 characters (Hermes Agent clips at 60).
    assert "ManimGX" in desc[:60] and "video" in desc[:60].lower()
    for word in ("animat", "ManimCE", "Triggers include"):
        assert word.lower() in desc.lower(), word
    assert isinstance(fm.get("metadata", {}), dict)


def test_frontmatter_is_plain_block_yaml():
    # The official validator parses with strictyaml; this test parses with PyYAML, which also
    # accepts flow style, anchors, tags and duplicate keys. Keep the frontmatter to the subset both
    # read the same way: top-level `key: plain value` lines, and `metadata` as quoted strings.
    raw = FRONT.match((SKILL / "SKILL.md").read_text(encoding="utf-8")).group(1)
    keys = []
    for line in raw.splitlines():
        top = re.fullmatch(r"([a-z][a-z-]*):(?: (.*))?", line)
        if top:
            keys.append(top.group(1))
            value = top.group(2)
            if value is None:
                assert top.group(1) == "metadata", f"only metadata may be a nested block: {line!r}"
                continue
            assert value[0] not in "{[&*!|>'\"%@`#", f"use a plain scalar: {line!r}"
            assert ": " not in value and " #" not in value, f"plain scalar would be misread: {line!r}"
        else:
            assert re.fullmatch(r'  [a-z_]+: "[^"\\]*"', line), f"metadata entries are quoted strings: {line!r}"
    assert len(keys) == len(set(keys)), "duplicate frontmatter key"


def test_skill_md_is_concise():
    lines = (SKILL / "SKILL.md").read_text(encoding="utf-8").splitlines()
    assert len(lines) < 500


def test_relative_links_resolve():
    for md in [SKILL / "SKILL.md", *SKILL.glob("references/*.md")]:
        for target in re.findall(r"\]\(([^)#\s]+)\)", md.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            assert (md.parent / target).exists(), f"{md.name}: broken link {target}"


def test_every_reference_and_template_is_linked_or_listed():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8") + "".join(p.read_text(encoding="utf-8") for p in SKILL.glob("references/*.md"))
    for p in [*SKILL.glob("references/*.md"), *SKILL.glob("templates/*")]:
        assert p.name in text or p.stem in text, f"{p} is never mentioned"


def test_no_empty_files():
    for p in SKILL.rglob("*"):
        if p.is_file() and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts:
            assert p.stat().st_size > 200, f"{p} looks like a placeholder"


def test_manifest_template_is_json():
    data = json.loads((SKILL / "templates/production-manifest.json").read_text(encoding="utf-8"))
    for key in ("schema_version", "title", "engine", "source", "stages", "outputs", "known_limitations", "reproduce"):
        assert key in data


def test_examples_follow_import_rules():
    files = sorted(EXAMPLES.glob("*.py"))
    assert len(files) >= 6
    for f in files:
        tree = ast.parse(f.read_text(encoding="utf-8"))
        imports = set()
        alias_ok = False
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    imports.add(a.name.split(".")[0])
                    alias_ok |= a.name == "manimgx" and a.asname == "m"
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module.split(".")[0])
        assert alias_ok, f"{f.name}: needs `import manimgx as m`"
        assert not imports & {"manim", "manimlib"}, f.name
        assert imports <= {"manimgx", "numpy", "collections", "fractions", "math", "re", "wave"}, (f.name, imports)
        assert '"""' in f.read_text(encoding="utf-8")[:5], f"{f.name}: module docstring explains the math"


def test_scripts_have_cli_help():
    for name in ("doctor.py", "validate_scene.py", "render_pipeline.py"):
        src = (SKILL / "scripts" / name).read_text(encoding="utf-8")
        assert "argparse" in src and '__name__ == "__main__"' in src, name


@pytest.mark.render
def test_documented_manimgx_names_exist():
    """Every `m.<Name>` mentioned in SKILL.md, references and templates exists in the installed
    ManimGX. Matches every mention, not only backticked ones: code-like text such as
    `m.Fal(model, …)` must be checked too."""
    py = manimgx_python(None)
    assert py, "the manimgx tool's Python was not found"
    out = subprocess.check_output([py, "-c", "import json, manimgx as m; print(json.dumps(dir(m)))"],
                                  text=True, encoding="utf-8")
    exports = set(json.loads(out))
    placeholders = {"X", "y", "Name"}
    files = [SKILL / "SKILL.md", *sorted(SKILL.glob("references/*.md")), *sorted(SKILL.glob("templates/*"))]
    seen: set[str] = set()
    missing: list[str] = []
    for doc in files:
        for name in sorted(set(re.findall(r"\bm\.([A-Za-z_][A-Za-z0-9_]*)", doc.read_text(encoding="utf-8")))):
            seen.add(name)
            if name not in exports and name not in placeholders:
                missing.append(f"{doc.name}: m.{name}")
    assert len(seen) > 40, "the pattern stopped matching the documentation"
    assert not missing, f"documented names missing from the installed manimgx: {missing}"
