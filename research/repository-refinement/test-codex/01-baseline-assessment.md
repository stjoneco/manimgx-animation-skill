# Baseline assessment

## Revision and environment

The shared tree is `78460de297a3fc2ca1713cc5dc0fe62752de7d78` from `main`. Local `test-codex` still had the earlier two commits. Its remote ref was absent. A merge preserved the old ancestry and established a tree byte-for-byte equal to the shared baseline at `245ef4723e701d20006cd945a101e9293b710938`. Only the shared main and this assigned branch were inspected. The baseline was extracted into separate scratch before implementation.

The local run used Linux x86-64, Python 3.14.8, uv 0.13.10, ManimGX 0.1.1 and CPU Vulkan. The shared CI command passed **69 tests in 527.37 s**. There were no baseline suite failures. CI declares Ubuntu, macOS and Windows. This timing measures one local run and is specific to that execution environment.

## What was already present

- A 195-line entrypoint (14,420 UTF-8 bytes), 17 routed references, six templates, seven scenes, three stdlib helpers and picker metadata. The entrypoint, mode table, drawing APIs, planning and review references, example/test inventory, installer and CI were assessed. No tokenizer measurements were taken.
- Five modes and an A–J workflow with a reverse knowledge tree, mathematical checks and required brief items carried into visual review. Examples cover area, derivative limits, linear maps, symbolic derivation, simulation and 3D framing.
- Installed-package type checking through optional `ty`. The AST layer handles obvious API/TeX and import errors. Its checks provide feedback on authored code and do not provide isolation for hostile input.
- ManimGX-native timeline, sampled 2D diagnostics and motion strips. The shared baseline already includes midpoints, exact scene-clock checks, shown-picture PTS capture, blank-frame notes, decode gates and environment-vs-scene reporting. Previous Math-To-Manim research is already consolidated under the installed provenance and synthesis references.
- One scene with editable source by default. Drafts and finals use a pure-Python MP4 probe. Encoded contact sheets can use optional PyAV and Pillow, and paid narration stays optional. Installation and command routing support multiple harnesses.

## Gaps reproduced before edits

| ID | Baseline observation | Coverage gap |
| --- | --- | --- |
| test-codex-01 | Native default inspect reported zero problems for `WideLabel`. Direct portrait render reported a clipped label. The pipeline recorded only the render header, so the problem did not survive in its output or manifest. | One inspection configured for widescreen cannot establish composition in an overridden portrait render. |
| test-codex-02 | `BrokenCues` rendered a valid 1.05 s MP4 and overlapping SRT. The pipeline exited 0 and only recorded its path. | Video validity and SRT existence do not establish a usable cue schedule. |
| test-codex-03 | A new source hash replaced an existing report and copied forward the old title, manual review and blank-frame limitation. | SHA binding of media and Python did not bind evidence added by a reviewer to that run. |
| test-codex-04 | The entrypoint and template prescribed a reveal at 60–70% while Quick and direct demonstrations were also supported. QA used an undocumented numerical calibration. | These are instruction observations. No causal effect on agent behavior has been measured. |

Keep the mode split, installed engine authority, bounded repair, source ownership and explicit evidence limits. The library inspection is fast enough for early iteration. Lower-resolution video and actual target-format stills address different questions. See [validation](05-validation-and-evidence.md) for the reproducible fixtures and scope of the tests.
