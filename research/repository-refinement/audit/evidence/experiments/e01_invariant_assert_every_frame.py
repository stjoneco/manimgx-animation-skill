"""Engine experiment: an assert inside an always_redraw factory is checked at every frame by a default `manimgx inspect` (fails mid-play here, by design)."""
import numpy as np

import manimgx as m

L = 2.0


class RodBug(m.Scene):
    def construct(self) -> None:
        theta = m.ValueTracker(0.0)

        def rod() -> m.Line:
            a = theta.get_value()
            r = L * (0.7 if 0.5 < a < 1.0 else 1.0)  # seeded bug: the rod shrinks mid-sweep
            line = m.Line(m.ORIGIN, np.array([r * np.cos(a), r * np.sin(a), 0.0]))
            assert abs(line.get_length() - L) < 1e-6, f"rod length {line.get_length():.3f} != {L}"
            return line

        self.add(m.always_redraw(rod))
        self.play(theta.animate.set_value(np.pi / 2), run_time=2, rate_func=m.linear)
        self.wait(0.5)
