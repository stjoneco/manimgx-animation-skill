"""Seeded defect: `{{...}}` around a group that contains braces is split wrongly on 0.1.1."""
import manimgx as m


class NestedBraces(m.Scene):
    def construct(self) -> None:
        eq = m.MathTex(r"{{ \frac{a}{b} }} + c")
        self.play(m.Write(eq))
