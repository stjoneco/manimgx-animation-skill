# Scene plan — {{title}}

<!-- Stage F contract: how the storyboard becomes code. Keep it short; the code is the truth. -->

- File: `scene.py` · Class: `{{SceneName}}(m.Scene | m.ThreeDScene)`
- Config: `m.config.background_color = BG` (+ size/fps only if not default)
- Imports: `import numpy as np`, `import manimgx as m` (+ stdlib only; anything else must be
  installed into the manimgx tool env — say why)

## Module-level constants
- Palette: `BG, INK, MUTED, …` (from visual-style.md)
- Geometry/physics parameters: …
- Precomputed data (trajectories, vertex lists): …
- `assert`s guarding the math: …

## Helpers
| function | returns | used in beats |
|---|---|---|
| `card(mob)` | text on a plate | 2–5 |
| … | … | … |

## Trackers and updaters
| tracker | range | drives | rate_func |
|---|---|---|---|
| `h` | 1.2 → 0.002 | Q, secant, readouts | ease_out_cubic |

## Beat → code map
| beat | lines (approx.) | plays | run time |
|---|---|---|---|
| 1 | `# ---- beat 1` | 3 | 4.0 s |

## Inspection plan
- Default inspect, then `-t` at: … (mid-transform / mid-camera-move / crowded beats / end)
- Motion strips: `--sequence a:b:n` for …
