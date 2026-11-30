"""Seeded defect: an empty required argument that the TeX-to-Typst conversion accepts silently."""
import manimgx as m


class BrokenTex(m.Scene):
    def construct(self) -> None:
        eq = m.MathTex(r"\frac{a}{} + 1")
        self.play(m.Write(eq))
