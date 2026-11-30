"""Engine experiment: Transform moves a rigid rod through shorter lengths; a watcher records them.

Run: manimgx inspect e02_transform_vs_rotate_rod.py TransformRod2  (prints "min rod length seen").
Replace the Transform with m.Rotate(a, angle=PI/2, about_point=m.ORIGIN) to see 2.0 held.
"""
import manimgx as m

L = 2.0
seen: list[float] = []


class TransformRod2(m.Scene):
    def construct(self) -> None:
        a = m.Line(m.ORIGIN, (L, 0, 0))
        b = m.Line(m.ORIGIN, (0, L, 0))
        self.add(a)

        def watch() -> m.Dot:
            seen.append(float(a.get_length()))
            return m.Dot(a.get_end(), radius=0.04)

        self.add(m.always_redraw(watch))
        self.play(m.Transform(a, b), run_time=2)
        print("min rod length seen:", round(min(seen), 3), "samples:", len(seen))
