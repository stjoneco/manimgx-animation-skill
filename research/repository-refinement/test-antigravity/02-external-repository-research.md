# External Repository Research

All five external repositories were shallow-cloned read-only into temporary directories on 2026-11-30 and inspected strictly as untrusted research material (no external repository code or scripts were executed, and no code, prompts, or prose were copied).

---

## Summary Table

| # | Repository | Inspected Commit SHA | License(s) Found | Engine Target | Inspection Depth |
|---|---|---|---|---|---|
| 1 | `adithya-s-k/manim_skill` | `cef045011722d285692e3381d12d4d637da56e18` | MIT root (`LICENSE`, `manimce-best-practices`); **CC BY-NC-SA 4.0** in `manimgl-best-practices` (plus 3b1b ports in CE examples) | ManimCE + ManimGL | All 160 files accounted for (`full` on all skills/rules/templates/references/tests + core examples; `skimmed` on 70 remaining GL examples) |
| 2 | `marcelo-earth/generative-manim` | `f681cc78a6b1cad8443b6af4b3a1adbfed9d3e0e` | **Apache-2.0** root (`LICENSE`); MIT declared in `animo/` (no `animo/LICENSE`) | ManimCE (web API + SFT/DPO/GRPO) | `full` on API routes/prompts/verifier/benchmarks/experiments/Streamlit/SDK; `partial` on OpenAPI & dataset samples |
| 3 | `Wing900/ManimCat` | `378e4dc31bdac4c8799ecc236db644ff7c3ebc25` | **GNU AGPL-3.0-or-later** (`LICENSE`) | **ManimGX `0.1.1`** + matplotlib | `full` on all EN prompt templates, narration runtime/alignment/hardsub, ManimGX runner/cleaner/catalog, retry/repair policy, Studio agent core, sandbox; `partial` on WAV parser |
| 4 | `Yusuke710/manim-skill` | `a0048d9e265499038f34a9aa58ff16d306b5034c` | **MIT** (`LICENSE`) | ManimCE + Kokoro TTS | `full` on all 12 text/code files (2 binary media files omitted) |
| 5 | `NousResearch/hermes-agent` (`skills/creative/manim-video` + harness) | `c1cd914b4d77fa6ba2c0e59c8dcb791115d9ce05` | **MIT** (`LICENSE`, `SKILL.md` frontmatter) | ManimCE v0.20.1 | `full` on all 17 files in `skills/creative/manim-video/`; targeted inspection of 7 surrounding Hermes skill/prompt/vision harness files |

---

## 1. `adithya-s-k/manim_skill` (`cef0450`)

- **Architecture:** Three skills (`manim-composer`, `manimce-best-practices`, `manimgl-best-practices`) following a hub-and-spoke `SKILL.md → rules/*.md + templates/*.py + examples/*.py` layout, plus 8 case-study guides under `manimgl-best-practices/references/`.
- **Strongest ideas:**
  - Pre-code `scenes.md` planning contract with **dependency-ordered build plan & shared components** (`manim-composer/templates/scenes-template.md`).
  - Named narrative arcs (*Mystery → Investigation → Resolution*, *Wrong → Less Wrong → Right*, *Two Perspectives → Unity*, *Build-Up → Payoff*) and rhythm rubric (*fast setup, slow reveal, pause*).
  - Explicit **cross-dialect confusion guards** in frontmatter and `SKILL.md` preventing ManimCE/ManimGL API hallucination.
  - Automated markdown code-block test harness (`tests/{manimce,manimgl}/test_all_skills.py`) catching doc rot against the real CLI.
  - Analytical/sub-stepped FPS-independent physics (`block_collision_basic.py`, `spring_mass_system.py`).
- **Weaknesses & traps avoided:**
  - **License hygiene risk:** `skills/manimgl-best-practices/LICENSE.txt` is CC BY-NC-SA 4.0 (adapted from `3b1b/videos`), and several `manimce-best-practices/examples/` files credit direct ports from `3b1b/videos` despite a parent MIT `LICENSE.txt`. Zero code or prose may be copied.
  - Zero visual inspection or self-repair loop; `test_utils.py` checks exit code 0 only (missing swapped rectangle dimensions in `equation_transforms.py`, no-op `Transform(rects, rects)`, conflicting `.animate` calls, and overlapping `TransformMatchingTex(current.copy(), ...)`).
  - Numerous internal contradictions and fabricated config/CLI flags (`manim.cfg` INI sections, `reorient()` argument order/units, `self.frame` vs `self.camera.frame`, broken example links in `manimgl/SKILL.md`).
  - ManimCE warning against dual `.animate` calls on one mobject does **not** apply to ManimGX 0.1.1 (verified empirically: `d.animate.shift(2*RIGHT)` + `d.animate.shift(2*UP)` composes additively to `[2, 2, 0]`).

## 2. `marcelo-earth/generative-manim` (`f681cc7`)

- **Architecture:** Four historical stacks in one repo — one-shot Flask API (`/v1/code/generation`, `/v1/video/generation`), multimodal chat loop with `get_preview` tool (`/v1/chat/generation`), LangGraph prototype, and a deterministic-verifier SFT/DPO/GRPO training + `pass@k` benchmark stack (`training/`).
- **Strongest transferable ideas (stripped of web-app/Flask/Azure/training infra):**
  - **Pre-code geometric decomposition** for composite subjects (breaking a car or solar system into named geometric primitives before coding) and explicit ban on hallucinated local asset paths (`api/routes/chat_generation.py`).
  - **Structured verifier error taxonomy + hard execution timeout** (`training/rendering/{manim_verifier.py,sandbox.py}`), preventing infinite loops from hanging automated runs.
  - **Category-balanced evaluation matrix** (`training/data/prompt_categories.py`, `training/benchmarks/core_v1.jsonl`) checking execution + required constructs + non-trivial animation activity.
  - **Bounded preview image budget** (strided downscaled frames + evicting stale preview batches during multi-round visual critique).
- **Weaknesses & bugs observed:**
  - Silent bug in `chat_generation.py`: `general_system_prompt` is a raw string never formatted, so `{manimDocs}`, `{project_title}`, and `{scenes_prompt}` are sent literally verbatim to the LLM.
  - Broken Anthropic preview/error-recovery loop (`IndexError` swallowed on render error, `max_tokens=1000`, single middle frame only).
  - Shared `api/temp_manim/` race condition, missing LaTeX in `Dockerfile`, `/v1/video/exporting` hardcodes `a=0` (dropping audio), and LangGraph prototype runs `exec()` without running `construct()`.

## 3. `Wing900/ManimCat` (`378e4dc`) — *Already on ManimGX `0.1.1`*

- **Architecture:** Full-stack TypeScript/React web app (Express + Bull/Redis + bubblewrap sandbox + ONNX/MiniLM API-RAG) with a multi-stage Workflow Mode (`Problem Framing → Concept Designer → parallel Code Gen + Edge TTS → Code Cleaner → Sandboxed ManimGX Render → Surgical Patch Retry → FFmpeg Mux`) and an early Studio Agent Mode (`builder.system.md`).
- **Strongest ideas (directly relevant because it targets `manimgx==0.1.1`):**
  - **Sharp ManimGX 0.1.1 API & Typst findings** (each independently re-verified by us on installed `manimgx 0.1.1`):
    - `MathTypst` wraps `$…$` automatically (outer `$` exits math mode and renders literal `x^2`); multi-letter identifiers (`PF`, `AB`) raise `TypstError` unless quoted (`"PF"`); `MathTypst("{{ expr : tag }}").select("tag")` targets parts natively.
    - No `set_width`/`set_height` on `Mobject`; `add_foreground_mobjects()` is z-order only (not 2D camera locking); `Text`/`MathTex`/`MathTypst` default to white even on light backgrounds.
    - **VFR + FFmpeg post-processing gotcha (`hardsub.ts`):** ManimGX VFR hold tails drop final captions under FFmpeg filters unless `fps=<nominal_fps>` precedes the filter.
  - **Pacing distinction (`reveal_until` vs `play_until` in `narration_runtime.py`):** Preventing static entrances/exits from stretching across long spoken sentences. Directly inspired our discovery in ManimGX's `scene.py` that `self.say()` stretches bracketless animations (`max(anim.run_time, span_duration)`) and that empty `[]` triggers solve this natively!
  - **Dual-channel scriptwriting** (screen owns exact symbols; voice explains *why* in natural spoken words; breathing gaps) and **non-repairable failure policy** (`render-failure-policy.ts`: stop retrying on OOM, disk full, segfault, timeout, signals) + **API introspection before patching** + **3-call doom-loop detection**.
- **License & rejected complexity:**
  - **GNU AGPL-3.0-or-later:** Strictly conceptual study; zero code or prompt prose copied.
  - Rejected: external Edge TTS + WAV-concat + word-boundary alignment + FFmpeg muxing stack (unnecessary when using ManimGX's native `self.say()`), ONNX/MiniLM RAG service (local agent has direct `inspect.signature` + `ty`), Redis/bubblewrap/web infra, star-import `from manimgx import *` convention, and prompt-only layout without visual inspection (ManimCat has no automated visual QA or keyframe inspection).

## 4. `Yusuke710/manim-skill` (`a0048d9`)

- **Architecture:** Minimal 142-line `SKILL.md` + 3 Python helper tools (`tts-generate.py` using local Kokoro-82M, `lint-subtitles.py` stubbed-manim clock simulator, `video_viewer.py` + `ui.html` local browser player).
- **Strongest transferable ideas:**
  - **`[M:SS]` timestamp-first human feedback protocol:** Capturing exact `[M:SS]` timestamps from playback and mandating visual inspection of that exact moment before editing code.
  - **Out-of-repo output isolation when animating an existing codebase:** Read source code in place, write animation outputs outside the target repo so git status stays clean (softened from Yusuke's overly rigid global ban on working-directory writes).
  - **Keyless local TTS option (Kokoro-82M) & single-line cache busting (`--bust`):** Maps effortlessly onto ManimGX's native `voice` callable (`m.Speech(samples, text=text, rate=24_000)`) and `voice/` cache files, eliminating Yusuke's entire external MP3-concat/timestamp/lint/mux pipeline.
- **Weaknesses & gaps:**
  - Large claim-vs-reality gap: frontmatter promises "anti-AI-slop" 3Blue1Brown aesthetics, yet `SKILL.md` has zero visual design, layout, camera, pedagogy, or math-verification rules and forbids writing a plan.
  - `lint-subtitles.py` never reads `timestamps.json` or detects gaps between subtitles (missing A/V drift), and executes generated code via `exec()` against fragile zero-returning stubs.
  - `video_viewer.py` caches chapters, SRT, and script text once at startup (contradicting `SKILL.md`'s reload claim) and forces `webbrowser.open()` without `--no-open`; automated tests were deleted in commit `a0048d9`.

## 5. `NousResearch/hermes-agent` — `skills/creative/manim-video` + Harness (`c1cd914`)

- **Architecture:** 278-line `SKILL.md` routing hub + 14 topical `references/*.md` + `scripts/setup.sh`, embedded in Hermes Agent's skill loader (`tools/skills_tool.py`, `agent/prompt_builder.py`, `agent/skill_utils.py`).
- **Separation of Universal Craft vs. Hermes Harness Dependencies:**
  - **Universal craft (strongest in this repo):**
    - *Dim-and-reveal* equation walkthrough (`opacity=0.2` full preview → illuminate terms in conceptual order → settle explained terms to `0.5`).
    - *Should I animate this?*, *See then hear*, *What would you do?* first-principles derivation arc, annotation lifecycle (*Appear → Hold → Disappear*), paper-explainer skip/expand heuristics, architecture-diagram box cap (~5–6 clear boxes + progressive build + flow pulses + zoom-and-return), and opt-in Creative Divergence.
    - Visual hierarchy system: opacity tiers (`1.0 / 0.35 / 0.15`), element cap (`≤ 5–6`), `≥ 15%` negative space, 6 named layout templates (`FULL_CENTER`, `LEFT_RIGHT`, `TOP_BOTTOM`, `GRID`, `PROGRESSIVE`, `ANNOTATED_DIAGRAM`), and per-scene layout/tempo variation.
  - **Hermes-specific coupling (explicitly rejected for universality):**
    - Ultra-terse 54-char `description` relying on Hermes's `<available_skills>` prompt wrapper and aggressive `skill_view` mandate; `metadata.hermes.*` schema; leaking Hermes's `` `write_file` `` tool name into `SKILL.md` and `rendering.md`; omitting media-delivery and visual-QA instructions because Hermes injects `MEDIA:` delivery hints and global `vision_analyze`/`video_analyze` tools outside the skill.
- **Critical flaws & ManimCE-only assumptions avoided:**
  - **Self-defeating visual review:** Review step runs `manim -s` (final frame only), while `SKILL.md` mandates ending every scene with `FadeOut(Group(*self.mobjects))` — producing a blank frame!
  - **API bugs in its own docs:** `DecimalNumber.animate.set_value(1000)` (we tested this on ManimGX 0.1.1 and discovered it ALSO morphs glyphs instead of counting on ManimGX — turning Hermes's bug into our Pitfall 29 + `validate_scene.py` check!), `MathTex(..., t2c=...)`, `TransformMatchingTex(..., matched_keys=...)`, `set_color_by_tex` without isolated parts, and broken `9:16` layouts using 16:9 x-coordinates.
  - **ManimCE-only Pango workaround:** Mandating monospace `"Menlo"` for all text (macOS-specific, unnecessary under ManimGX's Typst typesetting with bundled fonts).
