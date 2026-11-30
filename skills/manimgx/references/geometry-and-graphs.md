# Geometry, graphs and 2D transformations

## Geometry from computation

- Define points as numpy arrays at module level from the math (`A = np.array([x, y, 0.0])`),
  then build mobjects from them. Positions are `[x, y, 0]`.
- `m.Polygon(*pts)`, `m.Line(p, q)`, `m.DashedLine`, `m.Arrow(p, q, buff=0)` (arrows stop short
  of their endpoints unless `buff=0`), `m.Dot(p)`, `m.RightAngle(m.Line(C, A), m.Line(C, B), length=0.2)`.
- **Transforming polygons**: `Transform(poly, m.Polygon(*new_pts))` moves vertex *i* to vertex
  *i*. Keep the same vertex count and order so the in-between shapes are meaningful (a shear
  interpolates as a shear — `examples/geometric_proof.py`). Verify invariants (area) with
  a shoelace `assert` for every stage.
- **Rigid moves for dissection proofs**: when the argument is "these same pieces fit again",
  move the *same* polygon objects with `shift`/`rotate(angle, about_point=…)` instead of
  morphing outlines, so the viewer sees that nothing changed shape. Morph (`Transform`) only when
  the change itself is the mathematics (shear, scaling).
- **Keep invariants true during the move, not only at its ends.** `Transform` interpolates
  points in straight lines: a length-2 rod turned a quarter turn by `Transform` is 1.41 long
  halfway (measured on 0.1.1); `Rotate` keeps it at 2. Drive anything with a claimed invariant
  (length, area, angle, contact, "stays on the circle") from one tracker or a rigid move, and
  assert the invariant where it is built:

  ```python
  theta = m.ValueTracker(0.0)

  def rod() -> m.Line:
      end = L * np.array([np.cos(theta.get_value()), np.sin(theta.get_value()), 0.0])
      line = m.Line(m.ORIGIN, end)
      assert abs(line.get_length() - L) < 1e-6  # checked at every frame by `manimgx inspect`
      return line

  self.add(m.always_redraw(rod))
  self.play(theta.animate.set_value(np.pi / 2), run_time=2)
  ```

  `manimgx inspect` runs scene code at every frame (only layout checks are sampled), so such
  asserts cost nothing and catch a mid-move error the storyboard would not show. Do not put
  the check in an updater of the mobject being transformed: its updaters pause during the
  `Transform`.
- Layering: later-added mobjects draw on top; `set_z_index(k)` overrides (labels at 2,
  moving fills at 0, highlight boxes at −1).

## Axes and plots

```python
axes = m.Axes(x_range=[-0.5, 4, 1], y_range=[0, 7, 1], x_length=6.8, y_length=5.6,
              axis_config={"color": MUTED, "stroke_width": 2}, tips=False)
graph = axes.plot(f, x_range=[-0.4, 3.25], color=SKY)     # keep f(x) inside y_range
dot = m.Dot(axes.c2p(2, f(2)))
```

- `axes.c2p(x, y)` converts graph coordinates to scene points — use it for every point on a
  graph. `add_coordinates()` numbers the ticks; `get_axis_labels("x", "y")`.
- Restrict `x_range` of plots so the curve stays inside the axes' box; clip derived lines
  (secants, tangents) to the box analytically (`examples/animated_function.py`): content
  that leaves the axes is only a *note* in inspection but looks careless.
- Area: `axes.get_area(graph, x_range=[a, b], opacity=0.5)`; Riemann sums:
  `axes.get_riemann_rectangles(graph, x_range=[a, b], dx=…)` (animate dx shrinking by
  rebuilding with `always_redraw` or `Transform` between rectangle sets).
- Moving points on graphs: one `ValueTracker` for the parameter; everything else derived
  (`always_redraw` or updaters). See simulations-and-updaters.md.

## Planes and linear maps

- `m.NumberPlane(x_range=[-10, 10, 1], y_range=[-10, 10, 1], background_line_style={...})`:
  make the transformed plane larger than the frame so its edges never show after the map.
  Keep a faint static plane underneath for reference.
- `m.ApplyMatrix(M3, mob)` with a 3×3 matrix (`[[a, b, 0], [c, d, 0], [0, 0, 1]]`) moves a
  plane/polygon. For arrows, animate `vec.animate.put_start_and_end_on(m.ORIGIN, M @ v)`
  instead, so tips are not sheared (`examples/linear_transformation.py`).
- Show columns as destinations: color matrix columns like the basis vectors
  (`matrix.get_columns()[0].set_color(I_HAT)`), mark targets before applying.
- Determinant = area factor: transform the unit square with the plane and fill it.
- Eigenvectors: draw the span lines first; vectors on them stay on them (only scale) while
  others rotate; check eigenpairs with `np.linalg.eig` and assert them.
- `m.LinearTransformationScene` exists (D) but a plain `Scene` gives more control.

## Other 2D tools (documented; verify with ty before use)

`ComplexPlane` + `ApplyComplexFunction`, `PolarPlane`, `NumberLine`, `VectorField`,
`ArrowVectorField(func)`, `StreamLines`, `ParametricFunction(f, t_range=)`, `ImplicitFunction`,
`BarChart`, `Brace(mob, m.DOWN)` + `BraceLabel`, `Union/Intersection/Difference` (skia-pathops).
