# Contributing

This is a personal, AI-built learning project with no maintenance commitment. You are welcome to
open issues or pull requests, but they may not be reviewed or merged; forking is the most
reliable way to build on it. If you do send a change, these guidelines keep it consistent.

## Ground rules

- **ManimGX only.** Scenes use `import manimgx as m`. No Manim CE, ManimGL, LaTeX or ffmpeg
  dependencies.
- **Verified claims only.** Anything added to `skills/manimgx/references/` must be checked
  against an installed ManimGX (say which version). Mark API items *T* (tested) or *D*
  (documented only), as `manimgx-api.md` does.
- **Scripts stay dependency-free** (Python standard library, 3.10+). Optional tools run through
  `uv run --with …` in throwaway environments.
- **Keep `SKILL.md` short** (< 500 lines); put detail in a reference and link it.
- **No generated media in commits** except small README images in `docs/images/`.
- **No secrets or personal data** — no keys, tokens, absolute home paths or e-mail addresses.

## Development

```bash
uv tool install --python 3.14 manimgx
python3 install.py --link --dest /tmp/skills-dev     # or your agent's skills dir
uv run --no-project --python 3.14 --with-requirements requirements-dev.txt \
  python -m pytest skills/manimgx/tests -q
python3 skills/manimgx/scripts/doctor.py --render
```

## Adding an example

1. Put it in `skills/manimgx/examples/<topic>.py` with a module docstring that explains the
   mathematics, module-level `assert`s for the facts the picture depends on, and the house
   palette from `references/art-direction.md`.
2. `python3 skills/manimgx/scripts/validate_scene.py <file>` must report no errors or warnings.
3. `manimgx inspect <file>` must exit 0, and you must have looked at every storyboard sheet.
4. The test suite picks the example up automatically.

## Pull requests

Describe what changed, the ManimGX version you tested, and attach a storyboard or contact
sheet for visual changes. CI runs the suite on Linux, macOS and Windows.
