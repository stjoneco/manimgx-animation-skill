"""validate_scene.py finds what it promises and stays quiet on good scenes."""

import pytest

from conftest import EXAMPLES, HAS_MANIMGX
from validate_scene import validate

GOOD = '''import numpy as np

import manimgx as m


class Good(m.Scene):
    def construct(self) -> None:
        c = m.Circle(radius=1, color=m.BLUE)
        eq = m.MathTex(r"\\frac{1}{2}")
        self.play(m.Create(c), m.Write(eq), run_time=1.5)
        self.wait(0.5)
'''

BAD = '''from manim import *
import manimgx as m
import numpy as np


class Bad(m.MovingCameraScene):
    def construct(self) -> None:
        t = m.MathTex("\\\\frac{1}{2}")
        self.play(m.Create(m.Circle()), run_time=0)
        self.wait(-1)
        self.add(m.ImageMobject("nowhere.png"))
        x = np.random.rand(3)
        w = t.get_width()
        with self.voiceover(text="hi"):
            pass
'''


def write(tmp_path, text, name="scene.py"):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


def test_good_scene_has_no_errors(tmp_path):
    r = validate(write(tmp_path, GOOD), python=None, types=False)
    assert r["ok"], r["errors"]
    assert r["scenes"] == ["Good"]
    assert not [w for w in r["warnings"] if "raw" in w]


def test_bad_scene_errors(tmp_path):
    r = validate(write(tmp_path, BAD), python=None, types=False)
    text = "\n".join(r["errors"])
    assert not r["ok"]
    assert "imports `manim`" in text
    assert "run_time must be positive" in text
    assert "wait duration must be positive" in text
    assert "asset not found: nowhere.png" in text


def test_bad_scene_warnings(tmp_path):
    r = validate(write(tmp_path, BAD), python=None, types=False)
    text = "\n".join(r["warnings"])
    for needle in ("MovingCameraScene is Scene", "not raw", "unseeded np.random.rand", ".width", "self.say"):
        assert needle in text, needle


def test_syntax_error(tmp_path):
    r = validate(write(tmp_path, "import manimgx as m\nclass X(m.Scene:\n"), python=None, types=False)
    assert not r["ok"] and "syntax error" in r["errors"][0]


def test_no_scene(tmp_path):
    r = validate(write(tmp_path, "import manimgx as m\nx = 1\n"), python=None, types=False)
    assert "no Scene subclass found" in r["errors"]


def test_latex_package_is_error(tmp_path):
    src = GOOD.replace('r"\\frac{1}{2}"', 'r"\\usepackage{amsmath} x"')
    assert "usepackage" in src
    r = validate(write(tmp_path, src), python=None, types=False)
    assert any("usepackage" in e for e in r["errors"])


@pytest.mark.render
def test_missing_module_in_manimgx_env(tmp_path):
    r = validate(write(tmp_path, "import some_module_that_does_not_exist_xyz\n" + GOOD), python=None, types=False)
    assert any("not installed where manimgx runs scenes" in e for e in r["errors"])


@pytest.mark.render
def test_ty_catches_unknown_keyword_and_name(tmp_path):
    src = GOOD.replace("m.Circle(radius=1, color=m.BLUE)", "m.Circle(colour=m.BLUE)").replace("m.Create(c)", "m.ShowCreation(c)")
    r = validate(write(tmp_path, src), python=None, types=True)
    if not r.get("types_checked"):
        pytest.skip("ty unavailable (no uvx/network)")
    text = "\n".join(r["errors"])
    assert "colour" in text and "ShowCreation" in text


@pytest.mark.render
@pytest.mark.parametrize("example", sorted(p.name for p in EXAMPLES.glob("*.py")))
def test_examples_validate_clean_with_types(example):
    r = validate(EXAMPLES / example, python=None, types=True)
    assert r["ok"], r["errors"]
    assert not r["warnings"], r["warnings"]


def test_has_manimgx_flag_is_bool():
    assert isinstance(HAS_MANIMGX, bool)


NEW_CHECKS = '''import numpy as np

import manimgx as m


class Base(m.Scene):
    pass


class Lesson(Base):
    def construct(self) -> None:
        a = m.MathTex(r"{{\\frac{a}{b}}} + c")
        b = m.MathTex(r"\\frac{1}{2", "x")
        s = m.Surface(lambda u, v: np.array([u, v, 0.0]), surface_piece_config={})
        d = m.Circel()
        self.next_section("x", skip_animations=True)
        self.play(m.Create(m.Circle()))
'''


def test_brace_and_scene_checks_offline(tmp_path):
    r = validate(write(tmp_path, NEW_CHECKS), python=None, types=False)
    assert r["scenes"] == ["Base", "Lesson"]  # Lesson found through its local base class
    assert any("unclosed" in e for e in r["errors"])
    assert any("splits such parts wrongly" in w for w in r["warnings"])


def test_compile_time_errors(tmp_path):
    r = validate(write(tmp_path, "import manimgx as m\nreturn 1\n"), python=None, types=False)
    assert "outside function" in r["errors"][0]


@pytest.mark.render
def test_installed_engine_facts(tmp_path):
    r = validate(write(tmp_path, NEW_CHECKS), python=None, types=False)
    assert r["exports_checked"]
    assert any("no `m.Circel`" in e for e in r["errors"])
    assert any("Surface(surface_piece_config" in w for w in r["warnings"])
    assert any("next_section(skip_animations" in w for w in r["warnings"])


def test_latex_structure_arity_envs_and_dollars(tmp_path):
    src = '''import manimgx as m

class TexBugs(m.Scene):
    def construct(self) -> None:
        a = m.MathTex(r"\\frac{x}")
        b = m.MathTex(r"\\frac{x}{}")
        c = m.MathTex(r"\\begin{aligned} x &= 1 \\end{cases}")
        d = m.MathTex(r"\\begin{aligned} x &= 1")
        e = m.Tex(r"Area is $\\pi r^2")
        ok = m.MathTex(r"\\tfrac14 + \\sqrt[3]{x} + \\hat\\imath")
        self.add(a, b, c, d, e, ok)
'''
    r = validate(write(tmp_path, src), python=None, types=False)
    errs = "\n".join(r["errors"])
    warns = "\n".join(r["warnings"])
    assert not r["ok"]
    assert "expects 2 argument(s)" in errs
    assert "does not match \\begin{aligned}" in errs
    assert "has no matching \\end{aligned}" in errs
    assert "unclosed `$`" in errs
    assert "argument 2 is empty" in warns
    assert "\\tfrac14" not in errs and "\\tfrac14" not in warns


def test_mathtypst_say_decimal_and_dialect_checks(tmp_path):
    src = '''import manimgx as m

class EdgeChecks(m.Scene):
    def construct(self) -> None:
        bad_typ = m.MathTypst("$x^2$")
        ok_typ = m.MathTypst("{{ x^2 : x }} + y^2")
        num = m.DecimalNumber(0).shift(m.UP)
        tr = m.ValueTracker(0)
        self.play(num.animate.set_value(5), tr.animate.set_value(5))
        self.say("Here we introduce the main curve on screen.", m.FadeIn(ok_typ))
        self.say("[]This reveal stays crisp on screen.", m.FadeIn(bad_typ, run_time=0.6))
        self.say("One [span] and [two] spans.", m.Write(ok_typ))
        self.say("Nested [outer [inner]] brackets.", m.Write(ok_typ))
        ok_typ.set_width(3)
        ok_typ.fix_in_frame()
        ok_typ.set_backstroke()
        self.reorient()
'''
    r = validate(write(tmp_path, src), python=None, types=False)
    errs = "\n".join(r["errors"])
    warns = "\n".join(r["warnings"])
    assert not r["ok"]
    assert "2 bracketed span(s) for 1 animation(s)" in errs
    assert "nested or unbalanced" in errs
    assert "MathTypst wraps `$...$` automatically" in warns
    assert "`num.animate.set_value(...)` morphs glyph shapes" in warns
    assert "`tr.animate.set_value" not in warns
    assert "stretches `FadeIn` across the entire sentence" in warns
    assert "set_width does not exist" in warns
    assert "fix_in_frame is ManimGL" in warns
    assert "set_backstroke is ManimGL" in warns
    assert "reorient is ManimGL" in warns


def test_python_random_seeding_and_two_number_points(tmp_path):
    src = '''import random

import manimgx as m


class Points(m.Scene):
    def construct(self) -> None:
        a = m.Dot((1, 2))
        b = m.Line((0, 0), (1, 1))
        c = m.Dot().move_to((1, 2))
        ok = m.Dot((1, 2, 0)).move_to(m.ORIGIN)
        v = m.Vector((1, 2))
        x = random.uniform(-1, 1)
        self.play(m.FadeIn(a), m.Create(b), m.FadeIn(c), m.FadeIn(ok), m.GrowArrow(v))
'''
    warns = "\n".join(validate(write(tmp_path, src), python=None, types=False)["warnings"])
    assert warns.count("two-number point") == 3  # Dot, Line, move_to; not the 3D point or Vector
    assert "unseeded random.uniform" in warns
    seeded = src.replace("import random\n", "import random\n\nrandom.seed(7)\n")
    assert "unseeded random" not in "\n".join(validate(write(tmp_path, seeded), python=None, types=False)["warnings"])


@pytest.mark.render
def test_missing_export_suggests_close_names(tmp_path):
    src = GOOD.replace("m.Circle(radius", "m.Circel(radius")
    errs = "\n".join(validate(write(tmp_path, src), python=None, types=False)["errors"])
    assert "no `m.Circel` (did you mean `m.Circle`" in errs
