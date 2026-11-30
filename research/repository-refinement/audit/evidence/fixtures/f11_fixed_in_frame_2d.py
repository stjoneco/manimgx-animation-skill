"""Seeded defect: add_fixed_in_frame_mobjects exists only on ThreeDScene."""
import manimgx as m


class FixedIn2D(m.Scene):
    def construct(self) -> None:
        caption = m.Text("caption", font_size=28).to_edge(m.DOWN)
        self.add_fixed_in_frame_mobjects(caption)
        self.play(self.camera.frame.animate.scale(0.5))
