"""Seeded visual defect: white text (the default) on a near-white background."""
import manimgx as m


class LightBackground(m.Scene):
    def construct(self) -> None:
        self.camera.background_color = "#FAFAF7"
        title = m.Text("Invisible title", font_size=48)
        self.play(m.Write(title))
        self.wait(0.5)
