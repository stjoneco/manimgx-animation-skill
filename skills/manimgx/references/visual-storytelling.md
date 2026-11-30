# Visual concept and narrative (Stages C–D)

## Choosing the representation (Stage C)

Pick the picture in which the mathematical *relation* is visible, then make the motion carry
the argument. Decoration is not representation.

| The idea is about… | Strong representations (ManimGX tools) |
|---|---|
| equality of areas/lengths | dissection, shear, rearrangement (`Polygon` + `Transform` with matched vertices) |
| a limit | a parameter sliding to its limit while a readout settles (`ValueTracker`, readout); for local linearity, a *microscope* zoom tied to the parameter (`examples/derivative_of_sine.py`) |
| rate of change | secant → tangent; slope triangle; derivative traced as a second graph |
| accumulation/integral | Riemann rectangles refining (`get_riemann_rectangles`), area filling |
| linear maps | grid + basis vectors moving together (`ApplyMatrix` on `NumberPlane`), unit square → det |
| eigen-things | vectors that only stretch (stay on their span) while others turn |
| complex functions | a grid bent by `ApplyComplexFunction`, domain/codomain side by side |
| series/approximation | partial sums converging on the target; error band shrinking |
| periodic/Fourier | rotating vectors (tip-to-tail arrows) tracing the curve; `TracedPath` |
| multivariable functions | `Surface` colored by height; slices; contour = top-down view |
| optimization | a point descending a surface; gradient arrows; step size effects |
| dynamics | simulated state + phase portrait / time series side by side |
| probability | many deterministic-seeded trials accumulating into a histogram |
| algebraic derivation | `TransformMatchingTex` where each surviving symbol visibly travels |
| topology/geometry of space | 3D camera moves around the object; cross-sections |

Prefer **one continuous visual world** that grows (objects persist, move, and gain meaning)
over a sequence of slides. Reset the stage only when the idea changes.

- **Should I animate this?** If the idea is sequential ("first X, then Y causes Z"), animate the
  transition; if you are only pointing at parts of one static object, keep the picture still and
  shift focus with dimming or emphasis.
- **Composite subjects**: decompose non-primitive subjects (mechanisms, circuits, solar systems,
  architectures) into named geometric primitives before coding; never invent external image or
  SVG paths the user did not supply.

## Narrative arc (Stage D)

Choose the pattern that fits the core claim:
- *Mystery → Investigation → Resolution* (open with a surprising observation, then explain it)
- *Wrong → Less Wrong → Right* ("What would you do?" — test a naive idea, watch it fail, earn the fix)
- *Two Perspectives → Unity* (show geometry and algebra separately, then link them)
- *Build-Up → Payoff* (assemble simple pieces into a surprising consequence)

Default skeleton (compress for short films):

1. **Hook** — an intriguing image or question (≤ 5 s). No title cards longer than 2 s.
2. **Problem** — what we want to know, stated visually.
3. **Objects** — introduce only what the spine needs; name with color.
4. **Exploration** — let the viewer see the pattern before the formula.
5. **Development** — one new idea per beat; each beat opens with the question the previous
   one planted ("curiosity is the only legal segue").
6. **Revelation** — the central insight, at ~60–70 % of the runtime, given the slowest,
   clearest motion and a hold.
7. **Demonstration** — the result applied/checked (numbers, a second example).
8. **Conclusion** — the core claim, earned, in one line; a held final frame (≥ 2 s).

## Beat specification

Every beat in `planning/storyboard.md` states:
objective · math content · objects on screen (by stable name) · layout (screen region:
left stage / right panel / top card / bottom caption) · animation sequence with run times ·
camera · exact on-screen text/LaTeX · seconds · transition to next · narration (if any).

## Continuity rules

- An object keeps its **name, color and position** across beats unless the motion is the
  point. Notation never changes mid-film.
- New information enters near related information; the eye should never search.
- Persist the main stage; swap side panels and captions. Replace captions, never stack them.
- If an object leaves, it leaves with intent (fade/shrink toward where it is used later).

## Text economy

- Show, then name. The formula appears *after* the picture that motivates it.
- At most one headline or two short text blocks at once; captions ≤ 14 words.
- A beat whose only motion is text appearing is a slide: add the visual that the text is about,
  or cut the beat.

## Paper explainers and architecture diagrams

- **Papers**: spend the budget on Hook → Problem → Core mechanism → Key evidence → Takeaway.
  Skip related-work surveys, hyperparameter lists, full proof derivations and large ablation
  tables unless the user explicitly asks for them.
- **System / architecture diagrams**: cap active boxes at ~5–6 clear components (merge adjacent
  trivial steps rather than cramming 12 tiny labels). Build progressively, show data flow with
  moving pulses/dots (`ShowPassingFlash` or a tracked dot), and zoom-and-return into one module
  for details.
- **Creative divergence (opt-in)**: only when the user asks for an experimental or distinctive
  treatment, question one default assumption (e.g. invert the viewpoint, start from the edge
  case, or contrast a physical analogy against the abstract map) before locking the storyboard.
