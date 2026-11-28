"""The derivative as the limit of secant slopes (ManimGX).

A secant through P = (2, f(2)) and Q = (2 + h, f(2 + h)) on f(x) = x³/4 − x + 3/2 has slope
(f(2 + h) − f(2)) / h = 2 + 1.5h + 0.25h². As h shrinks the secant turns into the tangent and
the slope readout settles on f′(2) = 2. The animation never evaluates h = 0: it shows the
trend and then states the limit.

One ValueTracker (h) drives everything; the secant, Q, the Δx/Δy legs and both readouts are
derived from it every frame, so the motion is frame-rate independent.
"""

import numpy as np

import manimgx as m

BG = "#0F1217"
INK = "#E8ECF2"
MUTED = "#8A94A6"
CURVE = "#5DA9E9"  # the function
SECANT = "#F4A259"  # the secant and h
TANGENT = "#3FB8AF"  # the limit
FOCUS = "#FFD166"
m.config.background_color = BG

X0 = 2.0
H_START, H_END = 1.2, 0.002
Y_MAX = 7.0  # top of the axes: nothing is drawn above it


def f(x: float) -> float:
    return 0.25 * x**3 - x + 1.5


def secant_slope(h: float) -> float:
    return (f(X0 + h) - f(X0)) / h


FPRIME = 0.75 * X0**2 - 1  # = 2, from the power rule
# the closed form of the secant slope, checked against the definition
for _h in (1.5, 0.3, 1e-3):
    assert abs(secant_slope(_h) - (2 + 1.5 * _h + 0.25 * _h**2)) < 1e-9
assert abs(secant_slope(1e-6) - FPRIME) < 1e-5


class SecantToTangent(m.Scene):
    def construct(self) -> None:
        axes = m.Axes(
            x_range=[-0.5, 4, 1],
            y_range=[0, 7, 1],
            x_length=6.8,
            y_length=5.6,
            axis_config={"color": MUTED, "stroke_width": 2},
            tips=False,
        ).to_edge(m.LEFT, buff=0.7).shift(0.2 * m.DOWN)
        graph = axes.plot(f, x_range=[-0.4, 3.25], color=CURVE, stroke_width=5)  # f(3.25) < Y_MAX
        f_label = m.MathTex(r"f(x)=\tfrac14 x^3 - x + \tfrac32", color=CURVE, font_size=34)
        f_label.next_to(axes.c2p(0.05, 6.5), m.RIGHT, buff=0.15)

        h = m.ValueTracker(H_START)

        def p_point() -> np.ndarray:
            return axes.c2p(X0, f(X0))

        def q_point() -> np.ndarray:
            x = X0 + h.get_value()
            return axes.c2p(x, f(x))

        def make_secant() -> m.Line:
            slope = secant_slope(h.get_value())
            # clip the line to the axes' box: x in [X0-1.1, X0+1.4], y in [0, Y_MAX]
            x_a = max(X0 - 1.1, X0 - f(X0) / slope)
            x_b = min(X0 + 1.4, X0 + (Y_MAX - f(X0)) / slope)
            line = m.Line(
                axes.c2p(x_a, f(X0) + slope * (x_a - X0)),
                axes.c2p(x_b, f(X0) + slope * (x_b - X0)),
                color=SECANT,
                stroke_width=4,
            )
            return line

        def make_legs() -> m.VGroup:
            p, q = p_point(), q_point()
            corner = np.array([q[0], p[1], 0.0])
            return m.VGroup(
                m.DashedLine(p, corner, color=MUTED, stroke_width=2),
                m.DashedLine(corner, q, color=MUTED, stroke_width=2),
            )

        dot_p = m.Dot(p_point(), color=INK, radius=0.07)
        label_p = m.MathTex("P", font_size=34, color=INK).next_to(dot_p, m.UL, buff=0.1)
        tick_2 = m.MathTex("2", font_size=30, color=MUTED).next_to(axes.c2p(X0, 0), m.DOWN, buff=0.15)
        dot_q = m.always_redraw(lambda: m.Dot(q_point(), color=SECANT, radius=0.07))
        secant = m.always_redraw(make_secant)
        legs = m.always_redraw(make_legs)

        # ---- right-hand panel: the definition and live readouts ----
        quotient = m.MathTex(r"\text{slope}", "=", r"\frac{f(2+h)-f(2)}{h}", font_size=46)
        quotient[2].set_color(SECANT)
        quotient.move_to([3.6, 2.4, 0])
        h_label = m.MathTex("h =", font_size=42, color=SECANT)
        slope_label = m.MathTex(r"\text{slope} =", font_size=42, color=INK)
        labels = m.VGroup(h_label, slope_label).arrange(m.DOWN, aligned_edge=m.RIGHT, buff=0.45)
        labels.move_to([3.0, 0.6, 0])
        h_value = m.DecimalNumber(H_START, num_decimal_places=3, font_size=42, color=SECANT)
        slope_value = m.DecimalNumber(secant_slope(H_START), num_decimal_places=3, font_size=42, color=INK)
        h_value.add_updater(lambda d: d.set_value(h.get_value()).next_to(h_label, m.RIGHT, buff=0.2))
        slope_value.add_updater(
            lambda d: d.set_value(secant_slope(h.get_value())).next_to(slope_label, m.RIGHT, buff=0.2)
        )

        # ---- beat 1: the curve and one point ----
        self.play(m.Create(axes), run_time=1.2)
        self.play(m.Create(graph), m.FadeIn(f_label, shift=0.2 * m.RIGHT), run_time=1.6)
        self.play(m.GrowFromCenter(dot_p), m.Write(label_p), m.FadeIn(tick_2))
        self.wait(0.5)

        # ---- beat 2: a second point and the secant through both ----
        self.play(m.FadeIn(dot_q, scale=0.5), m.Create(secant), m.Create(legs), run_time=1.4)
        self.play(m.Write(quotient), run_time=1.4)
        self.play(m.FadeIn(labels), m.FadeIn(h_value), m.FadeIn(slope_value))
        self.wait(0.8)

        # ---- beat 3: slide Q toward P; watch the slope settle ----
        self.play(h.animate.set_value(0.6), run_time=2.5)
        self.wait(0.4)
        self.play(h.animate.set_value(H_END), run_time=4.5, rate_func=m.ease_out_cubic)
        self.wait(0.8)

        # ---- beat 4: name the limit, draw the tangent ----
        tangent = axes.plot(lambda x: f(X0) + FPRIME * (x - X0), x_range=[X0 - f(X0) / FPRIME, X0 + 1.4], color=TANGENT, stroke_width=5)
        limit = m.MathTex(r"f'(2)", "=", r"\lim_{h\to 0}\frac{f(2+h)-f(2)}{h}", "=", "2", font_size=42)
        limit[0].set_color(TANGENT)
        limit[4].set_color(TANGENT)
        limit.move_to([3.4, -1.5, 0])
        self.play(m.FadeOut(secant), m.FadeOut(legs), m.FadeOut(dot_q), m.Create(tangent), run_time=1.5)
        self.play(m.Write(limit), run_time=2)
        self.play(m.Circumscribe(limit[4], color=FOCUS))
        self.wait(2)
