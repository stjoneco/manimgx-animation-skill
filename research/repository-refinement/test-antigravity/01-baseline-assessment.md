# Baseline Assessment (`78460de`)

**Branch:** `test-antigravity`
**Shared baseline commit:** `78460de297a3fc2ca1713cc5dc0fe62752de7d78` (`feat(skill): merge the second Math-To-Manim research pass`)
**Verified runtime engine:** `manimgx 0.1.1` (Python `3.14.8`, `numpy 2.5.5`, Linux x86_64 Vulkan GPU)

---

## 1. Baseline Architecture & Strengths

At `78460de`, `skills/manimgx/` is already a mature, cross-agent ManimGX skill following the open Agent Skills progressive-disclosure layout (Claude Code, Antigravity, Codex):

- **Lean routing hub (`SKILL.md`):** 195 lines (14,420 bytes) — well under the 500-line guidance, with `description` + `when_to_use` within cross-agent listing caps, `${CLAUDE_SKILL_DIR}` resolution instructions, 5 production modes (`Quick`, `Standard`, `Cinematic`, `Revision`, `Conversion`), stages `A–J`, CLI quick commands, and 12 concise engine facts.
- **Topical references (`references/`, 17 files, 1,354 lines / 89,372 bytes):** On-demand topic guides covering pipeline, math reasoning, storytelling, art direction, choreography, typesetting, geometry/graphs, 3D, simulations, narration, rendering, QA, troubleshooting, verified ManimGX 0.1.1 API (`manimgx-api.md`, 27 verified pitfalls), CE→GX compatibility, research synthesis, and provenance.
- **Templates (`templates/`, 6 files, 232 lines / 8,520 bytes):** `concept-analysis.md`, `mathematical-verification.md`, `storyboard.md`, `scene-plan.md`, `visual-style.md`, `production-manifest.json`.
- **Stdlib-only scripts (`scripts/`, 3 files, 1,447 lines / 69,730 bytes):**
  - `doctor.py` (177 lines): checks CLI, scene interpreter, package/CLI version match, GPU adapter, and 2D+3D smoke renders.
  - `validate_scene.py` (589 lines): AST/compile check, offline check of `m.<Name>` against installed exports (531 names), docstring-scraped ignored keywords, TeX brace/command-arity/`\begin`-`\end`/`$` checks, forbidden-engine guard, CE idioms, literal durations, asset existence, unseeded randomness, and `ty@0.0.112` type checking.
  - `render_pipeline.py` (681 lines): `validate → inspect` (with `inspect_result()` distinguishing scene errors from layout findings), `--midpoints`, `--times`, `--sequence`, `--expect-duration`, draft/final render, dependency-free MP4 probe + request-matching `expectation_problems`, `--decode` gate, VFR-aware `--contact-sheet` / `--contact-times` with flat-frame detection, `classify_failure()`, non-overwriting outputs, and SHA-256 `manifest.json`.
- **Examples & tests (`examples/` 7 scenes; `tests/` 5 modules):** All 7 examples validate with 0 errors and 0 warnings (`ty` enabled) and inspect with 0 layout problems. Baseline pytest suite: **69 passed in 81.81 s**; `doctor.py --render` passes 13/13 checks (2D + 3D smoke renders).

## 2. Baseline Context-Budget Snapshot (`78460de`)

| Component | Files | Lines | Bytes |
|---|---:|---:|---:|
| `skills/manimgx/SKILL.md` | 1 | 195 | 14,420 |
| `skills/manimgx/references/*.md` | 17 | 1,354 | 89,372 |
| `skills/manimgx/templates/*` | 6 | 232 | 8,520 |
| `skills/manimgx/scripts/*.py` | 3 | 1,447 | 69,730 |
| **Total (skill core + scripts)** | **27** | **3,230** | **183,592** |

## 3. Baseline Weaknesses, Blind Spots & Opportunities Identified

Auditing `78460de` against the installed `manimgx 0.1.1` source (`cli/diagnostics.py`, `scene.py`, `audio/sound.py`, `mobjects/text.py`) and five external repositories surfaced concrete gaps:

1. **Undocumented native Typst & audio capabilities on 0.1.1:**
   - `MathTypst("{{ expr : tag }}").select("tag")` and `Typst("#box[…] <tag>").select("tag")` were absent from `manimgx-api.md` and `mathematical-typesetting.md`, even though they cleanly solve baseline pitfall 17 (`MathTex` `{{…}}` breaking on nested braces).
   - `m.Sound.of(fn, duration)` (procedural numpy audio) and `.duck(dB)` (automatic music ducking during speech) were undocumented.
2. **Silent visual and pacing traps undetected by `validate_scene.py`, `ty`, and `manimgx inspect`:**
   - `MathTypst("$x^2$")` exits math mode and silently renders literal `x^2` with a caret; multi-letter identifiers (`PF`) raise `TypstError: unknown variable` unless quoted (`"PF"`).
   - `DecimalNumber.animate.set_value(target)` morphs glyph outlines into overlapping shapes instead of counting smoothly (verified visually on 0.1.1); both `ty` and `inspect` pass it silently.
   - `self.say()` computes `anim.run_time = max(anim.run_time, span_duration)` (`scene.py`), so bracketless `FadeIn`/`FadeOut` animations stretch across an entire 4–6 s spoken sentence; baseline docs never explained using empty `[]` triggers for crisp reveals, nor did `validate_scene.py` catch `self.say()` bracket/animation count mismatches statically.
   - Light-background text trap: `Text`, `MathTex`, and `MathTypst` default to `#FFFFFF` even when `config.background_color` is light.
   - `Text("Hello World")` strips spaces from submobjects (`len == 10`), and `add_foreground_mobjects()` only controls draw order (not 2D camera locking).
3. **Offline dialect & conversion gaps:**
   - `validate_scene.py --no-types` missed `set_width`/`set_height` (which do not exist on `Mobject` in 0.1.1) and common ManimGL idioms (`fix_in_frame`, `set_backstroke`, `reorient`), and `compatibility.md` only addressed ManimCE.
4. **Pipeline operational hardening gaps (`render_pipeline.py`):**
   - `run()` had no subprocess timeout — an infinite updater or runaway `always_redraw` could hang indefinitely.
   - `classify_failure()` misclassified host/resource failures (`ENOSPC`, `MemoryError`/OOM, `SIGKILL`/`SIGSEGV` negative return codes) as `"scene"`, risking wasted agent code-edit loops.
   - `--times` and `--contact-times` rejected `M:SS` clock timestamps (e.g., `1:15`) that human reviewers naturally report from video players.
5. **Pedagogical, layout, and maintenance gaps:**
   - Missing concise guidance for: dim-and-reveal walkthroughs of dense equations, named narrative arcs and layout templates (with 9:16 adaptation), opacity/density tiers, annotation lifecycles (Appear → Hold → Disappear), paper/architecture explainer heuristics, composite-subject geometric decomposition, out-of-repo codebase isolation, timestamp-first revision repair, live 1-line API introspection before patching, and VFR FFmpeg `fps=` prefixing for external post-processing.
   - No automated test guarding against documentation drift for `m.<Name>` exports referenced in `SKILL.md` and `references/*.md`.
