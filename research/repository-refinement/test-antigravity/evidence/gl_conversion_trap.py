import manimgx as m


class GlPort(m.ThreeDScene):
    """Fixture exercising offline ManimGL / non-existent size-method idioms under --no-types."""

    def construct(self) -> None:
        lbl = m.Text("Surface", font_size=36)
        lbl.set_width(2.5)
        lbl.fix_in_frame()
        lbl.set_backstroke()
        self.reorient()
        self.add(lbl)
        self.wait(1)
