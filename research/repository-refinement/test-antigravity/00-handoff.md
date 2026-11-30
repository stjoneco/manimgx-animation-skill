# Independent-Audit Handoff (`test-antigravity`)

**Repository:** `stjoneco/manimgx-animation-skill`
**Assigned experimental branch:** `test-antigravity`
**Shared baseline commit:** `78460de297a3fc2ca1713cc5dc0fe62752de7d78`
**Implementation commits:**
- `4af4c79` — `feat(scripts): catch ManimGX typesetting/say/DecimalNumber traps and harden pipeline`
- `0114955` — `docs(skill): integrate verified ManimGX 0.1.1 gotchas, pacing, pedagogy, and layout craft`

---

## Executive Summary

We audited the baseline universal ManimGX skill at `78460de`, conducted read-only investigations of all five target external repositories (`adithya-s-k/manim_skill`, `marcelo-earth/generative-manim`, `Wing900/ManimCat`, `Yusuke710/manim-skill`, and `NousResearch/hermes-agent` `skills/creative/manim-video` + harness), empirically verified every candidate ManimGX behavior against installed **`manimgx 0.1.1`**, and implemented targeted, context-disciplined improvements without introducing bloat, third-party runtime dependencies, or copied upstream material.

### Top Verified Discoveries & Improvements
1. **Three silent ManimGX `0.1.1` traps missed by baseline `validate_scene.py`, `ty`, and `manimgx inspect`:**
   - `MathTypst("$x^2$")` exits math mode and renders literal `x^2` (while `MathTypst("{{ expr : tag }}").select("tag")` cleanly targets nested parts, and multi-letter names like `"PF"` must be quoted).
   - `DecimalNumber.animate.set_value(target)` morphs glyph outlines into overlapping blobs instead of counting (use `m.ChangeDecimalToValue` or a `ValueTracker` + updater).
   - `self.say()` stretches bracketless animations across the entire spoken sentence (`anim.run_time = max(anim.run_time, end - start)`); using an empty `[]` trigger keeps discrete reveals crisp.
   - All three are now caught statically in `validate_scene.py` and documented with verified pitfalls 28–33 (`SKILL.md`, `manimgx-api.md`, `mathematical-typesetting.md`, `narration-and-audio.md`, `troubleshooting.md`).
2. **Offline CE/GL conversion & doc-drift protection:** Added offline ManimGL/size-method checks (`set_width`, `set_height`, `fix_in_frame`, `set_backstroke`, `reorient`) to `validate_scene.py` + `compatibility.md`, and added `test_documented_manimgx_exports_exist` in `test_skill_structure.py` to prevent silent API doc rot.
3. **Pipeline resilience & human-review ergonomics (`render_pipeline.py`):** Added `M:SS` / `H:MM:SS` support in `--times` and `--contact-times`, per-stage `--timeout` (default 600 s), and expanded `classify_failure()` (`OOM`, `ENOSPC`, segfaults, negative signal return codes → `"environment"`).
4. **Concise pedagogical, visual & workflow craft:** Added dim-and-reveal equation walkthroughs, named narrative arcs & layout templates (with 9:16 adaptation), opacity/density tiers, annotation lifecycle, composite geometric decomposition, paper/architecture explainer heuristics, opt-in creative divergence, timestamp-first revision repair, live 1-line API introspection, out-of-repo codebase isolation, `Sound.of`/`Sound.duck`, and the VFR FFmpeg `fps=` post-processing caveat — keeping `SKILL.md` lean at **204 lines (+9 lines)** with **zero new reference files**.
5. **Validation:** Full CI pytest suite **75/75 passed** (up from 69/69 baseline, 0 errors/0 warnings on all 7 examples); `doctor.py --render` 13/13 `[ok ]`; controlled baseline-vs-revised comparisons confirmed every new check; fresh-session Antigravity live E2E evaluation passed both Quick-mode narrated derivation (`OddSquares`) and Revision-mode timestamped repair (`BrokenLesson` at `0:01.5`) with visually verified storyboards and decoded MP4s.

---

## Handoff Package Index

| File | Contents |
|---|---|
| [00-handoff.md](00-handoff.md) | This executive overview and index |
| [01-baseline-assessment.md](01-baseline-assessment.md) | Baseline `78460de` inventory, context budget, strengths, and identified gaps |
| [02-external-repository-research.md](02-external-repository-research.md) | Per-repository findings, exact SHAs, licenses, universal vs. harness separation, and flaws avoided |
| [03-findings-and-decisions.md](03-findings-and-decisions.md) | Complete decision log (`AG-001` – `AG-028`) across Adopt / Adapt / Synthesize / Already covered / Reject / Investigate further |
| [04-implementation-map.md](04-implementation-map.md) | Commit-to-file-to-finding traceability matrix and before/after context budget |
| [05-validation-and-evidence.md](05-validation-and-evidence.md) | Three-tier validation record (automated CI, empirical baseline-vs-revised probes, live Antigravity E2E runs + honest edge cases) |
| [06-risks-and-open-questions.md](06-risks-and-open-questions.md) | Self-critique, heuristic boundaries, unverified platforms, and open questions for auditing |
| [07-auditor-guide.md](07-auditor-guide.md) | Fast review sequence, exact reproduction commands, and skeptical audit prompts |
| [manifest.json](manifest.json) | Machine-readable metadata for automated or comparative branch auditing |
| `evidence/` | Reproducible minimal comparison fixtures (`trap_scene.py`, `clean_scene.py`, `gl_conversion_trap.py`) |
