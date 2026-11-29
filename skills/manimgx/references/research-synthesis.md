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

## 6. What the motion and review code adds

| Mechanism in Math-To-Manim | ManimGX adaptation |
|---|---|
| `src/mythos/motion/contracts.py` ties brief values to source phrases and checks the planned timing. `motion/qa.py` checks duration against the brief independently of the rendered timeline. | Carry hard requirements into the storyboard and use `--expect-duration` for a firm scene clock. Keep the existing MP4 closing-frame check separate. |
| `src/mythos/motion/qa.py` selects checkpoints inside each beat. The visual QA prompt asks for the frames used to judge an item. | Use `--contact-times` to review decoded pictures at the decision points, with both requested time and presented-frame PTS recorded for variable-rate holds. |
| `src/mythos/agents/motion-visual-qa.md` checks each brief item with expected and observed evidence. `src/astra/design.py` limits judgments to supplied evidence. | Record pass, fail or unverified for individual hard requirements. Sampled evidence cannot establish what happened in a gap. |
| `src/mythos/motion/agent.py` keeps scene versions and diffs. `motion-repair.md` directs edits to named failures. The visual-improvement design proposes a content-preservation gate. | Keep the prior numbered render and compare the changed checkpoint plus one nearby passing checkpoint that the edit could affect. A short Markdown row is enough. |
| `src/mythos/motion/pipeline.py` distinguishes unavailable QA, failed QA and a render error. | Make incomplete inspection and explicitly requested decode visible as failing stages. Continue through completed layout reports so the agent can review their findings. |
