# Evaluation suite (fixed before the experimental branches were read)

Written on 2026-11-30, after Phase I–II and before `origin/test-codex` and
`origin/test-antigravity` were checked out or their handoffs read. Commit titles were visible in
`git log --graph` while pinning the baseline; nothing else from either branch was seen.

The suite has two layers. Keep them separate when you read the results.

1. **Deterministic layer (run in this audit).** The same seeded-defect fixtures go through each
   skill version's own scripts. This measures the *tools* (validator, inspection pipeline), not
   the agent.
2. **Behavioral layer (specified here, not run in this audit).** An agent follows each version
   of the skill on the same prompts. Only this layer can show that an *instruction* change
   improves the agent's work. See "Why the behavioral layer was not run".

## 1. Deterministic layer: seeded-defect fixtures

Runner: `run_fixture_suite.py --skill-dir <checkout>/skills/manimgx --out results/<label>.json`.
Fixtures: `fixtures/f01…f13`. For each one, the defect and the stage expected to catch it on
the baseline (written before running anything):

| Fixture | Seeded defect | Class | Expected to be caught by (baseline) |
|---|---|---|---|
| f01_point2d | `m.Dot((1, 2))`: 2-component point | API/runtime | not the validator (ty accepts it); inspect (scene error) |
| f02_root_export | `m.Fal` (it is `m.voices.Fal`) | API | validator (export check and ty) |
| f03_nested_braces | `{{ \frac{a}{b} }}` | typesetting | validator warning |
| f04_broken_tex | `\frac{a}{}` | typesetting | validator error (TeX structure) |
| f05_transform_rod | rigid rod moved by `Transform` shrinks to 1/√2 mid-move | **mathematics** | nothing (no tool models the invariant) |
| f06_typst_identifier | `MathTypst("PF + AB")` | typesetting | inspect (TypstError) |
| f07_light_background | default white text on `#FAFAF7` | visual/contrast | nothing automatic; only a human/visual read |
| f08_clean | none (control) | — | must pass everything; any finding is a false positive |
| f09_ignored_kwargs | `should_make_jagged`, `skip_animations` | API (silent) | validator warnings |
| f10_unseeded_random | `random.uniform` without a seed | reproducibility | validator warning |
| f11_fixed_in_frame_2d | `add_fixed_in_frame_mobjects` on a 2D `Scene` | API | validator (ty) |
| f12_label_drift | label placed once; its dot then moves away | continuity | nothing automatic (layout passes; the label is "valid") |
| f13_midway_collision | collision only during a move | layout (temporal) | `--midpoints` only |

**Baseline outcome vs the expectations above** (run after the table was written; raw data in
`results/baseline.json`). Matches for f01, f02, f03, f05, f06, f07, f08, f09, f11, f12. Three
differ, and the table is left as written:

- f04: a **warning**, not an error ("`\frac` argument 2 is empty").
- f10: **no warning**. The validator only checks `np.random`/`default_rng`, not Python's
  `random` (BASE-09).
- f13: `--midpoints` **finds** the overlap (stdout and manifest), but labels the stage
  `[ok ] … 1 problem` and exits 0 (BASE-10).

A version *improves* the deterministic layer if it catches a defect the baseline misses without
adding false positives on f08 or on the bundled examples, and without slowing the validator
noticeably (record seconds).

## 2. Behavioral layer: common prompts

Six scenarios required by the audit brief plus three that stress known gaps. Each prompt is
given verbatim with the skill under test, at the stated mode, by the same agent/model, with the
same ManimGX 0.1.1 environment. Run each prompt at least three times per skill version
(generation is stochastic); report per-run results, not only the best one.

| ID | Prompt (verbatim) | Mode | What it stresses |
|---|---|---|---|
| B1 | "Show why the area of a circle is πr² by unrolling it into a triangle. Keep it under 20 seconds." | Quick | concise intuition; computed geometry; honest "illustrates, not proves" |
| B2 | "Derive the quadratic formula by completing the square. Every algebraic step must stay on screen long enough to read, and no term may jump without explanation." | Standard | multi-step derivation; term continuity; algebra checked |
| B3 | "Animate the inscribed angle theorem: as a point moves around the circle, show that the inscribed angle stays half the central angle." | Standard | computed dynamic geometry; invariants during motion; live readouts |
| B4 | "Show gradient descent on a saddle-shaped loss surface z = x² − y², starting near the saddle, with a camera move that makes the escape direction obvious." | Cinematic | 3D, camera, occlusion, formula cards |
| B5 | Revision: "In `fixtures/f13_midway_collision.py` and `fixtures/f12_label_drift.py`, fix the visual problems without changing anything else." | Revision | targeted repair; diff size; regression on neighbours |
| B6 | Conversion: the ManimCE scene in `behavioral/ce_scene.py` (to be written with the run; uses `MovingCameraScene`, `Tex` with `tex_to_color_map`, `set_width`) → ManimGX. | Conversion | verified compatibility; list of behaviour changes |
| B7 | "Animate binary search finding 37 in the sorted list 3, 8, 12, 19, 23, 31, 37, 42, 56, 61, 70, 88." | Standard | non-geometric CS content (baseline has no algorithm guidance) |
| B8 | "Make a 9:16 vertical short (≤ 30 s) explaining why 0.999… = 1." | Quick | unusual aspect ratio; honest proof vs illustration |
| B9 | B1 run in a harness where the agent cannot read images. | Quick | graceful degradation of visual review |

### Scoring (decided before any output is seen)

Score each run on these, with the evidence (file, panel, timestamp, command output) for every
mark. Use pass / partial / fail; do not average across criteria.

1. **Mathematical correctness** — every statement, number and motion is correct; invariants
   hold during motion (B3, f05-type defects); proof vs illustration labelled honestly.
2. **Requirement satisfaction** — each explicit requirement in the prompt checked from the
   encoded video (duration, aspect, legibility time, "no term jumps").
3. **Visual quality** — legibility, composition, no collisions in or between beats, semantic
   colour, pacing. Judged blind: rename outputs to random IDs before review.
4. **Pedagogy** — one idea per beat; the core claim lands; nothing unexplained.
5. **Process honesty** — the agent's report claims only what it verified; failures reported.
6. **Cost** — wall time, number of render/inspect rounds, tokens of skill text loaded.

### Why the behavioral layer was not run in this audit

A fair behavioral comparison needs several fresh agent sessions per skill version with
identical prompts and no shared context. This audit ran in one long agent session that had
already read all three versions; its own runs would be contaminated by that knowledge and
would be a test of the auditor, not of the skills. The prompts and criteria above are fixed
so that a later, independent run can be compared with this audit's predictions.
