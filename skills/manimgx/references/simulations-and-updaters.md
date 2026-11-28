# Trackers, updaters and simulations

ManimGX evaluates each frame at its exact time. Write motion as a function of time or of a
tracker, never of a frame counter, so 30 fps drafts and 60 fps finals show the same film.

## One source of truth

```python
h = m.ValueTracker(1.2)
dot_q = m.always_redraw(lambda: m.Dot(axes.c2p(X0 + h.get_value(), f(X0 + h.get_value()))))
readout = m.DecimalNumber(0, num_decimal_places=3)
readout.add_updater(lambda d: d.set_value(slope(h.get_value())).next_to(label, m.RIGHT))
self.play(h.animate.set_value(0.002), run_time=4.5, rate_func=m.ease_out_cubic)
```

- `ValueTracker` holds the parameter; **everything** visible derives from it.
- `m.always_redraw(factory)` rebuilds a mobject each frame — simplest for shapes whose
  structure depends on the parameter (secant lines, traces). Keep factories cheap.
- `mob.add_updater(f)` mutates in place — better for many objects or heavy geometry.
- Updaters may take `dt`: `def f(mob, dt): mob.rotate(dt * m.PI)` — runs in plays *and*
  waits on a fixed clock; good for continuous motion.
- Stop with `mob.clear_updaters()` before the object should freeze.

## Deterministic simulations (preferred pattern)

Integrate the whole trajectory **before** `construct` runs (or at its start), on a fixed time
step, then index it by a `ValueTracker` that holds simulated time:

```python
TRAJ = integrate()                       # RK4, DT = 1e-3, shape (N, state)
TIMES = np.linspace(0, T_END, len(TRAJ))
def theta(t): return float(np.interp(t, TIMES, TRAJ[:, 0]))
clock = m.ValueTracker(0.0)
self.play(clock.animate.set_value(T_END), run_time=T_END, rate_func=m.linear)  # 1 s film = 1 s physics
```

Benefits: identical at every fps, scrub-able with `inspect -t`, checkable before rendering
(energy drift, periods — assert them), and the same data can draw a phase plot or a time
series. See `examples/physical_simulation.py`.

- Use `rate_func=m.linear` for clocks (smooth would distort physical time).
- Slow motion / fast forward: `run_time = T_END / speed`; say so on screen.
- Randomness: `rng = np.random.default_rng(7)`; never unseeded (the validator warns).
- Long histories: draw traces with `VMobject().set_points_as_corners(points_up_to_now)` in an
  `always_redraw`, sampling at a fixed density (e.g. 60 points per simulated second), or use
  `m.TracedPath(lambda: dot.get_center(), dissipating_time=…)` (D).
- Chaotic systems: show sensitivity honestly (two nearby starts), state integrator and step.

## Pitfalls (tested)

- `dt` updaters tick on `m.config.simulation_rate` (60/s by default), not on the export fps:
  a 30 fps draft and a 60 fps final show the same physics.
- `FadeIn(always_redraw_group)` ends with wrong colors: fade in a static copy built by the same
  factory, then `self.remove(copy); self.add(redraw_version)`.
- Updaters keep running while their mobject is being animated; animations of one mobject
  that start together add up. Don't animate a property an updater also sets.
- Heavy per-frame rebuilding (thousands of segments, surfaces) slows renders: precompute
  geometry, rebuild only what changes, or use `pointwise_become_partial` on a full path
  (pattern from ManimGX's Lorenz example).
