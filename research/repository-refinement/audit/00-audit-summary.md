# 00 — Audit summary: repository refinement

| | |
|---|---|
| Shared baseline | `78460de297a3fc2ca1713cc5dc0fe62752de7d78` (= `main` when the audit started; merge base of both branches) |
| `test-codex` audited at | `644b6640f3709b35c42a50248c13902e18fdfe36` |
| `test-antigravity` audited at | `014113997bd09d13fd3e40d1b504a684248a2679` |
| Independent research committed first | `937da07` (before either branch was read) |
| Engine | ManimGX 0.1.1, Linux x86_64, GPU via Vulkan |
| Status | **Complete** for research, branch audits, deterministic validation and integration planning. **Behavioural evaluation not run** by anyone (specified for a later run) |

## Scope and method

1. Baseline re-read and tested (69 tests); 12 baseline findings.
2. Five external sources read at pinned revisions — adithya-s-k/manim_skill,
   marcelo-earth/generative-manim, Wing900/ManimCat, Yusuke710/manim-skill, Hermes
   `skills/creative/manim-video` plus its loader and authoring standards — together with the
   Agent Skills spec and re-checks of ManimGX and Math-To-Manim; 23 findings; engine claims
   tested on 0.1.1.
3. 13 seeded-defect fixtures and nine behavioural prompts with fixed scoring, committed before
   the branches were opened.
4. Each branch audited against the baseline from its diff, not its handoff; every major claim
   reproduced or tested (C1–C3, A-1…A-9).
5. Comparative analysis, finding-level verdicts (45 audit findings), integration order
   dry-run with cherry-picks.

## Overall conclusions

- **Neither branch should be merged as is; parts of both should be integrated.** Codex: three
  verified delivery-evidence defects fixed with tests, and two sound simplifications of
  instructions. Antigravity: four verified silent ManimGX traps turned into checks and
  references; also one regression and one test that over-claims.
- **Neither branch changes detection** of the 13 pre-registered defects (identical results on
  all three versions, no false positives); each improves only the defect classes it chose.
- **The most valuable discoveries:**
  1. Stale review notes copied into a new run's manifest (Codex; reproduced) — evidence
     integrity.
  2. Render-format layout findings discarded; portrait/square deliveries can ship clipped text
     with a clean report (Codex; reproduced).
  3. Motion that breaks the picture's own invariants (`Transform` shrinks a rigid rod to 1/√2
     mid-move), and the fact that `inspect` executes scene code at every frame so invariant
     asserts in observers are checked for free (audit; verified) — the only finding about
     mathematical correctness *during* motion.
  4. `DecimalNumber.animate.set_value` morphs glyphs instead of counting; `MathTypst("$…$")`
     renders literal text; bracketless `say` stretches animations (Antigravity; verified).
- **Most significant defects and risks:**
  - Antigravity's default 600 s stage timeout labels a slow but correct render as a *scene*
    defect (verified), inviting the repair loop to edit correct scenes (Medium, regression).
  - Antigravity's drift test checks 15 of 59 documented names and misses the one real error,
    `m.Fal` (Medium, false assurance).
  - Baseline (all versions): `[ok ]` printed for stages with layout problems and exit 0
    (Medium); frontmatter keys outside the Agent Skills spec (Medium, portability).
  - Merging both branches naively produces two narrative structures and a larger always-loaded
    body.

## Recommended direction

Integrate on a separate branch in the order of [07](07-integration-plan.md): Codex's four
commits by cherry-pick (clean), Antigravity's validator files whole, Antigravity's pipeline and
documentation items re-implemented with the listed corrections, then the audit's own additions
(stage status, invariants, spec-compliant frontmatter, small validator fixes, one narrative
table). Keep SKILL.md at about 200 lines. Rationale and trade-offs:
[08](08-final-recommendation.md).

## What is verified and what is not

- **Verified here:** every pipeline/validator claim used in a verdict (S in
  [06](06-audit-findings.md)); test counts; CI on three OSes for both tips; the cherry-pick order.
- **Not verified:** whether any instruction change improves agent output (no process measured
  it); the integrated code (planned, not built); the FFmpeg `fps=` note; Antigravity's
  "live E2E" sessions (no artifacts).

## Blockers and readiness

- Integration of production changes needs separate authorization (not done here).
- Before instruction changes reach `main`: run behavioural prompts B1–B9
  ([evidence/evaluation-suite.md](evidence/evaluation-suite.md)), ≥ 3 runs per version, blind
  review.
- **Readiness:** ready for an integration branch (steps 1–5 mechanically ready; 6–14 specified
  with tests); not ready for direct merge to `main`.

## Documents

[01 independent research](01-independent-research.md) ·
[02 test-codex audit](02-test-codex-audit.md) ·
[03 test-antigravity audit](03-test-antigravity-audit.md) ·
[04 comparative analysis](04-comparative-analysis.md) ·
[05 independent validation](05-independent-validation.md) ·
[06 finding register](06-audit-findings.md) ·
[07 integration plan](07-integration-plan.md) ·
[08 final recommendation](08-final-recommendation.md) ·
[09 integration record](09-integration-record.md) (branch `integrate/repository-refinement`) ·
[manifest.json](manifest.json) · [evidence/](evidence/README.md)
