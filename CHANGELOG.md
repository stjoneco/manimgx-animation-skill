# Changelog

No future releases are planned; this file records what exists.

## Unreleased

- Antigravity support: added `--agent {claude,codex,antigravity}` presets to `install.py`
  (global `~/.gemini/config/skills/manimgx` and workspace `./.agents/skills/manimgx` for
  Antigravity) with unit tests in `test_installer.py`.
- Replaced `${CLAUDE_SKILL_DIR}` in runnable commands across `SKILL.md` and `references/`
  with an agent-neutral `<skill-dir>` convention (retaining `${CLAUDE_SKILL_DIR}` in the
  path note for Claude Code) and updated `compatibility` frontmatter.
- Documented Antigravity installation, verification, invocation, output layout, and review
  artifacts in `README.md`.

## 1.0.0 — 2026-11-28

First public version (a single consolidated commit).

- `skills/manimgx`: workflow with five production modes (Quick, Standard, Cinematic, Revision,
  Conversion) and stages A–J; 17 references; 6 templates; Codex picker metadata.
- Scripts (standard library only): `doctor.py` (environment proof with 2D/3D renders, finds
  ManimGX outside PATH), `validate_scene.py` (offline export check, TeX brace checks, keywords
  the installed ManimGX ignores, ty type checking, CE idioms, assets, environment),
  `render_pipeline.py` (validate → inspect → draft → final → probe that the output matches the
  request → decode → contact sheet → manifest; never overwrites; refuses odd sizes).
- Seven tested examples, including a full Standard-mode film made from a one-line prompt.
- Ideas consolidated from two alternative prototypes (Antigravity, Codex) — see
  `references/source-provenance.md`.
- Cross-platform installer; CI on Linux, macOS and Windows. Verified against ManimGX 0.1.1.
