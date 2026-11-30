# Mathematical decomposition and verification (Stage B)

## 1. Reverse knowledge tree

Start at the **core claim** (one sentence the viewer should believe at the end). Ask: *what
must the viewer understand the moment before this lands?* Write each answer as a node; repeat
for each node until you reach what the stated audience already owns.

For each node record: name · why it is needed (one sentence to its parent) · depth · assumed
(yes → a nod, not a lesson) · **visual seed** (the most filmable image of it).

The **spine** is the shortest honest path from owned foundations to the claim. The film walks
the spine; other nodes are texture or are cut. A 60-second film usually has 3–5 spine nodes.
Keep the tree acyclic: every prerequisite sits deeper than what it supports, and the spine
starts at something the audience owns.

Example — "why d/dx sin x = cos x":
- core: the slope of sin at x equals cos x
- ← slope as the limit of secant slopes (assumed for calculus students? nod only)
- ← sin x is the height of a point moving on the unit circle at unit speed
- ← moving a tiny arc dθ raises the height by ≈ cos θ · dθ (similar triangles: the tiny arc
  is perpendicular to the radius) ← **the revelation**
- spine: unit circle → tiny step → similar triangle → ratio = cos θ → graph of slopes = cos.

## 2. The mathematics dossier

Write (in `planning/mathematical-verification.md` for Standard/Cinematic):

- **Definitions** in the order they appear on screen; every symbol defined before use.
- **Assumptions/hypotheses** and domains (r ≠ 1; f differentiable at x₀; small-angle regime;
  units). Boundary and degenerate cases the picture must not contradict.
- **Equations**, each once, in final LaTeX, split into the parts the animation will address
  (`MathTex("a^2", "+", "b^2")`) with a plain-words gloss for each part worth a camera stop.
- **Invariants** the motion preserves (area under shear, energy, determinant sign, length),
  and how the code keeps them *during* each move, not only at its ends (geometry-and-graphs.md:
  `Transform` does not preserve lengths mid-move; assert invariants in `always_redraw` builders).
- **Route**: if the user names a method, proof or representation, it is a hard requirement.
  If it is wrong or clearly weaker, say so and ask before switching; never swap it silently.
- **Coordinates & numbers**: coordinate system, scales, every value shown on screen — computed
  in the scene file from the same functions that draw the geometry ("geometry is computed").
- **Misconceptions** to pre-empt (e.g. "the derivative is the secant for small h"; "a saddle
  is a minimum along every line"; "big pendulum swings have the same period").
- **Proves vs illustrates**: say which. A rearrangement or shear argument can be a proof if
  every step is justified; a numerical sweep, a sampled plot or a simulation is *evidence*,
  never a proof — word captions accordingly ("for these values", "numerically").

## 3. Verification tools (no installs into the user's environment)

- Inside the scene: `assert` the facts the picture depends on, at module level, so a wrong
  constant fails at `inspect` time. Examples do this: areas under shear
  (`examples/geometric_proof.py`), the secant-slope closed form (`animated_function.py`),
  exact `Fraction` arithmetic (`equation_derivation.py`), energy drift and period ratio
  (`physical_simulation.py`), Hessian signature (`three_dimensional_surface.py`).
- Symbolic checks in a throwaway environment:
  ```bash
  uv run -q --no-project --python 3.14 --with sympy python -I -c "
  import sympy as s; x,h=s.symbols('x h')
  print(s.limit((s.sin(x+h)-s.sin(x))/h, h, 0))          # cos(x)
  print(s.simplify(s.integrate(s.cos(x)**2,(x,0,s.pi))))  # pi/2
  "
  ```
- Numerical checks with the scene interpreter's numpy (fast, same versions as the render):
  `PY=$(head -1 "$(command -v manimgx)" | sed 's/^#!//'); $PY -c "import numpy as np; …"`.
- Independent second derivation for nontrivial results (Cinematic): derive the same quantity a
  different way (series vs closed form, numeric quadrature vs antiderivative, two integrators
  at two step sizes) and record both outputs.
- For claims from papers or the web: cite the source in the dossier. Put anything you could
  not verify (a claim, date, constant) on a **Not verified** list; nothing on it reaches the
  screen.

## 4. Physical systems and other domains

- Write the governing equations, units, parameters and initial conditions explicitly.
- Choose an integrator that respects the physics (RK4 with a small fixed step for smooth
  systems; symplectic/velocity-Verlet for long conservative runs); check conserved
  quantities and the step-size sensitivity (halve `dt`, compare).
- Never let an animation look stable/periodic/chaotic unless the computation is. Show
  approximations as approximations (ghosted, labeled) next to the real thing.
- Show cause before effect: the force before the acceleration, the field before the motion.
- Quantum and stochastic topics: keep amplitude, probability, measurement and basis distinct;
  show sample paths next to distributions rather than a generic glowing cloud.
- Geometry and topology: don't blur a surface, the volume it bounds and its boundary curve;
  topology changes only at true critical values.

## 5. Red flags that send you back to this stage

A number typed by hand into a label · an equation that differs between two beats · a curve
that does not pass through a labeled point · a caption claiming generality from one example ·
a picture whose scale exaggerates a small effect without saying so.
