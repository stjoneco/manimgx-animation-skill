# Art direction (Stage E)

Aim for the clarity of the best mathematical explainers with an identity of our own: calm
dark stage, few saturated accents with fixed meanings, generous space, legible type.

## House palette (used by every example; override when the user asks)

| Role | Hex | Use |
|---|---|---|
| background `BG` | `#0F1217` | `m.config.background_color = BG` |
| ink `INK` | `#E8ECF2` | primary text, outlines of neutral geometry |
| muted `MUTED` | `#8A94A6` | axes, secondary text, captions, guides |
| teal | `#3FB8AF` | first quantity / result / "true" |
| amber | `#F4A259` | second quantity / the thing that moves / variable |
| violet | `#C792EA` | third quantity / area / combination |
| sky | `#5DA9E9` | functions, models, comparisons |
| focus | `#FFD166` | momentary emphasis only (Indicate, Circumscribe, a dot) |
| alarm | `#E5484D` | cancellation, error, contradiction (sparingly) |
| plate | `BG` at 0.9 opacity | `BackgroundRectangle` behind text over busy regions (inspect needs ≥ 0.9) |

Light theme (print, slides on white): background `#FAFAF7`, ink `#1B1F24`, muted `#6B7280`,
teal `#0F8B83`, amber `#C9711F`, violet `#7C4DBA`, sky `#2F7CC0`, focus `#B7791F`.
Check contrast: text vs background ≥ 4.5 : 1. Set a dark base `color=INK` explicitly on every
`Text`, `MathTex` and `MathTypst` before selective highlighting — ManimGX defaults text to
white even on light backgrounds (manimgx-api.md pitfall 33).

## Color semantics ("color is the cast list")

- Assign each recurring symbol/quantity one color for the entire film; record it in
  `planning/visual-style.md`. The same color on a shape, its label, and its symbol in an
  equation (`MathTex` parts) ties picture and algebra together.
- Neutral things are ink/muted. Never use a semantic color for decoration.
- Diverging data (heights, signs): a two-sided colorscale through a neutral mid
  (`#2E5EAA → #4FA3C7 → #E8ECF2 → #E9A35B → #C2413B` in the surface example).
- Don't rely on hue alone: also vary lightness, line style (dashed for approximations/ghosts),
  or labels, so the film survives color-vision deficiency and compression.

## Typography

- `Text` defaults to New Computer Modern (matches math). For UI-like labels use
  `font="sans-serif"`. Fonts are bundled — no installs.
- Sizes at 1080p: title 40–56 · formula 44–72 · caption/label 26–34 · tick labels 24–30.
  Never below ~20 (inspection flags glyphs < 20 px tall).
- One idea per line; ≤ 14 words per caption; sentence case; no trailing periods on labels.

## Composition

- Frame 14.2 × 8 units (the short side is always 8, so 1 unit = 135 px at 1080p, 90 px at
  720p); keep ≥ 0.4 unit margins (`to_edge(buff=0.4)`).
- Use stable regions: **stage** (main geometry, left or centre), **panel** (right third, for
  equations/readouts), **card** (top-left/top band for the governing formula), **caption**
  (bottom band). Decide regions per film in the style doc and keep them. Names that help when
  planning: full centre, left–right (16:9), top–bottom (the natural 9:16 layout), grid,
  progressive build, annotated diagram.
- Visual hierarchy: the thing that matters now is the brightest/most saturated and largest;
  everything else drops to muted or lower opacity (`set_opacity(0.3)`).
- Negative space is a feature: if a beat feels crowded, split it. (Some house styles fix
  numbers such as "at most six elements"; they are tastes, not rules — judge the frame.)
- For 9:16 output design inside the central 8 × 8 square (it is identical in both aspect
  ratios) or switch to a vertical `TOP_BOTTOM` layout (never reuse 16:9 `LEFT_RIGHT` x-offsets).
- Safe content zones (keep text and key geometry inside): 16:9 `x ∈ [-6.5, 6.5]`,
  `y ∈ [-3.5, 3.5]`; 9:16 `x ∈ [-3.5, 3.5]`, `y ∈ [-6.2, 6.2]`; 1:1 `x, y ∈ [-3.5, 3.5]`.

## Line and fill

- Stroke widths: geometry 3–5, emphasis 6, grids 1–2, guides 2 dashed.
- Fills: 0.3–0.5 opacity for regions that overlap other content; 0.8–0.9 for solids in 3D.
- Translucent highlight boxes go *behind* text (`set_z_index(-1)`, `stroke_width=0`): a stroke
  through glyphs is flagged by inspection and looks noisy.

## Avoid

Rainbow palettes without meaning · drop shadows/glow on everything · text over geometry
without a plate · more than ~4 accent colors at once · tiny tick labels · titles that stay
on screen for the whole film unless they carry information.
