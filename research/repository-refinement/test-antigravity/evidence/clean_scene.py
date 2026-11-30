import manimgx as m


class CleanScene(m.Scene):
    """Clean ManimGX 0.1.1 counterpart using MathTypst.select() and ChangeDecimalToValue."""

    def construct(self) -> None:
        eq = m.MathTypst("{{ x^2 : x }} + y^2 = r^2", font_size=56).shift(m.UP)
        eq.select("x").set_color(m.YELLOW)
        num = m.DecimalNumber(0, num_decimal_places=0, font_size=56).shift(m.DOWN)
        self.add(eq, num)
        self.play(m.ChangeDecimalToValue(num, 9), run_time=2.0)
        self.wait(1.0)
