# Independent audit handoff

Work on `test-codex` started from the shared main tree `78460de297a3fc2ca1713cc5dc0fe62752de7d78`. Earlier local branch history was preserved with a baseline bridge. The prior remote branch was absent when this pass began.

The strongest findings concern evidence that the old pipeline could report incorrectly. It discarded layout findings for the actual delivery aspect, accepted overlapping and overlong captions when the MP4 itself was valid, and moved review notes between unrelated runs. The changes expose actual render diagnostics, add an optional check on the native sidecar, and give each run a numbered report. The design guidance now selects motion and narrative based on what the viewer needs to observe, and the review asks for a defect, supporting evidence and its consequence. Behavioral effects of that instruction change remain unmeasured.

## Scope and environment

The five primary sources were Manim Composer/Manim Skill, Generative Manim, ManimCat, Manim Skill with local narration and viewer, and the Hermes Manim Video skill plus relevant loading infrastructure. The investigation also checked ManimGX, Agent Skills, and the existing Math-To-Manim synthesis. External content stayed research data. Linux x86-64, Python 3.14.8, uv 0.13.10, ManimGX 0.1.1, CPU Vulkan. No new required engine, provider, audiovisual, or orchestration dependency.

## Implementation references

| Work | Commit |
| --- | --- |
| Bridge to the exact shared tree | `245ef4723e701d20006cd945a101e9293b710938` |
| Target-format layout evidence | `1f9d5a9b03b08543d1d373dccb3f086b071763af` |
| Native subtitle timing check | `dd61f0dec83f26a807a75638a94480bfed5672d1` |
| Run-scoped manifests | `5d928711f3dc7216979bc785792d173796225856` |
| Viewer-led design and defect review | `6710099f18ba23bb6426d134ccb67a8ce3ccff5f` |

## Verification and audit order

1. Start with [baseline](01-baseline-assessment.md) and [validation](05-validation-and-evidence.md). Pytest reported 69 baseline and 82 revised passes. The experiment includes native portrait clipping and repair, negative and positive SRT outputs, and manifest preservation regression tests. The machine-readable [manifest](manifest.json) records these outcomes.
2. Read [findings](03-findings-and-decisions.md) and the [implementation map](04-implementation-map.md) to review changes independently. Start with the same rendering at both aspect ratios, sidecar freshness under overwrite, and review note retention in repeated runs.
3. Use [external research](02-external-repository-research.md) for pinned sources and original motivation. Legacy tools, provider layers, tokenizer or regex-based quality scores, and harness-specific execution were kept out of the core.
4. Use the [auditor guide](07-auditor-guide.md) and [open questions](06-risks-and-open-questions.md) to challenge the inferences. Native visuals are sampled, 3D requires visual judgment, and subtitle checks cannot establish speech synchronization. Both independent Codex CLI trials failed during startup because local state was read-only. Exact prompts and ordinary fixtures are preserved for independent reruns.
