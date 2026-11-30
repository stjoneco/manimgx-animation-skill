"""Seeded defect: a 2-component point. ManimGX 0.1.1 raises ValueError (broadcast (2,) into (3,)) at run time."""
import manimgx as m


class Point2D(m.Scene):
    def construct(self) -> None:
        dot = m.Dot((1, 2))
        self.play(m.FadeIn(dot))
