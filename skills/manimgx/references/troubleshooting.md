# Troubleshooting

Start with `python3 ${CLAUDE_SKILL_DIR}/scripts/doctor.py --render` — it names the failing
layer (CLI, interpreter, package/CLI mismatch, GPU adapter, render, MP4).

| Symptom | Cause | Fix |
|---|---|---|
| `manimgx: command not found` | not installed, or `~/.local/bin` not on PATH | `uv tool install --python 3.14 manimgx`; `uv tool update-shell`, new shell |
| no `manimgx` found by pip/uv | Python < 3.13 selected | keep `--python 3.14` (uv downloads it) |
| `no GPU adapter` | a sandbox hides the GPU | run outside the sandbox (ask the user to approve); see [Agent sandboxes](#agent-sandboxes-codex-and-others) |
| slow renders, adapter is llvmpipe/lavapipe | no usable GPU driver | works on CPU (Linux wheels bundle lavapipe); lower draft resolution; check GPU drivers/permissions (`/dev/dri/renderD*`) |
| `ModuleNotFoundError: scipy` (or other) at inspect | scene runs in the manimgx tool env | `uv tool install --force --python 3.14 manimgx --with scipy`, or use numpy |
| error naming a LaTeX command | not supported by the Typst conversion | rewrite (inline the macro), or use `m.MathTypst` |
| `ShowCreation is Create in ManimGX` (hint) | CE name | rename; run the validator for the rest |
| keyword "does nothing" | unknown keywords are ignored at run time | run `validate_scene.py` (ty flags it) |
| text tilts with the 3D camera | not fixed-in-frame | `add_fixed_in_frame_mobjects(mob); self.remove(mob)` then animate in |
| 3D text unreadable / crossed by axes | geometry under/over HUD | `BackgroundRectangle` plate; reduce zoom; move text to a free band |
| curve on surface flickers/hidden | depth fight | lift ≈0.03 along normal/+z |
| always_redraw object has wrong colors after FadeIn | rebuilt each frame | fade a static copy, then swap |
| group members fly around during Indicate | Indicate scales the group about its center | indicate members individually |
| storyboard/video not where expected | `-o` relative to cwd; outputs beside `-o` | use absolute paths or the pipeline |
| inspect exit 1 but output looks fine | layout problems are errors by design | fix or redesign (no opt-out); notes don't fail |
| lines become very thick when zooming in | stroke widths are in scene units | scale widths with `frame.width` (manimgx-api.md pitfall 11) |
| `font_size must be greater than 0` from a DecimalNumber | `set_value` after heavy down-scaling | rebuild the number per frame with `always_redraw` |
| a scaled fraction shows a fat white bar | fraction bars are strokes | write `a / b`, or keep fractions at normal scale |
| many "runs through the text" problems only in a very deep zoom | inspect's fixed 0.03-unit padding | verify visually; add plates (`add_background_rectangle(opacity=0.9)`) |
| final has fewer frames than duration×fps | variable frame rate (held frames once) | expected |
| Windows: `UnicodeEncodeError: 'charmap'` from `manimgx inspect`/`render` when output is piped | ManimGX 0.1.1 prints non-cp1252 characters (θ, →) to a legacy code page | set `PYTHONUTF8=1` (the skill's scripts do this for their child processes) |
| `width and height must be even and positive` | odd render size | use even sizes (`1280x720`, `1080x1920`) |
| a `{{…}}` part looks cut, or a colored term is wrong | nested braces in `{{…}}`, or `tex_to_color_map` cut a command | pass separate strings, color by index, or use `MathTypst("{{ expr : tag }}").select("tag")` (manimgx-api.md 17–18) |
| `MathTypst` shows literal `x^2`, or raises `unknown variable: PF` | outer `$…$` exits math mode; multi-letter names need quotes in Typst | remove outer `$…$`; quote multi-letter names (`"PF"`) (manimgx-api.md 28) |
| `DecimalNumber` morphs blobs instead of counting | `num.animate.set_value(target)` interpolates glyph shapes | use `m.ChangeDecimalToValue(num, target)` or a `ValueTracker` + updater (manimgx-api.md 29) |
| `FadeIn` inside `self.say()` takes 4–5 seconds | bracketless animations stretch to the full spoken span | put `[]` at the trigger word (`self.say("[]Now…", m.FadeIn(x, run_time=0.6))`) (manimgx-api.md 30) |
| `manimgx` works in your terminal but not for the agent | agent shell lacks `~/.local/bin` on PATH | the scripts also look in uv's tool bin dir and `~/.local/bin`; `doctor.py` says which |
| a keyword "has no effect" and the validator says *accepted but ignored* | CE compatibility parameter | use the ManimGX way (see the warning; e.g. `set_fill_by_value` for Surface colors) |
| preview fails headless | needs a display | use inspect/render |
| narration fails with missing key | default voice is fal.ai (`FAL_KEY`) | ask before using a paid voice; use the timing voice or recordings (narration-and-audio.md) |

## Agent sandboxes (Codex and others)

Agents that run commands in a sandbox (Codex, Claude Code and others) can hide the GPU, block
network downloads and block writes outside the workspace.

Run the doctor with `--render` first. Its adapter report distinguishes working CPU rendering
from failure to initialize a renderer.

| Symptom | What to try |
|---|---|
| Hardware GPU is unavailable or the doctor reports `no GPU adapter` | On Linux, keep using the CPU fallback if the smoke renders pass. If they fail, check driver or device access in a terminal with a working adapter, or request only the access needed for the render if the session allows it. |
| The first `ty` or PyAV download fails with a network error | Request network access for the download. For offline work, omit optional contact sheets and use `--no-types` for the validator or pipeline if needed. The installed-engine export checks still run. |
| uv reports that its cache is read-only | Set `UV_CACHE_DIR` to a writable folder in the workspace before invoking the scripts (the scripts only write uv's cache). Leave `UV_TOOL_DIR` alone, so the scripts can still find the installed `manimgx`. |
| A global install writes outside the workspace | Request write access to the skills destination and its sibling backup directory, or run the installer from a terminal that can write there. A project install can also need approval if `.agents/` is protected. |

[Codex sandbox and approvals](https://learn.chatgpt.com/docs/agent-approvals-security)

## Version drift

The references were verified on **manimgx 0.1.1** (2026-11-27). If `manimgx --version`
differs:

1. Read the changelog: https://manimgx.academa.ai/changelog/index.md (and llms.txt for
   renamed pages).
2. Run `python3 ${CLAUDE_SKILL_DIR}/scripts/doctor.py --render --online`.
3. Run the tests: `uv run -q --no-project --with pytest --with pyyaml python -m pytest ${CLAUDE_SKILL_DIR}/tests`
   (they inspect and render every example and type-check them with ty).
4. If anything fails, treat the affected reference statements as unverified, check the new
   behavior in the installed source/docs, update the reference and the example, and only then
   bump `metadata.tested_manimgx` in SKILL.md.
5. `validate_scene.py` pins `ty@0.0.112`; set `MANIMGX_TY=ty@<version>` to try a newer one.

Upgrade (only when the user wants it): `uv tool upgrade manimgx`. Reinstall cleanly:
`uv tool install --force --python 3.14 manimgx`. The skill folder can be replaced wholesale;
it holds no state.
