"""Seeded defect: a label computed once, then its target moves (stale label, a continuity defect)."""
import manimgx as m


class LabelDrift(m.Scene):
    def construct(self) -> None:
        dot = m.Dot(m.LEFT * 3)
        label = m.MathTex("P").next_to(dot, m.UP)
        self.play(m.FadeIn(dot), m.Write(label))
        self.play(dot.animate.move_to(m.RIGHT * 3), run_time=2)
        self.wait(0.5)
