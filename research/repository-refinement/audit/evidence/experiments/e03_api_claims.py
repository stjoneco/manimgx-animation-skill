"""Check API claims from external sources against the installed ManimGX (run with the manimgx tool's Python).

    "$(dirname "$(readlink -f "$(command -v manimgx)")")/python" e03_api_claims.py
"""
import manimgx as m

c = m.Circle()
for attr in ["set_width", "set_height", "scale_to_fit_width", "stretch_to_fit_width", "stretch_to_fit"]:
    print(f"Circle.{attr}: {hasattr(c, attr)}")
for label, build in [("Dot((1, 2))", lambda: m.Dot((1, 2))), ("Line((0,0),(1,1))", lambda: m.Line((0, 0), (1, 1)))]:
    try:
        build()
        print(label, "ok")
    except Exception as exc:  # noqa: BLE001 - recording the engine's behaviour
        print(label, type(exc).__name__, str(exc)[:80])
f = m.MathTypst("{{ a^2 : a }} + {{ b^2 : b }} = {{ c^2 : c }}")
print("MathTypst.select('a') parts:", len(f.select("a")))
print("MathTypst nested parentheses in a named group:", len(m.MathTypst("{{ frac(x^2, 2) : half }} + 1").select("half")))
try:
    m.MathTypst("PF + AB")
    print("MathTypst('PF + AB') ok")
except Exception as exc:  # noqa: BLE001
    print("MathTypst('PF + AB')", type(exc).__name__, str(exc)[:60])
m.MathTypst('"PF" + "AB"')
print("MathTypst with quoted identifiers ok")
try:
    m.TransformMatchingTex(f, m.MathTypst("{{ c^2 : c }} = {{ a^2 : a }} + {{ b^2 : b }}"))
    print("TransformMatchingTex(MathTypst, MathTypst) constructed")
except Exception as exc:  # noqa: BLE001
    print("TransformMatchingTex(MathTypst, MathTypst)", type(exc).__name__)
print("root export Fal:", hasattr(m, "Fal"), "| voices.Fal:", hasattr(m.voices, "Fal"))
