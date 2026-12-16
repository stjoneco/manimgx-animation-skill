# Contributing

This is a personal, AI-built project maintained on a best-effort basis. Issues and pull
requests are welcome, but review and merging are not guaranteed. Forking is always fine.

## Scope

The project is one Agent Skill for ManimGX animations: the skill text, references, templates,
examples, three scripts, the installer, the tests and CI. Changes outside that scope, new
dependencies and new infrastructure are unlikely to be accepted. Read [AGENTS.md](AGENTS.md)
first: it holds the development rules for both people and AI agents.

## Branches and pull requests

- Open pull requests against `dev`, not `main`. `main` receives `dev` at release milestones.
- Keep one focused change per pull request. Describe what changed and which ManimGX version you
  tested with, and attach a storyboard or contact sheet for visual changes.

## Testing (proportional)

- **Documentation:** check the diff and any links or references it touches.
- **Script fix:** run the tests that cover it, for example
  `uv run --no-project --python 3.14 --with-requirements requirements-dev.txt python -m pytest skills/manimgx/tests/test_validate_scene.py -q`.
- **Rendering change:** one low-cost preview, or `python3 skills/manimgx/scripts/doctor.py --render`.
- CI runs the full suite on Linux, macOS and Windows for every pull request.

## Quality expectations

- **ManimGX only:** scenes use `import manimgx as m`. No Manim CE, ManimGL, LaTeX or ffmpeg.
- **Verified claims only:** check anything added to `skills/manimgx/references/` against an
  installed ManimGX and name the version. Mark API items *T* (tested) or *D* (documented only).
- **Dependency-free scripts:** Python standard library, 3.10+.
- **Keep `SKILL.md` short** (under 500 lines) and put detail in a reference.
- **New examples** go in `skills/manimgx/examples/<topic>.py`. Each needs a docstring explaining
  the mathematics and `assert`s for the facts the picture depends on. It must pass
  `validate_scene.py` with no warnings and `manimgx inspect` with exit 0.
- **No generated media** in commits, except small README images in `docs/images/`.
- **No secrets or personal data**: no keys, tokens, home paths or e-mail addresses.
