> [!WARNING]
> **A personal project, built entirely by AI through vibe coding.**
>
> I'm a university student who has just started studying AI Engineering, not an experienced developer. I created this skill to generate mathematical animations for my own learning, and made it public in case others find it useful.
>
> - All development, commits, and updates are AI-generated.
> - Don't expect active maintenance, regular updates, or professional-grade reliability.
> - Use at your own discretion.

<br>

# ManimGX Animation Skill

An agent skill that turns a request like *"animate why the derivative of sin x is cos x"*
into a correct, inspected, rendered MP4 — planned, mathematically checked, written in
[ManimGX](https://github.com/academa-labs/manimgx), reviewed frame by frame, and delivered
with its source.

[![CI](https://github.com/stjoneco/manimgx-animation-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/stjoneco/manimgx-animation-skill/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-blue)

![Stills from the six example films](docs/images/examples.png)

<p align="center">
  <img src="docs/images/derivative-microscope.gif" width="640"
       alt="A camera zoom tied to dθ: the arc of the unit circle straightens onto the tangent step while the difference quotient settles on cos θ">
  <br><sub>From <code>examples/derivative_of_sine.py</code>: the zoom follows dθ, so the true arc visibly straightens onto the tangent step while the readout approaches cos θ.</sub>
</p>

> **Not affiliated.** This is an independent project. It uses ManimGX (by Academa) as its
> rendering engine and is *inspired by* the architecture of
> [Math-To-Manim](https://github.com/HarleyCoops/Math-To-Manim) (by Christian H. Cooper). It is
> not endorsed by or affiliated with either project, 3Blue1Brown, or Manim Community.

## Contents

- [What it does](#what-it-does)
- [Quick start](#quick-start)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [How it works](#how-it-works)
- [Relationship to Math-To-Manim](#relationship-to-math-to-manim)
- [Repository layout](#repository-layout)
- [Configuration](#configuration)
- [Testing](#testing)
- [Limitations](#limitations)
- [Contributing, license and attribution](#contributing-license-and-attribution)

## What it does

- **Plans before it codes.** Intent → mathematics → visual concept → storyboard → art
  direction → code, scaled to the request by five production modes: Quick, Standard,
  Cinematic, Revision (improve an existing scene) and Conversion (Manim CE or ManimGL → ManimGX).
- **Checks the mathematics.** A reverse knowledge tree from the core claim; equations split
  into addressable parts; numbers computed by the same code that draws; symbolic/numeric
  checks (sympy in a throwaway environment); explicit "proves vs illustrates"; invariants of
  moving objects asserted in the scene and checked at every frame by `manimgx inspect`.
- **Uses only ManimGX.** Every scene is `import manimgx as m`. No Manim CE, ManimGL, Blender,
  LaTeX, Cairo or ffmpeg: ManimGX typesets (Typst) and encodes (x264) itself.
- **Validates against the real API.** `validate_scene.py` checks every `m.Name` against the
  *installed* ManimGX (offline), type-checks with [ty](https://github.com/astral-sh/ty) (unknown
  keywords and `.animate` methods), reads the installed docstrings to flag keywords ManimGX
  accepts but ignores, checks TeX parts for braces, command arguments and `\begin`/`\end` and `$`
  pairs (broken TeX the Typst conversion would accept silently), and catches ManimGX traps
  (`MathTypst("$…$")`, unbracketed `self.say` animations, `DecimalNumber.animate.set_value`,
  two-number points), other Manim engines, missing packages/assets, Manim CE/GL idioms and
  unseeded randomness; a misspelled name gets the nearest installed ones.
- **Looks at its own output.** Native `manimgx inspect` storyboards with numbered layout
  problems, the middle of every animation (`--midpoints`) and chosen moments (`-t`), motion
  strips, and contact sheets from the *encoded* MP4 at even or chosen times (seconds or `M:SS`).
  A stage that found layout problems is marked `[warn]`, never `[ok ]`, including problems the
  final render reports in its own format (e.g. text clipped in portrait). Hard requirements
  from the request are traced to a pass/fail/unverified verdict, and rules forbid claiming a
  visual review that did not happen.
- **Delivers verifiable files.** Draft (720p30) and final (1080p60 by default) renders, a
  dependency-free MP4 probe that also checks the file matches the requested size, timeline rate
  and duration, optional full-frame decode (system FFmpeg/GStreamer offline, or PyAV), an optional
  subtitle timing check, and a JSON manifest per run binding source and outputs by SHA-256 with
  reproduction commands.
- **Narration without keys.** `self.say()` sync with an offline silent "timing voice" (captions
  + timing) or your own recordings; paid TTS stays optional and opt-in.

## Quick start

```bash
# 1. ManimGX (Python 3.13+; uv downloads Python 3.14 if needed)
uv tool install --python 3.14 manimgx

# 2. The skill
git clone https://github.com/stjoneco/manimgx-animation-skill.git
cd manimgx-animation-skill
python3 install.py            # → ~/.claude/skills/manimgx   (use `python` on Windows)

# 3. Prove the environment renders real video (2D + 3D)
python3 skills/manimgx/scripts/doctor.py --render
```

Then, in a new Claude Code session:

```text
/manimgx Animate why the derivative of sin(x) is cos(x).
```

or simply ask for an animation — the skill's description makes the agent load it on its own.

## Requirements

| Requirement | Why | Notes |
|---|---|---|
| [ManimGX](https://manimgx.academa.ai/) ≥ 0.1.1 | the renderer | `uv tool install --python 3.14 manimgx` (or `pip install manimgx` in a Python 3.13+ venv) |
| Python 3.10+ | runs the skill's scripts | standard library only |
| [uv](https://docs.astral.sh/uv/) | recommended | type checks (`uvx ty`), sympy checks, PyAV decode/contact sheets in throwaway environments |
| GPU (optional) | speed | Metal (macOS), Direct3D 12 (Windows), Vulkan (Linux). Linux wheels fall back to Mesa lavapipe on the CPU |
| An agent that supports skills | runs the workflow | developed for Claude Code; installs and triggers in Antigravity; follows the open [Agent Skills](https://agentskills.io) layout |

No API keys are required.

## Installation

The skill is the folder [`skills/manimgx/`](skills/manimgx). Any agent that loads
`<skills-dir>/<name>/SKILL.md` can use it.

```bash
python3 install.py                               # personal (Claude Code): ~/.claude/skills/manimgx
python3 install.py --project                     # this project (Claude Code): ./.claude/skills/manimgx
python3 install.py --agent antigravity           # global (Antigravity): ~/.gemini/config/skills/manimgx
python3 install.py --agent antigravity --project # this workspace (Antigravity): ./.agents/skills/manimgx
python3 install.py --agent codex                 # personal (Codex): ~/.agents/skills/manimgx
python3 install.py --dest <skills-dir>           # any other skills directory
python3 install.py --link                        # symlink, so `git pull` updates the skill
python3 install.py --check                       # only check manimgx and uv
```

`install.py` never overwrites an existing installation unless you pass `--force`, and then it
moves the old one to `skill-backups/` next to (not inside) the skills directory, so agents
don't load the backup as a second skill. You can also copy `skills/manimgx` by hand.

### Antigravity

Antigravity loads global skills from `~/.gemini/config/skills/` (shared by Antigravity App,
CLI and IDE) and workspace skills from `<workspace>/.agents/skills/`:

```bash
# Install globally (or add --project for ./.agents/skills/manimgx; add --link to follow git pull)
python3 install.py --agent antigravity --force

# Verify ManimGX and the installed skill
python3 install.py --check
python3 ~/.gemini/config/skills/manimgx/scripts/doctor.py --render
```

Start a new Antigravity conversation (or run `/skills reload` in Antigravity CLI), then test
with a prompt such as `Animate why the derivative of sin(x) is cos(x).` or `/manimgx ...`.
To update later, run `git pull` (if installed with `--link`) or re-run
`python3 install.py --agent antigravity --force`. To uninstall, delete
`~/.gemini/config/skills/manimgx` (or `./.agents/skills/manimgx`).

Paths inside `SKILL.md` use `${CLAUDE_SKILL_DIR}`. Claude Code fills it in; the skill tells
Antigravity, Codex and other agents to replace it with the folder containing `SKILL.md`.

### Codex

Run these commands from the checkout. To install in a different repository, switch to
that repository and call this checkout's installer by absolute path.

```bash
# Choose one scope
python3 install.py --agent codex           # ~/.agents/skills/manimgx
python3 install.py --agent codex --project # ./.agents/skills/manimgx

# Verify the environment and render a smoke test from the installed copy
python3 install.py --check
python3 ~/.agents/skills/manimgx/scripts/doctor.py --render
```

For project scope, point the doctor at `./.agents/skills/manimgx/scripts/doctor.py`. Add
`--link` to either install command to follow changes in the clone. Codex also scans
`.agents/skills` between its working directory and the repository root. Use one scope per
project to avoid duplicate entries. [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

In a new Codex session, use the skill picker or mention `$manimgx`, for example
`$manimgx Animate the derivative of sin(x) as a short video in Quick mode.` You can also
ask for the animation without a mention and let Codex select the skill from its description.
Name Quick, Standard, Cinematic, Revision, or Conversion to override the mode.
[Codex skill invocation](https://learn.chatgpt.com/docs/build-skills#how-chatgpt-and-codex-use-skills)

A relative `manimgx render -o` path starts at the current working directory. ManimGX puts
storyboards and any `.srt` subtitles beside the MP4. With `render_pipeline.py --project DIR`,
look in `DIR/previews/` for drafts and storyboards, `DIR/output/` for the final MP4, and
the printed manifest path for checks (`DIR/manifest.json` on the first run). Review
storyboard and motion samples, then the video and the manifest's duration and resolution.

For a linked install, update the clone with `git pull`. For a copied install, pull and
rerun the matching command with `--force` to keep a backup. To uninstall, remove the
installed `manimgx` folder or symlink in the scope you chose.

If Codex restricts global writes or a first-time tool download, approve the specific
access when available. For read-only uv directories or a missing GPU adapter, see
[sandbox troubleshooting](skills/manimgx/references/troubleshooting.md#agent-sandboxes-codex-and-others).

## Usage

Ask in natural language; mention a mode, duration or aspect ratio if you care:

- `Animate why the derivative of sin(x) is cos(x).` → Standard
- `Create a cinematic explanation of Fourier series using rotating vectors.` → Cinematic
- `Visualize eigenvectors and eigenvalues through a geometric transformation.` → Standard
- `Explain gradient descent using a three-dimensional loss surface.` → Standard (3D)
- `Turn this diagram into an animation` + an image → reads the image first
- `Port my manim scene to ManimGX` + a file → Conversion

In Antigravity, the skill activates automatically from natural-language prompts via its
`description`, or explicitly with `/manimgx <prompt>` (App and CLI). Name a mode
(`Quick`, `Standard`, `Cinematic`, `Revision`, `Conversion`) to override the default choice.
`manimgx render -o` is relative to the current working directory and writes the storyboard
and `.srt` next to the MP4; `render_pipeline.py --project DIR` puts drafts and storyboards
in `DIR/previews/` and the final MP4 in `DIR/output/`. When reviewing a run in Antigravity,
check the storyboard PNGs, contact sheet (when requested), final MP4, and the manifest
path printed for that run.

The scripts also work on their own:

```bash
S=skills/manimgx/scripts
python3 $S/validate_scene.py scene.py                         # static checks + ty
manimgx inspect scene.py MyScene                              # storyboard, timeline, layout
python3 $S/render_pipeline.py scene.py MyScene --midpoints    # validate → inspect (+ play middles) → 720p30 draft
python3 $S/render_pipeline.py scene.py MyScene --sequence 10:13:6   # motion strip 10–13 s
python3 $S/render_pipeline.py scene.py MyScene --final --project out --contact-sheet 6 --decode
python3 $S/render_pipeline.py scene.py MyScene --final --expect-duration 12 --contact-times 2,6,11.5
```

Render an example:

```bash
python3 skills/manimgx/scripts/render_pipeline.py \
  skills/manimgx/examples/geometric_proof.py --project build/geometric_proof --final
```

| Example | Shows |
|---|---|
| `geometric_proof.py` | Euclid's shear proof of a² + b² = c², every vertex computed and every area asserted |
| `animated_function.py` | secant → tangent with one `ValueTracker` driving every derived object |
| `linear_transformation.py` | a matrix moves the plane; columns as destinations; determinant as area |
| `three_dimensional_surface.py` | a saddle: colorscale, lights, materials, camera grammar, formula cards |
| `equation_derivation.py` | geometric series by shifting and cancelling, `TransformMatchingTex`, exact checks |
| `physical_simulation.py` | RK4 pendulum vs the small-angle model, energy-checked, frame-rate independent |
| `derivative_of_sine.py` | a full Standard-mode film made from a one-line prompt, with a "microscope" zoom |

## How it works

```
 request ─► A intent ─► B mathematics ─► C visual concept ─► D storyboard ─► E art & choreography
                │              │                                        (templates/*.md)
                ▼              ▼
          mode choice   checks recorded                F  scene.py  (import manimgx as m)
                                                         │
             ┌───────────────────────────────────────────┘
             ▼
   G validate_scene.py ─► H manimgx inspect (+ midpoints)  ─► I draft + motion strips ─► J final
     ty vs installed API     agent READS the storyboards        bounded repair loop       probe/decode
                                                                                          manifest.json
```

- **`SKILL.md`** (≈180 lines) holds the workflow, mode table, commands and the ManimGX facts
  that most often go wrong. Everything else is loaded only when needed (progressive disclosure).
- **`references/`** — 17 topic guides: pipeline, mathematical reasoning, storytelling, art
  direction, choreography, typesetting, geometry/graphs, 3D, simulations, narration, rendering,
  quality assurance, troubleshooting, the verified API surface (each item marked *tested* or
  *documented*), CE→GX compatibility, research synthesis and provenance.
- **`templates/`** — concept analysis, mathematical verification, storyboard, scene plan,
  visual style, production manifest.
- **`scripts/`** — `doctor.py` (environment proof), `validate_scene.py` (static + type checks),
  `render_pipeline.py` (end-to-end with probe, decode, contact sheets, manifest). Standard
  library only.
- **`examples/`** — seven tested scenes; **`tests/`** — a suite that also inspects and renders
  every example and proves the inspection gate catches a mid-move collision, so upgrading
  ManimGX can be re-validated in one command.
- **`agents/openai.yaml`** — display metadata for Codex's skill picker (ignored elsewhere).

## Relationship to Math-To-Manim

[Math-To-Manim](https://github.com/HarleyCoops/Math-To-Manim) is an ambitious system that
turns prompts into Manim **Community Edition** films through staged LLM pipelines. This
project re-implements its strongest ideas for a different engine and a different runtime.

| | Math-To-Manim | This skill |
|---|---|---|
| Engine | Manim CE (Cairo, LaTeX, ffmpeg) | ManimGX (Rust/wgpu, Typst, x264) |
| Reasoning | orchestrated calls to external models, API keys/logins | the agent that loads the skill; no keys |
| Contracts | typed JSON artifacts per stage | Markdown planning files where they pay off; mode-dependent depth |
| Static checks | AST + LaTeX structure | AST + `ty` type checking against the installed, typed API |
| Visual feedback | render → ffprobe → frames → separate auditor | `manimgx inspect` storyboards with located layout problems in ~1 s, `-t` moments, contact sheets from the encoded video |
| 2D camera "big zoom" | top-down `ThreeDScene` stage (CE workaround) | native 2D `camera.frame`, including a zoom tied to a parameter |
| Narration | manim-voiceover style | `self.say()` with offline timing voice or recordings |

Adopted ideas (re-expressed, not copied): the reverse knowledge tree and "spine"; one idea per
act with question-driven segues and an earned reveal; semantic color identities
("color is the cast list"); computed geometry and honest pictures; a camera grammar where every
zoom-in gets a pull-back; formula cards over 3D; evidence-cited review where stills are not
proof of motion; bounded, local repair; manifests bound to output hashes. Details:
[`references/research-synthesis.md`](skills/manimgx/references/research-synthesis.md).

**Consolidation.** This release also folds in the best ideas from two other prototypes of the
same skill that I generated with Google Antigravity and OpenAI Codex: an offline export check,
TeX brace checks, keywords ManimGX documents as ignored, output-vs-request verification,
offline decoding, a regression test for the inspection gate, and several verified ManimGX 0.1.1
quirks. Each was re-implemented and tested here; the mapping is in
[`source-provenance.md`](skills/manimgx/references/source-provenance.md). A later, deeper pass
over Math-To-Manim's motion, review and repair code (also run in Antigravity and Codex, then
merged after review) added mid-play inspection, TeX structure checks, requirement tracing and
the delivery checks; see [`research-synthesis.md`](skills/manimgx/references/research-synthesis.md) §6.

New here: production modes; ty-based API validation; ManimGX-specific pitfalls found by
rendering and *looking* (stroke widths grow with camera zoom; `always_redraw` + `FadeIn`;
`Indicate` on scattered groups; depth-fighting curves on surfaces; inspection padding at deep
zoom); offline narration workflows; an MP4 probe with no third-party tools; non-overwriting
outputs.

## Repository layout

```
.
├── skills/manimgx/            ← the skill (install this folder)
│   ├── SKILL.md
│   ├── references/            17 guides, loaded on demand
│   ├── templates/             planning templates + manifest example
│   ├── scripts/               doctor.py, validate_scene.py, render_pipeline.py
│   ├── examples/              7 tested ManimGX scenes
│   ├── agents/openai.yaml     Codex picker metadata
│   └── tests/                 pytest suite (unit + render integration + fixtures)
├── docs/images/               README media
├── install.py                 cross-platform installer
├── requirements-dev.txt       test dependencies
├── .env.example               optional settings (no keys required)
├── .github/workflows/ci.yml   tests on Linux, macOS and Windows
├── AGENTS.md · CLAUDE.md · GEMINI.md · PROJECT_STATUS.md   development rules and status
├── CONTRIBUTING.md · CHANGELOG.md · SECURITY.md
└── LICENSE · THIRD_PARTY_NOTICES.md
```

## Configuration

Nothing is required. Optional environment variables (see [`.env.example`](.env.example)):

| Variable | Effect |
|---|---|
| `FAL_KEY` | enables ManimGX's built-in fal.ai voices; sends narration text to fal.ai — use only with consent |
| `MANIMGX_PYTHON` | interpreter that runs scenes, if not found automatically (custom venvs) |
| `MANIMGX_TY` | ty version for type checks (default pinned `ty@0.0.112`) |

The scripts never read `.env` themselves; export variables in your shell or agent settings.

## Testing

```bash
uv run --no-project --python 3.14 --with-requirements requirements-dev.txt \
  python -m pytest skills/manimgx/tests -q
```

Without `manimgx` on `PATH`, render tests are skipped and the rest still run. CI runs the full
suite plus `doctor.py --render` on Ubuntu, macOS and Windows.

## Limitations

- Verified against **ManimGX 0.1.1**. ManimGX is young; after upgrading, run the tests and
  follow *Version drift* in [`troubleshooting.md`](skills/manimgx/references/troubleshooting.md).
- `manimgx inspect` checks sampled moments, in 2D only. The skill compensates by requiring the
  agent to read storyboards and mid-animation frames, but no tool sees every frame.
- Videos are variable-frame-rate H.264 (held frames are stored once).
- Scenes run in ManimGX's environment: extra packages (e.g. scipy) must be added with
  `uv tool install --python 3.14 manimgx --with scipy`.
- The workflow was developed and tested end to end with Claude Code. Installing and triggering
  it in Antigravity has been checked, but the full workflow has had less use there. Other agents
  can use the files, though automatic activation depends on their skill loader.
- Quality depends on the agent following the process; the skill makes shortcuts visible
  (manifest, evidence rules) but cannot force taste.
- Built and tested by AI agents for a student's own use; it has not been reviewed by
  experienced ManimGX developers and is maintained only on a best-effort basis.

## Contributing, license and attribution

This is a personal learning project, maintained on a best-effort basis. Releases are published
at milestones the owner approves, with no fixed schedule and no promise of review, fixes or
support. Forks are encouraged. Pull requests target `dev`. See [CONTRIBUTING.md](CONTRIBUTING.md),
[AGENTS.md](AGENTS.md) and [SECURITY.md](SECURITY.md).

Licensed under the [MIT License](LICENSE). Rendered videos you make are yours.

- **ManimGX** — © 2026 Academa, Inc., MIT (native wheels GPL-3.0-or-later as a whole because of x264).
  Not redistributed here; installed separately. This skill builds on the workflow of the
  official ManimGX agent skill (`skills/manimgx`, MIT).
- **Math-To-Manim** — © 2025-2026 Christian H. Cooper, MIT. Architectural inspiration only;
  no code is included.
- **Manim Community Edition** / **3Blue1Brown's Manim** — the API ManimGX follows and the
  explainer tradition this skill learns from.

Full notices: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
