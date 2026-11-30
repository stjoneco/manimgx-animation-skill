# 08 — Final recommendation

## What the skill should become

The same architecture, tightened in three places where the audit found the baseline's promises
were not fully kept, plus a modest set of engine-specific knowledge:

1. **Evidence that means what it says.** A run's manifest describes that run only (AUD-04);
   the formats actually encoded are checked and their findings recorded (AUD-01/02); a stage
   with problems is marked `warn`, not `ok` (AUD-37); a slow render is never mistaken for a
   broken scene (AUD-17 redesigned); a drift test checks every documented name (AUD-19).
2. **Mathematics that stays true while it moves.** Rigid things move rigidly; the invariants a
   picture claims are asserted in observers, and the engine checks them at every frame during
   ordinary inspection (AUD-31). This is the one new idea that serves ground rule 3 directly,
   and it costs a paragraph, not a tool.
3. **Judgment instead of fixed rules.** Replace the fixed 60–70 % reveal and the 0–1 self-scores
   with decision criteria: the viewer's question chooses the shape of the film (AUD-43), a
   user-named method is binding (AUD-38), review names the defect and its consequence
   (AUD-06), and visual checks become "unverified" when the agent cannot see (AUD-07).
4. **Engine knowledge, placed by frequency.** `DecimalNumber` counting and white-on-light text
   in SKILL.md (silent and common); `MathTypst`, `self.say` brackets, `Text` spaces,
   foreground vs fixed, 2D points in references and the validator (AUD-12–15, 27, 34).
5. **Portable by construction.** Spec-compliant frontmatter whose first 60 characters say
   what the skill is (AUD-32/33); harness-neutral wording (AUD-09).

## Why this is better than the baseline

Every accepted change either fixes a reproduced defect (C1, C2, C3, A-6 found and corrected,
A-8, BASE-09/10, `m.Fal`) or replaces a fixed rule with a criterion. Nothing adds a dependency,
a network call, a harness mechanism or an aesthetic. The always-loaded body stays at about
200 lines; reference growth is concentrated where agents look when they need it.

## What stays unchanged

ManimGX as the only engine; the installed package as API authority (ty + export check); the
five modes and A–J order; computed geometry and proves-vs-illustrates; native inspection,
mid-play sampling and motion strips; encoded-video checks, manifests and bounded repair; no
mandatory network or keys; cross-platform scripts with only the standard library.

## Simplified or replaced

- Numeric review rubric → defect and consequence (Codex).
- Fixed reveal position → question → shape table (Codex + Antigravity + audit).
- Four SKILL.md bullets → one, the rest in references (Antigravity's additions).
- Narrow drift test → full-coverage test (Antigravity's idea, corrected).
- Default timeout → opt-in timeout with its own failure kind (Antigravity's idea, corrected).

## Not ready

- **Behavioural evidence.** No process — Codex, Antigravity or this audit — measured whether
  the instruction changes improve what agents produce. The suite to do so is fixed in
  `evidence/evaluation-suite.md`. Until it runs, the instruction changes are reasoned
  recommendations.
- Long-form production (AUD-42), a contrast check (f07), FFmpeg post-processing notes (AUD-24).

## Universality

All accepted mechanisms are plain files, standard-library scripts and CLI calls. None depends
on Claude Code, Codex, Antigravity or Hermes features. The two harness-specific elements found
in the baseline (`when_to_use`, `argument-hint`) are moved toward the open spec. Agents
without image input get an explicit, honest fallback.

## Balance

- **Quality:** the integrity fixes and invariants raise the floor; the narrative criteria
  raise the ceiling only if they work in practice (unmeasured).
- **Efficiency:** SKILL.md ≤ 200 lines; validator time unchanged (0.8–1.8 s per fixture on
  every version); new checks are AST-only.
- **Creativity:** fixed aesthetic numbers rejected; divergence available on request; arcs are
  vocabulary, not templates.
- **Maintainability:** about 250 script lines with tests; the drift test and the engine-behaviour
  guard (AUD-31 test) make version upgrades fail loudly instead of silently.

## Remaining uncertainty

- Behavioural impact of instruction changes (largest).
- Whether `warn` without a non-zero exit is enough for agents to act on layout problems.
- Whether removing `argument-hint` costs anything in Claude Code.
- Whether ManimGX > 0.1.1 changes any verified behaviour (the tests should catch most).

## Readiness

**Ready to proceed to an integration branch, not to `main` directly.** Steps 1–5 of
[07](07-integration-plan.md) are mechanically ready (clean cherry-picks or whole-file
checkouts with tests). Steps 6–14 are specified but need implementation and their own tests.
Merging to `main` should wait for the §4 gates, including at least one behavioural run of
B1–B9 on the baseline and the integrated skill.
