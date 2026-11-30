"""C1b: with the aspect set in the file, inspect sees the portrait clipping (exit 1)."""
import manimgx as m

m.config.pixel_width, m.config.pixel_height = 216, 384


class WideLabel(m.Scene):
    def construct(self) -> None:
        self.add(m.Text("Reference", font_size=52).move_to(4.1 * m.RIGHT))
        self.wait(1)
