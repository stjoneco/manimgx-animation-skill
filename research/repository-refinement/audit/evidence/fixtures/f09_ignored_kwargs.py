"""Seeded defect: keywords that 0.1.1 accepts and ignores."""
import numpy as np

import manimgx as m


class Ignored(m.ThreeDScene):
    def construct(self) -> None:
        surface = m.Surface(lambda u, v: np.array([u, v, u * v]), u_range=(-1, 1), v_range=(-1, 1),
                            should_make_jagged=True)
        self.next_section("intro", skip_animations=True)
        self.play(m.Create(surface))
