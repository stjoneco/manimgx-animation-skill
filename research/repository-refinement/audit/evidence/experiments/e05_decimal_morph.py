"""A-3: DecimalNumber.animate.set_value morphs glyphs; ChangeDecimalToValue counts.

Run: manimgx inspect e05_decimal_morph.py DecimalMorph -t 0.5,1.0,end   (then look at the storyboard)
"""
import manimgx as m


class DecimalMorph(m.Scene):
    def construct(self) -> None:
        a = m.DecimalNumber(0, num_decimal_places=2, font_size=72).shift(m.UP * 1.5)
        b = m.DecimalNumber(0, num_decimal_places=2, font_size=72).shift(m.DOWN * 1.5)
        la = m.Text("animate.set_value", font_size=28).next_to(a, m.LEFT, buff=0.6)
        lb = m.Text("ChangeDecimalToValue", font_size=28).next_to(b, m.LEFT, buff=0.6)
        self.add(a, b, la, lb)
        self.play(a.animate.set_value(10), m.ChangeDecimalToValue(b, 10), run_time=2)
