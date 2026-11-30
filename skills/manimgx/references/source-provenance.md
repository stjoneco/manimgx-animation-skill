# Source provenance

Researched on 2026-11-27 from read-only shallow clones. Nothing from either repository is
imported or executed by this skill.

## ManimGX — the engine (runtime dependency)

- Repository: https://github.com/academa-labs/manimgx
  commit `1fb4dd7327bf5ed7d0c40d022c05cb816455ae1d` (2026-10-23), tags `v0.1.0`, `v0.1.1`.
- Installed and tested: **manimgx 0.1.1** from PyPI (latest on PyPI at research time) via
  `uv tool install --python 3.14 manimgx`; Python 3.14.8; numpy 2.5.5.
- Read: `README.md`, `AGENTS.md`, `skills/manimgx/SKILL.md`, `docs/content/user-guide/*.md`
  (quickstart, the-basics, animations, positions, mobjects, graphs, text-and-math, updaters,
  camera-and-3d, sound-and-voice, rendering, coming-from-manim-ce),
  `docs/content/reference/camera-and-3d/*.md`, `examples/lorenz_attractor.py`,
  https://manimgx.academa.ai/llms.txt (fetched 2026-11-27).
- Installed source consulted: `manimgx/__init__.py` exports (531 public names),
  `scene.py` (`say`, `speech`), `audio/sound.py` (`Speech`, `Voice`, `estimate`),
  `cli/diagnostics.py` (layout rules: what is a problem vs a note; the 0.9 plate opacity and
  0.03-unit padding), `rendering/feed.py` and `scene.py` (3D projection, `focal_distance`),
  `_engine.pyi` (`adapter_info`, `mitex_math`, `mitex_text`), signatures via
  `inspect.signature` for every API used in the examples.
- License: ManimGX's own code MIT; native wheels GPL-3.0-or-later as a whole (x264); see the
  repository's `LICENSE`, `LICENSE-THIRD-PARTY`. Videos you render are your own output.

### What this skill takes from the official skill (`skills/manimgx/SKILL.md`, MIT)

Its workflow skeleton and guidance are preserved and expanded: install via `uv tool`;
`import manimgx as m`; author in `construct`; time advances only through `play`/`wait`;
compose placement with `VGroup`/`next_to`/`arrange`/`to_edge`; `Text` for prose, raw-string
`MathTex` for math; `ValueTracker` + derived geometry; updaters use elapsed time, not frame
counts; `ThreeDScene` for 3D; `inspect` then draft `render -r 1280x720 --fps 30 -o draft.mp4`;
look at storyboards; inspections are sampled and 3D has no layout checks; review motion, not
only stills; deliver video path + source. Copyright (c) Academa; MIT License.

## Math-To-Manim — architecture reference only (not a dependency)

- Repository: https://github.com/HarleyCoops/Math-To-Manim
  commit `0457f8c0f2e060aca6c8a15f3742f479495bed03` (2026-11-22).
- Read: `README.md`, `CLAUDE.md`, `AGENTS.md`, `.claude/settings.json`, `.codex/config.toml`,
  `.codex/agents/mythos-{intent,cartographer,curriculum,math-director,cinematographer,scene-composer}.toml`,
  `docs/ARCHITECTURE.md`, `docs/ASTRA_PIPELINE.md`, `docs/JEV.md`, `docs/manifest-schema.md`,
  `src/astra/prompts.py`, `src/mythos/charter.py`, `src/mythos/cinematography.py` (palette,
  grammar), `src/mythos/scene_checks.py` (`validate_manim_code_report`), `src/mythos/layout.py`,
  `src/mythos/companions.py` (header), `src/neon/charter.py`, `src/neon/tools.py` (tool list).
- Second, deeper pass (2026-11-28, same commit; done independently in Antigravity and Codex,
  then cross-checked against ManimGX 0.1.1): `src/mythos/agents/*.md` (motion and math
  prompts), `src/mythos/charters/`, `src/mythos/motion/{contracts,qa,pipeline,agent}.py`,
  `src/mythos/{stages,lifecycle,layout,prereq_cache,companions,scene_checks,render}.py`,
  `src/sol/{staged,scene_checks,layout,astra_reviewer,validation}.py`, `src/argon/` (prompts,
  `validation.py`), `src/astra/{design,evidence,recommend}.py`, `src/studio/` (spec, prompts,
  `film.py`, `engines/manim_card.py`), `environments/m2m2_visual_improvement/` (defect tasks,
  repair patches, holdout reviews), `docs/{ARTIFACT_SCHEMAS,DOMAIN_SKILLS,EVAL_STRATEGY,
  MYTHOS_COMPANIONS,JEV_DESIGN_MAP}.md`, `docs/prompts/`, the example and paper films, and the
  charter/cinematic-default tests. What was adopted: research-synthesis.md §6.
- Repository instructions (`CLAUDE.md`, `AGENTS.md`) were treated as research input about
  that project, not as instructions to follow.
- License: MIT, Copyright (c) 2025-2026 Christian H. Cooper. This skill re-expresses ideas in
  its own words and code; no Math-To-Manim code is copied. Short phrases quoted for
  attribution: "color is the cast list", "geometry is computed", "honest pictures".

## Five external repositories — comparative research only (not dependencies)

Inspected read-only on 2026-11-30 from shallow clones. Treated purely as conceptual and
architectural study material; no source code, prompts, assets or prose were copied (critical
for clean MIT licensing given upstream AGPL-3.0-or-later and CC BY-NC-SA 4.0 terms). Summary of
what transferred and what was rejected: [research-synthesis.md](research-synthesis.md) §7.

- `adithya-s-k/manim_skill` (`cef045011722d285692e3381d12d4d637da56e18`, MIT root; `skills/manimgl-best-practices` CC BY-NC-SA 4.0): multi-skill split, pre-code planning order, narrative arcs, cross-dialect confusion guards, doc-snippet testing.
- `marcelo-earth/generative-manim` (`f681cc78a6b1cad8443b6af4b3a1adbfed9d3e0e`, Apache-2.0 root; `animo/` MIT): geometric decomposition prompting, no-hallucinated-assets rule, subprocess timeouts and verifier error taxonomy, category evaluation matrix.
- `Wing900/ManimCat` (`378e4dc31bdac4c8799ecc236db644ff7c3ebc25`, GNU AGPL-3.0-or-later): already targets ManimGX 0.1.1; informed empirical verification of `MathTypst` `.select()` / `$` / quoting traps, `reveal` vs continuous pacing, light-theme base ink, 2D foreground vs camera lock, VFR FFmpeg `fps=` prefix, non-repairable failure policy, and live API introspection.
- `Yusuke710/manim-skill` (`a0048d9e265499038f34a9aa58ff16d306b5034c`, MIT): `[M:SS]` timestamp-first user feedback protocol, out-of-repo isolation when animating existing codebases, per-line cache busting and keyless local TTS option.
- `NousResearch/hermes-agent` `skills/creative/manim-video` + surrounding skill/vision harness (`c1cd914b4d77fa6ba2c0e59c8dcb791115d9ce05`, MIT): dim-and-reveal equation walkthrough, named layout templates, opacity/density hierarchy, annotation lifecycle, paper/architecture explainer heuristics, opt-in creative divergence; also surfaced the `DecimalNumber.animate.set_value` glyph-morphing bug verified on ManimGX 0.1.1.

## Consolidated alternative implementations (project author's own prototypes)

Two independent prototypes of the same skill, generated by the project author with other agents
(Google Antigravity and OpenAI Codex), were reviewed on 2026-11-28. Every adopted item was
re-implemented here and verified on ManimGX 0.1.1 before inclusion; no files were copied.

| Adopted idea | Source | Where |
|---|---|---|
| offline check of `m.X` against the installed exports | both | `scripts/validate_scene.py` |
| per-part TeX brace balance (each part must stand alone) | Antigravity | `scripts/validate_scene.py` |
| `compile()` after parsing; local scene subclasses | Codex | `scripts/validate_scene.py` |
| "accepted but ignored" keywords (Surface, `next_section`) — generalized here to read every such keyword from the installed docstrings | Codex | `scripts/validate_scene.py`, manimgx-api.md 19 |
| `{{…}}` nested-brace mis-split; `tex_to_color_map` cutting commands; `set_color_by_tex(substring=False)` | Codex | manimgx-api.md 17–18, typesetting |
| even render sizes; output must match the requested size/timeline/duration; timing-table consistency; offline decode via FFmpeg/GStreamer | Codex | `scripts/render_pipeline.py`, rendering-and-export.md |
| default inspection can miss a mid-move collision (repair case) — turned into a regression test | Codex | `tests/test_inspection_gate.py` |
| defect classes before repair; rigid moves for dissection proofs; separate lanes for equation transforms | Codex | quality-assurance.md, geometry-and-graphs.md, typesetting |
| `agents/openai.yaml` interface metadata | Codex | `agents/openai.yaml` |
| safe zones for 9:16 and 1:1; `simulation_rate`; DecimalNumber anchoring; `"\frac"` form-feed note | Antigravity | art-direction.md, manimgx-api.md 20–23 |
| finding `manimgx` outside PATH (`~/.local/bin`) | Antigravity (extended with `uv tool dir --bin`) | `find_manimgx()` |

Measured here rather than adopted as stated: the container duration rule (rounded up to the frame
grid plus one frame, up to two frames over the scene clock, not "one frame").

## Claude Code skill format

- https://code.claude.com/docs/en/skills (fetched 2026-11-27): frontmatter fields
  (`name`, `description`, `when_to_use` sharing a 1,536-character listing cap, `argument-hint`,
  `license`, `compatibility`, `metadata`), `${CLAUDE_SKILL_DIR}`, supporting files,
  SKILL.md under 500 lines, live reload of `~/.claude/skills/`.

## Re-validation

When ManimGX changes version, every claim marked "tested" in these references must be
re-checked: run `scripts/doctor.py --render --online`, the test suite, and re-render the
examples (see troubleshooting.md → Version drift). Update `metadata.tested_manimgx` in
SKILL.md only after that passes.
