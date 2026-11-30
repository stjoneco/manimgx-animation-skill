# Implementation map

All code changes retain the engine, Python standard-library requirements and installer conventions. The baseline bridge is `245ef4723e701d20006cd945a101e9293b710938`. Its tree is the shared main tree. This audit and provenance/changelog updates are independent of runtime changes.

| Finding | Commit and files | Integration and reversal |
| --- | --- | --- |
| test-codex-01 | `1f9d5a9b03b08543d1d373dccb3f086b071763af`. `scripts/render_pipeline.py`, `tests/test_render_pipeline.py`, `references/rendering-and-export.md`. | Shares the existing parser and records successful draft/final render findings separately. Layout status still calls for human judgment. This commit stands alone. Reverse it to restore header-only render reporting. |
| test-codex-02 | `dd61f0dec83f26a807a75638a94480bfed5672d1`. Adds an optional check in the pipeline, coverage in `test_render_pipeline.py`, and usage in rendering/narration references. | Apply after 01 or transplant the subtitle helper and stage independently. The chosen final or draft exposes the SRT path and hash, and the existing top-level path remains usable. The scope is the native single-lane sidecar. Drop the flag and stage together if the gate is rejected. |
| test-codex-03 | `5d928711f3dc7216979bc785792d173796225856`. Changes manifest writing and tests, README and pipeline/export references. | Independent behavior with overlapping edit context in the render pipeline. Cherry-pick after 01–02 for easiest application or extract the `finish` and `free_path` edits and their tests. Default retains every prior manifest even for an explicit path. The existing `--overwrite` opts into replacement. The old implicit merge of title, review, and limitations is intentionally removed. |
| test-codex-04 | `6710099f18ba23bb6426d134ccb67a8ce3ccff5f`. `SKILL.md`, README, visual-storytelling and QA references, concept-analysis and manifest templates. | Docs-only. Review narrative and evaluation edits independently. The four lenses and optional discovery arc remain. Fixed reveal placement and uncalibrated approval scores were removed. Machine-generated manifest schema stayed additive. |

Subtitle checks run after encoding so failed captioned media remain available for review. Prior timestamps and manifests remain referenceable. Recovery for format clipping is a scene composition change, while repairing a stale audit report means matching evidence to the right run. The runtime README's opening disclaimer and cross-agent metadata were retained.

The aggregate diff adds no public runtime service or required dependency. The renderer exercises all three changes using the pinned native CLI. See [the adversarial guide](07-auditor-guide.md) if taking only parts of the series.
