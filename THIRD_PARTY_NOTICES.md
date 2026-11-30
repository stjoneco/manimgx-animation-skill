# Third-party notices

This repository contains no third-party source code. It references, and was informed by, the
projects below. Their notices are reproduced where material from them is adapted.

## ManimGX and its official agent skill

- Project: https://github.com/academa-labs/manimgx — documentation https://manimgx.academa.ai/
- License: MIT. Copyright (c) 2026 Academa, Inc.
- Use here: ManimGX is the runtime renderer. It is **not** redistributed; users install it
  from PyPI. Its native wheels are GPL-3.0-or-later as a whole (they include x264) and bundle
  other components under their own licenses — see ManimGX's `LICENSE-THIRD-PARTY`.
- Adapted material: the workflow guidance of the official skill
  (`skills/manimgx/SKILL.md`: installation with `uv tool`, scene authoring conventions,
  inspect-then-draft-render loop, sampled-inspection caveats) is preserved and expanded in
  `skills/manimgx/SKILL.md` and its references, under the MIT terms below.

> MIT License — Copyright (c) 2026 Academa, Inc.
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software
> and associated documentation files (the "Software"), to deal in the Software without
> restriction, including without limitation the rights to use, copy, modify, merge, publish,
> distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the
> Software is furnished to do so, subject to the following conditions: The above copyright notice
> and this permission notice shall be included in all copies or substantial portions of the
> Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
> INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR
> PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR
> ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
> ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

## Math-To-Manim

- Project: https://github.com/HarleyCoops/Math-To-Manim
- License: MIT. Copyright (c) 2025-2026 Christian H. Cooper.
- Use here: architectural inspiration only (staged pipeline, reverse knowledge tree, camera
  grammar, evidence-based review). Ideas are re-expressed in original prose and code; no code
  or prompts are copied. A few short phrases are quoted with attribution in
  `skills/manimgx/references/research-synthesis.md`.

## Comparative research references (conceptual study only)

The repositories below were reviewed for comparative analysis (`skills/manimgx/references/research-synthesis.md` §7 and `source-provenance.md`). **No code, prompts, assets, or documentation text from any of them is included or copied here**; every adopted concept was independently re-designed and verified against ManimGX 0.1.1 in original prose and code:

- `adithya-s-k/manim_skill` (MIT root; `skills/manimgl-best-practices` CC BY-NC-SA 4.0)
- `marcelo-earth/generative-manim` (Apache-2.0 root; `animo/` MIT)
- `Wing900/ManimCat` (GNU AGPL-3.0-or-later)
- `Yusuke710/manim-skill` (MIT)
- `NousResearch/hermes-agent` (`skills/creative/manim-video`, MIT)

## Tools used at run time (not distributed)

- [uv](https://github.com/astral-sh/uv) and [ty](https://github.com/astral-sh/ty) — Astral, MIT/Apache-2.0.
- [sympy](https://www.sympy.org) (BSD-3-Clause), [PyAV](https://github.com/PyAV-Org/PyAV)
  (BSD-3-Clause; bundles FFmpeg), [Pillow](https://python-pillow.org) (MIT-CMU) — fetched into
  throwaway environments only when optional checks run.

The names ManimGX, Manim, Math-To-Manim and 3Blue1Brown belong to their owners; their use
here is descriptive and implies no affiliation or endorsement.
