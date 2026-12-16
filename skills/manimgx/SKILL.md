---
name: manimgx
description: ManimGX animation videos (MP4) for math, science and technical ideas — plan, verify, write, inspect and render them with `import manimgx as m` (Manim CE-style API on a Rust/GPU engine). Use to animate, visualize or explain a math, physics, CS, engineering or data concept as a video, explainer, 3Blue1Brown-style film, slide-style presentation or narrated lesson; to turn equations, proofs, derivations, papers, diagrams, sketches or images into an animation; for 2D/3D scenes, graphs, surfaces, vector fields, linear maps, simulations, algorithms; to fix or improve an existing ManimGX scene or video; or to convert ManimCE or ManimGL code to ManimGX. Triggers include "animate", "make a video/animation of", "visualize", "explain … with an animation", "manim", "manimgx", "render this scene", "Fourier/eigenvector/derivative/gradient descent animation", "turn this diagram into an animation", "port my manim scene".
license: MIT (skill text and scripts); builds on the official ManimGX skill (MIT, Academa)
compatibility: Claude Code, Antigravity, Codex (or any Agent Skills runtime with shell access); ManimGX 0.1.x (tested 0.1.1) via `uv tool install --python 3.14 manimgx`; Python 3.13+; Linux/macOS/Windows.
metadata:
  tested_manimgx: "0.1.1"
  tested_on: "2026-11-30, Linux x86_64, integrated GPU via Vulkan; CI: Ubuntu, macOS, Windows"
---

# ManimGX animation production

Turn the user's idea into a correct, clear, beautiful MP4 made with **ManimGX**, and deliver
the video, its editable Python source, and (for larger work) the plan behind it.

## Ground rules

1. **ManimGX is the only engine.** Every scene starts with `import manimgx as m`. Never
   install or import `manim` (ManimCE), `manimlib` (ManimGL), Blender, Cairo, Pango, LaTeX or
   ffmpeg: ManimGX typesets (Typst) and encodes (x264) on its own.
2. **The installed package is the truth.** The API is Manim CE's *names*, not its behavior.
   Never guess a class, keyword, CLI flag or feature: check with
   `scripts/validate_scene.py` (runs `ty` against the installed package), the installed
   source, or the docs (https://manimgx.academa.ai/llms.txt). See
   [references/manimgx-api.md](references/manimgx-api.md).
3. **Correct mathematics beats attractive pictures.** Compute geometry from the math; check
   nontrivial claims numerically or symbolically; never present an illustration as a proof.
   A finite construction (n rings, strips, steps) standing for a limit must say so on screen.
4. **Evidence, not assurance.** A render that exits 0 is not a reviewed video. Look at the
   storyboard PNGs (your file/image reading tool) and mid-animation frames before claiming anything looks right.
   If you cannot view images, say so, mark visual checks "unverified" and give the user the files to look at.
5. **No external model APIs or keys** are needed. Narration with a paid voice is optional and
   needs the user's consent before any text leaves the machine.
6. **Never overwrite user files** without asking; the pipeline numbers new outputs.

## Paths and commands in this file

`${CLAUDE_SKILL_DIR}` is the folder containing this `SKILL.md`. Claude Code fills it in; in
Antigravity, Codex and other agents it stays literal, so replace it with the directory of the
`SKILL.md` you read before running a command. In Codex, use the installed skill's
absolute path so scripts resolve from any working directory. Scripts use only the Python
3.10+ standard library. Run them with `python3` (or `python` / `py` on Windows).
`$MANIMGX_PYTHON` overrides the scene interpreter.

## 0. Environment (every session, ~5 s)

```bash
manimgx --version            # tested: 0.1.1
```

Missing, failing, or a different version → run
`python3 "${CLAUDE_SKILL_DIR}/scripts/doctor.py" --render` (installs nothing; says what is
wrong). Install with `uv tool install --python 3.14 manimgx`. If the version is not 0.1.1,
follow "Version drift" in [references/troubleshooting.md](references/troubleshooting.md)
before trusting the references. `no GPU adapter` = a sandbox hides the GPU: run outside it
(ask the user). For blocked downloads or writes in a sandbox, see
[agent sandboxes](references/troubleshooting.md#agent-sandboxes-codex-and-others).

## 1. Choose a production mode

Pick from the request; say which one you chose in one line. The user can override.

| Mode | When | Stages | Artifacts |
|---|---|---|---|
| **Quick** | one idea, ≤ ~20 s, "show me", a single graph/shape/formula | A (brief) → F → G → H → J | `scene.py`, video |
| **Standard** (default for "explain/teach X") | complete short lesson, 30–90 s | A → J, draft review | + `planning/storyboard.md`, manifest |
| **Cinematic** | "cinematic", film, research visualization, complex 3D, > 90 s, multi-act | A → J at full depth, multiple inspection passes, art-direction doc | full `planning/`, manifest, contact sheets |
| **Revision** | existing scene/video to improve | read source + inspect existing (a time the user names first: `--times M:SS`) → change only what's asked → H → I → J | updated source, new numbered outputs |
| **Conversion** | user's ManimCE/ManimGL code → ManimGX | [references/compatibility.md](references/compatibility.md) audit → F → G → H → J | converted `scene.py`, list of behavior changes |

Ask the user only about decisions you cannot default (e.g. narration with a paid voice,
target audience when it changes the whole film). Otherwise assume: 1920×1080, 60 fps, 16:9,
dark background, silent, Standard mode.

## 2. The pipeline (stages A–J)

Full detail, artifact formats and retry policy: [references/animation-pipeline.md](references/animation-pipeline.md).

- **A. Intent** — learner, prior knowledge, the one *core claim* the viewer should leave with,
  scope in/out, duration, aspect, narration. Vague topic → develop an explanation first.
  Images/papers/sketches → read them and describe their math before designing.
  List hard requirements (exact values, wording, order, prohibitions, a method or proof the
  user named) apart from your own defaults; each becomes an acceptance check. Template: [templates/concept-analysis.md](templates/concept-analysis.md).
- **B. Mathematics** — reverse knowledge tree from the core claim to what the audience owns;
  definitions, assumptions, equations, invariants, edge cases, misconceptions; verify with
  numbers/sympy. [references/mathematical-reasoning.md](references/mathematical-reasoning.md),
  [templates/mathematical-verification.md](templates/mathematical-verification.md).
- **C. Visual concept** — pick what the viewer must notice. Hold references still and animate
  the change that makes the claim visible. [references/visual-storytelling.md](references/visual-storytelling.md).
- **D. Storyboard** — beats with objective, on-screen objects, layout, animation, camera,
  text, timing, transition. Put the answer where the viewer has enough evidence to see why.
  [templates/storyboard.md](templates/storyboard.md).
- **E. Art direction & choreography** — semantic color identities, type sizes, composition,
  camera grammar, pacing. [references/art-direction.md](references/art-direction.md),
  [references/scene-choreography.md](references/scene-choreography.md),
  [templates/visual-style.md](templates/visual-style.md).
- **F. Implementation** — [templates/scene-plan.md](templates/scene-plan.md) maps beats to code.
  Write typed, deterministic, frame-rate-independent code; module-level constants for
  palette and geometry; `assert` the math the picture depends on, including invariants of
  moving objects inside their `always_redraw` builders (inspect runs them every frame). Topic references:
  [typesetting](references/mathematical-typesetting.md),
  [geometry & graphs](references/geometry-and-graphs.md),
  [3D](references/three-dimensional-scenes.md),
  [simulations & updaters](references/simulations-and-updaters.md),
  [narration & audio](references/narration-and-audio.md).
- **G. Static validation** — `python3 "${CLAUDE_SKILL_DIR}/scripts/validate_scene.py" scene.py`
  (syntax/compile, forbidden engines, `m.X` against the installed exports (offline), TeX braces,
  command arguments, `\begin`/`\end` and `$` pairs, `MathTypst` `$`, `self.say` brackets,
  `DecimalNumber` animation, 2-number points, unseeded randomness, keywords the installed
  version ignores, missing packages/assets, CE/GL idioms, `ty` type check). Fix all errors;
  read every warning.
- **H. Native inspection** — `manimgx inspect scene.py Scene` → read every storyboard sheet;
  then the middle of every play (`render_pipeline.py --midpoints`) and `-t` moments for camera
  moves and crowded beats. Exit 1 = layout problems *or* a scene error: read the output; a
  pipeline stage marked `[warn]` found problems and is not a pass. 3D gets no layout checks:
  check it visually. [references/quality-assurance.md](references/quality-assurance.md).
- **I. Draft & iterate** — draft at the delivery aspect; review motion
  with `--sequence START:END:N` strips; fix the smallest cause without deleting required math,
  then re-check that moment and its neighbours. `error_kind` other than `"scene"`
  (environment, resource, timeout) → report or change settings, don't edit the scene. Bounded: stop and report after 3 rounds on the same defect.
- **J. Final & deliver** — final render (default 1920×1080/60), playable-MP4 probe, manifest,
  open it if asked, report paths. Firm runtime → `--expect-duration`; check named moments of
  the encoded video with `--contact-times`. [references/rendering-and-export.md](references/rendering-and-export.md).

## 3. Commands

```bash
S="${CLAUDE_SKILL_DIR}/scripts"
python3 "$S/validate_scene.py" scene.py                         # static checks + ty
manimgx inspect scene.py MyScene                              # storyboard + timeline + 2D layout
manimgx inspect scene.py MyScene -t 2.5,7.25,end -o moments.png
python3 "$S/render_pipeline.py" scene.py MyScene --midpoints    # validate, inspect (+ play middles), 720p30 draft
python3 "$S/render_pipeline.py" scene.py MyScene --sequence 10:13:6   # motion strip
python3 "$S/render_pipeline.py" scene.py MyScene --final --project DIR --contact-sheet 6 --decode
python3 "$S/render_pipeline.py" scene.py MyScene --final --skip-draft --contact-times 2,5.5,9
python3 "$S/doctor.py" --render                                 # environment proof
```

`manimgx render`'s `-o` is resolved against the **current directory**, and storyboards,
`.srt` subtitles and the video land beside the output. Pass absolute paths or use the pipeline.

## 4. ManimGX facts that most often bite

- Frame is 14.2 × 8 units (16:9); keep content within x∈[−7,7], y∈[−4,4] and leave margins.
  Tall 9:16 is 8 × 14.2: design inside the central 8 × 8 square to support both.
- Time passes only in `self.play(...)` and `self.wait(...)`; `self.add` shows instantly.
- `import numpy as np` yourself. Scenes run in the **manimgx tool environment** (numpy,
  pillow, networkx, svgelements, skia-pathops only). Anything else (scipy, sympy…) must be
  added with `uv tool install --python 3.14 manimgx --with scipy` or computed with numpy.
- LaTeX is translated to Typst: no `\usepackage`, `\def`, TexTemplate. Raw strings always.
  `{{…}}` around anything containing braces is split wrongly on 0.1.1: pass separate strings
  (or `m.MathTypst` named groups for colouring, not derivations: mathematical-typesetting.md).
- `Transform` interpolates points: a rigid shape moved between two states shrinks on the way.
  Move rigid things with `Rotate`/`shift` or one tracker (geometry-and-graphs.md).
- Never `Transform` text into other text: it garbles both mid-swap. Swap captions with `FadeOut(old)`
  then `FadeIn(new)`; use `FadeTransform` between dissimilar shapes.
- `DecimalNumber.animate.set_value` morphs digit shapes: use `m.ChangeDecimalToValue`. Text
  defaults to white even on a light background: set a dark `color` explicitly.
- Render sizes must be even (`-r 1280x720`); the MP4 lasts the scene rounded up to the frame
  grid plus one closing frame, and holds are stored as long frames.
- 3D text: `self.add_fixed_in_frame_mobjects(mob); self.remove(mob)` then animate it in;
  give text a dark plate (`BackgroundRectangle`) because surfaces and axes can draw across it.
- `always_redraw` + `FadeIn`, `Indicate` on scattered groups, curves on surfaces: see
  manimgx-api.md pitfalls 2–3 and three-dimensional-scenes.md.
- Inspection samples play/wait endings only, checks 2D only, and exits 1 for layout problems
  (notes don't count) **and** for scene errors. A collision *during* a move passes default
  inspection: use `--midpoints` and `-t` moments for every important motion. There is no
  "intentional overlap" opt-out: redesign (fills behind text, dimming) instead of crossing
  glyphs with strokes.
- **Stroke widths scale with camera zoom** (a 4 px line is ~120 px at 30× zoom): for deep zooms
  set widths from `frame.width` (pattern in `examples/derivative_of_sine.py`). A `MathTex`
  fraction bar is a stroke too, and `DecimalNumber.set_value` fails after heavy down-scaling:
  rebuild such readouts per frame with `always_redraw`.
- Inspect treats a plate as hiding lines only at **opacity ≥ 0.9**: `add_background_rectangle(opacity=0.9)`
  (its default 0.75 fails), or a separate `BackgroundRectangle(fill_opacity=0.9, buff≥0.04)` drawn
  before the text (it must cover the text plus 0.03 units). At deep zoom that fixed 0.03 *world*
  padding reports crossings that are not visible; plates fix both the risk and the noise.

## 5. Deliver

Report, concisely: what the animation shows and the mode used; the final video path (and
draft/storyboard/contact-sheet paths for Standard/Cinematic); the source path; what was
verified (math checks, inspection results, which images you actually looked at, probe/decode
result); and any limitations. Open the video only if asked (`xdg-open`/`open`).

## Resources

- References: [research synthesis](references/research-synthesis.md) ·
  [provenance](references/source-provenance.md) · [troubleshooting](references/troubleshooting.md)
- Templates: `templates/` (concept analysis, mathematical verification, storyboard, scene
  plan, visual style, production manifest)
- Tested examples (`examples/`, each renders clean at 1080p60): `geometric_proof.py`
  (Euclid's shear proof), `animated_function.py` (secant → tangent), `linear_transformation.py`
  (matrix moves the plane), `three_dimensional_surface.py` (saddle, camera grammar, lights),
  `equation_derivation.py` (geometric series by cancellation), `physical_simulation.py`
  (RK4 pendulum vs small-angle model), `derivative_of_sine.py` (a full Standard-mode film from
  the prompt "why is the derivative of sin x cos x": planning → microscope zoom tied to dθ →
  honest finite-step check). Read the closest one before writing a new scene.
- Tests (re-run after upgrading ManimGX): `uv run -q --no-project --with pytest --with pyyaml python -m pytest "${CLAUDE_SKILL_DIR}/tests"`.

Builds on the official ManimGX agent skill (academa-labs/manimgx `skills/manimgx`, MIT) and
on architectural ideas from HarleyCoops/Math-To-Manim (MIT); see provenance.
