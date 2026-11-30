# Implementation Map

**Branch:** `test-antigravity`
**Shared baseline:** `78460de297a3fc2ca1713cc5dc0fe62752de7d78`
**Implementation commits:**
- Commit 1 (`4af4c79`): `feat(scripts): catch ManimGX typesetting/say/DecimalNumber traps and harden pipeline`
- Commit 2 (`0114955`): `docs(skill): integrate verified ManimGX 0.1.1 gotchas, pacing, pedagogy, and layout craft`

---

## 1. File-by-File Change & Traceability Matrix

| File | Commit | Finding IDs | Summary of Change |
|---|---|---|---|
| `skills/manimgx/scripts/validate_scene.py` | `4af4c79` | `AG-001`, `AG-002`, `AG-003`, `AG-004` | Added `MathTypst("$…$")` warning; `say_issues()` static bracket/animation count & nested-bracket error + bracketless stretched-reveal warning; `_constructed_type()` + `DecimalNumber`/`Integer` `.animate.set_value(...)` warning; added `set_width`, `set_height`, `fix_in_frame`, `set_backstroke`, `reorient` to `CE_METHODS`. |
| `skills/manimgx/scripts/render_pipeline.py` | `4af4c79` | `AG-005`, `AG-006`, `AG-007` | Added `parse_seconds()` and `parse_inspect_times()` (`M:SS` / `H:MM:SS` support in `--times` and `--contact-times`); added `--timeout` (default 600 s, `0` disables) with `TimeoutExpired` handling; expanded `classify_failure()` for OOM, disk-full, segfault, and signal kills (`returncode < 0`). |
| `skills/manimgx/tests/test_validate_scene.py` | `4af4c79` | `AG-001`–`AG-004` | Added `test_mathtypst_say_decimal_and_dialect_checks` verifying positives + zero false positives on `ValueTracker.animate.set_value` and `self.say("[]...")`. |
| `skills/manimgx/tests/test_render_pipeline.py` | `4af4c79` | `AG-005`–`AG-007` | Added `test_parse_timestamps_and_timeout`, expanded `classify_failure` assertions (ENOSPC, OOM, `returncode=-9`), and added invalid CLI cases (`1:75`, `bad`, `--timeout -5`). |
| `skills/manimgx/tests/test_skill_structure.py` | `4af4c79` | `AG-008` | Added `@pytest.mark.render` `test_documented_manimgx_exports_exist` verifying every backticked `` `m.<Name>` `` in `SKILL.md` and `references/*.md` exists in installed `manimgx`. |
| `skills/manimgx/SKILL.md` | `0114955` | `AG-001`–`AG-004`, `AG-007`, `AG-015` | +9 net lines (195 → 204): added Revision `--times M:SS` rule, ManimCE/ManimGL conversion scope, updated Stage G summary, and 3 concise ManimGX 0.1.1 facts (`MathTypst`, `DecimalNumber.animate.set_value` + light-theme color, `self.say()` `[]`). |
| `skills/manimgx/references/manimgx-api.md` | `0114955` | `AG-001`–`AG-004`, `AG-010`, `AG-015` | Documented verified `Typst.select` / `MathTypst` tags, `.width=` / `scale_to_fit_width`, `ChangeDecimalToValue`, `Sound.of` / `.duck(dB)`, and verified pitfalls 28–33. |
| `skills/manimgx/references/mathematical-typesetting.md` | `0114955` | `AG-001`, `AG-003`, `AG-009`, `AG-015` | Added native `MathTypst` `.select("tag")` + quoting/outer-`$` rules, `Text` whitespace-slice note, light-theme base ink note, dim-and-reveal equation walkthrough, and `ChangeDecimalToValue` guidance. |
| `skills/manimgx/references/narration-and-audio.md` | `0114955` | `AG-002`, `AG-010` | Documented `Sound.of`, `.duck(dB)`, `[]` trigger vs `[span]` continuous pacing, single-line `voice/` cache invalidation, keyless local TTS pointer, dual-channel scriptwriting, and see-then-hear opening rule. |
| `skills/manimgx/references/visual-storytelling.md` | `0114955` | `AG-011` | Added "Should I animate this?", composite geometric decomposition + no-hallucinated-assets, 4 named narrative arcs, paper/architecture explainer heuristics, and opt-in creative divergence. |
| `skills/manimgx/references/art-direction.md` | `0114955` | `AG-009`, `AG-015` | Added light-theme explicit dark base ink rule, 6 named layout templates with 9:16 `TOP_BOTTOM` adaptation, opacity/stroke hierarchy tiers, and ≤5–6 active elements / ≥15% negative space budget. |
| `skills/manimgx/references/scene-choreography.md` | `0114955` | `AG-009`, `AG-015` | Added moving-2D-camera `add_foreground_mobjects` caveat, layout/rhythm variation, annotation Appear → Hold → Disappear lifecycle, and avoid blank `FadeOut(all)` ending. |
| `skills/manimgx/references/rendering-and-export.md` | `0114955` | `AG-005`–`AG-007`, `AG-012` | Documented `--timeout`, `M:SS` support in `--times`/`--contact-times`, expanded `error_kind: "environment"` markers, and VFR FFmpeg `fps=` prefix caveat. |
| `skills/manimgx/references/quality-assurance.md` | `0114955` | `AG-007`, `AG-013` | Added timestamp-first user feedback repair (`--times M:SS`), 1-line `inspect.signature` API introspection before patching, and anti-loop guard. |
| `skills/manimgx/references/animation-pipeline.md` | `0114955` | `AG-011`, `AG-014` | Added out-of-repo isolation when animating an existing software repository and shared-components build-first discipline in Stage F. |
| `skills/manimgx/references/compatibility.md` | `0114955` | `AG-004` | Expanded to ManimCE / ManimGL → ManimGX (`set_width`/`set_height`, `from manimlib`, `TexText`, `self.frame`, `fix_in_frame`, `set_backstroke`, `reorient`, 2D foreground caveat). |
| `skills/manimgx/references/troubleshooting.md` | `0114955` | `AG-001`–`AG-003` | Added 3 concise symptom rows (`MathTypst` `$…$` / `unknown variable`, `DecimalNumber` glyph morphing, stretched `FadeIn` in `self.say()`). |
| `skills/manimgx/references/research-synthesis.md` | `0114955` | `AG-016` | Added §7 summarizing the 5-repository comparative refinement pass (adopted/adapted vs intentionally rejected). |
| `skills/manimgx/references/source-provenance.md` | `0114955` | `AG-016` | Documented all 5 inspected repositories with exact SHAs, licenses, and conceptual-study-only boundary. |
| `THIRD_PARTY_NOTICES.md` | `0114955` | `AG-016` | Added clean comparative-research attribution notice explicitly confirming zero copied code/prose across MIT, Apache-2.0, CC BY-NC-SA 4.0, and AGPL-3.0-or-later sources. |
| `CHANGELOG.md` | `0114955` | `AG-016` | Added concise `Unreleased` summary of the 5-repository refinement pass. |

---

## 2. Context-Budget Impact (`78460de` → `0114955`)

| Component | Baseline Lines / Bytes | Revised Lines / Bytes | Delta |
|---|---:|---:|---:|
| `SKILL.md` (always loaded on activation) | 195 / 14,420 | **204 / 15,187** | **+9 lines (+767 B, +5.3%)** |
| `references/*.md` (17 files, loaded on demand) | 1,354 / 89,372 | 1,499 / 102,772 | +145 lines (+13,400 B) |
| `templates/*` (6 files) | 232 / 8,520 | 232 / 8,520 | 0 |
| `scripts/*.py` (3 files, never loaded into prompt) | 1,447 / 69,730 | 1,639 / 78,785 | +192 lines (+9,055 B) |
| **Total** | **3,230 / 183,592** | **3,575 / 208,029** | **+345 lines (+24,437 B)** |

No new reference files or external scripts were added; `SKILL.md` remains well below the 500-line ceiling (40.8% of limit).
