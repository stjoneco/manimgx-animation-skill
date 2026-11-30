# Quality assurance (Stages G–I)

## Evidence rules

1. Only claim what you observed: name the image file and panel (`#7 t=9.9s`) or the command
   output you relied on. "Looks good" without having read the PNG is not allowed.
2. Stills do not prove motion. For motion that matters, look at a strip
   (`--sequence START:END:N` or `inspect -t a,b,c`) across the movement, or the contact sheet.
3. Inspection is sampled (play/wait endings, or the times you ask for) and its layout checks
   are 2D-only. A clean report is necessary, not sufficient.
4. Numerical evidence is not proof; captions must say "numerically"/"for these values".

## Stage G — static validation

`python3 ${CLAUDE_SKILL_DIR}/scripts/validate_scene.py scene.py` must report no errors:
syntax · `import manimgx as m` and no other Manim engine · imports available in the manimgx
environment · literal assets exist · positive durations · TeX structure (braces, command
arguments, `\begin`/`\end`, `$` pairs; manimgx-api.md pitfall 26) · `ty` type check against the
installed package. Read every warning (CE idioms, non-raw TeX, unseeded randomness) and fix or
justify it. Also run the scene's own `assert`s (they run during inspect).

## Stage H — native inspection protocol

1. `manimgx inspect scene.py Scene` → read **every** storyboard sheet (`…storyboard.png`,
   `…-2.png`, …). Fix every numbered layout problem; notes ("runs off", outside frame) are
   usually intended — confirm visually.
2. Critical moments: `render_pipeline.py --midpoints` inspects the middle of every play; add
   the middle of each camera move, the most crowded beat, the revelation and the final frame
   with `--times` (or `inspect -t t1,t2,…,end -o moments.png`).
3. 3D: storyboards at each camera stop and mid-move; layout checks don't run, so you are the
   layout checker.
4. Re-inspect after every fix (it takes about a second).
   Default sampling can pass while a collision happens *between* play endings: the test
   `tests/test_inspection_gate.py` proves it on a fixture, and that `--midpoints` catches it.
5. Deep zooms (frame width ≪ 1 unit): the crossing check pads text by a fixed 0.03 scene units,
   so it flags lines that are visibly clear. Confirm in the image; plates (opacity ≥ 0.9) on
   the text make the check (and the viewer) safe.
6. Unsure whether a move collides or reads? Sample it (`-t`, `--sequence`) before editing.

### Visual checklist (apply to each panel)

- **Math**: every label on the right object; numbers match the computation; equations
  correct and consistent across beats; shapes satisfy what is claimed (right angles, tangency).
- **Legibility**: text ≥ ~24 pt equivalent; no glyph crossed by lines; contrast; plates under
  text over geometry.
- **Composition**: nothing clipped; margins; the subject large enough to read (not a speck in
  a corner); regions consistent across beats; a zoom lands on the right region and pulls back.
- **Color**: semantic colors consistent; highlight color used only for focus.
- **Continuity**: objects keep identity/position/color; nothing pops without reason; no stale
  title or caption left behind, and no two captions overlapping mid-swap.
- **Clutter**: ≤ 2 text blocks; dim what is not the subject.

## Stage I — draft review and iteration

- Draft: `render_pipeline.py scene.py Scene` (1280×720, 30 fps). Motion strips for each
  critical motion; for Cinematic also `--contact-sheet` on the draft.
- Timing: does each beat leave time to read? Is anything rushed after a revelation? Is total
  duration within ±15 % of the plan?
- Hard requirements from Stage A: one line each with expected, observed, evidence and a
  verdict (pass / fail / unverified). The MP4 probe settles size and duration; wording, order
  and positions need encoded-video moments (`--contact-times`). What happens between sampled
  moments stays unverified.

### Classify each defect, then repair surgically

mathematics · pedagogy · API · layout · camera · timing · rendering · performance · design.
The class names the stage to repair (animation-pipeline.md): mathematics/pedagogy defects go
back to the plan; API/layout/camera/timing are code fixes; rendering/performance are settings.
A failed stage with `error_kind: "environment"` is not a scene defect: report it.

- Never fix crowding by deleting a required formula, idea or beat, or by pushing it off frame:
  change spacing, scale, camera, plates, or split the beat.
- **Timestamp-first user feedback**: when a user flags an issue at a timestamp (e.g. `1:15`),
  inspect that exact moment first (`render_pipeline.py scene.py Scene --times 1:15 --skip-draft`)
  and read the image before editing code.
- **Introspect before patching API errors**: on `AttributeError` or `TypeError`, check the
  real signature in the scene interpreter (`$PY -c "import inspect, manimgx as m; print(inspect.signature(...))"`)
  instead of guessing parameter names.
- **Anti-loop guard**: never repeat an identical failing edit; if 2–3 attempts hit the same
  error or defect, stop, re-read the evidence/API, and rethink the approach or report the blocker.
- Change only what failed. Keep the previous numbered render, then compare the same moments
  before and after the fix plus one nearby beat that passed and the edit could affect.

### Review rubric (score each 0–1; ship at ≥ 0.8 each)

| Axis | 1.0 means |
|---|---|
| Mathematics | every claim correct, computed, scoped; proves/illustrates honest |
| Pedagogy | core claim lands; one idea per beat; motion carries the argument; no unexplained symbols |
| Visual design | legible, uncluttered, consistent semantics, intentional composition and camera |
| Implementation | validator clean, deterministic, frame-rate independent, no hacks hiding problems |

Record scores with the evidence (file + panel) in the manifest's `validation_notes` for
Standard/Cinematic. A score < 0.8 names the earliest stage to repair (see
animation-pipeline.md retry policy).

## Stage J — final checks

- Final render at requested settings; `probe.ok` true (and `decode.ok` with `--decode`);
  duration ≈ inspect duration; audio present iff expected; `.srt` present iff narrated.
- Look at the 1080p contact sheet too: thin strokes, banding in glows and seams between
  curve segments can pass a 720p draft.
- Manifest written; paths reported; known limitations listed (sampled checks, numerical
  evidence, anything simplified).
