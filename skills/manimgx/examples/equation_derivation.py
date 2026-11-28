"""Deriving the finite geometric series by shifting and cancelling (ManimGX).

S = 1 + r + … + r^{n−1}. Multiply by r and the whole list moves one place to the right;
written under S, the shared terms line up in columns and cancel, leaving S − rS = 1 − rⁿ.
Factor and divide (r ≠ 1). A numerical check with r = 1/2, n = 10 closes the derivation.

TransformMatchingTex carries every part whose LaTeX is unchanged to its new place, so the
viewer sees which symbols survive each step.
"""

from fractions import Fraction

import manimgx as m

BG = "#0F1217"
INK = "#E8ECF2"
MUTED = "#8A94A6"
SUM = "#5DA9E9"  # S
RATIO = "#F4A259"  # r
RESULT = "#3FB8AF"
CANCEL = "#E5484D"
m.config.background_color = BG
FS = 52

# exact check of the closed form for the values shown on screen
R_CHECK, N_CHECK = Fraction(1, 2), 10
LHS = sum(R_CHECK**k for k in range(N_CHECK))
RHS = (1 - R_CHECK**N_CHECK) / (1 - R_CHECK)
assert LHS == RHS == Fraction(1023, 512)


def tint(tex: m.MathTex) -> m.MathTex:
    """Color S and r consistently wherever they appear as whole parts."""
    for part in tex:
        s = part.tex_string if hasattr(part, "tex_string") else ""
        if s in ("S", "rS"):
            part.set_color(SUM)
    return tex


class GeometricSeries(m.Scene):
    def construct(self) -> None:
        title = m.Text("A finite geometric series", font_size=40, color=INK).to_edge(m.UP, buff=0.4)
        top = m.MathTex("S", "=", "1", "+", "r", "+", "r^2", "+", r"\cdots", "+", "r^{n-1}", font_size=FS)
        tint(top).move_to(1.4 * m.UP + 0.6 * m.LEFT)
        bottom = m.MathTex("rS", "=", "r", "+", "r^2", "+", r"\cdots", "+", "r^{n-1}", "+", "r^n", font_size=FS)
        tint(bottom)
        # line up each shared term under its twin: r under r, r^2 under r^2, ...
        bottom.shift(top[4].get_center() - bottom[2].get_center() + 1.2 * m.DOWN)
        bottom[0:2].next_to(bottom[2], m.LEFT, buff=0.25)
        bottom[1].align_to(top[1], m.LEFT)
        bottom[0].next_to(bottom[1], m.LEFT, buff=0.2)

        # ---- beat 1: the sum ----
        self.play(m.FadeIn(title, shift=0.2 * m.DOWN))
        self.play(m.Write(top), run_time=2)
        self.wait(0.6)

        # ---- beat 2: multiply by r, which shifts every term one place right ----
        self.play(m.TransformFromCopy(top, bottom), run_time=2)
        self.wait(0.6)
        pairs = [(4, 2), (6, 4), (8, 6), (10, 8)]
        # translucent fills drawn behind the text (no outline), so nothing crosses a glyph
        columns = m.VGroup(*[
            m.SurroundingRectangle(m.VGroup(top[i], bottom[j]), buff=0.1, corner_radius=0.08,
                                   stroke_width=0, fill_color=RATIO, fill_opacity=0.16).set_z_index(-1)
            for i, j in pairs
        ])
        self.play(m.LaggedStart(*[m.FadeIn(c) for c in columns], lag_ratio=0.2), run_time=1.6)
        self.wait(0.5)

        # ---- beat 3: subtract; each column cancels (dim it rather than strike it) ----
        cancelled = m.VGroup(*[mob for i, j in pairs for mob in (top[i], bottom[j])])
        cancelled.add(*[top[k] for k in (3, 5, 7, 9)], *[bottom[k] for k in (3, 5, 7, 9)])
        self.play(
            columns.animate.set_fill(CANCEL, opacity=0.12),
            cancelled.animate.set_color(CANCEL).set_opacity(0.3),
            run_time=1.6,
        )
        self.wait(0.4)
        diff = tint(m.MathTex("S", "-", "rS", "=", "1", "-", "r^n", font_size=FS)).move_to(1.2 * m.DOWN)
        survivors = [top[0], bottom[0], top[2], bottom[10]]
        # Indicate each survivor in place: Indicate on a scattered group would scale the
        # whole group about its centre and fling its members across the frame
        self.play(*[m.Indicate(mob, color=RESULT) for mob in survivors], run_time=1.2)
        self.play(
            m.TransformFromCopy(top[0], diff[0]),
            m.TransformFromCopy(bottom[0], diff[2]),
            m.TransformFromCopy(top[2], diff[4]),
            m.TransformFromCopy(bottom[10], diff[6]),
            m.FadeIn(diff[1]), m.FadeIn(diff[3]), m.FadeIn(diff[5]),
            run_time=2,
        )
        self.wait(0.6)

        # ---- beat 4: factor, then divide ----
        work = m.VGroup(top, bottom, columns)
        self.play(m.FadeOut(work, shift=0.4 * m.UP), diff.animate.move_to(1.0 * m.UP), run_time=1.2)
        factored = tint(m.MathTex("S", "(1-r)", "=", "1", "-", "r^n", font_size=FS)).move_to(diff)
        self.play(m.TransformMatchingTex(diff, factored), run_time=1.6)
        self.wait(0.5)
        solved = tint(m.MathTex("S", "=", r"\frac{1-r^n}{1-r}", font_size=FS + 8)).move_to(diff)
        condition = m.MathTex(r"(r \neq 1)", font_size=36, color=MUTED).next_to(solved, m.RIGHT, buff=0.5)
        self.play(m.TransformMatchingTex(factored, solved), run_time=1.6)
        self.play(m.FadeIn(condition))
        box = m.SurroundingRectangle(solved, color=RESULT, buff=0.2)
        self.play(m.Create(box))
        self.wait(0.6)

        # ---- beat 5: a check with numbers ----
        check = m.MathTex(
            r"r=\tfrac12,\ n=10:\quad 1+\tfrac12+\cdots+\tfrac1{512}", "=", r"\frac{1023}{512}", "=",
            r"\frac{1-(1/2)^{10}}{1-1/2}",
            font_size=38,
        ).move_to(1.6 * m.DOWN)
        check[2].set_color(RESULT)
        self.play(m.Write(check), run_time=2.5)
        self.wait(2)
