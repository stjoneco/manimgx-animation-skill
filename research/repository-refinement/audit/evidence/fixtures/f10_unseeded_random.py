"""Seeded defect: unseeded randomness (non-reproducible film)."""
import random

import manimgx as m


class Unseeded(m.Scene):
    def construct(self) -> None:
        dots = m.VGroup(*[m.Dot((random.uniform(-3, 3), random.uniform(-2, 2), 0)) for _ in range(20)])
        self.play(m.FadeIn(dots))
