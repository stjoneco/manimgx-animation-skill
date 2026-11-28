"""Fixture: two labels collide only in the middle of a move (QA regression test).

Default inspection samples play endings, where the labels are apart, so it passes; inspecting
the moment of the crossing must report overlapping text. This is why the skill inspects
mid-animation moments.
"""

import manimgx as m


class MidwayCollision(m.Scene):
    def construct(self) -> None:
        fixed = m.Text("fixed label", font_size=40)
        moving = m.Text("moving label", font_size=40).move_to(5 * m.LEFT)
        self.add(fixed, moving)
        self.play(moving.animate.move_to(5 * m.RIGHT), run_time=2, rate_func=m.linear)
