"""Why the derivative of sin θ is cos θ (ManimGX, Standard mode).

sin θ is the height of a point on the unit circle. Nudge the angle by dθ: the point moves a
distance dθ along the tangent, which is perpendicular to the radius, so the step makes the
same angle θ with the vertical as the radius makes with the horizontal. Its vertical part is
cos θ · dθ, hence d(sin θ)/dθ = cos θ (θ in radians).

For a finite step the tangent step and the true arc differ (at dθ = 0.6 the true rise is 43 %
smaller). A "microscope" ties the camera's zoom to dθ, so the triangle keeps its size on screen
while dθ shrinks: the arc straightens onto the tangent step and the ratio rise/dθ settles on
cos θ. A final sweep plots the slope of sin at every θ: it traces cos θ.

    manimgx inspect scene.py && manimgx render scene.py
"""

import numpy as np

import manimgx as m

BG = "#0F1217"
INK = "#E8ECF2"
MUTED = "#8A94A6"
SIN = "#5DA9E9"  # sin θ, the height
COS = "#3FB8AF"  # cos θ, the slope
STEP = "#F4A259"  # dθ and the tangent step
ANGLE = "#C792EA"  # θ
FOCUS = "#FFD166"
m.config.background_color = BG

C0 = np.array([-4.3, -0.3, 0.0])  # circle centre
R = 1.7  # screen units per unit of length
THETA0 = 0.9  # the moment we study
D_START, D_END = 0.6, 0.02
TAU = 2 * np.pi
FULL_W = m.config.frame_width
ZOOM = 0.4  # first zoom: the frame is 40 % of its full width (both angles θ in view)
Z1 = np.array([-3.6, 0.65, 0.0])  # where the first zoom looks


def on_circle(theta: float) -> np.ndarray:
    return C0 + R * np.array([np.cos(theta), np.sin(theta), 0.0])


def tangent_step(theta: float, d: float) -> np.ndarray:
    """End of the step of arc length d along the tangent at θ (direction of increasing θ)."""
    return on_circle(theta) + R * d * np.array([-np.sin(theta), np.cos(theta), 0.0])


def true_ratio(d: float) -> float:
    return float((np.sin(THETA0 + d) - np.sin(THETA0)) / d)


P0 = on_circle(THETA0)
# the facts the picture relies on
assert abs((tangent_step(THETA0, 0.3) - P0)[1] - R * 0.3 * np.cos(THETA0)) < 1e-12  # rise = cos θ dθ exactly
assert abs(true_ratio(1e-5) - np.cos(THETA0)) < 1e-4  # the limit
assert abs(true_ratio(D_END) - np.cos(THETA0)) < 0.01  # the readout ends within 0.01 of cos θ
assert true_ratio(D_START) < 0.75 * np.cos(THETA0)  # a finite step is visibly not the tangent step


class SinDerivative(m.Scene):
    def construct(self) -> None:
        frame = self.camera.frame

        def sized(r: float) -> float:
            """A radius that keeps its size on screen whatever the zoom."""
            return r * frame.width / FULL_W

        def stroke(width: float) -> float:
            """Stroke widths grow with camera zoom in ManimGX: below the first zoom's frame
            size, shrink them so lines keep the thickness they had at that zoom."""
            return width * min(1.0, frame.width / (ZOOM * FULL_W))

        # ---------------- the stage: circle (left) and graph (right) ----------------
        circle = m.Circle(radius=R, color=MUTED, stroke_width=3).move_to(C0)
        x_axis = m.Line(C0 + 2.1 * m.LEFT, C0 + 2.1 * m.RIGHT, color="#3A4558", stroke_width=2)
        y_axis = m.Line(C0 + 2.1 * m.DOWN, C0 + 2.1 * m.UP, color="#3A4558", stroke_width=2)
        axes = m.Axes(
            x_range=[0, 6.6, np.pi / 2],
            y_range=[-1.2, 1.2, 0.5],
            x_length=7.0,
            y_length=2.4 * R,  # the graph's height unit equals the circle's radius
            axis_config={"color": MUTED, "stroke_width": 2},
            tips=False,
        )
        axes.shift(np.array([-1.9, C0[1], 0.0]) - axes.c2p(0, 0))
        ticks = m.VGroup(*[
            # below the axis, except 2π: there the curves arrive from below
            m.MathTex(tex, font_size=36, color=MUTED).next_to(axes.c2p(x, 0), side, buff=0.35)
            for x, tex, side in ((np.pi / 2, r"\tfrac{\pi}{2}", m.DOWN), (np.pi, r"\pi", m.DOWN),
                                 (1.5 * np.pi, r"\tfrac{3\pi}{2}", m.DOWN), (TAU, r"2\pi", m.UP))
        ])

        theta = m.ValueTracker(0.0)

        def graph_point(t: float) -> np.ndarray:
            return axes.c2p(t, np.sin(t))

        def make_sin_trace() -> m.VMobject:
            t_now = max(theta.get_value(), 1e-3)
            curve = m.VMobject(stroke_color=SIN, stroke_width=4)
            curve.set_points_as_corners([graph_point(t) for t in np.linspace(0, t_now, max(2, int(t_now * 40)))])
            return curve

        radius = m.always_redraw(lambda: m.Line(C0, on_circle(theta.get_value()), color=INK, stroke_width=stroke(3)))
        height = m.always_redraw(lambda: m.Line(
            on_circle(theta.get_value()), [on_circle(theta.get_value())[0], C0[1], 0], color=SIN, stroke_width=stroke(4)))
        point = m.always_redraw(lambda: m.Dot(on_circle(theta.get_value()), radius=sized(0.08), color=INK))
        connector = m.always_redraw(lambda: m.DashedLine(
            on_circle(theta.get_value()), graph_point(theta.get_value()), color="#3A4558", stroke_width=stroke(2),
            dash_length=0.1 * frame.width / FULL_W))
        graph_dot = m.always_redraw(lambda: m.Dot(graph_point(theta.get_value()), radius=sized(0.07), color=SIN))
        sin_trace = m.always_redraw(make_sin_trace)
        sin_full = axes.plot(np.sin, x_range=[0, TAU], color=SIN, stroke_width=4)
        sin_label = m.MathTex(r"\sin\theta", font_size=38, color=SIN).move_to(axes.c2p(2.55, 1.05))

        def caption(text: str) -> m.Text:
            return m.Text(text, font_size=30, color=INK).to_edge(m.DOWN, buff=0.4)

        # ---------------- beat 1: the height draws a wave ----------------
        cap1 = caption("sin θ is the height of a point on the unit circle")
        self.play(m.Create(x_axis), m.Create(y_axis), m.Create(circle), m.Create(axes), m.FadeIn(ticks), run_time=1.5)
        still = m.VGroup(m.Line(C0, on_circle(0), color=INK, stroke_width=3), m.Dot(on_circle(0), radius=0.08, color=INK))
        self.play(m.FadeIn(still), m.FadeIn(cap1, shift=0.1 * m.UP))
        self.remove(still)
        self.add(radius, height, connector, sin_trace, point, graph_dot)
        self.play(theta.animate.set_value(TAU), run_time=6, rate_func=m.linear)
        self.remove(sin_trace)
        self.add(sin_full)
        self.play(m.Write(sin_label), run_time=0.8)

        # ---------------- beat 2: the question ----------------
        cap2 = caption("How fast does the height change?")
        self.play(theta.animate.set_value(THETA0), m.FadeOut(cap1), run_time=2)
        tangent = axes.plot(
            lambda t: np.sin(THETA0) + np.cos(THETA0) * (t - THETA0), x_range=[THETA0 - 0.85, THETA0 + 0.85],
            color=COS, stroke_width=4)
        slope_q = m.MathTex(r"\text{slope} = \,?", font_size=34, color=COS)
        slope_q.next_to(axes.c2p(THETA0 + 0.85, np.sin(THETA0) + 0.85 * np.cos(THETA0)), m.RIGHT, buff=0.15)
        self.play(m.Create(tangent), m.FadeIn(cap2), m.Write(slope_q), run_time=1.5)
        self.wait(1.5)

        # ---------------- beat 3: the angle at the centre, then zoom in and nudge ----------------
        angle_center = m.Arc(radius=0.45, start_angle=0, angle=THETA0, arc_center=C0, color=ANGLE, stroke_width=4)
        theta_center = m.MathTex(r"\theta", font_size=34, color=ANGLE).move_to(
            C0 + 0.72 * np.array([np.cos(THETA0 / 2), np.sin(THETA0 / 2), 0]))
        self.play(m.FadeOut(cap2), m.FadeOut(slope_q), m.Create(angle_center), m.Write(theta_center), run_time=1.2)
        self.wait(0.5)
        self.play(frame.animate.scale(ZOOM).move_to(Z1), run_time=2.2)

        d = m.ValueTracker(D_START)

        def step_end() -> np.ndarray:
            return tangent_step(THETA0, d.get_value())

        def corner() -> np.ndarray:
            return np.array([step_end()[0], P0[1], 0.0])

        step = m.always_redraw(lambda: m.Line(P0, step_end(), color=STEP, stroke_width=stroke(6)))
        run_leg = m.always_redraw(lambda: m.DashedLine(P0, corner(), color=MUTED, stroke_width=stroke(2), dash_length=0.04 * d.get_value()))
        rise_leg = m.always_redraw(lambda: m.Line(corner(), step_end(), color=COS, stroke_width=stroke(6)))
        true_arc = m.always_redraw(lambda: m.Arc(
            radius=R, start_angle=THETA0, angle=d.get_value(), arc_center=C0, color=INK, stroke_width=stroke(3)))
        true_point = m.always_redraw(lambda: m.Dot(on_circle(THETA0 + d.get_value()), radius=sized(0.06), color=INK))

        def plate(mob: m.Mobject) -> m.Mobject:
            return mob.add_background_rectangle(color=BG, opacity=0.9, buff=0.02)

        outward = np.array([np.cos(THETA0), np.sin(THETA0), 0.0])
        mid0 = (P0 + tangent_step(THETA0, D_START)) / 2
        step_label = plate(m.MathTex(r"d\theta", font_size=20, color=STEP)).move_to(mid0 + 0.2 * outward)
        t_end0 = tangent_step(THETA0, D_START)
        rise_label = plate(m.MathTex(r"\text{rise}", font_size=19, color=COS)).next_to(
            (corner_start := np.array([t_end0[0], P0[1], 0.0])) / 2 + t_end0 / 2, m.LEFT, buff=0.05)
        self.play(m.Create(step), m.FadeIn(step_label), run_time=1.2)
        self.play(m.Create(run_leg), m.Create(rise_leg), m.FadeIn(rise_label), run_time=1)
        self.wait(0.6)

        # ---------------- beat 4: the revelation — the same angle θ ----------------
        why = plate(m.Text("step ⟂ radius", font_size=19, color=MUTED)).move_to(np.array([-5.45, 1.75, 0.0]))
        angle_top = m.Arc(radius=0.12, start_angle=-np.pi / 2, angle=THETA0, arc_center=t_end0, color=ANGLE, stroke_width=4)
        theta_top = plate(m.MathTex(r"\theta", font_size=19, color=ANGLE)).move_to(
            t_end0 + 0.21 * np.array([np.cos(-np.pi / 2 + THETA0 / 2), np.sin(-np.pi / 2 + THETA0 / 2), 0]))
        self.play(m.FadeIn(why), m.Indicate(step, color=FOCUS), run_time=1)
        self.play(m.Create(angle_top), m.Write(theta_top), run_time=1.2)
        self.wait(0.8)
        rise_eq = plate(m.MathTex(r"\cos\theta\,d\theta", font_size=19, color=COS)).next_to(
            corner_start / 2 + t_end0 / 2, m.LEFT, buff=0.05)
        self.play(m.FadeTransform(rise_label, rise_eq), run_time=1)
        self.wait(1.2)

        # the microscope: zoom follows dθ, so the triangle keeps its size while dθ → 0
        # upper-right wedge of the view: the tangent line, radius and connector through P keep
        # their directions at every zoom, so this region stays empty as dθ shrinks
        offset = np.array([0.15, 0.235, 0.0])  # in frame widths, from the frame's centre

        def make_readout() -> m.VGroup:
            """Rebuilt each frame at a normal font size, then scaled to a fixed share of the
            frame: a DecimalNumber shrunk to microscope scale cannot be updated in place."""
            group = m.VGroup(
                # no fraction bar: a bar is a stroke, and strokes do not shrink with scale()
                m.MathTex(r"\bigl(\sin(\theta+d\theta)-\sin\theta\bigr)\,/\,d\theta =", font_size=40, color=INK),
                m.MathTex(f"{true_ratio(d.get_value()):.3f}", font_size=40, color=COS),
            ).arrange(m.RIGHT, buff=0.15)
            for part in group:
                part.add_background_rectangle(color=BG, opacity=0.9, buff=0.04)
            group.scale_to_fit_width(0.28 * frame.width)
            return group.move_to(frame.get_center() + offset * frame.width)

        readout = m.always_redraw(make_readout)
        # honesty check: the real point follows the arc, not the tangent step
        self.play(m.FadeOut(why), m.FadeOut(angle_top), m.FadeOut(theta_top), m.FadeOut(angle_center),
                  m.FadeOut(theta_center), m.FadeOut(rise_eq), m.FadeOut(step_label), run_time=1)
        self.play(m.Create(true_arc), m.FadeIn(true_point), run_time=1.2)
        self.play(m.FadeIn(readout), run_time=0.8)

        def follow(f: m.Mobject) -> None:
            s = d.get_value() / D_START
            f.scale_to_fit_width(ZOOM * FULL_W * s)
            f.move_to(P0 + (Z1 - P0) * s)

        thin = {circle: 3.0, y_axis: 2.0, x_axis: 2.0}
        for mob, width in thin.items():
            mob.add_updater(lambda mb, w=width: mb.set_stroke(width=stroke(w)))
        frame.add_updater(follow)
        self.play(d.animate.set_value(D_END), run_time=5, rate_func=m.smooth)
        frame.clear_updaters()
        target = m.MathTex(rf"\text{{as }} d\theta\to 0:\ \cos\theta = {np.cos(THETA0):.3f}", font_size=40, color=COS)
        target.add_background_rectangle(color=BG, opacity=0.9, buff=0.04)
        target.scale_to_fit_width(0.24 * frame.width).next_to(readout, m.DOWN, buff=0.1 * frame.width / 4, aligned_edge=m.RIGHT)
        self.play(m.FadeIn(target, shift=0.02 * frame.width * m.UP))
        self.wait(1.2)

        # pull back to the whole picture
        zoom_only = m.VGroup(step, run_leg, rise_leg, true_arc, true_point, readout, target)
        self.play(m.FadeOut(zoom_only), run_time=0.8)
        self.play(frame.animate.scale_to_fit_width(FULL_W).move_to(m.ORIGIN), run_time=3)
        for mob in thin:
            mob.clear_updaters()

        # ---------------- beat 5: the equation ----------------
        approx = m.MathTex(r"d(\sin\theta)", r"\approx", r"\cos\theta", r"\,d\theta", font_size=48)
        approx[0].set_color(SIN)
        approx[2].set_color(COS)
        approx[3].set_color(STEP)
        approx.move_to(np.array([2.2, 3.15, 0.0]))
        exact = m.MathTex(r"\frac{d}{d\theta}", r"\sin\theta", "=", r"\cos\theta", font_size=48)
        exact[1].set_color(SIN)
        exact[3].set_color(COS)
        exact.move_to(approx)
        self.play(m.Write(approx), run_time=1.5)
        self.wait(1)
        self.play(m.TransformMatchingTex(approx, exact), run_time=1.6)
        radians = m.Text("θ in radians: the step's length is dθ", font_size=28, color=MUTED).to_edge(m.DOWN, buff=0.4)
        self.play(m.FadeIn(radians))
        self.wait(1)

        # ---------------- beat 6: the slope at every θ traces cos θ ----------------
        self.play(m.FadeOut(tangent), theta.animate.set_value(0.0), run_time=1.5)

        def make_tangent() -> m.VMobject:
            t = theta.get_value()
            return axes.plot(lambda s: np.sin(t) + np.cos(t) * (s - t), x_range=[max(0, t - 0.7), min(TAU, t + 0.7)],
                             color=COS, stroke_width=3)

        def make_cos_trace() -> m.VMobject:
            t_now = max(theta.get_value(), 1e-3)
            curve = m.VMobject(stroke_color=COS, stroke_width=4)
            curve.set_points_as_corners([axes.c2p(t, np.cos(t)) for t in np.linspace(0, t_now, max(2, int(t_now * 40)))])
            return curve

        moving_tangent = m.always_redraw(make_tangent)
        cos_trace = m.always_redraw(make_cos_trace)
        slope_dot = m.always_redraw(lambda: m.Dot(axes.c2p(theta.get_value(), np.cos(theta.get_value())), radius=0.07, color=COS))
        self.add(moving_tangent, cos_trace, slope_dot)
        self.play(theta.animate.set_value(TAU), run_time=7, rate_func=m.linear)
        cos_label = m.MathTex(r"\cos\theta", font_size=38, color=COS).next_to(axes.c2p(TAU, 1), m.RIGHT, buff=0.15)
        self.play(m.FadeOut(moving_tangent), m.Write(cos_label), run_time=1)

        # ---------------- beat 7: conclusion ----------------
        box = m.SurroundingRectangle(exact, color=FOCUS, buff=0.15, corner_radius=0.08)
        self.play(m.Create(box), m.FadeOut(radians))
        self.wait(2.5)
