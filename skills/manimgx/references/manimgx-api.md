# ManimGX API — verified working set (0.1.1)

Legend: **T** = exercised in this skill's examples/tests on 0.1.1; **D** = documented by
ManimGX but not exercised here (verify before relying on it). Anything not listed: look it up.

## Look things up (in this order)

1. **Type check** — `python3 ${CLAUDE_SKILL_DIR}/scripts/validate_scene.py scene.py` runs
   `ty` against the installed package: unknown names, wrong keywords, unknown `.animate`
   methods and wrong argument types are reported with line numbers. (At run time most
   mobjects silently *ignore* unknown keywords — only `ty` tells you.)
2. **Signature/docstring** from the interpreter that runs scenes:
   ```bash
   PY=$(head -1 "$(command -v manimgx)" | sed 's/^#!//')
   $PY -c "import inspect, manimgx as m; print(inspect.signature(m.Surface)); print(m.Surface.__doc__)"
   $PY -c "import manimgx as m; print([n for n in dir(m) if 'Arrow' in n])"
   ```
3. **Docs as Markdown**: https://manimgx.academa.ai/llms.txt (index; each page has an
   `index.md`), https://manimgx.academa.ai/llms-full.txt (everything), Reference pages per
   topic, Gallery with ~50 complete films.
4. **Installed source**: `$PY -c "import manimgx, os; print(os.path.dirname(manimgx.__file__))"`.

## Scenes and time

| Item | Notes | |
|---|---|---|
| `m.Scene`, `construct(self) -> None` | every scene's camera moves (`self.camera.frame`) | T |
| `self.play(*anims, run_time=, rate_func=)` | default 1 s, `m.smooth` | T |
| `self.wait(s)` / `self.add(...)` / `self.remove(...)` | add/remove are instant | T |
| `self.camera.frame.animate.scale(k).move_to(p)` | 2D pan/zoom | T |
| `m.ThreeDScene` + `set_camera_orientation(phi, theta, gamma, zoom, focal_distance, frame_center)` | instant | T |
| `move_camera(phi=, theta=, zoom=, frame_center=, added_anims=[...], run_time=)` | one play; `zoom=2, frame_center=p` pushes in on `p` | T |
| `begin_ambient_camera_rotation(rate)` / `stop_ambient_camera_rotation()` | rad/s | T |
| `add_fixed_in_frame_mobjects(...)` / `remove_fixed_in_frame_mobjects(...)` | HUD text in 3D | T |
| `self.next_section(name, notes=)` | slides for `manimgx present` | D |
| `self.add_subcaption(text, duration, offset)` | captions → `.srt` | D |
| `Scene().render("out.mp4")` | render from Python; returns `Film` | D |
| `m.config.background_color`, `pixel_width/height`, `frame_rate` | set after import | T (background) |

## Mobjects

- Shapes: `Circle, Square, Rectangle, RoundedRectangle, Triangle, Polygon(*pts), RegularPolygon,
  Star, Arc, Sector, Annulus, Ellipse, Line, DashedLine, Arrow(start, end, buff=0), Vector,
  DoubleArrow, CurvedArrow, Dot, Dot3D, Elbow, RightAngle(l1, l2, length=), Angle(l1, l2)` (T for
  Polygon, Line, DashedLine, Arrow, Dot, Dot3D, RightAngle, Circle, Square).
- Annotations: `Brace, BraceLabel, SurroundingRectangle(mob, buff=, corner_radius=, stroke_width=, fill_*)`,
  `BackgroundRectangle(mob, color=, fill_opacity=, buff=, corner_radius=)` (T), `Underline, Cross, Title`.
- Groups: `VGroup`/`Group` (same class), `.arrange(dir, buff=, aligned_edge=)` (T), indexing (T).
- Paths: `VMobject().set_points_as_corners(pts)` (T), `pointwise_become_partial(full, a, b)`,
  `TracedPath(point_func, dissipating_time=)` (D), `DashedVMobject(vmob, num_dashes=)` (T).
- Text/math: `Text, MathTex, Tex, Typst, MathTypst, DecimalNumber, Integer, Paragraph,
  BulletedList, Code` — see mathematical-typesetting.md (T for Text, MathTex, Typst, MathTypst,
  DecimalNumber). `Typst("#box[…] <tag>").select("tag")` and `MathTypst("{{ … : tag }}").select("tag")`
  return a `VGroup` of the tagged parts (T). Resize via `.width = …` / `.height = …` or
  `.scale_to_fit_width/height(…)` (no `set_width`/`set_height`) (T).
- Graphs: `Axes(x_range=[a,b,step], y_range=, x_length=, y_length=, axis_config=, tips=)` (T),
  `.plot(f, x_range=)` (T), `.c2p(x, y)` (T), `.get_area`, `.get_graph_label`, `.get_axis_labels`,
  `.get_riemann_rectangles`, `.get_secant_slope_group`, `.input_to_graph_point` (D),
  `NumberPlane(x_range=, y_range=, background_line_style=, axis_config=)` (T), `ComplexPlane,
  PolarPlane, NumberLine, ParametricFunction(f, t_range=)` (T), `FunctionGraph, ImplicitFunction,
  VectorField, ArrowVectorField, StreamLines, BarChart` (D).
- Matrices/tables: `Matrix(entries, h_buff=)` + `.get_columns()` (T), `IntegerMatrix, DecimalMatrix,
  MathTable, Table` (D).
- 3D: `ThreeDAxes(x_range, y_range, z_range, x_length, y_length, z_length, axis_config)` (T),
  `Surface(func, u_range, v_range, resolution=(nu, nv), checkerboard_colors=False|(..), fill_opacity,
  stroke_width, stroke_color)` (T), `.set_fill_by_value(axes=, colorscale=[(color, value), …], axis=2)` (T),
  `.set_fill_by_checkerboard(...)`; `Sphere(radius=)`, `Cube(side_length=)` (T); `Cylinder, Cone, Torus,
  Prism, Line3D, Arrow3D, Polyhedron family` (D).
- Lights/materials (3D): `SunLight(location, intensity, shadows)`, `AmbientLight(intensity)` (T);
  `PointLight, SpotLight, EnvironmentLight(picture)` (D); `mob.set_material(m.Material(metallic,
  roughness, reflectance))` (T). Without lights a scene keeps plain shading.
- Images/SVG: `ImageMobject(path)`, `SVGMobject(path)` (D; paths are checked by the validator).
- Point clouds: `PMobject(stroke_width=2).add_points(pts_Nx3, color=…)` (T: 5,000 points in a
  `ThreeDScene`): one mobject instead of thousands of `Dot`s.
- Booleans: `Union, Difference, Intersection, Exclusion` (D; not in the browser build).

## Animations

- Show/hide: `Create, Uncreate, Write, Unwrite, DrawBorderThenFill, FadeIn(mob, shift=, scale=),
  FadeOut, GrowFromCenter, GrowArrow, GrowFromPoint, SpinInFromNothing` (T for the common ones).
- Change: `.animate` chains (T), `Transform` (keeps the source object) vs `ReplacementTransform`
  (swaps in the target) (T), `TransformFromCopy` (T), `TransformMatchingTex` (T),
  `ChangeDecimalToValue(decimal_mob, target)` (T),
  `TransformMatchingShapes, FadeTransform, ApplyMatrix(matrix3x3, mob)` (T for ApplyMatrix),
  `ApplyFunction, ApplyPointwiseFunction, ApplyComplexFunction, Homotopy, MoveAlongPath, Rotate` (D).
- Emphasis: `Indicate(mob, color=)` (T — per-object, see pitfalls), `Circumscribe` (T), `Flash,
  Wiggle, FocusOn, ShowPassingFlash, ApplyWave` (D).
- Composition: `AnimationGroup, LaggedStart(*anims, lag_ratio=), Succession, LaggedStartMap` (T for
  LaggedStart).
- Rate functions: `m.smooth` (default), `m.linear`, `m.ease_out_cubic` (T), `rush_into, rush_from,
  there_and_back, double_smooth, running_start, lingering, ease_in_out_sine, …` (D).
- Updaters: `ValueTracker` (T), `mob.add_updater(f)` with `f(mob)` or `f(mob, dt)` (T),
  `m.always_redraw(factory)` (T), `clear_updaters()` (T). `UpdateFromAlphaFunc` (D).
- Sound/voice: `m.Sound(path)`, `m.Sound.of(fn, duration)` (T), `.gain()` / `.fade_in()` /
  `.fade_out()` / `.loop()` / `.duck(dB)` (T for `Sound.of` + `duck`), `self.add_sound(sound)`,
  `self.say(script, *anims, voice=)`, `m.Speech(source, text=, words=, rate=)`,
  `m.voices.Word(text, start, end)`, `m.voices.Fal(model, …)` (T for say with a custom voice and with
  a recording; Fal not exercised: needs a key).

## Pitfalls verified on 0.1.1

1. `-o` on `render`/`inspect` is relative to the **current working directory**, and the
   storyboard/`.srt` land beside that output.
2. `FadeIn` on an `always_redraw` group does not show the intended colors at the end: fade in
   a static copy, then `remove` it and `add` the redraw version.
3. `Indicate(VGroup(a, b, c))` on members far apart scales the *group* about its centre and
   throws the members around mid-animation: `self.play(*[m.Indicate(x) for x in (a, b, c)])`.
4. A `ParametricFunction` lying exactly on a `Surface` is partly hidden (depth): lift it ≈0.03
   along the normal / +z.
5. In 3D, a zoom that pushes geometry under fixed-in-frame text makes it unreadable, and axis
   lines can draw over that text: put text on a `BackgroundRectangle` plate and cap the zoom.
6. Lines/graphs leaving the axes region are only *notes* in inspection, but look sloppy: clip
   them to the axes box mathematically.
7. A `Transform` between polygons interpolates vertex *i* to vertex *i*: list target vertices
   in matching order (a shear then really looks like a shear).
8. `numpy` is not re-exported for you by contract (docs): `import numpy as np`.
9. `MathTex("a", "b")` and `{{…}}` make addressable parts; each part has `.tex_string`.
10. Text glyphs under 20 px tall at 1080p are flagged as too small (`font_size` ≈ 14 or less).
11. **Stroke widths are in scene units: they grow with camera zoom** (and do not shrink with
    `mob.scale`). For deep zooms compute widths from the frame:
    `stroke_width=base * min(1, frame.width / reference_width)` in `always_redraw` factories, and
    `mob.add_updater(lambda mb: mb.set_stroke(width=...))` for static mobjects during the zoom.
12. A `MathTex` fraction bar is a stroke: scaled-down fractions get a thick bar. Prefer `a / b`
    for readouts that are rescaled.
13. `DecimalNumber.set_value` recomputes its font size from its current size and raises
    `font_size must be greater than 0` after heavy down-scaling: build the number fresh each
    frame (`always_redraw` + `MathTex(f"{v:.3f}")`) and scale that.
14. `Scene` (2D) has no `add_fixed_in_frame_mobjects`; to keep a readout fixed on screen while
    the 2D camera zooms, rebuild it relative to `frame.get_center()` and `frame.width`.
15. `frame.add_updater(...)` works: tie the camera to a tracker (zoom follows a parameter);
    `frame.clear_updaters()` before animating the frame again.
16. Render sizes must be **even and positive** (`-r 641x360` is refused) and fps an integer.
17. `{{…}}` parts that contain braces are **split wrongly**: `MathTex(r"{{\frac{a}{b}}} + c")`
    gives the parts `\frac{a}{b` and `} + c`. Pass separate strings instead
    (`MathTex(r"\frac{a}{b}", "+ c")`); the validator warns about this pattern.
18. `tex_to_color_map` can cut inside commands (`{"x": RED}` with `\text{max}` fails with
    "unknown command \te"). Color whole parts by index, or `set_color_by_tex("x", c, substring=False)`.
19. Some keywords are accepted for Manim CE compatibility but **ignored**, e.g.
    `Surface(surface_piece_config=, should_make_jagged=, pre_function_handle_to_anchor_scale_factor=)`,
    `next_section(skip_animations=)`, `SVGMobject(opacity=)`. `validate_scene.py` reads the
    installed docstrings and warns for every such keyword, so the list follows your version.
20. `dt` updaters run on `m.config.simulation_rate` (60 ticks/s by default), independent of `--fps`.
21. The MP4 lasts the scene's duration rounded up to the frame grid **plus one closing frame**
    (26.1 s at 12 fps → 315 frames = 26.25 s); its track timescale equals the requested fps.
22. A non-raw `"\frac"` is a form feed plus `rac`: always write TeX in raw strings.
23. `DecimalNumber` widths change with their digits: keep a readout's left edge fixed
    (`next_to(label, m.RIGHT)` in the updater, or `move_to(anchor, aligned_edge=m.LEFT)`).
24. Inspect counts a plate as hiding lines behind text only at opacity ≥ 0.9
    (`cli/diagnostics.py`): the text's own `add_background_rectangle(opacity=0.9)` (default 0.75
    fails), or a separate filled shape drawn before the text that covers it plus 0.03 units.
    Repro: `Line` + `BackgroundRectangle(text, fill_opacity=0.82, buff=0.15)` + text → exit 1;
    0.9 → exit 0; 0.9 with `buff=0.02` → exit 1.
25. `ThreeDScene` perspective: the eye is `focal_distance` (default 20) from the frame centre,
    and the visible height there is `8 / zoom`. Geometry approaching the eye distorts.
    Repro: `m.ThreeDScene().camera.focal_distance_tracker.get_value()` → 20.0.
26. The TeX→Typst conversion accepts some broken TeX silently: `\frac{a}{}` gives an empty slot
    and `\begin{aligned} … \end{cases}` renders as `aligned`, both with exit 0; `\frac{a}`
    fails only at inspect (`missing argument: den`). `validate_scene.py` flags all three.
27. `manimgx inspect` exits 1 for layout problems **and** for a scene error or a `-t` time past
    the end (`error: the scene ends at …`). A completed report has the `Scene, N s, k plays`
    header and a `layout:` line; `render_pipeline.py` stops when either is missing.
28. `MathTypst` wraps `$…$` automatically: `MathTypst("$x^2$")` silently exits math mode and
    renders literal `x^2` (flagged by `validate_scene.py`). Multi-letter identifiers such as
    `PF` or `AB` raise `TypstError: unknown variable` unless quoted (`"PF"`); single letters
    and built-ins (`sin`, `cos`) stay unquoted. `TransformMatchingTex` raises on `MathTypst`;
    `TransformMatchingShapes` works but matches by shape, so changed terms cross-fade instead of
    travelling. Use `MathTypst` to colour or select parts, `MathTex` for derivations.
29. `DecimalNumber.animate.set_value(target)` morphs glyph outlines instead of counting
    smoothly (passes both `ty` and `inspect`!). Use `m.ChangeDecimalToValue(num, target)` or
    a `ValueTracker` + updater. `validate_scene.py` warns on this pattern.
30. `self.say()` gives each animation `max(its run_time, its span's duration)`, and without
    brackets the span is the whole line (documented in `Scene.say`): a `FadeIn` stretches over
    the sentence. Put an empty `[]` at the trigger word to keep its own `run_time`
    (`validate_scene.py` warns on long bracketless lines with a discrete animation).
31. `Text("Hello World")` strips spaces from its submobjects (`len == 10`, not `11`). Style
    substrings with `t2c={…}` or `Typst("#box[…] <tag>").select("tag")`, not character slices.
32. `add_foreground_mobjects()` only raises draw order; it does **not** lock a HUD to a moving
    2D camera (`add_fixed_in_frame_mobjects` exists only on `ThreeDScene`). For moving 2D
    cameras, reposition HUD elements from `self.camera.frame` in an updater, or transform the
    geometry instead of moving the camera.
33. `Text`, `MathTex` and `MathTypst` default to `#FFFFFF` even when `config.background_color`
    is light. On light themes, pass a dark base `color` explicitly before selective highlighting
    so operators and exponents stay visible. Nothing in inspect checks contrast.
34. Points are 3D: `m.Dot((1, 2))`, `m.Line((0, 0), (1, 1))`, `move_to((1, 2))` raise a NumPy
    broadcast error at run time (ty accepts them). Write `(x, y, 0)`. `m.Vector((1, 2))` is
    fine. `validate_scene.py` warns.
35. `Transform` interpolates points, so a rigid shape moved between two states changes size on
    the way (a length-2 rod rotated a quarter turn measures 1.41 halfway). Updaters on the
    mobject being transformed are paused, so an invariant check placed on it never runs. Move
    rigid things with `Rotate`/`shift`, or rebuild them from one tracker, and assert the
    invariant in an `always_redraw` builder: `manimgx inspect` runs scene code at every frame,
    so the assert is checked throughout the move (geometry-and-graphs.md).
