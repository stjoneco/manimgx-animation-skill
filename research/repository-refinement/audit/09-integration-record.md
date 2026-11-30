# 09 — Integration record

What was built from [07-integration-plan.md](07-integration-plan.md), on branch
`integrate/repository-refinement` (from `main` at `4117c7f`). Not merged into `main`.

## Commits, in order

| Plan step | Commit | Source | Notes |
|---|---|---|---|
| 1 | `572aa0d` | cherry-pick of Codex `1f9d5a9` | render-stage layout findings (AUD-01) |
| 2 | `a79f7da` | cherry-pick of Codex `dd61f0d` | `--check-subtitles` (AUD-03) |
| 3 | `f445759` | cherry-pick of Codex `5d92871` | per-run manifests (AUD-04) |
| 4 | `631a106` | cherry-pick of Codex `6710099` | viewer-question arc, defect review, no-vision line (AUD-05–07) |
| 3, 4 follow-up | `8d39d56` | new | carry title/planning/scenes from the newest earlier report; restore Stage H sentence (AUD-04, AUD-08) |
| 5 | `25227e9` | Antigravity `4af4c79`, validator files unchanged | `MathTypst`, `say`, `DecimalNumber`, GL idioms (AUD-12–15) |
| 6 | `1b486f8` | Antigravity ideas re-implemented | `M:SS`; failure kinds incl. `resource`, `timeout`; opt-in `--timeout` passed explicitly (AUD-16–18) |
| 7 | `f9b374b` | new | `ok`/`warn`/`FAIL`, `problems_total`, closing `[warn]` line (AUD-37) |
| 8 | `79e9adf` | new | unseeded `random`, two-number points, close-name hints (AUD-34, 36, 40) |
| 9 | `1f4f9b0` | new (idea: Antigravity AG-008) | full-coverage doc-name test; `m.Fal` → `m.voices.Fal` (AUD-19, 39) |
| 10–13 | `4e34411` | Antigravity `0114955` docs merged by hand + new text | pitfalls 28–35, invariants, question → shape table, algorithms, route fidelity, frontmatter (AUD-12–14, 20–23, 25–27, 31–33, 35, 38, 43) |
| 14 | `23e6206` | new | research-synthesis §7, provenance, notices, changelog (AUD-28) |
| 12 (test) | `13bc3e4` | new | engine guard: default inspect stops on a mid-play builder assert |
| — | `c99b256` | new | remove duplicated text across references (AUD-44) |

## Differences from the plan

- `--timeout 0` is rejected instead of meaning "no limit"; no limit is the default.
- The close-name hint lists names only, not signatures.
- Three SKILL.md facts already covered in the references (`always_redraw` + `FadeIn`,
  `Indicate` on groups, curves on surfaces) became one pointer line, and the variable-frame-rate
  line moved out entirely (rendering-and-export.md and troubleshooting.md keep it). SKILL.md is
  199 lines.
- The FFmpeg `fps=` note is kept but labelled untested (plan allowed either).
- Expected in 07 §4 but not observed: f02 (`m.Fal`) gets no "did you mean" — no installed
  name is close enough. The error itself is unchanged.
- **Gate missed: reference growth.** References went from 90,922 to 107,470 bytes (+18.2 %),
  above the 12 % the plan set. After removing duplicates, what remains is new guidance
  (pitfalls 28–35, invariants with an example, the question → shape table, algorithms and
  systems, failure kinds, stage marks). References load on demand; SKILL.md, which is always
  loaded, grew by 4 lines. The 12 % figure was this audit's own target, not a measured limit.

## Gate results

| Gate (07 §4) | Result |
|---|---|
| 1. Test suite | **95 passed** in 86 s at `c99b256` (baseline 69, Codex 82, Antigravity 75) |
| 2. Pre-registered fixtures (`evidence/results/integrated.json`) | as expected: f01 now warns (two-number point), f10 warns (unseeded `random`), f13 `--midpoints` stage `[warn]` with `problems_total` 1 and the closing "warn is not a pass" line; f08 clean; all others unchanged. Not as expected: f02 has no close-name hint |
| 3. Examples: validator and inspect | covered by the suite (0 errors, 0 warnings, 0 layout problems for all seven) |
| 4. Examples rendered at 1080p60 with `--final --decode` | **7/7 succeeded**: 1920×1080, full decode OK (GStreamer), `problems_total` 0 |
| 5. CI on ubuntu, macOS, Windows | run 46533998968 on `c99b256`: **success** on all three |
| 6. SKILL.md ≤ 200 lines; references ≤ +12 % | SKILL.md **199** lines (pass); references **+18.2 %** (missed, see above) |
| 7. Behavioural prompts B1–B9 | **not run** |
| Privacy and secrets | no personal paths or addresses; `detect-secrets` flags only the 12 git commit IDs in the audit manifest |

## Not done

- Behavioural runs B1–B9 (`evidence/evaluation-suite.md`) on the baseline and this branch.
  Until then, the instruction changes are reasoned, not measured.
- A fresh Claude Code session check that `/manimgx` still triggers from the merged
  description (no `when_to_use`, no `argument-hint`).
- Merge into `main`: needs the two items above and the user's decision.
