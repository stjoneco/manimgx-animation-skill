# Storyboard — {{title}}

Target duration: … s · Beats: … · Revelation at beat … (~…% of runtime)
Screen regions: stage = …, panel = …, card = …, caption = …

<!-- One block per beat. One new idea per beat. Each beat opens with the question the previous one planted. -->

## Beat 1 — {{name}} (≈ … s)
- **Opening question**: …
- **Objective**: the viewer now sees/knows …
- **Math**: … (equation ids from the verification doc)
- **Objects** (stable names): `triangle`, `label_a`, …
- **Layout**: … in stage (left), … in panel (right)
- **Animation sequence**:
  1. `Create(triangle)` 1.2 s
  2. `LaggedStart(Write(labels))` 1.6 s
  3. hold 0.6 s
- **Camera**: static | ZOOM_IN on … | TILT_3D phi … | ORBIT rate …
- **Text / LaTeX on screen**: `r"a^2 + b^2 = c^2"`; caption "…" (≤ 14 words)
- **Narration** (optional): "… [bracketed words] …"
- **Transition → next**: … (what carries over, what leaves)

## Beat 2 — …

…

## Timing budget
| beat | planned s | cumulative |
|---|---|---|
| 1 | … | … |

## Acceptance checks for the rendered film
For a constrained brief, give each hard requirement an ID and a checkpoint or a metric.
Record the expected result, observed result, evidence, and pass/fail/unverified verdict
after review. Keep hard requirements separate from art direction defaults.

- [ ] e.g. "the two rectangles exactly fill the hypotenuse square at the end of beat 4"
- [ ] e.g. "no text crossed by lines in any storyboard panel"
- [ ] e.g. "every zoom-in has a pull-back"
