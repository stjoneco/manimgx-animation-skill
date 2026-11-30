import manimgx as m


class WideLabel(m.Scene):
    def construct(self) -> None:
        self.add(m.Text('Reference', font_size=52).move_to(4.1 * m.RIGHT))
        self.wait(1)


class CleanCues(m.Scene):
    def construct(self) -> None:
        self.add(m.Circle(color=m.BLUE))
        self.add_subcaption('Start', duration=0.5)
        self.wait(0.5)
        self.add_subcaption('Keep going', duration=0.5)
        self.wait(0.5)


class BrokenCues(m.Scene):
    def construct(self) -> None:
        self.add(m.Circle(color=m.BLUE))
        self.add_subcaption('Starts', duration=0.8)
        self.wait(0.5)
        self.add_subcaption('Overlaps and outlasts the clip', duration=1)
        self.wait(0.5)
