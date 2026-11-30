import numpy as np
import manimgx as m


def timing_voice(text: str) -> m.Speech:
    words = [m.voices.Word(w, i * 0.4, (i + 1) * 0.4) for i, w in enumerate(text.split())]
    return m.Speech(
        np.zeros(int((len(words) * 0.4 + 0.2) * 48_000), dtype=np.float32),
        text=text,
        words=words,
        rate=48_000,
    )


class TrapScene(m.Scene):
    """Fixture exercising three silent ManimGX 0.1.1 traps missed by baseline 78460de."""

    voice = staticmethod(timing_voice)

    def construct(self) -> None:
        eq = m.MathTypst("$x^2 + y^2$")
        num = m.DecimalNumber(0).shift(m.DOWN)
        self.add(num)
        self.say("Here we introduce the main equation on screen.", m.FadeIn(eq))
        self.play(num.animate.set_value(10), run_time=2.0)
        self.wait(0.5)
