"""A-6: a stage timeout is classified. Run with test-antigravity (0141139):
render_pipeline.py e06_slow_scene.py Slow --skip-draft --no-validate --timeout 2  -> error_kind "scene".
"""
import time

import manimgx as m


class Slow(m.Scene):
    def construct(self) -> None:
        time.sleep(4)  # stands in for a legitimately slow scene on a CPU-only machine
        self.play(m.Create(m.Circle()))
