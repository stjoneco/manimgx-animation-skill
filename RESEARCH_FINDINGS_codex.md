# Math-To-Manim research findings

## 1. Scope

Read Math-To-Manim at [`0457f8c0f2e060aca6c8a15f3742f479495bed03`](https://github.com/HarleyCoops/Math-To-Manim/tree/0457f8c0f2e060aca6c8a15f3742f479495bed03), the same revision as the first pass. Research used a separate checkout read as data. Verification used ManimGX 0.1.1, its installed source and CLI help, and local renders. No upstream code, agent configuration, services or dependencies were executed.

| Area | Coverage and depth |
| --- | --- |
| Mythos | **Full** — `src/mythos/agents/*.md` (six motion and eight math/companion prompts), `charters/{math_profile,motion}.py`, `motion/{contracts,qa,pipeline,agent}.py`, `{stages,lifecycle,layout,prereq_cache,companions,scene_checks}.py` under `src/mythos/`. |
| Sol | **Full** — `src/sol/{staged,layout,astra_reviewer,validation}.py`. **Partial** — `scene_checks.py`, compared with the Mythos version. |
| Argon, Astra and Studio | **Full** — `src/argon/agents/*.md`, `src/argon/{validation,stages}.py`, `src/astra/{design,evidence,recommend,prompts}.py`, `src/studio/agents/*.md` and `src/studio/spec/expr.py`. **Partial** — `src/studio/spec/{models,compile,convert}.py`, covering references, curves, surfaces and cameras. |
| Visual-improvement environment | **Full** — `environments/m2m2_visual_improvement/README.md` and the package's `merge_patch.py` and `fixtures/provider_holdout/sol/review.json`. **Partial** — package `{dataset,micro_scenes,safety,schemas}.py` and both provider holdout folders (stage JSON fields, provenance and manifests). Parsed all 144 `data/tasks.jsonl` records for task and split counts. |
| Design and production docs | **Full** — `docs/{ARTIFACT_SCHEMAS,DOMAIN_SKILLS,EVAL_STRATEGY,MYTHOS_COMPANIONS}.md` and `docs/prompts/{astra-morse-torus,every-orbit-great-circle,score-sde-consistency}.md`. **Partial** — `docs/{HERMES_LEARNS_MANIM,JEV_DESIGN_MAP,SHOWCASE}.md` and `docs/prompts/{erdos-1038-off-white-3d,olin-off-white-3d-space,the-second-turn-mimo26}.md` for brief constraints, shot progression and review evidence. |
| Design history | **Partial** — `docs/superpowers/{plans,specs}/2026-07-23-sol-staged-agent-pipeline*.md` and `2026-07-24-prime-visual-improvement-rl*.md` for handoffs, repair scope and scoring. **Skimmed** — remaining Markdown in those two folders for related design decisions. |
| Films | **Full** — `examples/reference/limit_tangent_reference.py`. **Partial** — `examples/mythos/{grammar_reel,reverse_reasoning_tree}.py` and `examples/physics/{classical_mechanics/dzhanibekov_traitor_axis,fluid_dynamics/vortex_leapfrog,nuclear/the_valley}.py` for staging, timings, simulation and caption replacement. |
| Paper productions | **Partial** — `papers/{mahler,pi-approximations,quasi-riemann,three-frontiers}/{README.md,prompt.txt}`, available top-level JSON, and the first three films' `scene.py`. Also sampled Mahler's `production/{first-render-audit,final-render-audit,render-verification,production}.json`. |
| Tests and history | **Partial** — `tests/test_{charter,cinematic_defaults,fallbacks,motion_profile,companions,astra_design,studio_spec}.py`. **Skimmed** — `legacy/` (inventory and nested README opening) and `archive/codex-pipeline/` (inventory and CLI header). |

The motion-profile tests make source attribution and contiguous beats executable invariants. The visual-improvement task data groups six defect families by base scene (96 train, 24 validation, 24 test). Its holdout includes a review alongside the scene and stage artifacts. The RL design separately specifies relative framing, legibility, focus and pairwise preference scores, with preservation and render eligibility gates.

The films offer measurable checks. The grammar reel gives each formula term a 1.2 s reading hold. The reverse reasoning tree spends 0.75 s on each tier's highlight during its forward pass. The nuclear valley swaps one caption per formula term and reserves 2.8 s for each later terrain transition. The upstream tangent reference labels a finite secant at \(h=0.55\) as the tangent. For its own quadratic the displayed slope is 0.297 and the derivative at the anchor is 0.176. The existing ManimGX example already draws the exact tangent independently.

## 2. Adopted

| Idea and source | ManimGX adaptation and location | Verification |
| --- | --- | --- |
| Brief provenance and independent runtime, from `src/mythos/motion/{contracts,qa}.py`, `motion-brief-parser.md`, and Mahler's `scene.py` beat-clock guard | Record exact text, values and prohibitions with their origin. Map them to storyboard checkpoints. `--expect-duration` checks the native scene clock (±0.01 s) before rendering. See `SKILL.md`, `animation-pipeline.md`, `storyboard.md` and `render_pipeline.py`. | A 4.00 s scene passed a 4 s request and failed a 5 s request before encoding. The fresh Codex run tracked wording, grouping, color, static camera, silence and timing in the review. |
| Beat-relative video evidence, from `src/mythos/motion/qa.py` and `motion-visual-qa.md` | `--contact-times` samples the encoded deliverable at named times. The manifest records requested seconds and the presentation time of each visible picture. Equal sampling now uses the same selection in `render_pipeline.py`. | A two-picture, four-second hold yielded two of four panels on the base branch. It yielded all four with presented PTS `0, 0, 2, 2` after the change. An exact beat-boundary request selected the new picture. |
| Per-constraint evidence, from `src/mythos/agents/motion-visual-qa.md`, `src/astra/{design,evidence}.py` and Sol's `astra_reviewer.py` | Use one expected/observed/evidence verdict per hard item. Mark missing evidence as unverified. See `quality-assurance.md`. | The fresh Codex run opened the native storyboard and encoded contact sheet, then cited checkpoints separately from MP4 and decode measurements in its manifest. |
| Preserve the baseline during repair, from `src/mythos/motion/agent.py`, `motion-repair.md` and the environment's `schemas.py` / RL design | Keep numbered output. Compare the same target checkpoint plus a nearby passing checkpoint that the change could affect. See `animation-pipeline.md`. | A test edit shifted only the second held square. Comparison at matched times left the 1 s panel pixel-identical and changed the 2, 3.75 and 4 s panels. The Quick run's native and exact delivery contact sheets were pixel-identical after the timing correction. |
| Explicit review-stage failures, from `src/mythos/motion/pipeline.py` and the completed-artifact handoff in `src/sol/staged.py` | Treat a failed native inspect as a failed stage. Completed layout reports remain available to review. An explicitly requested full decode must run and pass on the selected MP4. See `render_pipeline.py` and `rendering-and-export.md`. | A request beyond the end returned exit 1 and an error. A completed layout report with exit 1 remained reviewable. Regression tests cover both, plus decode failure, missing decoder and successful draft decode. |

## 3. Skipped on purpose

- Mythos role sessions, Sol resume/cache orchestration, Argon provider tools and model fallback ladders require extra infrastructure. The agent already performs the stages and can preserve a small set of local artifacts.
- Mandatory repository-wide artifact schemas, prereq caches and the Studio expression/film DSL would add another representation for work already conveyed by the storyboard and Python. Reusing a prerequisite decision across audiences can change the lesson.
- Companion paper generation, Lean builds, system TeX checks, engine-specific camera idioms and alternate renderers have separate toolchains. The animation workflow retains the existing distinction between checked computations, explanations and formal proofs.
- The benchmark's RFC 7396 machine patches, OCR gates, weighted reward and pairwise judge target automated rollout evaluation. They would add dependencies and make local visual review rely on uncalibrated scores.
- Fixed palettes, fixed camera call counts and house timings can override a user's direction. Film measurements here informed the way to verify a brief, and remain specific to their source films.

## 4. Other gaps in the skill

- The native `inspect` exit status was documented too narrowly. Reproduced with `manimgx inspect held.py -t 9 -o invalid.png` on a 4 s scene. The script now checks that inspection emitted its report and stops before encoding when that report is missing.
- Explicit decode previously populated a probe field on final renders without affecting success. It now contributes a manifest stage for drafts and finals. Review arguments that require a video are rejected in inspection-only mode.
- The native MP4's closing tick is observable even on a static hold. The Quick run reported a 4.00 s scene, a 4.05 s native export and a separately checked 4.00 s delivery. Both were 384×216 on a 20 FPS track with two coded pictures and no audio. Full decode passed. All 66 CI tests passed, the seven examples validated and inspected, and the doctor rendered playable 2D and 3D clips.

## 5. Open trade-offs and risks

- Strict duration currently checks the scene clock. A request for exact container duration requires checking the delivered MP4 independently. Automatic media trimming is outside the pipeline.
- Native 2D layout diagnostics and sparse video samples have limited coverage. Inspect 3D visibility by eye and watch motion when a claim depends on what happens between frames.
- Contact sheets use optional local PyAV and Pillow. Full decode requires an available decoder. The regression suite and smoke run used Linux with the CPU Vulkan fallback. The cross-platform CI matrix covers additional environments when it runs.
