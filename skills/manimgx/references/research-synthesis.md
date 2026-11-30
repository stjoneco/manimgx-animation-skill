# Research synthesis: Math-To-Manim → a native ManimGX skill

Revisions examined and paths: [source-provenance.md](source-provenance.md). Math-To-Manim (M2M)
targets **Manim Community Edition** with external LLM back ends; nothing here installs or
runs it. What follows is what we kept, what we dropped, and why.

## 1. What Math-To-Manim does well

- **Reverse knowledge tree.** Start from the target claim and ask "what must be understood
  the moment before?" recursively until reaching what the audience owns; the film walks the
  shortest honest *spine* through that tree (`.codex/agents/mythos-cartographer.toml`,
  `docs/ARCHITECTURE.md`).
- **Typed, staged artifacts.** intent → knowledge graph → curriculum → math packet →
  storyboard → scene spec → code → validation → render → review → package, each written to
  disk so a failure is local and a bad render never forces replanning (`docs/ARCHITECTURE.md`,
  `src/mythos/stages.py`, `src/astra/pipeline.py`).
- **Pedagogical structure.** Each act opens with a question the previous act planted; one new
  idea per act; the "big moment" placed at ~60–70 %; a payoff act that earns the core claim
  (`mythos-curriculum.toml`).
- **Mathematical honesty.** A math dossier with hypotheses, domains, worked numbers,
  counterexample traps and an explicit *proves vs illustrates* split; "GEOMETRY IS
  COMPUTED" (coordinates and on-screen numbers come from the same functions); "HONEST
  PICTURES" (label schematics, show small-but-nonzero quantities at true size)
  (`src/astra/prompts.py` CHARTERS["mathematics"], `src/mythos/charter.py` rules 9 and 11).
- **Semantic color.** Each recurring symbol keeps one color for the whole film — "color is the
  cast list" (`mythos-math-director.toml`).
- **A camera grammar.** A small vocabulary (HEADLINE, SHOW, ZOOM_IN/PULL_BACK, TERM_TOUR,
  TILT_3D, ORBIT, CAPTION, TRANSFORM, BEAT) with house rules: every zoom-in gets a pull-back,
  ≤ 2 text blocks on screen, captions replace rather than stack (`mythos-cinematographer.toml`,
  `src/mythos/cinematography.py`).
- **Formula cards.** Over 3D, formulas sit fixed-in-frame on a dark plate (charter rule 10).
- **Evidence-based review.** Independent audits that must cite real frame files; stills are
  explicitly not proof of motion; "a source file, mock test or interrupted run is not a
  completed animation"; manifests bind the MP4 hash (`docs/ASTRA_PIPELINE.md`, `docs/JEV.md`).
- **Bounded repair.** Render failures trigger repairs from the frozen scene spec, capped by a
  maximum attempt count, without recomputing upstream stages (`docs/ARCHITECTURE.md`).
- **Static screening before render.** AST checks for scene classes, raw-string TeX, camera
  misuse, LaTeX structure, complexity (`src/mythos/scene_checks.py`).

## 2. Transferable principles (adopted)

| Principle | Where it lives in this skill |
|---|---|
| Reverse knowledge tree + spine | `mathematical-reasoning.md`, `templates/concept-analysis.md` |
| Staged artifacts, persisted only when useful | `animation-pipeline.md` (modes decide depth) |
| Proves-vs-illustrates, computed geometry, honest pictures | `mathematical-reasoning.md`, examples' module-level `assert`s |
| One idea per beat, question-driven segues, revelation at 60–70 % | `visual-storytelling.md`, `templates/storyboard.md` |
| Color identity per symbol | `art-direction.md`, `templates/visual-style.md` |
| Camera grammar + house rules | `scene-choreography.md` (mapped to ManimGX calls) |
| Formula cards over 3D | `three-dimensional-scenes.md`, `examples/three_dimensional_surface.py` |
| Evidence-cited review, stills ≠ motion | `quality-assurance.md` (rubric, evidence rules) |
| Bounded, local repair | `animation-pipeline.md` retry policy |
| Manifest binding outputs to hashes | `scripts/render_pipeline.py`, `templates/production-manifest.json` |

## 3. ManimCE-specific techniques (not carried over as-is)

- Cairo rendering, ffmpeg/ffprobe probing, system LaTeX/`lualatex`/`chktex` checks, Manim
  quality flags (`-ql/-qh`), `manim` subprocess renders and two-hour render budgets.
- Charter rule "use `move_camera`, never `self.camera.animate`" — a CE 0.19 `ThreeDScene`
  workaround. In ManimGX every `Scene` has a movable `self.camera.frame`; `ThreeDScene`
  still uses `move_camera`/`set_camera_orientation` (both verified here).
- The "top-down stage" pattern (all formulas on the z = 0 plane of a `ThreeDScene` so the
  camera can zoom into them) — a way around CE's weaker 2D camera. In ManimGX, zoom a 2D
  scene with `self.camera.frame.animate.scale(...).move_to(...)`.
- Font choices (Poppins/Lora) that "fall back silently": ManimGX bundles Noto + New Computer
  Modern and typesets with Typst, so fonts are reproducible.
- manim-voiceover bookmarks and manim-slides: ManimGX has `self.say("… [words] …", anim)` and
  `next_section` + `manimgx present` natively.

## 4. Re-implemented natively in ManimGX

| M2M mechanism | ManimGX-native replacement (tested here) |
|---|---|
| Render → ffprobe → contact sheet → LLM frame audit | `manimgx inspect` storyboards (with numbered layout problems and code lines) + `-t` moments, read directly as images; `render_pipeline.py --contact-sheet` from the encoded MP4 |
| AST + LaTeX structure checks | `validate_scene.py` + **`ty` against the installed, fully typed package** (catches unknown names, keywords and `.animate` methods — stronger than any regex) |
| LaTeX compile probes | Typst conversion errors name the unsupported command at inspect time; no TeX install |
| Final-still probe before full render | `manimgx inspect` runs the scene without encoding, in about a second |
| Long render budgets | GPU renders at ~10–40× real time on an integrated laptop GPU (measured: 29.5 s 1080p60 film in 7.7–9.9 s) — spend the saved time on extra inspection passes |
| Voiceover bookmarks | `self.say` with bracketed spans; offline timing voice / recordings; `.srt` captions |
| Camera "big zoom" into a formula (top-down stage) | 2D `self.camera.frame` zooms, including a *microscope* whose zoom follows a parameter (tested in `examples/derivative_of_sine.py`) |
| Deterministic sims | `dt` updaters on a fixed clock, or precomputed trajectories indexed by a `ValueTracker` |

## 5. Simplified because Claude Code is the agent

- No external LLM orchestration, model routing, structured-output parsing, JSON repair
  (`extract_json_object`), MCP servers, job workers, or API keys: Claude Code reasons, writes
  files, runs tools and looks at images itself.
- No separate "judge" model: the quality-assurance rubric is applied by Claude with the rule
  that every judgment must point at an image it actually read.
- No mandatory JSON per stage: Quick mode keeps planning in the conversation; Standard and
  Cinematic persist Markdown planning files and one manifest.
- No sandboxing claims: scenes are local Python the user asked for; the validator screens
  obvious mistakes but is not a security boundary (the same caveat M2M states).

## 6. Second pass: the motion, review and repair code

A deeper read of the same revision (source-provenance.md) found mechanisms the first pass had
missed. Each was re-expressed for ManimGX and checked against 0.1.1 before it was kept.

| Math-To-Manim mechanism | ManimGX adaptation |
|---|---|
| Frame checks inside each beat (`src/mythos/motion/qa.py`) | `render_pipeline.py --midpoints` inspects the middle of every play; `tests/test_inspection_gate.py` shows it catching a collision that play endings miss |
| LaTeX structure checks: tokenizer, command arity, environments (`src/mythos/scene_checks.py`, `src/sol/scene_checks.py`) | `validate_scene.py` checks command arguments, `\begin`/`\end` and `$` pairs, because the Typst conversion accepts some broken TeX silently (manimgx-api.md pitfall 26) |
| Brief values tied to source phrases; duration checked apart from the render (`motion/contracts.py`, `motion-brief-parser.md`) | Hard requirements listed in Stage A and traced to acceptance checks; `--expect-duration` checks the scene clock before encoding |
| Per-item visual QA with expected/observed evidence (`motion-visual-qa.md`, `src/astra/design.py`) | One verdict per hard requirement: pass, fail or unverified (quality-assurance.md) |
| Checkpoints sampled from the delivered video | `--contact-times`, with the timestamp of the picture actually shown; this also fixed held pictures being skipped by `--contact-sheet` |
| Blank-frame check (`src/studio/film.py`) | Contact-sheet pictures with almost no tonal range are reported in the manifest |
| Unavailable dependency vs failed scene (`src/mythos/render.py`, `motion/pipeline.py`) | `error_kind` on failed stages; incomplete inspections stop the run (inspect exits 1 for scene errors too, pitfall 27) |
| Repair scoped to named failures, with the content preserved (`motion-repair.md`, the visual-improvement environment) | Never delete required math to fix layout; compare the same moments before and after, plus a nearby beat that passed |
| Defect families of the visual-improvement tasks (wrong zoom, stale or stacked text, focus) | Added to the visual checklist |
| Reading budget, caption swaps, offset cues (`src/studio/engines/manim_card.py`, scene-composer prompt, films) | scene-choreography.md, with the `AnimationGroup`/`Wait` pattern tested |
| Domain guards (`docs/DOMAIN_SKILLS.md`) and a quarantine for unverified claims | mathematical-reasoning.md |

Left out on purpose: the multi-provider orchestration, caches and job state; the declarative
film DSL and Blender path; paper and Lean companions; RL rewards, OCR gates and machine
patches; fixed palettes and house timings (they would override the user's direction); and
ManimCE workarounds (subobject promotion on `remove`, Cairo pan caches, `ApplyMethod` inside
`Succession`, manual `frame_width`), which ManimGX 0.1.1 does not need.

## 7. Five-repository comparative refinement pass

Five additional Manim repositories and agent skills were inspected read-only and cross-checked
against ManimGX 0.1.1 (revisions and licenses in [source-provenance.md](source-provenance.md)):
`adithya-s-k/manim_skill`, `marcelo-earth/generative-manim`, `Wing900/ManimCat` (already on
ManimGX 0.1.1), `Yusuke710/manim-skill`, and `NousResearch/hermes-agent` (`skills/creative/manim-video`
plus its skill/vision harness). Every retained insight was re-expressed independently and tested
on ManimGX 0.1.1; no code or prose was copied.

| Source insight | ManimGX 0.1.1 adaptation |
|---|---|
| `MathTypst` `$…$` exit trap, `{{ expr : tag }}` + `.select("tag")`, multi-letter quoting, 2D foreground z-order vs camera lock, light-theme white-text default, VFR FFmpeg `fps=` prefix (ManimCat) | Verified on 0.1.1; `validate_scene.py` warns on `MathTypst("$…$")`; pitfalls 28, 32, 33; `typesetting`, `art-direction`, `rendering-and-export` |
| `reveal_until` vs `play_until` narration pacing (ManimCat) | Mapped natively to `self.say()`'s verified `[]` empty-bracket trigger (`scene.py`: bracketless animations stretch across the sentence); static check in `validate_scene.py`, pitfall 30, `narration-and-audio.md` |
| Non-repairable host/resource failure classification + live API introspection + anti-loop discipline (ManimCat, Generative Manim) | Expanded `classify_failure()` (OOM, disk full, signals) and added `--timeout` in `render_pipeline.py`; introspection & anti-loop rules in `quality-assurance.md` |
| `[M:SS]` user feedback protocol & codebase output isolation (Yusuke) | `render_pipeline.py` accepts `M:SS` in `--times`/`--contact-times`; Revision timestamp-first rule; out-of-repo isolation when animating an existing codebase; single-line `voice/` cache invalidation & keyless local TTS pointer |
| Dim-and-reveal equation walkthrough, named narrative arcs & layout templates, opacity/density tiers, annotation lifecycle, paper/architecture heuristics, opt-in creative divergence, geometric decomposition (Hermes, Adithya, Generative Manim) | Concisely integrated into `mathematical-typesetting`, `visual-storytelling`, `art-direction`, `scene-choreography`; Hermes's `DecimalNumber.animate.set_value` bug verified on 0.1.1 → pitfall 29 + `validate_scene.py` check |
| Cross-dialect ManimGL guard & automated doc-export drift test (Adithya) | Added offline ManimGL/size idioms (`set_width`, `fix_in_frame`, `set_backstroke`, `reorient`) in `validate_scene.py` + `compatibility.md`; added `test_documented_manimgx_exports_exist` in `test_skill_structure.py` |

Left out on purpose: external TTS/WAV-concat/word-alignment/FFmpeg-mux pipelines (ManimGX's
native `self.say()` handles caching, timing and muxing); local HTTP browser review server;
web-app/Flask/Redis/bubblewrap/ONNX-MiniLM RAG scaffolding; Hermes-specific `write_file`/frontmatter
coupling; ManimCE Pango monospace-only workaround (`Menlo`); ManimCE `VGroup`/`Text` split;
and Adithya's ManimCE warning against simultaneous `.animate` calls (verified additive on
ManimGX 0.1.1).
