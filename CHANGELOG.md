# Changelog

Maintained on a best-effort basis. Releases follow semantic versioning and are published at
milestones the owner approves. There is no fixed schedule and no guaranteed support.

## 1.2.0 — 2026-12-16

- `SKILL.md`: two rules from blind trials against 1.1.0 (12 runs, 3 per version and prompt;
  small sample) (#3):
  - Never `Transform` text into other text. Swap captions with `FadeOut(old)` then
    `FadeIn(new)`, and use `FadeTransform` between dissimilar shapes.
  - A finite construction (n rings, strips, steps) standing for a limit must say so on screen.
- Tests: `test_frontmatter_is_plain_block_yaml` checks that the SKILL.md frontmatter is plain
  block YAML (#3).
- `source-provenance.md` records the commit the ManimGX `v0.1.1` tag points to (#3).
- `research-synthesis.md` §5 is harness-neutral; it previously assumed Claude Code (#2).
- Development governance: `AGENTS.md` (canonical rules), `CLAUDE.md` and `GEMINI.md` (imports),
  `PROJECT_STATUS.md`, and a rewritten `CONTRIBUTING.md`. Branches are `main` (stable,
  protected) and `dev` (development).
- README and `SECURITY.md` describe the best-effort maintenance policy.
- Unchanged: the tested ManimGX version (0.1.1) and the manifest schema version.

## 1.1.0 — 2026-11-30

- Five-repository refinement (Codex and Antigravity passes, integrated after an independent
  audit; pull request #1; the audit is kept in the history at commit `4ec4172`, under
  `research/repository-refinement/audit/`, and is no longer on the default branch):
  - `render_pipeline.py`: stages with layout problems are `[warn]`, with `problems_total` in the
    manifest; draft and final record the render's own layout findings; each run writes its own
    manifest and keeps only the project's title, planning and scenes; `--check-subtitles`;
    `--times`/`--contact-times` accept `M:SS`; failures are `scene`, `environment`, `resource`
    or `timeout`; `--timeout` is opt-in.
  - `validate_scene.py`: `MathTypst("$…$")`, `self.say` brackets, `DecimalNumber` animation,
    two-number points, unseeded `random`, ManimGL idioms; close-name suggestions for missing
    exports.
  - Guidance: invariants during motion, the viewer's question picks the film's shape (no fixed
    reveal position), defect-and-consequence review, a user-named method is binding, algorithms
    and systems, no-vision fallback, pitfalls 28–35.
  - SKILL.md frontmatter uses only Agent Skills fields (`when_to_use` folded into
    `description`; `argument-hint` removed). `m.Fal` corrected to `m.voices.Fal`.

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
