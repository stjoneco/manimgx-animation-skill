"""A matrix moves the plane: columns are where the basis vectors land (ManimGX).

M = [[2, 1], [-1, 1]] sends î to (2, −1) and ĵ to (1, 1): its columns. The grid stays
parallel and evenly spaced, the origin stays put, and the unit square becomes a
parallelogram whose area, det M = 3, scales every area in the plane.
"""

import numpy as np

import manimgx as m

BG = "#0F1217"
INK = "#E8ECF2"
MUTED = "#8A94A6"
I_HAT = "#3FB8AF"
J_HAT = "#F4A259"
AREA = "#C792EA"
FOCUS = "#FFD166"
m.config.background_color = BG

MATRIX = np.array([[2.0, 1.0], [-1.0, 1.0]])
DET = float(np.linalg.det(MATRIX))
assert abs(DET - 3.0) < 1e-12
MATRIX_3D = np.array([[2.0, 1.0, 0.0], [-1.0, 1.0, 0.0], [0.0, 0.0, 1.0]])


def to_3d(v: np.ndarray) -> np.ndarray:
    return np.array([v[0], v[1], 0.0])


class LinearTransformation(m.Scene):
    def construct(self) -> None:
        background = m.NumberPlane(
            background_line_style={"stroke_color": "#253041", "stroke_width": 1, "stroke_opacity": 0.6},
            axis_config={"stroke_color": "#3A4558", "stroke_width": 1.5},
        )
        plane = m.NumberPlane(
            x_range=[-10, 10, 1],
            y_range=[-10, 10, 1],
            background_line_style={"stroke_color": "#4C78A8", "stroke_width": 2, "stroke_opacity": 0.8},
            axis_config={"stroke_color": INK, "stroke_width": 2},
        )
        unit_square = m.Polygon(
            m.ORIGIN, m.RIGHT, m.UR, m.UP, color=AREA, fill_opacity=0.35, stroke_width=3
        )
        i_vec = m.Arrow(m.ORIGIN, m.RIGHT, buff=0, color=I_HAT, stroke_width=7)
        j_vec = m.Arrow(m.ORIGIN, m.UP, buff=0, color=J_HAT, stroke_width=7)
        i_label = m.MathTex(r"\hat\imath", color=I_HAT, font_size=44).next_to(i_vec, m.DOWN, buff=0.1)
        j_label = m.MathTex(r"\hat\jmath", color=J_HAT, font_size=44).next_to(j_vec, m.LEFT, buff=0.1)

        matrix = m.Matrix([[2, 1], [-1, 1]], h_buff=0.9).scale(0.9)
        columns = matrix.get_columns()
        columns[0].set_color(I_HAT)
        columns[1].set_color(J_HAT)
        m_label = m.MathTex("M =", font_size=48, color=INK)
        card = m.VGroup(m_label, matrix).arrange(m.RIGHT, buff=0.2).to_corner(m.UL, buff=0.4)
        plate = m.BackgroundRectangle(card, color=BG, fill_opacity=0.85, buff=0.2)

        # ---- beat 1: the plane, its basis, its unit square ----
        self.add(background)
        self.play(m.Create(plane), run_time=1.5)
        self.play(m.DrawBorderThenFill(unit_square), m.GrowArrow(i_vec), m.GrowArrow(j_vec), run_time=1.2)
        self.play(m.Write(i_label), m.Write(j_label))
        self.play(m.FadeIn(plate), m.Write(card), run_time=1.2)
        self.wait(0.6)

        # ---- beat 2: read the columns as destinations ----
        i_target = to_3d(MATRIX @ np.array([1.0, 0.0]))
        j_target = to_3d(MATRIX @ np.array([0.0, 1.0]))
        ghost_i = m.Dot(i_target, color=I_HAT, radius=0.09)
        ghost_j = m.Dot(j_target, color=J_HAT, radius=0.09)
        self.play(m.Indicate(columns[0], color=I_HAT), m.FadeIn(ghost_i, scale=2))
        self.play(m.Indicate(columns[1], color=J_HAT), m.FadeIn(ghost_j, scale=2))
        self.wait(0.4)

        # ---- beat 3: apply M to everything at once ----
        self.play(m.FadeOut(i_label), m.FadeOut(j_label))
        self.play(
            m.ApplyMatrix(MATRIX_3D, plane),
            m.ApplyMatrix(MATRIX_3D, unit_square),
            i_vec.animate.put_start_and_end_on(m.ORIGIN, i_target),
            j_vec.animate.put_start_and_end_on(m.ORIGIN, j_target),
            run_time=3,
        )
        self.play(m.FadeOut(ghost_i), m.FadeOut(ghost_j))
        i_new = m.MathTex(r"M\hat\imath", color=I_HAT, font_size=40).next_to(i_target, m.DR, buff=0.1)
        j_new = m.MathTex(r"M\hat\jmath", color=J_HAT, font_size=40).next_to(j_target, m.UR, buff=0.1)
        self.play(m.Write(i_new), m.Write(j_new))
        self.wait(0.6)

        # ---- beat 4: the determinant is the area factor ----
        area_eq = m.MathTex(r"\text{area} \times", r"\det M", "=", r"\times\,3", font_size=44)
        area_eq[1].set_color(AREA)
        area_eq[3].set_color(AREA)
        area_eq.next_to(card, m.DOWN, buff=0.5, aligned_edge=m.LEFT)
        det_eq = m.MathTex(r"\det M = 2\cdot 1-1\cdot(-1)=3", font_size=36, color=MUTED)
        det_eq.next_to(area_eq, m.DOWN, buff=0.3, aligned_edge=m.LEFT)
        plate2 = m.BackgroundRectangle(m.VGroup(area_eq, det_eq), color=BG, fill_opacity=0.85, buff=0.2)
        self.play(unit_square.animate.set_fill(AREA, opacity=0.6), m.FadeIn(plate2))
        self.play(m.Write(area_eq), m.FadeIn(det_eq, shift=0.1 * m.UP), run_time=1.5)
        self.play(m.Circumscribe(unit_square, color=FOCUS, run_time=1.5))
        self.wait(2)
