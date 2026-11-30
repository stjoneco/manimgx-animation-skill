"""Control: a clean scene. Any error or warning here is a false positive."""
import numpy as np

import manimgx as m


class Clean(m.Scene):
    def construct(self) -> None:
        axes = m.Axes(x_range=(-3, 3, 1), y_range=(-1, 9, 2), x_length=6, y_length=4.5)
        graph = axes.plot(lambda x: x**2, x_range=(-3, 3), color=m.BLUE)
        label = m.MathTex(r"y = x^2").next_to(axes, m.UP)
        tracker = m.ValueTracker(-2.0)
        dot = m.always_redraw(lambda: m.Dot(axes.c2p(tracker.get_value(), tracker.get_value() ** 2), color=m.YELLOW))
        assert np.isclose(2.0**2, 4.0)
        self.play(m.Create(axes), m.Create(graph), m.Write(label))
        self.add(dot)
        self.play(tracker.animate.set_value(2.0), run_time=2)
        self.wait(0.5)
