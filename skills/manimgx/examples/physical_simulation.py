"""A large-swing pendulum against its small-angle approximation (ManimGX).

θ'' = −(g/L) sin θ, released from rest at 120°. The small-angle model replaces sin θ with θ
and predicts θ(t) = θ₀ cos(√(g/L) t) with period 2π√(L/g). At 120° the true pendulum
lingers near the top and its period is about 37% longer, so the two drift apart.

The trajectory is integrated once, before the scene starts, with fourth-order Runge–Kutta
on a fixed step; a ValueTracker holding the simulated time indexes it. The motion is
therefore deterministic and identical at every export frame rate. Energy is checked.
"""

from collections.abc import Callable

import numpy as np

import manimgx as m

BG = "#0F1217"
INK = "#E8ECF2"
MUTED = "#8A94A6"
TRUE = "#F4A259"  # the real pendulum
LINEAR = "#5DA9E9"  # the small-angle model
FOCUS = "#FFD166"
m.config.background_color = BG

G, L = 9.81, 1.0
THETA0 = np.radians(120.0)
DT = 1e-3
T_END = 8.0
OMEGA0 = np.sqrt(G / L)


def rhs(state: np.ndarray) -> np.ndarray:
    theta, omega = state
    return np.array([omega, -(G / L) * np.sin(theta)])


def integrate() -> np.ndarray:
    steps = int(round(T_END / DT))
    out = np.empty((steps + 1, 2))
    s = np.array([THETA0, 0.0])
    out[0] = s
    for k in range(steps):
        a = rhs(s)
        b = rhs(s + DT / 2 * a)
        c = rhs(s + DT / 2 * b)
        d = rhs(s + DT * c)
        s = s + DT / 6 * (a + 2 * b + 2 * c + d)
        out[k + 1] = s
    return out


TRAJ = integrate()
TIMES = np.linspace(0, T_END, len(TRAJ))
energy = 0.5 * L**2 * TRAJ[:, 1] ** 2 + G * L * (1 - np.cos(TRAJ[:, 0]))
assert np.max(np.abs(energy - energy[0])) < 1e-8, "integrator drift"

# measured period: time between successive returns to θ0 (sign change of ω from + to −)
crossings = np.where((TRAJ[:-1, 1] > 0) & (TRAJ[1:, 1] <= 0))[0]
T_TRUE = float(TIMES[crossings[0]])
T_LINEAR = float(2 * np.pi / OMEGA0)
assert 1.3 < T_TRUE / T_LINEAR < 1.45


def theta_true(t: float) -> float:
    return float(np.interp(t, TIMES, TRAJ[:, 0]))


def theta_linear(t: float) -> float:
    return float(THETA0 * np.cos(OMEGA0 * t))


class PendulumSimulation(m.Scene):
    def construct(self) -> None:
        pivot = np.array([-3.6, 1.15, 0.0])
        arm = 1.85  # screen length of the rod

        def bob_position(theta: float) -> np.ndarray:
            return pivot + arm * np.array([np.sin(theta), -np.cos(theta), 0.0])

        clock = m.ValueTracker(0.0)

        def make_pendulum(theta_of: Callable[[float], float], color: str, opacity: float) -> m.VGroup:
            theta = theta_of(clock.get_value())
            end = bob_position(theta)
            return m.VGroup(
                m.Line(pivot, end, color=color, stroke_width=4, stroke_opacity=opacity),
                m.Dot(end, radius=0.16, color=color, fill_opacity=opacity),
            )

        mount = m.Circle(radius=0.12, color=MUTED, stroke_width=3).move_to(pivot)
        pivot_dot = m.Dot(pivot, radius=0.05, color=INK)
        reach = m.DashedVMobject(m.Circle(radius=arm, color="#2A3140", stroke_width=2).move_to(pivot), num_dashes=60)
        ghost = m.always_redraw(lambda: make_pendulum(theta_linear, LINEAR, 0.55))
        real = m.always_redraw(lambda: make_pendulum(theta_true, TRUE, 1.0))

        axes = m.Axes(
            x_range=[0, T_END, 1],
            y_range=[-2.4, 2.4, 1],
            x_length=6.4,
            y_length=4.2,
            axis_config={"color": MUTED, "stroke_width": 2},
            tips=False,
        ).move_to([3.3, -0.4, 0])
        t_label = m.MathTex("t", font_size=34, color=MUTED).next_to(axes.x_axis, m.RIGHT, buff=0.15)
        th_label = m.MathTex(r"\theta", font_size=36, color=MUTED).next_to(axes.y_axis, m.UP, buff=0.15)

        def trace(theta_of: Callable[[float], float], color: str) -> m.VMobject:
            def build() -> m.VMobject:
                t_now = max(clock.get_value(), 1e-3)
                ts = np.linspace(0, t_now, max(2, int(t_now * 60)))
                pts = [axes.c2p(t, theta_of(t)) for t in ts]
                curve = m.VMobject(stroke_color=color, stroke_width=4)
                curve.set_points_as_corners(pts)
                return curve

            return m.always_redraw(build)

        real_trace = trace(theta_true, TRUE)
        linear_trace = trace(theta_linear, LINEAR)

        legend = m.VGroup(
            m.MathTex(r"\ddot\theta = -\tfrac{g}{L}\sin\theta", font_size=34, color=TRUE),
            m.MathTex(r"\ddot\theta = -\tfrac{g}{L}\,\theta", font_size=34, color=LINEAR),
        ).arrange(m.RIGHT, buff=0.8).move_to([3.3, 2.75, 0])
        title = m.Text("Released at 120°", font_size=32, color=INK).move_to([-3.6, 3.45, 0])

        # ---- beat 1: two pendulums, one release angle ----
        self.play(m.Create(reach), m.Create(mount), m.FadeIn(pivot_dot), m.FadeIn(title))
        # fade in still copies, then hand over to the always_redraw versions: an
        # always_redraw mobject is rebuilt every frame, so FadeIn cannot style it
        still_ghost = make_pendulum(theta_linear, LINEAR, 0.55)
        still_real = make_pendulum(theta_true, TRUE, 1.0)
        self.play(m.FadeIn(still_ghost), m.FadeIn(still_real))
        self.remove(still_ghost, still_real)
        self.add(ghost, real)
        self.play(m.Create(axes), m.FadeIn(t_label), m.FadeIn(th_label), m.Write(legend), run_time=1.5)
        self.add(real_trace, linear_trace)
        self.wait(0.5)

        # ---- beat 2: let simulated time run (1 s of film = 1 s of physics) ----
        self.play(clock.animate.set_value(T_END), run_time=T_END, rate_func=m.linear)
        self.wait(0.5)

        # ---- beat 3: compare the periods, computed from the simulation ----
        result = m.MathTex(
            rf"T_{{\sin}} \approx {T_TRUE:.2f}\,\mathrm{{s}}", r"\quad", rf"T_{{\theta}} = {T_LINEAR:.2f}\,\mathrm{{s}}",
            font_size=36,
        ).move_to([-3.4, -2.9, 0])
        result[0].set_color(TRUE)
        result[2].set_color(LINEAR)
        note = m.Text("Big swings are slower: sin θ < θ.", font_size=26, color=MUTED).next_to(result, m.DOWN, buff=0.3)
        self.play(m.Write(result), run_time=1.5)
        self.play(m.FadeIn(note, shift=0.1 * m.UP))
        self.wait(2.5)
