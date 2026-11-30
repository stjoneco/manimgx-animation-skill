"""Seeded defect: Typst math reads `PF` as one unknown identifier (TypstError at run time)."""
import manimgx as m


class TypstIdentifier(m.Scene):
    def construct(self) -> None:
        eq = m.MathTypst("PF + AB")
        self.play(m.Write(eq))
