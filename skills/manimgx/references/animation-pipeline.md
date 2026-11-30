# The production pipeline in detail

Stages A–J are a reasoning order, not paperwork. Persist an artifact only when it pays for
itself: it will be reviewed by the user, reused by a later stage, or needed to resume.

## Depth by mode

| Stage | Quick | Standard | Cinematic | Revision | Conversion |
|---|---|---|---|---|---|
| A Intent | 3 lines in chat | `planning/concept-analysis.md` | same, plus audience interview if ambiguous | the change request | what the CE scene shows |
| B Math | mental check + asserts | `planning/mathematical-verification.md` | + independent symbolic/numeric checks of every nontrivial claim | only if math changes | only if code computes math |
| C Visual concept | pick one | per beat | per beat, with alternatives considered | — | — |
| D Storyboard | — | `planning/storyboard.md` (5–8 beats) | 8–14 beats with timing budget | diff of beats | — |
| E Art/choreo | house palette | `planning/visual-style.md` optional | required, incl. camera score | keep existing | keep existing |
| F Code | `scene.py` | + `planning/scene-plan.md` | same | minimal diff | full rewrite of imports/APIs |
| G Validate | yes | yes | yes | yes | yes (ty is the converter's checklist) |
| H Inspect | default sampling | + `-t` key moments | + every transform/camera move | changed beats | all beats |
| I Draft loop | optional | 1–3 rounds | 2–4 rounds with motion strips | 1–2 rounds | 1–2 rounds |
| J Final | yes | + manifest | + manifest, contact sheet, decode check | new numbered output | yes |

## Project layout (Standard / Cinematic)

```
<project>/
├── scene.py                 # the only source of truth for the film
├── assets/                  # user-provided images, SVGs, audio (validator checks paths)
├── voice/                   # created by self.say(): cached/recorded speech
├── planning/
│   ├── concept-analysis.md
│   ├── mathematical-verification.md
│   ├── storyboard.md
│   ├── visual-style.md      # Cinematic
│   └── scene-plan.md
├── previews/                # storyboards, moments, motion strips, draft.mp4, contact sheet
├── output/                  # final.mp4 (+ .srt, final storyboard written by render)
└── manifest.json            # written by scripts/render_pipeline.py
```

Inside an existing user workspace, adapt: put the project in a new folder named for the topic
unless the user named a place. When the film is about code in an existing software repository,
read the user's files in place and write animation artifacts outside that repository (or in a
folder they chose or git ignores) so their `git status` stays clean. Never overwrite their
files; the pipeline numbers outputs (`X-2.mp4`, `manifest-2.json`) unless `--overwrite`.
Evidence belongs to its own run.

## Stage contracts (what "done" means)

- **A**: one sentence core claim; audience and what they already own; in/out of scope;
  duration (default 30–90 s Standard), aspect (16:9), narration yes/no; for each input
  image/paper: what it shows mathematically, and what must be preserved. Hard requirements
  (exact values, wording, order, prohibitions, a method or proof the user named), each with
  the phrase it came from, apart from
  defaults you chose; give them IDs that the storyboard's acceptance checks reuse.
- **B**: reverse knowledge tree with a spine; every on-screen equation written once, correct;
  every number shown computed by code; proves-vs-illustrates stated; checks recorded with
  their actual output.
- **C**: each beat names its representation and why it beats the alternatives.
- **D**: each beat has objective, math, objects, layout (which screen region), animation
  sequence, camera, text, seconds, transition. Total within ±15 % of the target duration.
- **E**: palette with semantic roles; font sizes; max simultaneous text; camera rules.
- **F**: code follows the scene plan; constants at top; shared helper functions/mobjects built
  first so repeated constructions stay consistent across beats; `assert`s for the math the
  picture relies on; deterministic.
- **G**: `validate_scene.py` OK (no errors; warnings read and either fixed or justified).
- **H**: storyboards *read*; every layout problem fixed or explained; mid-animation
  moments inspected for each transform/camera move in the beats that matter.
- **I**: draft rendered; motion strips read for the critical motion; quality rubric applied.
- **J**: final rendered at requested settings; probe ok (decode ok in Cinematic); manifest;
  report with real paths.

## Retry policy (bounded, evidence-driven)

- Fix the **earliest responsible stage**: wrong math → B (then regenerate downstream);
  confusing story → D; clutter/legibility → E/F; runtime error → F.
- Each repair must cite the evidence that triggered it (error text, storyboard panel `#n`,
  timestamp, layout problem number).
- Max 3 repair rounds for the same defect; after that, stop and report the blocker with the
  evidence and the options (simplify the visual, change representation, ask the user).
- Never "fix" a failing check by deleting the check, hiding the problem off-frame, or claiming
  a problem is intended without changing anything (inspection has no opt-out — redesign).

## Inputs that are images, sketches, papers

1. Read the image/PDF (Read tool). Transcribe the mathematics: objects, labels, equations,
   relations, what is given vs derived. Note ambiguities.
2. Decide what the animation adds: motion that reveals a relation, a construction order,
   a transformation, a parameter sweep. A static diagram re-drawn is not an animation.
3. Preserve the source's notation and orientation unless they are wrong; say when you change
   them. Recreate geometry from the math (coordinates), not by tracing pixels.
4. To show the original itself, `m.ImageMobject("assets/figure.png")` (copy it into assets/).
