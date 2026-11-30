# Choreography, camera and pacing (Stage E → F)

Every motion must serve a mathematical, narrative or attentional purpose. If you cannot say
what a motion teaches, cut it.

## Camera grammar (adapted from Math-To-Manim's Mythos grammar, mapped to ManimGX)

| Verb | Purpose | ManimGX |
|---|---|---|
| ESTABLISH | show the whole stage before details | default frame; in 3D `set_camera_orientation(phi=…, theta=…)` |
| ZOOM_IN | fly into the term/region being explained (×1.5–3) | 2D: `self.play(self.camera.frame.animate.scale(0.4).move_to(target))`; 3D: `self.move_camera(zoom=1.5, frame_center=point)` |
| PULL_BACK | restore context — **every ZOOM_IN gets one** | 2D: `frame.animate.scale(1/0.4).move_to(m.ORIGIN)`; 3D: `move_camera(zoom=1, frame_center=m.ORIGIN)` |
| TERM_TOUR | visit formula parts one by one with a caption each | `Indicate(eq[i], color=…)` + caption swap, or small zooms |
| TILT_3D | leave top-down for shape (phi 55–70°) | `move_camera(phi=62*m.DEGREES, theta=-50*m.DEGREES, run_time=3)` |
| ORBIT | keep a 3D set piece alive | `begin_ambient_camera_rotation(rate=0.08–0.15)` … `stop_ambient_camera_rotation()` |
| CAPTION | plain-language line, bottom band | fixed-in-frame in 3D; replace, never stack |
| TRANSFORM | one object becomes another *because* of the math | `Transform`, `TransformMatchingTex`, `ApplyMatrix` |
| BEAT | deliberate stillness to read/absorb | `self.wait(0.6–1.6)`; ≥ 2 s on the final frame |
| MICROSCOPE | show a limit: zoom follows the shrinking parameter so the local picture keeps its size while the curve straightens | `frame.add_updater(lambda f: f.scale_to_fit_width(W0 * s()).move_to(P + (Z0 - P) * s()))` with `s = d/d0`; compensate stroke widths (see manimgx-api.md pitfalls 11–14); `examples/derivative_of_sine.py` |

House rules: one camera move at a time; no camera motion while the viewer must read a
new formula; 3D set pieces are never fully still (slow orbit), 2D stages mostly are. For
moving 2D cameras, remember `add_foreground_mobjects()` only raises draw order (it does not
lock HUD text to the frame — pitfall 32).

## Timing (seconds, at normal pace)

- Create/Write a simple shape or short formula: 1–1.5; a long formula: 2–2.5.
- A transform the viewer must *follow*: 1.5–3. Camera tilt/orbit segment: 2.5–4.
- Hold after a new formula: ≈ 0.25 s per symbol group, min 0.8. After the revelation: 1.5–2.5.
- Reading time for captions: ≈ 0.3 s per word + 0.5.
- Budget each beat as ≤ 70 % motion and ≥ 30 % settled hold, so it can be read.
- Running long (> 15 % over the plan)? Trim holds and orbits first; never the revelation or
  the signature zoom.
- Total: Quick 10–25, Standard 30–90, Cinematic 90–180 (unless the user says otherwise).

## Rate functions

`m.smooth` (default) for most moves; `m.linear` for time itself (simulation clocks, sweeps
that represent uniform parameters); `m.ease_out_cubic` for approaching a limit (fast then
settling); `m.there_and_back` for "try and return"; avoid bouncy/elastic easing in math films.
To slow down one moment of a precomputed trajectory, drive its `ValueTracker` with a monotonic
warp, e.g. `rate_func=lambda t: float(np.interp(t, [0, .4, .6, 1], [0, .3, .7, 1]))` (T): the
path stays the same, only the clock changes.

## Simultaneity

- Things that are *one* change move together (`self.play(a, b, c)`): grid + vectors + square
  under a matrix.
- Things that are a sequence use `LaggedStart(..., lag_ratio=0.15–0.3)` or separate plays.
- Cues at exact offsets inside one beat (T): `m.AnimationGroup(m.Succession(m.Wait(0.3), a),
  m.Succession(m.Wait(0.8), b), m.Wait(2.0), lag_ratio=0)` — the trailing `Wait` fixes the
  beat's length, so the offsets are not rescaled.
- Labels that orbit should stay upright: move each label's centre along the path with a
  `ValueTracker` updater instead of rotating the group.
- Never animate two unrelated focal points at once; dim what is not the subject.

## Transitions

- Keep the stage; move the panel. Swap captions in sequence, `FadeOut(old, run_time=0.25)` then
  `FadeIn(new, shift=0.1*UP)`, so two sentences never overlap mid-fade.
- Carry objects forward: `TransformFromCopy` from where a quantity came from to where it is
  used next (the viewer sees provenance).
- Replace repetitive fade-in/fade-out with motion that carries meaning: shift, grow from the
  thing that caused it, transform from a predecessor. Vary consecutive beat layouts and entry
  rhythms (fast setup → slow reveal → pause to absorb) rather than repeating identical timing.
- Annotation lifecycle: callouts, braces and highlight boxes **appear → hold → disappear**
  when the point lands; never leave expired annotations stacked as clutter.
- End on a composed tableau that summarizes the film; hold it (avoid ending on `FadeOut(all)`
  unless explicitly asked, so the closing frame is informative rather than blank).
