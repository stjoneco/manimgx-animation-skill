# Findings and Decisions (`AG-001` – `AG-028`)

Every significant discovery across the five external repositories and baseline audit is recorded below with a stable branch-qualified ID, source provenance, empirical ManimGX `0.1.1` verification status, and explicit disposition (`Adopt`, `Adapt`, `Synthesize`, `Replace`, `Simplify`, `Already covered`, `Reject`, `Investigate further`).

---

## Disposition Summary

| Disposition | Count | Finding IDs |
|---|---:|---|
| **Adapt** | 8 | `AG-001`, `AG-004`, `AG-005`, `AG-006`, `AG-007`, `AG-008`, `AG-012`, `AG-014` |
| **Synthesize** | 6 | `AG-002`, `AG-003`, `AG-009`, `AG-010`, `AG-011`, `AG-013` |
| **Adopt** | 2 | `AG-015`, `AG-016` |
| **Already covered** | 4 | `AG-017`, `AG-018`, `AG-019`, `AG-020` |
| **Reject** | 6 | `AG-021`, `AG-022`, `AG-023`, `AG-024`, `AG-025`, `AG-026` |
| **Investigate further** | 2 | `AG-027`, `AG-028` |

---

## Detailed Decision Log

### Implemented Improvements (`AG-001` – `AG-016`)

#### `AG-001` — `MathTypst` outer `$…$` trap, native `.select("tag")` part targeting, and multi-letter identifier quoting
- **Source:** `Wing900/ManimCat` (`src/prompts/templates/en-US/shared/{specification,api-index}.md`) + installed `manimgx/mobjects/text.py`
- **Disposition:** **Adapt**
- **Verification on ManimGX `0.1.1`:** Experimentally verified via Python + `manimgx inspect` (`probe_visual.png`). `MathTypst("$x^2$")` exits math mode and silently renders literal plain text `x^2` (passing both `ty` and `inspect`). `MathTypst("PF")` raises `TypstError: unknown variable: PF`, whereas `MathTypst('"PF"')` succeeds. `MathTypst("{{ frac(a, b) : f }} + c").select("f")` returns a `Group` of the tagged glyphs even with nested expressions (solving baseline pitfall 17).
- **Action:** Added static warning in `validate_scene.py` for outer `$…$` in `MathTypst(...)`; documented `.select()` and pitfall 28 in `SKILL.md`, `manimgx-api.md`, `mathematical-typesetting.md`, `troubleshooting.md`.

#### `AG-002` — `self.say()` bracket contract + native `[]` reveal trigger vs `[span]` continuous motion
- **Source:** `Wing900/ManimCat` (`narration_runtime.py` `reveal_until` vs `play_until` guardrail) synthesized with installed `manimgx/scene.py` (`Scene.say`)
- **Disposition:** **Synthesize**
- **Verification on ManimGX `0.1.1`:** Source-verified (`scene.py`: `anim.run_time = max(anim.run_time, end - start)` and `if found and len(found) != len(animations): raise ValueError(...)`) and experimentally verified: `self.say("[]One two three four five six.", FadeIn(c, run_time=0.5))` kept `run_time = 0.5 s`, whereas omitting `[]` stretched `FadeIn` to `3.2 s`.
- **Action:** Added static error (mismatched/nested brackets) and stretched-discrete-reveal warning (`FadeIn`/`FadeOut`/`Indicate`/etc. on bracketless ≥4-word lines) in `validate_scene.py`; documented pitfall 30 and pacing rules in `SKILL.md`, `manimgx-api.md`, `narration-and-audio.md`, `troubleshooting.md`.

#### `AG-003` — `DecimalNumber` / `Integer` `.animate.set_value(...)` glyph-morphing bug
- **Source:** Discovered as a bug in `NousResearch/hermes-agent` (`graphs-and-data.md:65`, `production-quality.md:160`), then tested on ManimGX `0.1.1`
- **Disposition:** **Synthesize**
- **Verification on ManimGX `0.1.1`:** Visually verified in `probe_visual.png`: `d1.animate.set_value(10)` morphed `"0.00"` into overlapping glyph blobs at `t=1.0s` (passing both `ty` and `inspect` silently!), while `m.ChangeDecimalToValue(d2, 10)` counted cleanly `0.00 → 0.70 → 5.00 → 10.00`.
- **Action:** Added AST tracking of `DecimalNumber`/`Integer` assignments (including chained calls like `.shift(...)`) in `validate_scene.py` to warn on `.animate.set_value(...)` (zero false positives on `ValueTracker`); documented `ChangeDecimalToValue` and pitfall 29 in `SKILL.md`, `manimgx-api.md`, `mathematical-typesetting.md`, `troubleshooting.md`.

#### `AG-004` — Offline CE/GL dialect & size-method guard (`set_width`, `set_height`, `fix_in_frame`, `set_backstroke`, `reorient`)
- **Source:** `adithya-s-k/manim_skill` (cross-dialect confusion tables) + `Wing900/ManimCat` (`api-index.md` size rules) + `NousResearch/hermes-agent`
- **Disposition:** **Adapt**
- **Verification on ManimGX `0.1.1`:** Verified `hasattr(m.Mobject, "set_width") == False`, `set_height == False`, while `c.width = 4.0` and `scale_to_fit_width` work; ManimGL methods `fix_in_frame`, `set_backstroke`, `reorient` do not exist.
- **Action:** Added all 5 methods to `CE_METHODS` in `validate_scene.py` (catching them even under `--no-types`), expanded `compatibility.md` with ManimGL mappings, and documented `.width = …` / `.scale_to_fit_width` in `manimgx-api.md`.

#### `AG-005` — Non-repairable host/resource failure classification (`OOM`, `ENOSPC`, `SIGSEGV`/`SIGKILL`)
- **Source:** `Wing900/ManimCat` (`render-failure-policy.ts`) + `marcelo-earth/generative-manim` (`manim_verifier.py`)
- **Disposition:** **Adapt**
- **Verification:** Verified via baseline vs. revised comparison (`05-validation-and-evidence.md`): baseline `classify_failure()` misclassified `ENOSPC`, `MemoryError`, and `returncode=-9` as `"scene"`.
- **Action:** Extended `_ENVIRONMENT_MARKERS` and negative-returncode signal check in `render_pipeline.py:classify_failure()`; documented in `rendering-and-export.md`.

#### `AG-006` — Per-stage subprocess timeout guard (`--timeout`)
- **Source:** `marcelo-earth/generative-manim` (`training/rendering/sandbox.py`, `manim_verifier.py`)
- **Disposition:** **Adapt**
- **Verification:** Unit-tested with `time.sleep(2)` under `timeout=0.05` returning exit `124`, `timed_out=True`, and actionable stderr.
- **Action:** Added `--timeout SECONDS` (default `600`, `0` disables) to `render_pipeline.py` without breaking 2-argument monkeypatches in existing tests.

#### `AG-007` — `[M:SS]` timestamp-first user feedback protocol & CLI clock-timestamp support
- **Source:** `Yusuke710/manim-skill` (`SKILL.md:126-142`, `video_viewer.py` timestamp capture)
- **Disposition:** **Adapt**
- **Verification:** Verified baseline `render_pipeline.py --times 0:01` failed with `'0:01' is not a time`, whereas revised `parse_seconds()` / `parse_inspect_times()` normalizes `M:SS` and `H:MM:SS.s` cleanly for both `--times` and `--contact-times`.
- **Action:** Added `parse_seconds()` / `parse_inspect_times()` to `render_pipeline.py`; added timestamp-first Revision rule to `SKILL.md` and `quality-assurance.md`.

#### `AG-008` — Automated documentation-export drift regression test
- **Source:** `adithya-s-k/manim_skill` (`tests/manimce/test_all_skills.py` doc-block testing)
- **Disposition:** **Adapt** (simplified to avoid brittle heuristic snippet wrapping)
- **Verification:** Runs under `@pytest.mark.render` against installed `manimgx 0.1.1`; confirmed every backticked `` `m.<Name>` `` in `SKILL.md` and all 17 `references/*.md` resolves to a real ManimGX export.
- **Action:** Added `test_documented_manimgx_exports_exist` to `skills/manimgx/tests/test_skill_structure.py`.

#### `AG-009` — Dim-and-reveal equation walkthrough, opacity/density tiers, layout templates & annotation lifecycle
- **Source:** `NousResearch/hermes-agent` (`visual-design.md`, `equations.md`, `animation-design-thinking.md`, `scene-planning.md`) + `Wing900/ManimCat` (`visual-style.md`)
- **Disposition:** **Synthesize**
- **Action:** Concisely folded into `mathematical-typesetting.md` (dim-and-reveal), `art-direction.md` (opacity/stroke tiers, ≤5–6 active elements, ≥15% negative space, 6 named layout templates with explicit 9:16 `TOP_BOTTOM` adaptation), and `scene-choreography.md` (annotation Appear → Hold → Disappear lifecycle, layout/rhythm variation, avoid blank `FadeOut(all)` endings).

#### `AG-010` — Dual-channel narration, `Sound.of`/`Sound.duck`, single-line cache busting & local keyless TTS option
- **Source:** `Wing900/ManimCat` (`narration/system.md`), `Yusuke710/manim-skill` (`tts-generate.py` Kokoro-82M + `--bust`), `NousResearch/hermes-agent` (*See then hear*), and installed `manimgx/audio/sound.py`
- **Disposition:** **Synthesize**
- **Verification on ManimGX `0.1.1`:** Verified `m.Sound.of(...)` and `.duck(12)` execute cleanly (`duration=0.5`, `(24000, 1)`), and `audio/sound.py:cached()` stores `<slug>-<digest>.{wav,json}` per line.
- **Action:** Updated `narration-and-audio.md` and `manimgx-api.md` without adding any external dependency.

#### `AG-011` — Named narrative arcs, geometric decomposition, paper/architecture heuristics & opt-in creative divergence
- **Source:** `adithya-s-k/manim_skill` (`manim-composer/references/narrative-patterns.md`), `marcelo-earth/generative-manim` (`chat_generation.py` composite decomposition + no-hallucinated-assets), `NousResearch/hermes-agent` (`paper-explainer.md`, `animation-design-thinking.md`, `SKILL.md` creative appendix)
- **Disposition:** **Synthesize**
- **Action:** Added concise, structured guidance to `visual-storytelling.md` (+26 lines total) and shared-components build order in `animation-pipeline.md`.

#### `AG-012` — VFR + FFmpeg external post-processing `fps=` prefix gotcha
- **Source:** `Wing900/ManimCat` (`src/rendering/manim/hardsub.ts:41-62`)
- **Disposition:** **Adapt**
- **Verification:** Consistent with ManimGX 0.1.1's verified VFR MP4 output (held frames stored once with long durations; documented in baseline `rendering-and-export.md` and pitfall 21). Note: FFmpeg burn-in itself was not re-tested here (documented as an external-post-processing caveat, not a required runtime path).
- **Action:** Added one concise sentence to `rendering-and-export.md` warning users who later pipe ManimGX VFR MP4s into FFmpeg filters to prepend `fps=<nominal_fps>`.

#### `AG-013` — Live 1-line API introspection before patching + anti-doom-loop guard
- **Source:** `Wing900/ManimCat` (`api-hints.ts`, `doom-loop.ts`)
- **Disposition:** **Synthesize**
- **Action:** Added crisp operational rules to `quality-assurance.md`: on `AttributeError`/`TypeError`, run `inspect.signature` in the scene interpreter instead of guessing; never repeat identical failing edits across 2–3 attempts.

#### `AG-014` — Out-of-repo output isolation when animating an existing user codebase
- **Source:** `Yusuke710/manim-skill` (`SKILL.md:13-36`)
- **Disposition:** **Adapt** (softened: applies when visualizing an existing software repo, without forbidding workspace writes in dedicated animation folders)
- **Action:** Added two-sentence guidance in `animation-pipeline.md`.

#### `AG-015` — Verified ManimGX `0.1.1` pitfalls: `Text` whitespace stripping, 2D `add_foreground_mobjects` vs camera lock, light-theme default white ink
- **Source:** `adithya-s-k/manim_skill` (Text whitespace bug), `Wing900/ManimCat` (`api-index.md`, `visual-style.md`)
- **Disposition:** **Adopt** (empirically verified on ManimGX `0.1.1` before inclusion)
- **Verification on ManimGX `0.1.1`:** Confirmed `len(m.Text("Hello World")) == 10`; `hasattr(m.Scene, "add_fixed_in_frame_mobjects") == False`; `m.Text("Hello").color == "#FFFFFF"` even when `m.config.background_color = "#FAFAF7"`.
- **Action:** Added pitfalls 31, 32, 33 to `manimgx-api.md` and cross-referenced in `SKILL.md`, `art-direction.md`, `scene-choreography.md`, `mathematical-typesetting.md`.

#### `AG-016` — Clean license-aware provenance & third-party attribution update
- **Source:** License audit across all 5 repositories (specifically catching AGPL-3.0-or-later in ManimCat and CC BY-NC-SA 4.0 in `adithya-s-k/manim_skill`)
- **Disposition:** **Adopt**
- **Action:** Updated `research-synthesis.md` §7, `source-provenance.md`, `THIRD_PARTY_NOTICES.md`, and `CHANGELOG.md` with exact SHAs, license boundaries, and explicit confirmation that zero upstream code/prose was copied.

---

### Already Covered in Baseline `78460de` (`AG-017` – `AG-020`)

- **`AG-017` — Pre-computed FPS-independent physics trajectories & `ValueTracker` single source of truth** (`adithya-s-k/manim_skill`, `generative-manim` comparison, `ManimCat`): Already implemented in `simulations-and-updaters.md` and `examples/physical_simulation.py` (RK4 pre-integration + `ValueTracker` + `rate_func=linear` + energy/period asserts).
- **`AG-018` — Multi-moment visual QA & contact sheets from rendered video** (`generative-manim` `get_preview` strided frames): Already surpassed by ManimGX-native `manimgx inspect` + `render_pipeline.py --midpoints --sequence --contact-sheet --contact-times` with flat-frame detection.
- **`AG-019` — Missing-asset & forbidden-engine static screening** (`generative-manim` no-hallucinated-assets rule, `adithya-s-k` negative triggers): Already enforced in `validate_scene.py` (`ASSET_CALLS`, `OTHER_ENGINES`) and `SKILL.md` ground rules.
- **`AG-020` — Progressive-disclosure hub-and-spoke skill structure** (`hermes-agent`, `adithya-s-k`): Already established in `SKILL.md` (195→204 lines) + 17 on-demand `references/*.md`.

---

### Rejected Ideas (`AG-021` – `AG-026`)

- **`AG-021` — External TTS / WAV-concat / word-boundary alignment / subtitle-linter / FFmpeg-mux pipeline** (`Yusuke710/manim-skill`, `Wing900/ManimCat`): Heavy ManimCE/server plumbing made obsolete by ManimGX's native `self.say()`, built-in `voice/` caching, `.srt` export, and bundled-FFmpeg muxing.
- **`AG-022` — Local HTTP video-review web server (`video_viewer.py` + 48 KB `ui.html`)** (`Yusuke710/manim-skill`): Adds ~56 KB of UI/server maintenance surface, assumes local browser access (breaks headless/remote agents), and suffers from stale-metadata reload bugs. Adopting the *timestamp-first `[M:SS]` protocol* captures ~80% of the workflow value with zero server bloat.
- **`AG-023` — Web-app / API / Redis / bubblewrap / local ONNX-MiniLM API-RAG scaffolding** (`marcelo-earth/generative-manim`, `Wing900/ManimCat`): Designed for stateless hosted web apps; an agent with local shell access gets exact, zero-drift ground truth directly from `validate_scene.py` (`ty` + installed exports) and `inspect.signature`.
- **`AG-024` — Hermes harness coupling (54-char `description`, `metadata.hermes`, `` `write_file` `` tool names, omitted delivery/QA rules)** (`NousResearch/hermes-agent`): Breaks cross-agent discoverability and portability in Antigravity, Claude Code, and Codex.
- **`AG-025` — ManimCE-only workarounds (monospace `"Menlo"` for all text, `VGroup`/`Text` split, `from manim import *`, `manim -s` final-frame-only review, `manim.cfg`)** (`hermes-agent`, `adithya-s-k`, `Yusuke710`, `generative-manim`): Contradicts ManimGX's Typst typography, unified `VGroup is Group`, GPU-fast multi-moment inspection, and `import manimgx as m` standard.
- **`AG-026` — Warning against simultaneous `.animate` calls on one mobject** (`adithya-s-k/manim_skill`): Empirically refuted on ManimGX `0.1.1` (verified `d.animate.shift(2*RIGHT), d.animate.shift(2*UP)` composes additively to `[2, 2, 0]`).

---

### Deferred / Investigate Further (`AG-027` – `AG-028`)

- **`AG-027` — Automated 2D shape-to-shape overlap diagnostics (non-text collisions):** Reading `manimgx/cli/diagnostics.py` confirmed native `inspect` checks text-text overlap, text-shape crossing/covering, small text, and frame clipping, but does **not** flag non-text shape-to-shape collisions (e.g., two diagram nodes colliding). Building a custom scene-execution geometry checker risks maintenance coupling to ManimGX internals; revisit if ManimGX adds a public layout-hook API or if empirical failure rates justify it.
- **`AG-028` — Multi-scene assembly / chapter stitching helper for long (>120 s) multi-act films:** Both `Yusuke710` and `hermes-agent` split long films into per-chapter `Scene` classes stitched externally via FFmpeg, whereas ManimGX keeps one `Scene` (with `next_section` for slides) and avoids external FFmpeg as a mandatory dependency. Revisit only if long single-scene ManimGX renders hit memory or incremental-rebuild bottlenecks on future versions.
