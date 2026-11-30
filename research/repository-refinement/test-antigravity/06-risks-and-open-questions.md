# Risks, Limitations & Open Questions

This document critically examines the weaknesses, edge cases, and unverified boundaries of our changes on `test-antigravity`.

---

## 1. Known Limitations of the New Static Checks (`validate_scene.py`)

1. **AST scope of `DecimalNumber` / `Integer` tracking:**
   - `validate_scene.py` tracks direct and chained local/attribute assignments (`num = m.DecimalNumber(0).shift(m.UP)`, `self.num = m.Integer(0)`).
   - **False negatives:** It will not flag `DecimalNumber.animate.set_value(...)` if the mobject is returned by a helper function (`num = make_counter()`), stored inside a list/group (`counters[0].animate.set_value(5)`), or created inside a loop variable without a direct constructor call.
   - **False positives (low risk):** If the same local variable name `num` is reassigned later in another function or branch from `DecimalNumber` to a `ValueTracker`, a file-wide name set could emit a spurious warning. Scoping `decimal_vars` per `FunctionDef` (instead of whole-module) would eliminate cross-method collisions; we kept it simple because reusing `num` for both a `DecimalNumber` and a `ValueTracker` in one scene is rare, but an auditor should note this trade-off.
2. **`self.say()` heuristic boundaries:**
   - Only inspects string literals when no `*starargs` are used (dynamic f-strings or pre-built lists are skipped silently to avoid false positives).
   - The stretched-reveal warning triggers on bracketless lines with `>= 4` whitespace-separated words and a discrete animation (`FadeIn`, `FadeOut`, `Indicate`, `Circumscribe`, `Flash`, `ShowPassingFlash`, `Wiggle`). It does **not** flag a long bracketed span such as `self.say("[Here is a very long five-word phrase]", m.FadeIn(x))`, because estimating spoken duration statically without running the voice is heuristic and could over-warn on intentional slow reveals.
3. **`MathTypst` outer-`$` check:**
   - Only checks string literals passed as the first positional argument (`MathTypst("$x^2$")`). Dynamically constructed strings (`MathTypst(f"${expr}$")`) or unquoted multi-letter Typst identifiers (`MathTypst("PF")`) are not statically flagged — the latter already fails loudly at `manimgx inspect` with `TypstError: unknown variable: PF`.
4. **Offline ManimGL idiom guard (`CE_METHODS`):**
   - `set_width`, `set_height`, `fix_in_frame`, `set_backstroke`, `reorient` are matched by method name on any attribute call. A user-defined helper class with a method literally named `.set_width(...)` would get a warning (not an error).

## 2. Known Limitations of Pipeline Changes (`render_pipeline.py`)

1. **Global `STAGE_TIMEOUT` state during `main()`:**
   - To preserve backward compatibility with callers and tests that monkeypatch `pipeline.run(cmd, cwd)` with a 2-argument function, `main()` sets module-level `STAGE_TIMEOUT` inside a `try/finally` block rather than passing `timeout=` as a keyword argument. This is completely safe for CLI execution and sequential tests, but is **not thread-safe** if two threads ever invoked `render_pipeline.main()` concurrently inside the same Python process.
2. **External FFmpeg VFR `fps=` caveat (`AG-012`) is source-informed, not locally re-tested with FFmpeg burn-in:**
   - We verified ManimGX 0.1.1 produces VFR MP4s with held tail frames (matching baseline pitfall 21) and read ManimCat's `hardsub.ts` fix, but we intentionally did not install or invoke FFmpeg subtitle burn-in as part of our test suite (keeping the skill free of external FFmpeg dependencies). The note in `rendering-and-export.md` is clearly scoped to external post-processing.
3. **Environment vs. scene failure heuristic (`classify_failure`):**
   - Substring matching on `stderr`/`stdout` plus `returncode < 0` catches common host failures (GPU/Vulkan, permissions, ENOSPC, OOM, SIGKILL/SIGSEGV), but a scene that deliberately allocates a huge numpy array (e.g., `np.zeros((10**11,))`) raises `MemoryError`, which `classify_failure` classifies as `"environment"`. In practice, surfacing `MemoryError` to the user rather than blindly rewriting code is still safer, though an auditor may argue whether Python `MemoryError` should be `"scene"` or `"environment"`.

## 3. Unverified / Partially Verified Claims & Cross-Agent Coverage

- **Tested live on Antigravity (Linux x86_64, AMD RADV Vulkan, ManimGX `0.1.1`):** Full pytest suite (75/75), `doctor.py --render`, baseline-vs-revised script benchmarks, and fresh-session Antigravity E2E agent evaluation (`05-validation-and-evidence.md`).
- **Not live-tested in this session:** Claude Code and Codex live agent sessions, macOS (Metal) and Windows (D3D12) runtime execution, and third-party local TTS libraries (e.g., Kokoro-82M — mentioned strictly as an optional user-provided callable, not bundled or executed).
- **Doc-export drift test scope (`test_documented_manimgx_exports_exist`):** Checks every backticked `` `m.<Name>` `` export in `SKILL.md` and `references/*.md`, but does not execute inline code blocks inside `references/*.md` (unlike full scripts in `examples/`, inline prose snippets intentionally omit boilerplate).

## 4. Open Questions for Future Passes or the Independent Auditor

1. Should `decimal_vars` tracking in `validate_scene.py` be scoped per `FunctionDef` to remove any theoretical cross-method variable-name collision?
2. Should `MathTypst("$…$")` be promoted from a **warning** to an **error** (since wrapping `MathTypst` in `$…$` is virtually always accidental LaTeX habit)? We kept it as a warning for conservative backward compatibility, matching raw-string warnings.
3. Is `MemoryError` better classified as `"environment"` (halt & report) or `"scene"` (suggest lowering surface resolution / trajectory size)?
4. Should future ManimGX versions (> `0.1.1`) expose a public 2D layout hook so non-text shape-to-shape collisions (`AG-027`) can be checked without coupling to `cli/diagnostics.py` internals?
5. In live E2E testing (`05-validation-and-evidence.md`), `--midpoints` sampled the arithmetic midpoint of a multi-span `self.say()` play, landing between an early `[]` entrance and a late `[span]` sweep; and single-timestamp `--contact-times` rendered a 3-column canvas with two empty gray slots. Neither broke correctness, but both are small polish opportunities if revisited later.
