# Visual concept and narrative (Stages C–D)

## Choosing the representation (Stage C)

Choose the simplest picture that exposes the relation. Ask what the viewer could learn from
the motion that the two end states alone would hide. Keep labels, axes and reference shapes
still while they provide that comparison. If two held states answer the question more clearly,
use the holds and spend motion on the relation that changes.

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

Let the viewer's question choose the shape; there is no fixed place for the reveal. Put the
answer where the viewer already has the evidence to see why.

| The viewer asks… | Shape |
|---|---|
| why is this true? | a tempting prediction against the observed result, or the discovery arc below |
| how do I do it? | the operation, then a check of its result (no hook needed) |
| what is it? | two contrasting examples that fix the boundary, then the definition |
| (needs the result early) | state it first, then use the film to explain or test it |

Useful names for common shapes: mystery → resolution; wrong → less wrong → right ("what would
you do?": try the naive idea, watch it fail, earn the fix); two perspectives → unity (geometry
and algebra, then the link); build-up → payoff.

Discovery arc (compress for short films):

1. **Hook** — an intriguing image or question (≤ 5 s). No title cards longer than 2 s.
2. **Problem** — what we want to know, stated visually.
3. **Objects** — introduce only what the spine needs; name with color.
4. **Exploration** — let the viewer see the pattern before the formula.
5. **Development** — one new idea per beat; each beat opens with the question the previous
   one planted ("curiosity is the only legal segue").
6. **Revelation** — give the central insight the motion and reading time it needs.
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

## Algorithms, systems and papers

- **Algorithms and data structures**: the state is computed geometry, like any other picture
  (array cells, pointers, tree nodes placed from the data, not by hand). One operation per beat;
  show the invariant the algorithm keeps as a live readout (binary search: "target is in
  [lo, hi]"), and assert it in code so inspect checks it every frame. Show the cost growing
  (comparisons, steps) when the point is efficiency.
- **System / architecture diagrams**: a few clear components beat many abbreviated boxes
  (merge "X" and "process X's output" into one). Build progressively, show data flowing with a
  moving dot or `ShowPassingFlash`, and zoom into one module, then return to the overview.
- **Papers**: spend the time on problem → core mechanism → key evidence → takeaway. Skip
  related work, hyperparameter lists, full proofs and large tables unless the user asks.
- **Creative divergence (opt-in)**: only when the user asks for an experimental or distinctive
  treatment, question one default assumption (invert the viewpoint, start from the edge case,
  contrast a physical analogy with the abstract map) before locking the storyboard. The result
  must still pass the proves-vs-illustrates test.
