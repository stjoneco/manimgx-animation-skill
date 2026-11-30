# 05 — Independent validation

Everything in this file was run by the auditor unless it is marked **reported**. Raw outputs:
`evidence/results/`; scenes and scripts: `evidence/fixtures/`, `evidence/experiments/`.

## Revisions and environment

| Item | Value |
|---|---|
| Baseline | `78460de297a3fc2ca1713cc5dc0fe62752de7d78` |
| `test-codex` | `644b6640f3709b35c42a50248c13902e18fdfe36` |
| `test-antigravity` | `014113997bd09d13fd3e40d1b504a684248a2679` |
| Checkouts | detached `git worktree`s of the three SHAs; nothing merged or pushed to the branches |
| OS / CPU / GPU | Linux 7.3 x86_64; integrated AMD GPU through Vulkan (RADV) |
| ManimGX | 0.1.1 (uv tool, Python 3.14.8, numpy 2.5.5) |
| Tooling | uv 0.13.10; ty `0.0.112` (pinned by the validator); pytest/pyyaml via `uv run --with` |
| Date | 2026-11-30 |

The branches were developed on the same kind of machine (Linux x86_64, ManimGX 0.1.1).
Codex reports CPU Vulkan (lavapipe); Antigravity and this audit used a GPU. Timings are
therefore comparable between this audit's own runs only.

## 1. Test suites

```bash
uv run -q --no-project --with pytest --with pyyaml python -m pytest skills/manimgx/tests -q
```

| Version | Result (this audit) | Wall time | Reported by the branch |
|---|---|---|---|
| baseline | 69 passed | 81.5 s | — (Codex: 69 in 527 s on CPU; Antigravity: 69 in 81.8 s) |
| test-codex | 82 passed | 91.7 s | 82 passed, 528.8 s (CPU) |
| test-antigravity | 75 passed | 88.5 s | 75 passed, 94.9 s |

Reported counts reproduce exactly. Passing suites say nothing about instruction quality
(AUD-41) and, for Antigravity's drift test, less than they appear to (AUD-19).

## 2. Pre-registered fixture suite (deterministic layer)

Fixtures and expectations were committed before the branches were read
(`937da07`, [evidence/evaluation-suite.md](evidence/evaluation-suite.md)).

```bash
python3 research/repository-refinement/audit/evidence/run_fixture_suite.py \
  --skill-dir <checkout>/skills/manimgx --label <name> --out results/<name>.json
```

| Fixture | Defect | Baseline | Codex | Antigravity |
|---|---|---|---|---|
| f01 | 2-component point | V pass · inspect **fail** | same | same |
| f02 | `m.Fal` | V **error** | same | same |
| f03 | nested `{{…}}` | V warning | same | same |
| f04 | `\frac{a}{}` | V warning | same | same |
| f05 | `Transform` shrinks a rigid rod | **nothing** | nothing | nothing |
| f06 | `MathTypst("PF + AB")` | inspect **fail** | same | same |
| f07 | white text on light background | **nothing** | nothing | nothing |
| f08 | clean control | clean | clean | clean |
| f09 | ignored keywords | 2 warnings | same | same |
| f10 | unseeded `random` | **nothing** | nothing | nothing |
| f11 | fixed-in-frame on 2D scene | V **error** (ty) | same | same |
| f12 | label left behind by a moving dot | **nothing** | nothing | nothing |
| f13 | collision only mid-move | `--midpoints` finds it, stage `[ok ]`, **exit 0** | same | same |

Validator time per fixture: 0.8–1.8 s on every version (no measurable slowdown).
**Result:** identical detection on all 13 fixtures; no false positives. Neither branch improves
the defect classes this audit chose in advance (AUD-45).

### Cross-run of the branches' own fixtures

`evidence/results/cross-fixtures.txt` (validator with ty):

| Fixture (source) | Baseline | Codex | Antigravity |
|---|---|---|---|
| `trap_scene.py` (AG evidence: `MathTypst("$…$")`, bracketless `say` + `FadeIn`, `DecimalNumber.animate.set_value`) | OK, 0 warnings | OK, 0 warnings | **3 warnings** |
| `gl_conversion_trap.py` (AG) | **4 errors** (ty) | 4 errors | 4 errors + 4 warnings |
| `clean_scene.py` (AG) | OK | OK | OK |
| Bundled examples (7) through AG's validator | — | — | all OK (no false positives) |

The GL/size idioms are already errors on the baseline when ty runs; Antigravity's warnings add
value only with `--no-types` (its handoff states that condition).

## 3. Reproductions of branch claims

| ID | Claim | Command (from the evidence directory, see 02/03 for full lines) | Outcome |
|---|---|---|---|
| C1 | Baseline loses the render's own layout findings | `render_pipeline.py variants.py WideLabel --skip-draft --final --final-res 216x384 --final-fps 20 --preset ultrafast` on baseline and Codex (`variants.py` from `test-codex` evidence) | **Reproduced**. Baseline: no `final.layout_problems`; Codex: `[1] … 'Reference': 1.58 past the right edge`. Both exit 0 with `[ok ] final` |
| C1b | File-level aspect makes inspect see it | `manimgx inspect experiments/e09_portrait_config.py WideLabel` | **Reproduced**: exit 1, same problem |
| C2 | `--check-subtitles` | `CleanCues`/`BrokenCues` with `--final --check-subtitles` (Codex) | **Reproduced**: exit 0 (2 cues) / exit 1 (overlap 300 ms, overrun 450 ms) |
| C3 | Baseline carries old review into a new run | run, add `validation_notes` and a limitation, change the source, run again (baseline) | **Reproduced**: the new-source manifest contains both |
| A-1 | `MathTypst("$x^2$")` renders literal text | `experiments/e03_api_claims.py` + part count | **Verified**: 3 parts vs 2 |
| A-2 | Bracketless `say` stretches animations; `[]` keeps their run time | read `manimgx/scene.py` `Scene.say` | **Verified from source** (documented behaviour) |
| A-3 | `DecimalNumber.animate.set_value` morphs glyphs | `manimgx inspect experiments/e05_decimal_morph.py DecimalMorph -t 0.5,1.0,end`; image `e05_decimal_morph_storyboard.png` looked at | **Verified** |
| A-4 | `set_width`/`set_height`/`stretch_to_fit` absent | e03 | **Verified** |
| A-5 | `Text("Hello World")` has 10 parts; text defaults to white | e03 / interactive check; f07 | **Verified** |
| A-6 | `--timeout` prevents hangs | `render_pipeline.py experiments/e06_slow_scene.py Slow --skip-draft --no-validate --timeout 2` (AG) | Timeout works; **`error_kind: "scene"`** (AUD-17) |
| A-7 | `--times 0:01` | f08 with `--times 0:01` | **Reproduced**: baseline fails, AG passes |
| A-8 | Drift test checks every documented `m.<Name>` | `experiments/e07_drift_regex_coverage.py <checkout>/skills/manimgx` | **Contradicted**: 12/58 names (baseline docs), 15/59 (AG docs) are checked; `m.Fal` missed |
| A-9 | Two `.animate` on one mobject compose | `experiments/e08_dual_animate.py` | **Verified**: (2, 2, 0) |
| — | Sidecar/VFR `fps=` note (AG-012) | not run | **Unverified** (no FFmpeg path in the skill) |
| — | Antigravity Tier 3 fresh-session E2E | no artifacts in the branch | **Reported only** (AUD-29) |
| — | Codex agent trials | failed to start (reported) | nothing to reproduce |

## 4. Independent experiments (new findings)

| ID | Question | Result |
|---|---|---|
| e01 | Does inspect run scene code between sampled endings? | **Yes, every frame.** An `assert` failing only for 0.5 < θ < 1.0 stops a default inspect; a watcher saw 122 calls for a 2 s play |
| e02 | Does `Transform` keep a rigid rod's length? | **No**: 1.414 at mid-move (rod of 2); `Rotate` keeps 2.000. Updaters on the transformed mobject are suspended during the `Transform` |
| e03 | API claims from ManimCat/Antigravity | as A-1, A-4, A-5; `TransformMatchingTex(MathTypst, …)` raises `AssertionError`; `m.voices.Fal` exists, `m.Fal` does not |
| e04 | Can a `MathTypst` derivation morph? | `TransformMatchingShapes` works; matching is by shape, so changed terms cross-fade; the mid-morph overlap is not flagged by inspect (image `e04_mathtypst_derivation_storyboard.png`) |
| — | Agent Skills spec | `when_to_use`, `argument-hint` not in `ALLOWED_FIELDS` (read from `skills-ref` source; running it was blocked by the harness as external code) |

## 5. Comparative scenarios (Phase VI)

- **Deterministic layer**: done (sections 2–3).
- **Behavioural layer (agents following each skill): not run.** This session had read all
  three versions, so its own scene-writing would test the auditor, not the skills, and the
  harness policy here does not start independent agent sessions without an explicit request.
  The six required scenarios plus three gap scenarios, with fixed scoring, are in
  `evidence/evaluation-suite.md` (B1–B9). Neither branch supplies usable behavioural data
  either (Codex: blocked; Antigravity: unverifiable, AUD-29).
- Consequence: verdicts on instruction changes (narrative, review style, design guidance) rest
  on reasoning, source analysis and agreement between independent analyses, not on measured
  outcomes. They are marked W in 06.

## 6. Negative results and limits

- No version's tools catch f05 (invariants), f07 (contrast) or f12 (stale label): these need
  judgment or in-scene asserts (AUD-31).
- `--midpoints` and render-stage findings never change the exit code (AUD-37).
- Only Linux was exercised locally. GitHub Actions (checked with `gh run view`): the tips
  `644b664` (run 46525049645) and `0141139` (run 46524864478) passed `tests` on
  ubuntu-latest, macos-latest and windows-latest, as did `937da07` on `main`. CI runs without a
  GPU (software Vulkan on Linux) and does not exercise the timeout path
  (AUD-17) or portrait renders (AUD-01).
- External repositories were read, never run (one attempt to run the spec validator was
  blocked; its rules were read instead).
- The integration order was dry-run with cherry-picks in a scratch worktree (07); the merged
  result was not built or tested.
