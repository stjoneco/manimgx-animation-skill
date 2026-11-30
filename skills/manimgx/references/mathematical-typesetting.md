# Mathematical typesetting

ManimGX typesets with **Typst** and bundled fonts; LaTeX input is translated by mitex. No TeX
installation, ever.

## Which class

| Need | Use |
|---|---|
| words | `m.Text("…", font_size=, color=, t2c={"word": color}, font="sans-serif")` |
| a formula | `m.MathTex(r"\int_0^1 x^2\,dx = \tfrac13", font_size=)` |
| words with inline math | `m.Tex(r"The area is $\pi r^2$.")` |
| Typst markup / math | `m.Typst("*Bold* $sum_(k=1)^n k$")`, `m.MathTypst("sum_(k=1)^n k")` |
| a changing number | `m.DecimalNumber(x, num_decimal_places=3)`, `m.Integer(n)`; `.set_value(v)` in an updater |
| matrices | `m.Matrix([[2, 1], [-1, 1]])`, `.get_columns()`, `.get_rows()` |

Always raw strings for TeX (`r"…"`); the validator warns otherwise. Supported: fractions,
roots, sums, integrals, limits, matrices, `cases`, Greek, `\mathbb`, `\text`, `\hat`,
`\dot/\ddot`, `\tfrac`, `\left…\right`, alignment `&` with `\\` (MathTex uses `align*`).
**Not supported**: `\usepackage`, `\def`, `\newcommand`, `TexTemplate`, package-specific
macros (an unknown command fails at inspect time with an error naming it).

## Parts: make formulas addressable

- Several strings → several parts: `eq = m.MathTex("a^2", "+", "b^2", "=", "c^2")`; `eq[2]`
  is `b^2`; each part has `.tex_string`.
- Double braces make a part anywhere: `m.MathTex(r"E = {{m}}{{c^2}}")` → parts
  `'E ='`, `'m'`, `'c^2'` (verified).
- To colour or select parts, Typst names them even around nested fractions:
  `eq = m.MathTypst("{{ frac(a, b) : f }} + c"); eq.select("f")`; for derivations keep `MathTex`
  (manimgx-api.md pitfall 28 has the traps).
- Split by meaning (terms that will be colored, moved or zoomed), not by character (`Text`
  drops spaces from its parts: pitfall 31).
- Color parts by their semantic role: `eq[0].set_color(LEG_A)` — the same color as the shape
  they describe. On light backgrounds, set a dark base `color=INK` first (defaults are white).

## Derivations

- `m.TransformMatchingTex(src, dst)`: parts with identical TeX travel to their new place;
  others fade. Design consecutive equations so that surviving terms are **identical parts**
  (`"S"` in both, not `"S("` vs `"S"`).
- `m.TransformFromCopy(src_part, dst_part)`: show where a term came from while the source
  stays (good for "subtract these two lines").
- To cancel terms, dim them (`.animate.set_color(ALARM).set_opacity(0.3)`) or put a
  translucent fill *behind* them; strike-through lines are flagged by inspection as lines
  through text.
- Keep the "=" signs aligned between consecutive lines: `new.align_to(old, m.LEFT)` or move
  by `old[k].get_center() - new[k].get_center()`.
- Keep one derivation step per play; hold 0.6–1.2 s after each.
- **Dim and reveal** a dense formula: show it whole and dimmed so the viewer sees the
  destination, then light terms in the order of the explanation, not left to right.
- When few parts match between two steps, unmatched glyphs can fly through each other: place
  the new line in its own vertical lane (below the old one) or fade the old line first, and
  inspect the transform's midpoint.
- Coloring parts: index them (`eq[2].set_color(…)`) or `set_color_by_tex("x", c, substring=False)`;
  color whole terms, not half a fraction, radicand or index.
  Avoid `{{…}}` around anything that contains braces and `tex_to_color_map` near `\text{…}`
  (both mis-split on 0.1.1; see manimgx-api.md pitfalls 17–18).

## Numbers

- Readouts: `DecimalNumber` + `add_updater(lambda d: d.set_value(tracker.get_value()).next_to(label, m.RIGHT))`
  (re-anchoring every frame keeps the left edge still while the digits change width), or
  `m.ChangeDecimalToValue(num, target)` — never `num.animate.set_value` (pitfall 29).
- Compute displayed numbers from the same functions that draw (f-strings into `MathTex` for
  static values: `rf"T \approx {T:.2f}\,\mathrm{{s}}"` — double braces inside f-strings).
- Exact values: use `fractions.Fraction` or sympy to produce the TeX, not hand-typed strings.

## Placement

- Labels: `label.next_to(target, direction, buff=0.1–0.25)`; for points on graphs use
  `axes.c2p(x, y)`.
- Panels: `m.VGroup(...).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.3–0.5)`.
- Over busy backgrounds: `m.BackgroundRectangle(mob, color=BG, fill_opacity=0.9, buff=0.15)`
  as a separate mobject behind it. Inspection treats it as a backdrop only at opacity ≥ 0.9 and
  when it covers the text plus 0.03 units (manimgx-api.md pitfall 24).
