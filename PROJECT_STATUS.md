# Project status

Keep this current; it is a handoff, not a history log. Release history is in `CHANGELOG.md`.

## Purpose

An Agent Skill for Claude Code, Antigravity and Codex. It turns a request such as "animate why
the derivative of sin x is cos x" into a planned, mathematically checked, inspected and rendered
ManimGX MP4, delivered with its source.

## Current stable release

- **v1.2.0** (tag `v1.2.0` on `main`). Tested with ManimGX 0.1.1.
- Branches: `main` holds stable work and is protected; `dev` holds development work.

## Implemented

- `skills/manimgx/SKILL.md`: the workflow and its modes (Quick, Standard, Cinematic, Revision,
  Conversion), with progressive disclosure into `references/`.
- `scripts/validate_scene.py`: static checks on a scene, such as API names, ManimGL idioms,
  unseeded randomness and `MathTypst`.
- `scripts/render_pipeline.py`: draft, inspection and final stages, with a JSON manifest and
  layout and subtitle checks.
- `scripts/doctor.py`: environment check; `--render` makes 2D and 3D smoke videos.
- `install.py`: personal or project install for each host, plus `--dest`, `--link`, `--check`
  and `--force`.
- 7 tested examples, 6 templates, and a pytest suite. CI runs it on Linux, macOS and Windows.

## Known limitations

- CI tests the scripts and renders, not agent behaviour. The film's quality depends on the
  host agent following the workflow.
- Small blind trials support the caption-swap and finite-construction rules added in v1.2.0
  (3 runs per version per prompt), so the evidence is limited.
- The skill was developed mostly in Claude Code; it has had less use in Antigravity and Codex.
- Built for ManimGX 0.1.x, which needs a working GPU adapter. Narrated voices need a fal.ai key
  (optional, and a paid service).
- Not reviewed by experienced ManimGX developers.

## Architectural decisions

- ManimGX only (`import manimgx as m`): no Manim CE, ManimGL, LaTeX or ffmpeg.
- Scripts use only the Python standard library. Optional tools run in throwaway `uv` environments.
- One self-contained skill folder (`skills/manimgx/`). Development files stay at the root.
- Research and audit material is kept out of `main`. The repository-refinement audit is in the
  history at commit `4ec4172`. Earlier prototypes are kept as the tags `archive/test-codex` and
  `archive/test-antigravity`.
- Merges use merge commits, so cited commit IDs stay in the history.

## Approved priorities

None assigned at present. Wait for the owner's assignment.

## Outstanding work

None assigned.

## Where to look

- Development rules: `AGENTS.md`. Contributor guide: `CONTRIBUTING.md`.
- Users: `README.md` (install, usage, limitations). Releases: `CHANGELOG.md`. Security: `SECURITY.md`.
- Skill entry point: `skills/manimgx/SKILL.md`. ManimGX API notes: `skills/manimgx/references/manimgx-api.md`.
- CI: `.github/workflows/ci.yml`.
