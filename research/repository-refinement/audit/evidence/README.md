# Audit evidence

Lightweight, reproducible evidence for the audit in `..`. Nothing here is part of the installed
skill. Paths in result files that point into temporary directories are from the auditor's
machine and are not needed to reproduce anything.

| Path | What it is |
|---|---|
| `evaluation-suite.md` | the deterministic fixture table and the behavioral prompts/criteria, fixed before the branches were read |
| `fixtures/f01…f13` | seeded-defect scenes (f08 is the clean control; f13 is the baseline's `midway_collision`) |
| `run_fixture_suite.py` | runs one skill version's validator, `manimgx inspect` and `render_pipeline.py --midpoints` over the fixtures |
| `results/*.json` | fixture-suite output per audited revision |
| `experiments/e01…e09` | engine experiments behind the "verified" claims: invariants per frame (e01), Transform vs Rotate (e02), API claims (e03), MathTypst derivation (e04), DecimalNumber morph (e05), timeout classification (e06), drift-test coverage (e07), dual `.animate` (e08), file-level portrait aspect (e09) |
| `experiments/*_storyboard.png` | the two storyboards a verdict depends on visually (e04, e05; 103 kB together) |
| `results/cross-fixtures.txt` | the branches' own fixtures run through all three validators |

Reproduce (ManimGX 0.1.1 on PATH, uv available for ty):

```bash
git worktree add --detach /tmp/wt-base 78460de297a3fc2ca1713cc5dc0fe62752de7d78
python3 research/repository-refinement/audit/evidence/run_fixture_suite.py \
  --skill-dir /tmp/wt-base/skills/manimgx --label baseline --out /tmp/baseline.json
manimgx inspect research/repository-refinement/audit/evidence/experiments/e01_invariant_assert_every_frame.py RodBug
```
