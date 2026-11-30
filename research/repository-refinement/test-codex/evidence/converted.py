import manimgx as m


class TwoUnitCircle(m.Scene):
    def construct(self) -> None:
        circle = m.Circle().set(width=2)
        assert abs(circle.width - 2) < 1e-9
        self.play(m.Create(circle), run_time=0.5)
        self.wait(0.5)
