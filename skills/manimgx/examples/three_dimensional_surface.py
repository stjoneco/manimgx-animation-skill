"""A saddle seen three ways: color from above, shape from the side, curvature up close (ManimGX).

z = (x² − y²)/4. From straight above the height is only color. Tilting the camera turns
color into shape; two curves through the origin, along x and along y, bend in opposite
directions, which is what makes the origin a saddle point rather than a peak or a pit
(the Hessian diag(1/2, −1/2) has one positive and one negative eigenvalue).

Camera grammar: top-down establish → tilt to reveal → slow orbit → push in on the saddle
point → pull back. Formula cards are fixed in frame so they never tilt with the world.
"""

import numpy as np

import manimgx as m

BG = "#0F1217"
INK = "#E8ECF2"
MUTED = "#8A94A6"
UP_CURVE = "#3FB8AF"  # z along y = 0: curves upward
DOWN_CURVE = "#F4A259"  # z along x = 0: curves downward
FOCUS = "#FFD166"
m.config.background_color = BG

R = 2.6  # half-width of the square patch
LIFT = 0.03  # curves drawn on the surface sit this far above it, so depth testing never hides them


def height(x: float, y: float) -> float:
    return (x**2 - y**2) / 4


HESSIAN = np.array([[0.5, 0.0], [0.0, -0.5]])
eigenvalues = np.linalg.eigvalsh(HESSIAN)
assert eigenvalues[0] < 0 < eigenvalues[1]  # indefinite: a saddle


class SaddleSurface(m.ThreeDScene):
    def construct(self) -> None:
        axes = m.ThreeDAxes(
            x_range=[-3, 3, 1],
            y_range=[-3, 3, 1],
            z_range=[-2, 2, 1],
            x_length=6,
            y_length=6,
            z_length=4,
            axis_config={"color": MUTED, "stroke_width": 2},
        )
        surface = m.Surface(
            lambda u, v: axes.c2p(u, v, height(u, v)),
            u_range=[-R, R],
            v_range=[-R, R],
            resolution=(48, 48),
            fill_opacity=0.9,
            checkerboard_colors=False,
            stroke_width=0.4,
            stroke_color="#1C2330",
        )
        surface.set_fill_by_value(
            axes=axes,
            colorscale=[("#2E5EAA", -1.7), ("#4FA3C7", -0.6), ("#E8ECF2", 0.0), ("#E9A35B", 0.6), ("#C2413B", 1.7)],
            axis=2,
        )
        surface.set_material(m.Material(roughness=0.45, reflectance=0.4))
        along_x = m.ParametricFunction(
            lambda t: axes.c2p(t, 0, height(t, 0) + LIFT), t_range=[-R, R], color=UP_CURVE, stroke_width=6
        )
        along_y = m.ParametricFunction(
            lambda t: axes.c2p(0, t, height(0, t) + LIFT), t_range=[-R, R], color=DOWN_CURVE, stroke_width=6
        )
        saddle_point = m.Dot3D(axes.c2p(0, 0, 0), radius=0.09, color=FOCUS)

        def card(mob: m.Mobject) -> m.VGroup:
            """Text on a dark plate: readable over any part of the surface."""
            plate = m.BackgroundRectangle(mob, color=BG, fill_opacity=0.82, buff=0.15, corner_radius=0.08)
            return m.VGroup(plate, mob)

        formula = card(m.MathTex(r"z = \tfrac14\,(x^2 - y^2)", font_size=44, color=INK)).to_corner(m.UL, buff=0.35)

        def new_caption(text: str) -> m.VGroup:
            return card(m.Text(text, font_size=28, color=INK)).to_edge(m.DOWN, buff=0.35)

        caption = new_caption("From above, height is only color.")

        self.add(m.SunLight([-4, -3, 6], intensity=1.4), m.AmbientLight(intensity=0.35))

        # ---- beat 1: top-down establish ----
        self.set_camera_orientation(phi=0, theta=-90 * m.DEGREES, zoom=0.9)
        self.add_fixed_in_frame_mobjects(formula, caption)
        self.remove(formula, caption)
        self.play(m.Create(axes), run_time=1.2)
        self.play(m.FadeIn(surface), m.Write(formula), run_time=1.8)
        self.play(m.FadeIn(caption))
        self.wait(1)

        # ---- beat 2: tilt to reveal shape ----
        caption2 = new_caption("Tilt the camera: color becomes shape.")
        self.add_fixed_in_frame_mobjects(caption2)
        self.remove(caption2)
        self.play(m.FadeOut(caption), m.FadeIn(caption2), run_time=0.8)
        self.move_camera(phi=62 * m.DEGREES, theta=-50 * m.DEGREES, zoom=1.0, run_time=3)
        self.wait(0.5)

        # ---- beat 3: two curves through the origin, opposite bending ----
        caption3 = new_caption("Along x it curves up; along y it curves down.")
        self.add_fixed_in_frame_mobjects(caption3)
        self.remove(caption3)
        self.play(m.FadeOut(caption2), m.FadeIn(caption3), run_time=0.8)
        self.play(m.Create(along_x), run_time=1.6)
        self.play(m.Create(along_y), run_time=1.6)
        self.begin_ambient_camera_rotation(rate=0.12)
        self.wait(4)
        self.stop_ambient_camera_rotation()

        # ---- beat 4: push in on the saddle point ----
        caption4 = new_caption("Neither a peak nor a pit: a saddle point.")
        self.add_fixed_in_frame_mobjects(caption4)
        self.remove(caption4)
        self.play(m.FadeOut(caption3), m.FadeIn(caption4), m.FadeIn(saddle_point), run_time=0.8)
        self.move_camera(phi=70 * m.DEGREES, zoom=1.45, run_time=2.5)
        self.wait(1.5)

        # ---- beat 5: pull back to the whole ----
        self.move_camera(phi=58 * m.DEGREES, theta=-130 * m.DEGREES, zoom=1.0, run_time=3)
        self.wait(1.5)
