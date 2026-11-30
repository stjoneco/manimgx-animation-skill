"""A-9: two .animate builders on one mobject in one play compose additively on 0.1.1 (prints final center)."""
import manimgx as m

seen = {}


class Dual(m.Scene):
    def construct(self) -> None:
        d = m.Dot()
        self.add(d)
        self.play(d.animate.shift(2 * m.RIGHT), d.animate.shift(2 * m.UP))
        print("final center:", [round(float(v), 3) for v in d.get_center()])
