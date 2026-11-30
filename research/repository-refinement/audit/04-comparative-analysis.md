# 04 — Comparative analysis

Finding-level comparison of the baseline (`78460de`), `test-codex` (`644b664`),
`test-antigravity` (`0141139`) and this audit's independent research (Part A of
[01](01-independent-research.md), committed before the branches were read). Verdicts and
evidence: [06](06-audit-findings.md).

## 1. What each process found

| Area | Codex | Antigravity | Independent (pre-branch) |
|---|---|---|---|
| Pipeline evidence integrity | render-format layout findings (AUD-01); stale manifests (AUD-04); SRT timing (AUD-03) | timeouts (AUD-17), failure classes (AUD-16), `M:SS` (AUD-18) | `[ok ]`-with-problems (AUD-37) |
| ManimGX engine traps | — | `MathTypst` `$` and quoting, `DecimalNumber` morph, `say` stretch, `Text` spaces, white text (AUD-12–14, 27) | `MathTypst` quoting and `TransformMatchingTex` limit, 2D points, `set_width`, `m.Fal` (AUD-34, 39) |
| Mathematical integrity of motion | — | — | invariants during motion; inspect runs code every frame (AUD-31) |
| Narrative/pedagogy | reveal by evidence, arc by question (AUD-05) | four named arcs, dim-and-reveal, should-I-animate, papers/architecture, divergence (AUD-20, 23) | question → arc (IND-11), route fidelity (AUD-38), animate vs static, divergence |
| Review method | defect + consequence instead of scores (AUD-06); no-vision fallback (AUD-07) | timestamp-first, introspect, anti-loop (AUD-18, 25) | rubric uncalibrated (BASE-11); no-vision (BASE-06); timestamp-first (IND-07) |
| Portability / format | harness-neutral wording (AUD-09) | — | spec frontmatter (AUD-32), 60-char front-loading (AUD-33) |
| Docs drift | — | export test (narrow) (AUD-19) | executable docs incl. `m.Fal` (IND-15) |
| Scope gaps | — | architecture/paper explainers | algorithms/data (AUD-35), long-form (AUD-42) |
| Evaluation method | frozen-suite idea; honest about failed trials | Tier-3 demo without artifacts | pre-registered fixtures + behavioural suite spec |

## 2. Convergent findings (found by at least two processes independently)

- **Fixed 60–70 % reveal is wrong as a rule** — Codex (removed it) and the audit (IND-11).
  Antigravity added alternative arcs but kept the rule, so it half-converged.
- **Timestamped feedback → look at that exact moment first** — Antigravity (implemented with
  `M:SS`) and the audit (IND-07). Codex mentions the idea in research only.
- **Executable/checked documentation** — Antigravity (narrow test) and the audit (IND-15).
- **Numeric self-scores are weak evidence** — Codex (removed) and the audit (BASE-11).
- **No-vision fallback** — Codex (one line) and the audit (BASE-06).
- **`MathTypst` quoting / outer `$` / `.select`** — Antigravity and the audit both verified
  these from ManimCat; only the audit checked the `TransformMatchingTex` limit.
- **Rejecting harness coupling** (Hermes 60-char descriptions, tool names), CE-only advice
  (monospace fonts, TeX installs), web/RAG/TTS stacks — all three.
- **Licensing**: all three identified ManimCat as AGPL and adithya-s-k's GL subtree as
  CC BY-NC-SA 4.0 and copied nothing.

Agreement here strengthens confidence in the problem, not automatically in either fix.

## 3. Unique findings

- **Codex only:** render-format layout evidence; stale-review manifests; SRT gate. All three
  verified, all real defects of the *delivery evidence*, which is the skill's core promise.
- **Antigravity only:** `DecimalNumber` morph; `say` stretch; `Text` spaces; `Sound.of`/`duck`;
  `M:SS`; failure classes; timeouts. Engine-specific and mostly verified; one regression.
- **Audit only:** invariants during motion (the one finding about mathematical *correctness* of
  animation, the skill's ground rule 3); spec-compliant frontmatter; stage-status semantics;
  2D-point crash; unseeded `random`; `m.Fal`; algorithm coverage; route fidelity.

## 4. Competing or conflicting decisions

| Mechanism | Codex | Antigravity | Recommended final behaviour |
|---|---|---|---|
| Narrative structure | remove fixed reveal; arc by viewer's question; keep discovery arc | add four named arcs; keep skeleton with 60–70 % | question → arc table; named arcs as vocabulary; no fixed percentage (AUD-43) |
| Review rubric | defect + consequence | numeric rubric unchanged | Codex |
| Stage H wording | "`--midpoints` for broad coverage" | unchanged | baseline wording + "check 3D visually" (AUD-08) |
| `render_pipeline.py main()` | `stage_render` refactor | `_run_pipeline` split + global timeout | apply Codex first (clean), then re-implement AG's parsing/classification/timeout (07) |
| SKILL.md size | −1 line | +9 lines | ≤ 200 lines: move `say`/`MathTypst` detail to references (AUD-44) |
| Failure handling for slow runs | none | timeout → "scene" | opt-in timeout → `timeout` kind (AUD-17) |

## 5. Complementary mechanisms (stronger together)

- **AUD-01 + AUD-02 + AUD-37**: inspect where you deliver (root cause), record what the render
  itself found (safety net), and make the status say so (`warn`). Each alone leaves a hole.
- **AUD-04 + AUD-07**: per-run evidence plus an explicit "unverified" state when the agent
  cannot look: both stop the manifest from claiming review that did not happen.
- **AUD-18 + Codex's per-run manifests**: a user's `M:SS` complaint maps to one run's evidence.
- **AUD-31 + e01 + AG's validator style**: invariant asserts in observers turn inspect's
  per-frame execution into a mathematical check; a validator could later warn on `Transform`
  between two `Line`s of equal length (not proposed now: too narrow).
- **AUD-19 + AUD-39 + IND-15**: a drift test is only worth having with full coverage, and the
  first run must fix what it finds.

## 6. Differences in evidence quality

| | Codex | Antigravity |
|---|---|---|
| Reproducible fixtures for its claims | yes (`variants.py`, commands, MP4 hashes) | yes for checks (`trap_scene.py` etc.) |
| Claims reproduced by this audit | 3/3 | 9 verified, 1 contradicted (drift coverage), 1 regression found (timeout), 2 unverified (FFmpeg note, Tier-3 E2E) |
| Behavioural evidence | none; failure reported plainly | claimed but not reproducible; confounded by seeded defects |
| Overstatement | low ("behavioural effects remain unmeasured") | medium ("confirmed every backticked `m.<Name>`", "verified" E2E) |
| Research breadth | narrower, precise | broader, more ManimGX-specific |

Neither documentation style was taken as evidence; each claim was weighed by what reproduced.

## 7. Cumulative effects

- **Union of both branches** (if merged naively): SKILL.md ≈ 203 lines, references ≈ 108 kB
  (+19 %), two narrative structures, numeric rubric removed by one side and still referenced by
  the other, a timeout that misclassifies, and a drift test that does not detect drift. Worse
  than a curated merge.
- **Recommended synthesis**: SKILL.md ≈ 198–200 lines (adds: one invariant line, one
  `DecimalNumber`/white-text line; removes: `say`/`MathTypst` detail to references), references
  ≈ +10 % concentrated in narration, typesetting, storytelling and QA, scripts +~250 lines with
  tests. No new dependency, no network, no harness-specific mechanism.
- **Judgment vs procedure**: the accepted instruction changes mostly *remove* fixed rules
  (reveal percentage, numeric scores) or add *decision criteria* (question → arc, animate vs
  static, route fidelity, invariants). The rejected ones add fixed numbers (opacity tiers,
  element caps). That is the line this audit drew between better judgment and more procedure.

## 8. Insights preserved from rejected or deferred items

- Hermes's numeric hierarchy (AUD-21): keep "make the subject the brightest thing" (already in
  the baseline) and the layout names; drop the percentages.
- Hermes "first-render excellence": rejected as an instruction, but the underlying point —
  plan enough that the first inspect is mostly clean — is what Stages A–E already do.
- generative-manim's benchmark: regex scoring rejected; frozen tasks, pass@k-style repeated
  runs and versioned reports kept for the behavioural suite.
- ManimCat's narration runtime: not for the core, but its rule "the audio manifest is the only
  source of truth; never silently move a cue" is the right contract for anyone adding external
  TTS.
- Yusuke710's subtitle linter: replaced by Codex's check on the real SRT (no stubs).

## 9. Overlooked by all three

- No process ran a fair behavioural comparison (AUD-41).
- Contrast/legibility on light backgrounds is caught by nothing automatic (f07); ManimGX's
  inspect does not check colour contrast. A cheap check (text colour vs background luminance
  from the scene config) is possible but was not explored.
- Stale labels after motion (f12) — the fix is guidance to attach labels with updaters, already
  partly in the baseline; no tool support.
- Long-form, multi-act production (AUD-42).
