# Three-dimensional scenes

Tested pattern: `examples/three_dimensional_surface.py`.

## Camera

- `class X(m.ThreeDScene)`. `phi` = angle from straight above (0 = top-down, looks like 2D),
  `theta` = angle around the vertical axis (−90° puts +x to the right), `zoom`, `frame_center`.
- `self.set_camera_orientation(...)` (instant) to establish; `self.move_camera(phi=, theta=,
  zoom=, frame_center=, run_time=)` (one play) to move; `added_anims=[...]` to animate
  alongside the camera move.
- `begin_ambient_camera_rotation(rate=0.08–0.15)` keeps a set piece alive; stop it before a
  precise move. Rates > 0.3 rad/s feel like spinning.
- Choreography: top-down establish (color = height) → tilt to reveal shape (phi 55–70°) →
  slow orbit → push in (zoom ≤ ~1.5 with text on screen) → pull back. Every push-in gets a
  pull-back.
- Ground the object: keep a faint reference plane or axes, and use oblique views with real
  parallax; a `ThreeDScene` seen from straight above reads as 2D.
- Framing: keep the geometry in the middle ~70 % of the height for the whole orbit, clear of a
  top formula band and a bottom caption band. Perspective comes from an eye `focal_distance`
  (20) from the frame centre (manimgx-api.md pitfall 25); keep geometry well inside it.
- Vector fields and lattices: arrows shorter than ~40 % of the grid spacing, so tips never meet.

## Text in 3D

```python
def card(mob):  # dark plate: readable over any geometry
    return m.VGroup(m.BackgroundRectangle(mob, color=BG, fill_opacity=0.9, buff=0.15, corner_radius=0.08), mob)

formula = card(m.MathTex(r"z = \tfrac14(x^2 - y^2)")).to_corner(m.UL, buff=0.35)
self.add_fixed_in_frame_mobjects(formula)
self.remove(formula)            # registered as fixed, but not visible yet
self.play(m.Write(formula))     # now animate it in
```

- Fixed-in-frame text stays still while the camera moves. Without a plate, surfaces and axis
  lines can show through/over it (seen in testing) — always use a plate in 3D.
- Labels that belong to 3D points (axis names, point names) may stay in world space; keep them
  few, and check them at several camera angles.
- Swap captions: build the new caption, register it fixed, `remove` it, then
  `self.play(m.FadeOut(old), m.FadeIn(new))`.

## Surfaces

```python
surface = m.Surface(lambda u, v: axes.c2p(u, v, f(u, v)), u_range=[-R, R], v_range=[-R, R],
                    resolution=(48, 48), checkerboard_colors=False, fill_opacity=0.9,
                    stroke_width=0.4, stroke_color="#1C2330")
surface.set_fill_by_value(axes=axes, colorscale=[("#2E5EAA", -1.7), ("#E8ECF2", 0), ("#C2413B", 1.7)], axis=2)
surface.set_material(m.Material(roughness=0.45, reflectance=0.4))
self.add(m.SunLight([-4, -3, 6], intensity=1.4), m.AmbientLight(intensity=0.35))
```

- Build surfaces through `axes.c2p` so they share the axes' scale.
- Resolution: 32–48 per side is smooth; 64+ costs render time (a 48×48 surface at 1080p60 took
  ~31 s for 26.6 s of film on an integrated laptop GPU vs ~8 s for 2D films).
- The default checkerboard is two blues; pass `checkerboard_colors=False` to use a colorscale.
- Lights are optional; without them shading is plain. With `SunLight`, place it above and in
  front of the main camera direction. `Material(metallic, roughness, reflectance)`.
- Curves on a surface: lift by ~0.03 (`height(u, v) + LIFT`) or depth testing hides them.
- Other solids (D): `Sphere(radius, resolution)`, `Cube`, `Cylinder`, `Cone`, `Torus`, `Prism`,
  `Line3D`, `Arrow3D`, `Dot3D` (T), polyhedra. Thousands of points: one `PMobject` (T), not
  thousands of `Dot`s.

## Quality checks specific to 3D

- `manimgx inspect` gives storyboards and timeline but **no layout checks** in 3D: read every
  storyboard panel and inspect `-t` during each camera move (start, middle, end).
- Check: text readable on its plate; nothing important hidden behind the surface at the
  chosen angles; perspective not distorting labels; zoom not cropping key geometry; color
  scale legible; the orbit does not end on an uninformative angle.
