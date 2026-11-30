# Changelog

No future releases are planned; this file records what exists.

## Unreleased

- Five-repository comparative refinement pass (`adithya-s-k/manim_skill`, `marcelo-earth/generative-manim`, `Wing900/ManimCat`, `Yusuke710/manim-skill`, `NousResearch/hermes-agent`):
  - `validate_scene.py`: warn on `MathTypst("$…$")` (silently renders literal text on 0.1.1), check `self.say()` bracket/animation counts and bracketless stretched reveals, warn on `DecimalNumber`/`Integer` `.animate.set_value(...)` (morphs glyphs instead of counting), and extend offline CE/GL idiom checks (`set_width`, `set_height`, `fix_in_frame`, `set_backstroke`, `reorient`).
  - `render_pipeline.py`: accept `M:SS` / `H:MM:SS` timestamps in `--times` and `--contact-times`, add `--timeout` subprocess guard, and classify OOM, disk-full, segfault and signal kills as `environment`.
  - Docs & tests: verified ManimGX 0.1.1 pitfalls 28–33 (`MathTypst.select`, `Sound.of`/`duck`, `ChangeDecimalToValue`, `Text` whitespace indexing, 2D foreground vs camera lock, light-theme default white text, VFR FFmpeg `fps=` prefix); dim-and-reveal equations, `self.say()` `[]` pacing, named narrative arcs & layout templates, opacity/density tiers, annotation lifecycle, paper/architecture explainer heuristics, timestamp-first revision repair, out-of-repo codebase isolation, and automated doc-export drift test (`test_documented_manimgx_exports_exist`).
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
