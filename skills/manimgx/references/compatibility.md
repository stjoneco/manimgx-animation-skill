# ManimCE / ManimGL → ManimGX (Conversion mode)

Never install ManimCE or ManimGL to "compare": convert by reading, then prove the result by inspecting
and rendering with ManimGX. ManimGX keeps CE's *names*; behavior is ManimGX's own
(https://manimgx.academa.ai/user-guide/coming-from-manim-ce/index.md).

## Procedure

1. Read the whole CE file. List every import, scene class, plugin (`manim_voiceover`,
   `manim_slides`, `manim_physics`…), config/quality flag, asset, LaTeX template and custom
   `TexTemplate`.
2. Rewrite imports: `import manimgx as m` and `import numpy as np`; prefix names with `m.`
   (or `from manimgx import *` if the user insists on star-imports — still add numpy).
3. Apply the table below. Then run `validate_scene.py`: `ty` lists every name or keyword that
   does not exist, and the CE-idiom warnings list renamed/deprecated calls. Fix until clean.
4. `manimgx inspect` the scene; compare storyboards with what the CE scene was meant to show
   (ask for the CE video if available). Pay attention to the behavior changes below.
5. Draft render; review motion strips; final render. Report every behavior change the user
   will notice (e.g. rotation now rigid, frame size in tall videos).

## Mapping

| Manim CE | ManimGX |
|---|---|
| `from manim import *` (brings `np`) | `import manimgx as m` + `import numpy as np` |
| `from manim.utils.x import y` | `m.y` (every name is on the package) |
| `manim -pqh scene.py S` / `-ql` | `manimgx render scene.py S` (1080p60) / `-r 854x480 --fps 15` |
| `config.quality`, `--format gif` | `-r WxH --fps N`; MP4 only |
| `ShowCreation` | `Create` |
| `MovingCameraScene` | `Scene` (`self.camera.frame` always exists) |
| `ApplyMethod(mob.f, x)`, `ScaleInPlace`, `FadeToColor` | `mob.animate.f(x)` |
| `get_width()`, `get_height()`, `get_color()` | `.width`, `.height`, `.color` |
| `set_width(w)`, `set_height(h)` | `.width = w` / `.scale_to_fit_width(w)` (and `height`) |
| `arrange_submobjects` | `arrange` |
| `rotate_about_origin(a)` | `rotate(a, about_point=m.ORIGIN)` |
| `get_edge_center(UP)` | `get_top()` (and `get_bottom/left/right`) |
| `PGroup` | `Group`; `VGroup` and `Group` are one class |
| `add_foreground_mobject` | `add_foreground_mobjects` (draw order only, not 2D camera lock) |
| ManimGL: `from manimlib import *`, `TexText`, `self.frame`, `.fix_in_frame()`, `.set_backstroke()`, `.reorient(...)` | `import manimgx as m`, `m.Tex`/`m.Typst`, `self.camera.frame`, `ThreeDScene.add_fixed_in_frame_mobjects(...)`, `m.BackgroundRectangle(..., fill_opacity=0.9)`, `set_camera_orientation`/`move_camera` |
| `TexTemplate`, `\usepackage`, `\def`, `\newcommand` | not available: Typst conversion; rewrite macros inline or use `m.MathTypst` |
| `MathTex("x={{y}}")` (part only at start/after space) | `{{…}}` makes a part anywhere |
| manim-voiceover `with self.voiceover(text=…) as tracker` + bookmarks | `self.say("… [words] …", anim1, …)` |
| manim-slides `self.next_slide(loop=True)` | `self.next_section(name, "presentation.loop")`, `manimgx present` |
| `self.renderer.time`, frame counting in updaters | use `dt` updaters or a `ValueTracker` driven by `play` |
| `self.camera.frame` in `ThreeDScene` via `.animate` | `move_camera(...)` / `set_camera_orientation(...)` |
| `Code(file_name=…)` | check `m.Code` signature with ty before use |

## Behavior differences to expect

- **Frame**: same 14.2 × 8 for wide video; tall video is 8 wide × 14.2 high (CE: 4.5 wide).
- **Time**: every frame is the scene at its exact time; updaters get exact elapsed time; `dt`
  updaters run on their own fixed clock (simulations match at every fps).
- **`.animate`** applies its calls when the animation *starts*; in `Succession` each `.animate`
  starts where the previous ended.
- **Rotation** is rigid about one point; animations of one mobject starting together *add*.
- **Unknown keywords** are silently ignored at run time — run ty.
- **Text** is typeset by Typst with bundled fonts (default New Computer Modern); metrics differ
  slightly from CE+LaTeX, so re-check layouts.
- **Booleans** (`Union` …) need skia-pathops (bundled natively; absent in the browser).
- **Accepted but ignored**: several CE keywords are kept so code runs but do nothing (Surface's
  per-piece styling, `next_section(skip_animations=)`, …). The validator lists every one it
  finds in your scene, read from the installed docstrings.

## What not to do

- Don't keep a CE install around for side-by-side checks, and don't vendor CE code.
- Don't preserve CE bugs or workarounds "for compatibility" (e.g. the CE 0.19 top-down
  `ThreeDScene` trick for zooming formulas — in ManimGX use a 2D `Scene` and the frame).
