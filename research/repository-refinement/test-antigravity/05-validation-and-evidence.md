# Validation and Evidence

**Branch:** `test-antigravity`
**Shared baseline:** `78460de297a3fc2ca1713cc5dc0fe62752de7d78`
**Implementation commits evaluated:** `4af4c79` (scripts + tests), `0114955` (skill docs, references, provenance, changelog)
**Test environment:** Linux x86_64, `manimgx 0.1.1`, Python `3.14.8`, `numpy 2.5.5`, AMD Radeon Graphics (RADV Vulkan)

Validation is strictly separated into **three distinct tiers** so an auditor can tell what was proven deterministically, what was compared baseline-vs-revised, and what was observed in a live agent-following-skill session.

---

## Tier 1 — Deterministic Automated Verification & CI Suite

| Check | Command | Baseline (`78460de`) | Revised (`0114955`) | Result |
|---|---|---:|---:|---|
| Environment & 2D/3D smoke renders | `python3 skills/manimgx/scripts/doctor.py --render` | 13/13 `[ok ]` (`Smoke2D.mp4`, `Smoke3D.mp4`) | 13/13 `[ok ]` | **Pass** |
| Full pytest suite (structure, doc-export drift, validator, pipeline, installer, inspection gate, all 7 bundled examples) | `uv run --no-project --python 3.14 --with-requirements requirements-dev.txt python -m pytest skills/manimgx/tests -q` | 69 passed (81.81 s) | **75 passed (94.91 s)** | **Pass (+6 new tests, 0 warnings on all 7 examples)** |

Key new deterministic tests added in `4af4c79`:
- `test_validate_scene.py::test_mathtypst_say_decimal_and_dialect_checks` — verifies `MathTypst("$x^2$")`, `DecimalNumber.animate.set_value` (with zero false positives on `ValueTracker.animate.set_value`), `self.say()` bracket mismatch / nested brackets / bracketless stretched `FadeIn` (with zero false positives on `self.say("[]...")`), and offline ManimGL/size idioms (`set_width`, `fix_in_frame`, `set_backstroke`, `reorient`).
- `test_render_pipeline.py::test_parse_timestamps_and_timeout` + expanded `classify_failure` and CLI invalid-arg cases (`1:75`, `bad`, `--timeout -5`).
- `test_skill_structure.py::test_documented_manimgx_exports_exist` — verifies every backticked `` `m.<Name>` `` across `SKILL.md` and all 17 `references/*.md` resolves in installed `manimgx 0.1.1`.

---

## Tier 2 — Empirical ManimGX `0.1.1` Probes & Baseline-vs-Revised Script Comparisons

### A. Direct ManimGX `0.1.1` Ground-Truth Probes
Executed directly against the installed `manimgx 0.1.1` Python environment and `manimgx inspect`:
- `MathTypst("{{ a^2 : a }} + b^2 = c^2").select("a")` → returns `Group` of 2 parts; `MathTypst("{{ frac(a, b) : f }} + c").select("f")` → returns 3 parts (nested expressions supported).
- `MathTypst("$x^2$")` → succeeds silently and renders literal plain text `x^2` (visually verified in inspect storyboard).
- `MathTypst("PF")` → raises `TypstError: unknown variable: PF`; `MathTypst('"PF"')` → succeeds.
- `DecimalNumber(0).animate.set_value(10)` vs `ChangeDecimalToValue(d2, 10)` → visually inspected at `t=0.5, 1.0, 2.0 s`: `.animate.set_value(10)` morphs `"0.00"` into distorted overlapping glyph blobs at `t=1.0 s` while passing both `ty` and `inspect` silently; `ChangeDecimalToValue` counts cleanly (`0.00 → 0.70 → 5.00 → 10.00`).
- `Scene.say()` with silent voice (3.2 s line): `self.say("[]One two three four five six.", FadeIn(c, run_time=0.5))` kept `run_time = 0.5 s`; omitting `[]` stretched `FadeIn` to `3.2 s`.
- `Mobject` size APIs: `set_width` / `set_height` = `False`; `c.width = 4.0` and `scale_to_fit_width` = `True`.
- `Line(LEFT, RIGHT, dash_length=0.2)` → succeeds silently as solid line at runtime, caught by `ty` (`error[unknown-argument]`).
- `Text("Hello World")` → `len == 10` (whitespace stripped from submobjects); `VGroup is Group == True`.
- Light-theme default color: with `m.config.background_color = "#FAFAF7"`, `Text`, `MathTex`, and `MathTypst` all default to `#FFFFFF`.
- `Sound.of(...)` + `.duck(12)` → executes cleanly (`duration=0.5`, `(24000, 1)`).
- Dual `.animate` shifts on one mobject (`d.animate.shift(2*RIGHT), d.animate.shift(2*UP)`) → final center `[2., 2., 0.]` (additive in ManimGX 0.1.1 — refuting ManimCE's warning against dual `.animate` calls).

### B. Controlled Baseline (`78460de`) vs. Revised (`0114955`) Script Comparisons
Reproducible fixtures are preserved in `evidence/{trap_scene,clean_scene,gl_conversion_trap}.py`:

| Fixture / Experiment | Baseline (`78460de`) Observed Output | Revised (`0114955`) Observed Output |
|---|---|---|
| `validate_scene.py evidence/trap_scene.py` (with `ty` enabled) | `OK` (**0 errors, 0 warnings** — missed all 3 silent bugs) | **3 actionable warnings**: `MathTypst` outer `$` (L19), bracketless `self.say(..., FadeIn)` stretch (L22), `num.animate.set_value` glyph morphing (L23) |
| `validate_scene.py evidence/gl_conversion_trap.py --no-types` | `OK` (**0 warnings** — missed all 4 ManimGL/size idioms offline) | **4 actionable warnings**: `set_width`, `fix_in_frame`, `set_backstroke`, `reorient` |
| `render_pipeline.py evidence/clean_scene.py --times 0:01 --skip-draft --no-types` | `[FAIL] inspect:moments — error: '0:01' is not a time` | `[ok ] inspect:moments — no problems in 1 sample`; visually verified yellow `x² + y² = r²` and crisp `4` at `t=1s` |
| `classify_failure()` on `ENOSPC`, `MemoryError`, `returncode=-9`, `NameError` | `scene`, `scene`, `scene`, `scene` | `environment`, `environment`, `environment`, `scene` |

---

## Tier 3 — Live Fresh-Session Antigravity Agent E2E Evaluation

After installing the revised skill via `python3 install.py --agent antigravity --force` into `~/.gemini/config/skills/manimgx`, an independent fresh-session Antigravity agent (with no prior context of our edits) read `SKILL.md` and executed two end-to-end tasks:

### Scenario A — Quick Mode Narrated Derivation + Counting Readout (`1 + 3 + 5 = 3^2`)
- **Prompt:** Short (~10–14 s) Quick-mode animation showing L-shaped odd-number tiling of a 3×3 square paired with a counting readout `1 → 9` and silent `self.say()` timing voice.
- **Observed behavior following revised skill:**
  - Authored `OddSquares` using house palette (`#0F1217`), semantic color-matched L-shells (teal `1`, amber `3`, violet `5`, gold `3^2`), `[]`-triggered crisp entrances paired with late-line `[reach four]` / `[reach nine]` `ChangeDecimalToValue` counter sweeps, and silent timing voice.
  - Validation (`validate_scene.py` with `ty`): **0 errors, 0 warnings** on first pass.
  - Inspection (`--midpoints` + `--times 4.4,7.2,7.5`): **0 layout problems** across default (5 samples), midpoints (4 samples), and targeted counter moments (3 samples).
  - Visual verification (storyboard & moment PNGs read by both evaluator and author): crisp dark stage, clean semantic color alignment between L-shells and equation terms, clean intermediate digit `7` at `t=7.5 s`, no clipping or overlaps.
  - Final 720p30 MP4 (`12.09 s`, `121` VFR frames, audio track `mp4a` present, `.srt` generated with 5 cues, 4 cached `voice/` line pairs): **decoded OK** (`gst-launch-1.0`).

### Scenario B — Revision Mode on Defective Scene (`broken_scene.py`, user defect at `0:01.5`)
- **Injected defects:** `box.set_width(2.0)`, `m.MathTypst("$A = s^2$")`, `counter.animate.set_value(9)`.
- **Observed behavior following revised skill:**
  - Ran timestamp-first inspection `render_pipeline.py broken_scene.py BrokenLesson --times 0:01.5 --skip-draft` before editing.
  - `validate_scene.py` surfaced all three defects immediately (`1 error, 3 warnings`) before rendering.
  - Ran 1-line scene-interpreter introspection confirming `box.width = 2.0` preserves uniform square scaling (`2.0 × 2.0`).
  - Applied minimal 3-line surgical fix (`"A = s^2"`, `box.width = 2.0`, `m.ChangeDecimalToValue(counter, 9)`).
  - Post-fix `render_pipeline.py` with `--midpoints --times 0:01.5 --sequence 0.3:2.4:6` and final `--contact-times 0:01.5 --decode`: **0 errors, 0 warnings, 0 layout problems, decoded OK** (`gst-launch-1.0`).
  - Visual verification of both `BrokenLesson.moments.png` (`t=1.5 s`) and encoded-video `BrokenLesson.contact.png` (`t=1.500 s`, PTS `1.467 s`): confirmed properly typeset $A = s^2$, blue 2.0×2.0 square, and crisp integer `7` (sequence `1 → 2 → 4 → 7 → 9`).

### Scenario Coverage Across All 6 Shared Evaluation Domains
1. **Intuitive math explainer:** Verified via bundled `derivative_of_sine.py` (pytest inspect + validate clean) and live E2E `OddSquares`.
2. **Multi-step equation derivation:** Verified via bundled `equation_derivation.py` (pytest full `render_pipeline.py` E2E + validate clean) and live E2E `OddSquares`.
3. **Dynamic computed geometry / physics:** Verified via bundled `geometric_proof.py`, `animated_function.py`, `linear_transformation.py`, `physical_simulation.py` (pytest inspect + validate clean).
4. **3D visualization with camera & occlusion:** Verified via bundled `three_dimensional_surface.py` (pytest inspect + validate clean) and `doctor.py --render` (`Smoke3D.mp4`).
5. **Surgical revision of a defective scene:** Verified via live E2E `BrokenLesson` (`0:01.5` timestamp-first inspection + surgical 3-line fix + contact-sheet proof) and `test_inspection_gate.py`.
6. **ManimCE / ManimGL → ManimGX conversion:** Verified via deterministic baseline-vs-revised `evidence/gl_conversion_trap.py` and `test_validate_scene.py` (`BAD`, `NEW_CHECKS`, `EdgeChecks`).

### Honest Negative / Edge-Case Findings Observed
1. **Multi-span `self.say()` vs `--midpoints`:** When one `self.say()` play combines an early `[]` reveal and a late `[span]` animation, `--midpoints` samples the play's arithmetic midpoint, which can fall in the quiet gap between the two animations; targeted `--times` / `--sequence` is still needed to inspect late-line spans.
2. **Single-frame `--contact-times` layout:** Passing a single timestamp (`--contact-times 0:01.5`) still draws a 3-column contact-sheet grid with two blank gray slots to the right (purely cosmetic).
3. **Untested environments:** Live sessions on Claude Code, Codex, macOS (Metal), and Windows (D3D12) were not executed in this Linux Antigravity session.
