"""Euclid's shear proof of the Pythagorean theorem (ManimGX).

The square on each leg is carried onto part of the square on the hypotenuse by three
area-preserving moves: a shear (one side stays fixed, the opposite side slides along its
own line), a slide along the altitude, and a second shear. Base and height never change,
so neither does the area. The altitude from the right angle cuts the hypotenuse's square
into two rectangles of areas b² and a², which gives c² = a² + b².

Every vertex is computed from the side lengths; the module checks each stage's area
before anything is drawn.

    manimgx inspect geometric_proof.py
    manimgx render geometric_proof.py
"""

import numpy as np

import manimgx as m

# --- art direction (shared semantic palette, see references/art-direction.md) ---
BG = "#0F1217"
INK = "#E8ECF2"
MUTED = "#8A94A6"
LEG_A = "#3FB8AF"  # a, a² : teal
LEG_B = "#F4A259"  # b, b² : amber
HYP = "#C792EA"  # c, c² : violet
FOCUS = "#FFD166"
m.config.background_color = BG

# --- geometry: a 3-4-5 right triangle, hypotenuse AB horizontal ---
UNIT = 0.5
A_LEN, B_LEN = 3 * UNIT, 4 * UNIT  # legs BC = a, AC = b
C_LEN = float(np.hypot(A_LEN, B_LEN))
ORIGIN_SHIFT = np.array([-3.0, -0.65, 0.0])  # the figure lives in the left half

A = np.array([-C_LEN / 2, 0.0, 0.0]) + ORIGIN_SHIFT
B = np.array([C_LEN / 2, 0.0, 0.0]) + ORIGIN_SHIFT
H = A + np.array([B_LEN**2 / C_LEN, 0.0, 0.0])  # foot of the altitude
C = H + np.array([0.0, A_LEN * B_LEN / C_LEN, 0.0])  # right-angle vertex
DOWN_C = C_LEN * m.DOWN
UP_C = C_LEN * m.UP


def outward_square(p: np.ndarray, q: np.ndarray, side: float, sign: int) -> list[np.ndarray]:
    """The square on segment pq, on the side given by `sign` (+1 left of p→q)."""
    d = (q - p) / np.linalg.norm(q - p)
    n = sign * np.array([-d[1], d[0], 0.0]) * side
    return [p, q, q + n, p + n]


def area(points: list[np.ndarray]) -> float:
    xy = np.array(points)[:, :2]
    x, y = xy[:, 0], xy[:, 1]
    return float(abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2)


# the square on b (side AC, outside the triangle) and its three stages
SQ_B = outward_square(A, C, B_LEN, +1)
SHEAR_B = [A, C, C + UP_C, A + UP_C]
SLID_B = [A + DOWN_C, C + DOWN_C, C, A]
RECT_B = [A + DOWN_C, H + DOWN_C, H, A]
# the square on a (side CB) and its stages, mirrored
SQ_A = outward_square(B, C, A_LEN, -1)
SHEAR_A = [B, C, C + UP_C, B + UP_C]
SLID_A = [B + DOWN_C, C + DOWN_C, C, B]
RECT_A = [B + DOWN_C, H + DOWN_C, H, B]

for stages, expected in ((
    (SQ_B, SHEAR_B, SLID_B, RECT_B), B_LEN**2), ((SQ_A, SHEAR_A, SLID_A, RECT_A), A_LEN**2)):
    for stage in stages:
        assert abs(area(stage) - expected) < 1e-9, (area(stage), expected)
assert abs(area(RECT_A) + area(RECT_B) - C_LEN**2) < 1e-9


class GeometricProof(m.Scene):
    def construct(self) -> None:
        # ---- beat 1: the triangle and its three squares ----
        triangle = m.Polygon(A, B, C, color=INK, stroke_width=4, fill_color=INK, fill_opacity=0.08)
        right_angle = m.RightAngle(m.Line(C, A), m.Line(C, B), length=0.22, color=MUTED)
        label_a = m.MathTex("a", color=LEG_A).next_to((B + C) / 2, m.UR, buff=0.08)
        label_b = m.MathTex("b", color=LEG_B).next_to((A + C) / 2, m.UL, buff=0.08)
        label_c = m.MathTex("c", color=HYP).next_to((A + B) / 2, m.UP, buff=0.12)
        for mob in (triangle, right_angle, label_a, label_b, label_c):
            mob.set_z_index(2)  # moving fills pass beneath the triangle and its labels

        title = m.Text("Euclid's shear proof", font_size=40, color=INK)
        title.move_to([3.4, 3.2, 0])
        claim = m.MathTex("a^2", "+", "b^2", "=", "c^2", font_size=64)
        claim[0].set_color(LEG_A)
        claim[2].set_color(LEG_B)
        claim[4].set_color(HYP)
        claim.move_to([3.4, 1.9, 0])

        self.play(m.Create(triangle), m.Create(right_angle), run_time=1.2)
        self.play(m.LaggedStart(m.Write(label_a), m.Write(label_b), m.Write(label_c), lag_ratio=0.3))
        self.play(m.FadeIn(title, shift=0.2 * m.DOWN), m.Write(claim), run_time=1.2)
        self.wait(0.6)

        square_b = m.Polygon(*SQ_B, color=LEG_B, fill_opacity=0.45, stroke_width=3)
        square_a = m.Polygon(*SQ_A, color=LEG_A, fill_opacity=0.45, stroke_width=3)
        square_c = m.Polygon(A, B, B + DOWN_C, A + DOWN_C, color=HYP, fill_opacity=0.0, stroke_width=3)
        tag_b = m.MathTex("b^2", color=INK, font_size=40).move_to(np.mean(SQ_B, axis=0))
        tag_a = m.MathTex("a^2", color=INK, font_size=40).move_to(np.mean(SQ_A, axis=0))
        tag_c = m.MathTex("c^2", color=HYP, font_size=44).move_to(A + DOWN_C / 2 + [C_LEN / 2, 0, 0])
        self.play(
            m.DrawBorderThenFill(square_b),
            m.DrawBorderThenFill(square_a),
            m.Create(square_c),
            run_time=1.6,
        )
        self.play(m.FadeIn(tag_a), m.FadeIn(tag_b), m.FadeIn(tag_c))
        self.wait(0.8)

        # ---- beat 2: the altitude splits the big square ----
        altitude = m.DashedLine(C, H + DOWN_C, color=FOCUS, stroke_width=3)
        self.play(m.Create(altitude), m.FadeOut(tag_c), run_time=1.2)

        rule = m.Text("Shear: base and height stay,\nso the area stays.", font_size=28, color=MUTED, line_spacing=0.9)
        rule.move_to([3.4, 0.2, 0])
        self.play(m.FadeIn(rule, shift=0.15 * m.UP))

        # ---- beat 3: carry b² onto the left rectangle ----
        self.play(m.FadeOut(tag_b), m.Indicate(label_b, color=LEG_B))
        self.play(m.Transform(square_b, m.Polygon(*SHEAR_B, color=LEG_B, fill_opacity=0.45, stroke_width=3)), run_time=2)
        self.play(m.Transform(square_b, m.Polygon(*SLID_B, color=LEG_B, fill_opacity=0.45, stroke_width=3)), run_time=1.8)
        self.play(m.Transform(square_b, m.Polygon(*RECT_B, color=LEG_B, fill_opacity=0.45, stroke_width=3)), run_time=2)
        rect_tag_b = m.MathTex("b^2", color=INK, font_size=40).move_to(np.mean(RECT_B, axis=0))
        self.play(m.FadeIn(rect_tag_b, scale=0.8))
        self.wait(0.4)

        # ---- beat 4: the same three moves carry a² onto the right rectangle ----
        self.play(m.FadeOut(tag_a), m.Indicate(label_a, color=LEG_A))
        self.play(m.Transform(square_a, m.Polygon(*SHEAR_A, color=LEG_A, fill_opacity=0.45, stroke_width=3)), run_time=1.6)
        self.play(m.Transform(square_a, m.Polygon(*SLID_A, color=LEG_A, fill_opacity=0.45, stroke_width=3)), run_time=1.4)
        self.play(m.Transform(square_a, m.Polygon(*RECT_A, color=LEG_A, fill_opacity=0.45, stroke_width=3)), run_time=1.6)
        rect_tag_a = m.MathTex("a^2", color=INK, font_size=40).move_to(np.mean(RECT_A, axis=0))
        self.play(m.FadeIn(rect_tag_a, scale=0.8))

        # ---- beat 5: the payoff ----
        conclusion = m.Text("The two rectangles fill c².", font_size=30, color=INK)
        conclusion.move_to(rule)
        self.play(m.FadeOut(rule), m.FadeIn(conclusion), m.FadeOut(altitude))
        self.play(m.Circumscribe(claim, color=FOCUS, run_time=1.5), square_c.animate.set_stroke(width=6))
        self.wait(2)
