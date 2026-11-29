# Changelog

No future releases are planned; this file records what exists.

## Unreleased

- Sample encoded contact sheets at the requested presentation times, including held pictures,
  and record the sampled timestamps in the manifest.
- Check explicit scene duration and requested decode, and stop on incomplete native inspections.
- Trace hard brief requirements to review evidence and compare targeted repairs at matched checkpoints.
- Documented Codex installation, invocation, output review, updates and uninstallation.
- Shortened the Codex picker label, quoted script paths in `SKILL.md`, and documented
  workarounds for restricted GPU, network and filesystem access in agent sandboxes.
- Antigravity support: added `--agent {claude,codex,antigravity}` presets to `install.py`
  (Antigravity: global `~/.gemini/config/skills`, workspace `./.agents/skills`; Codex:
  `~/.agents/skills` and `./.agents/skills`) with unit tests in `test_installer.py`.
- `SKILL.md` now tells agents other than Claude Code how to resolve `${CLAUDE_SKILL_DIR}`, and
  the `compatibility` field names Claude Code, Antigravity and Codex.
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
