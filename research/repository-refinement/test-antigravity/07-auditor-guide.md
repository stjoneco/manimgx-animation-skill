# Independent Auditor Guide (`test-antigravity`)

This guide helps an independent auditor inspect, challenge, and verify every claim on `test-antigravity` against the shared baseline `78460de297a3fc2ca1713cc5dc0fe62752de7d78` (and compare cleanly against any peer branch).

---

## 1. Fastest High-Signal Review Order

1. **Diff overview & commit hygiene (~2 min):**
   ```bash
   git log --oneline 78460de..HEAD
   git diff --stat 78460de..HEAD -- skills/ THIRD_PARTY_NOTICES.md CHANGELOG.md
   ```
   Verify that implementation commits (`4af4c79` scripts/tests, `0114955` docs/references/provenance) are cleanly separated from the audit handoff commit, and that no files outside `skills/manimgx/`, `THIRD_PARTY_NOTICES.md`, `CHANGELOG.md`, and `research/repository-refinement/test-antigravity/` were touched.
2. **Core script logic (~5 min):**
   - `git diff 78460de..4af4c79 -- skills/manimgx/scripts/validate_scene.py`
   - `git diff 78460de..4af4c79 -- skills/manimgx/scripts/render_pipeline.py`
   Check specifically for false-positive/false-negative boundaries (see `06-risks-and-open-questions.md`).
3. **Skill surface & progressive disclosure (~5 min):**
   - `git diff 78460de..0114955 -- skills/manimgx/SKILL.md`
   Confirm `SKILL.md` grew only modestly (195 → 204 lines, < 500 limit), preserved `${CLAUDE_SKILL_DIR}`, did not touch `README.md` disclaimers, and kept all deep detail in existing `references/*.md` without adding new files.
4. **License & provenance hygiene (~3 min):**
   - Inspect `THIRD_PARTY_NOTICES.md`, `skills/manimgx/references/source-provenance.md`, and `skills/manimgx/references/research-synthesis.md` §7.
   Confirm zero code, prompt templates, or prose were copied from AGPL-3.0-or-later (`Wing900/ManimCat`) or CC BY-NC-SA 4.0 (`adithya-s-k/manim_skill/skills/manimgl-best-practices`).

---

## 2. Exact Commands to Reproduce Validation

```bash
# 1. Environment & smoke renders (2D + 3D)
python3 skills/manimgx/scripts/doctor.py --render

# 2. Full CI test suite (75 tests: structure, doc-export drift, validator, pipeline, installer, inspection gate, all 7 examples)
uv run --no-project --python 3.14 --with-requirements requirements-dev.txt \
  python -m pytest skills/manimgx/tests -q

# 3. Reproduce baseline (78460de) vs revised detection on bundled evidence fixtures
git show 78460de:skills/manimgx/scripts/validate_scene.py > /tmp/base_validate.py
python3 /tmp/base_validate.py research/repository-refinement/test-antigravity/evidence/trap_scene.py
python3 skills/manimgx/scripts/validate_scene.py research/repository-refinement/test-antigravity/evidence/trap_scene.py

# 4. Reproduce M:SS timestamp inspection on clean_scene.py
python3 skills/manimgx/scripts/render_pipeline.py \
  research/repository-refinement/test-antigravity/evidence/clean_scene.py \
  --project /tmp/audit_clean --times 0:01 --skip-draft --no-types

# 5. Clean privacy & secret hygiene scan (remove caches first)
rm -rf .pytest_cache && find skills -name __pycache__ -exec rm -rf {} +
uvx detect-secrets==1.5.0 scan --all-files
```

---

## 3. Specific Skeptical Questions Worth Challenging

1. **`validate_scene.py` `decimal_vars` scoping:** Currently file-wide rather than per-function (`06-risks-and-open-questions.md` §1.1). Check whether per-function scoping is preferable before merging to `main`.
2. **`MathTypst("$…$")` severity:** Currently a warning rather than an error (`06-risks-and-open-questions.md` §4.2). Decide whether promoting to error is warranted.
3. **`STAGE_TIMEOUT` module global in `render_pipeline.py`:** Chosen to keep 2-arg `monkeypatch.setattr(pipeline, "run", lambda cmd, _: ...)` tests compatible (`06-risks-and-open-questions.md` §2.1). Consider whether updating test fakes to accept `*args, **kwargs` and passing `timeout=` explicitly is cleaner for `main`.
4. **External FFmpeg VFR `fps=` caveat (`AG-012`):** Informed by ManimCat's `hardsub.ts` and consistent with ManimGX's VFR container format, but not locally executed with FFmpeg burn-in (`06-risks-and-open-questions.md` §2.2). Verify if desired before keeping in `rendering-and-export.md`.
5. **Cross-agent live parity:** Verified end-to-end in Antigravity on Linux/Vulkan; Claude Code, Codex, macOS (Metal), and Windows (D3D12) were verified via unit/CI design rather than live sessions here.
