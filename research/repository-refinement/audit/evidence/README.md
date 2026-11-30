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
| `experiments/e01…` | engine experiments behind the "verified" claims (invariants per frame, Transform vs Rotate, API claims) |

Reproduce (ManimGX 0.1.1 on PATH, uv available for ty):

```bash
git worktree add --detach /tmp/wt-base 78460de297a3fc2ca1713cc5dc0fe62752de7d78
python3 research/repository-refinement/audit/evidence/run_fixture_suite.py \
  --skill-dir /tmp/wt-base/skills/manimgx --label baseline --out /tmp/baseline.json
manimgx inspect research/repository-refinement/audit/evidence/experiments/e01_invariant_assert_every_frame.py RodBug
```
