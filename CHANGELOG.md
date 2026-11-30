# Changelog

No future releases are planned; this file records what exists.

## Unreleased

- Record the draft and final render's layout findings, number manifests per run, and add
  an optional `--check-subtitles` gate for the generated SRT.
- Choose the teaching arc by the viewer's question and record consequential review findings
  with evidence. See the repository-refinement handoff for reproduction and source coverage.

- Second Math-To-Manim research pass (Antigravity and Codex in parallel, merged after review):
  - `render_pipeline.py`: `--midpoints` inspects the middle of every play; `--expect-duration`
    checks the scene clock; `--contact-times` samples chosen moments of the encoded video, and
    contact sheets now show the picture actually on screen during holds and flag blank ones;
    `--decode` is a real gate for drafts and finals; incomplete inspections (inspect exits 1
    for scene errors too) stop the run; failed stages carry `error_kind`.
  - `validate_scene.py`: TeX command arguments, `\begin`/`\end` and `$` pairs.
  - Plates: inspect needs opacity ≥ 0.9, so the advice (and two examples) moved off 0.82/0.85.
  - Requirement tracing from intent to review, surgical repair rules, pacing, 3D framing,
    domain guards and pitfalls 24–27, each checked on ManimGX 0.1.1.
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
