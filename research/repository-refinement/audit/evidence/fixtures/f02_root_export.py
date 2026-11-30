"""Seeded defect: `m.Fal` is not a package-root export on 0.1.1 (it is `m.voices.Fal`)."""
import manimgx as m


class RootExport(m.Scene):
    def construct(self) -> None:
        voice = m.Fal("elevenlabs")
        self.say("Hello [circle]", m.Create(m.Circle()), voice=voice)
