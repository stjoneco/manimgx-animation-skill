"""Seeded mathematical defect: a rigid rod moved with Transform shrinks to 1/sqrt(2) of its length mid-move.

Nothing in the picture's code is wrong for the API; the motion is wrong for the mathematics.
"""
import manimgx as m

L = 2.0


class TransformRod(m.Scene):
    def construct(self) -> None:
        rod = m.Line(m.ORIGIN, (L, 0, 0))
        label = m.MathTex(r"\ell = 2").to_corner(m.UL)
        self.add(rod, label)
        self.play(m.Transform(rod, m.Line(m.ORIGIN, (0, L, 0))), run_time=2)
        self.wait(0.5)
