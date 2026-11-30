"""Can a MathTypst derivation morph between steps? TransformMatchingTex asserts on MathTypst (e03);
this checks TransformMatchingShapes and ReplacementTransform with named groups.

Run: manimgx inspect e04_mathtypst_derivation.py TypstDerivation -t 1,end
"""
import manimgx as m


class TypstDerivation(m.Scene):
    def construct(self) -> None:
        a = m.MathTypst("{{ a^2 : a }} + {{ b^2 : b }} = {{ c^2 : c }}")
        b = m.MathTypst("{{ a^2 : a }} = {{ c^2 : c }} - {{ b^2 : b }}").shift(m.DOWN)
        a.select("a").set_color(m.BLUE)
        b.select("a").set_color(m.BLUE)
        self.add(a)
        self.play(m.TransformMatchingShapes(a, b), run_time=2)
        self.wait(0.5)
