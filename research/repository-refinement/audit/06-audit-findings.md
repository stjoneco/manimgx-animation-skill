# 06 — Audit finding register (authoritative)

Revisions: baseline `78460de`, `test-codex` `644b664`, `test-antigravity` `0141139`.
ManimGX 0.1.1. Evidence paths are relative to `research/repository-refinement/audit/`;
"C1–C3", "A-…" and "e01–e04" refer to [05-independent-validation.md](05-independent-validation.md).

**Kinds:** *impl* = implementation defect or improvement · *research* = research error ·
*evidence* = insufficient or misleading evidence · *arch* = architectural disagreement ·
*gap* = missing capability. **Evidence strength:** S = reproduced here (experiment, run or
source read) · M = read in code, not executed · W = reasoning/hypothesis only.

## Summary table

| ID | Title | Branch | Kind | Severity of defect | Verdict | Strength |
|---|---|---|---|---|---|---|
| AUD-01 | Render-stage layout findings recorded | codex | impl | Medium (baseline drops them) | Accept | S |
| AUD-02 | Draft at the delivery aspect; file-level aspect | codex | impl | Medium | Accept | S |
| AUD-03 | `--check-subtitles` SRT timing gate | codex | impl | Low | Accept | S |
| AUD-04 | Run-scoped manifests (stale review carried forward) | codex | impl | Medium | Accept with modifications | S |
| AUD-05 | Arc and reveal chosen by the viewer's question | codex | arch | Low | Accept (synthesize, AUD-43) | W |
| AUD-06 | Defect-and-consequence review replaces 0–1 scores | codex | arch | Low | Accept | W |
| AUD-07 | No-vision/no-playback fallback | codex | gap | Medium (BASE-06) | Accept | M |
| AUD-08 | Stage H wording makes `--midpoints` sound optional | codex | impl | Low | Prefer baseline | S |
| AUD-09 | Harness-neutral research-synthesis §5 | codex | impl | Informational | Accept | M |
| AUD-10 | Narration wording ("subtitle track carries speech") | codex | impl | Informational | Accept | M |
| AUD-11 | Runtime provenance points to repository research | codex | impl | Informational | Accept with modifications | M |
| AUD-12 | `MathTypst` guidance + outer-`$` warning | antigravity | impl | Low | Accept with modifications | S |
| AUD-13 | `self.say` bracket checks | antigravity | impl | Low | Accept with modifications | S |
| AUD-14 | `DecimalNumber.animate.set_value` warning | antigravity | impl | Medium (silent visual defect) | Accept | S |
| AUD-15 | Offline CE/GL method warnings | antigravity | impl | Informational | Accept | S |
| AUD-16 | Wider failure classification | antigravity | impl | Low | Accept with modifications | M |
| AUD-17 | `--timeout` default 600 s; timeout labelled "scene" | antigravity | impl | **Medium (regression)** | Accept with modifications | S |
| AUD-18 | `M:SS` times; timestamp-first revision | antigravity | impl | Low | Accept | S |
| AUD-19 | Doc-export drift test checks 15/59 names | antigravity | evidence | **Medium (false assurance)** | Accept with modifications | S |
| AUD-20 | Dim-and-reveal, annotation lifecycle, informative ending | antigravity | impl | Informational | Accept | W |
| AUD-21 | Numeric opacity/density/negative-space rules | antigravity | arch | Low | Reject numbers, keep vocabulary | W |
| AUD-22 | Narration craft, `Sound.of`/`.duck`, cache refresh | antigravity | impl | Informational | Accept | S |
| AUD-23 | Arcs, decomposition, paper/architecture, divergence | antigravity | arch | Low | Accept with modifications | W |
| AUD-24 | VFR → FFmpeg `fps=` note | antigravity | evidence | Informational | Defer | W |
| AUD-25 | Introspect before patching; anti-loop guard | antigravity | impl | Informational | Accept first part; prefer baseline for second | M |
| AUD-26 | Write outside the user's code repository | antigravity | impl | Informational | Accept | W |
| AUD-27 | Pitfalls: `Text` spaces, foreground ≠ fixed, white text | antigravity | impl | Low | Accept | S |
| AUD-28 | Provenance and notices | antigravity | impl | Informational | Accept with modifications | M |
| AUD-29 | "Live fresh-session E2E" without artifacts | antigravity | evidence | Low | Not evidence for any verdict | S |
| AUD-30 | Cumulative SKILL.md/reference growth | antigravity | arch | Low | Simplify (AUD-44) | S |
| AUD-31 | Motion must keep claimed invariants | independent | gap | Medium | Accept (new) | S |
| AUD-32 | Frontmatter outside the Agent Skills spec | independent | gap | Medium | Accept (new) | S |
| AUD-33 | Description's first 60 characters | independent | gap | Low | Accept (new) | S |
| AUD-34 | Two-component points crash at run time | independent | gap | Low | Accept (new) | S |
| AUD-35 | No algorithm/data/system-diagram guidance | independent + AG | gap | Medium | Synthesize | M |
| AUD-36 | Python `random` not checked for seeding | independent | impl | Low | Accept (new) | S |
| AUD-37 | `[ok ]` stage status with problems; exit 0 | independent | impl | Medium | Synthesize with AUD-01 | S |
| AUD-38 | Honour a user-specified method or proof | independent | gap | Low | Accept (new) | W |
| AUD-39 | `m.Fal` documented at package root | independent | impl | Low | Accept (fix with AUD-19) | S |
| AUD-40 | "Did you mean" for missing exports | independent | gap | Low | Accept (new, proposed) | M |
| AUD-41 | No behavioural evaluation of instructions | all | evidence | Medium | Defer (suite specified) | S |
| AUD-42 | Long-form, multi-scene production | all | gap | Low | Defer | W |
| AUD-43 | Two conflicting narrative structures after merge | codex × AG | arch | Low | Synthesize | M |
| AUD-44 | SKILL.md "facts that bite" accumulation | all | arch | Low | Simplify | S |
| AUD-45 | Neither branch improves detection on the pre-registered fixtures | all | evidence | Informational | — | S |

## Details

### AUD-01 — Render-stage layout findings recorded
- Related: test-codex-01. Commit `1f9d5a9`; `scripts/render_pipeline.py` (`stage_render`),
  `tests/test_render_pipeline.py`, `references/rendering-and-export.md`.
- Description: `manimgx render` prints its own storyboard layout problems for the format it
  encodes; the baseline records only the header. Source: Codex's own reproduction; composer's
  frame-review idea (adithya-s-k), generative-manim's aspect handling.
- Evidence (S): C1 — baseline manifest has no `final.layout_problems`; codex records
  "`Text 'Reference': 1.58 past the right edge`".
- Reproduce: `render_pipeline.py variants.py WideLabel --skip-draft --final --final-res 216x384
  --final-fps 20 --preset ultrafast` on both checkouts (`variants.py` from `test-codex` evidence).
- Impact: portrait/square deliveries can ship clipped text with a clean report.
- Regression risk: low (same stdout parser as inspect).
- Correction: none required; pair with AUD-37 so these findings change the status.

### AUD-02 — Draft at the delivery aspect
- Related: test-codex-01. Commits `1f9d5a9`, `6710099`; SKILL.md stage I, rendering reference.
- Evidence (S): with `m.config.pixel_width, pixel_height = 216, 384` in the file, inspect exits
  1 with the same clipping (C1b). Root-cause fix; AUD-01 is the safety net.
- Verdict: Accept.

### AUD-03 — `--check-subtitles`
- Related: test-codex-02. Commit `dd61f0d`; `check_subtitles()`, tests, two references.
- Evidence (S): C2 — clean cues exit 0; overlapping/overlong exit 1 with exact messages.
- Impact: captioned films only. Regression risk: none (opt-in). Verdict: Accept.

### AUD-04 — Run-scoped manifests
- Related: test-codex-03. Commit `5d92871`; `finish()`, `free_path()`, tests, README,
  `animation-pipeline.md`, `rendering-and-export.md`.
- Baseline defect (S): C3 — a second run with a changed source inherits the first run's
  `validation_notes` and limitations.
- Codex fix: numbered `manifest-N.json`, exclusive create, symlink-aware numbering.
- Side effect (M): `title`, `planning`, `scenes` (project-level, authored once) are no longer
  carried forward.
- Correction: carry forward only `title`, `planning`, `scenes`; never `validation_notes` or
  `known_limitations`; keep numbering and exclusive create.
- Verdict: Accept with modifications. Condition to revisit: if downstream tooling needs a fixed
  latest path, add `latest.json` pointing to the newest run.

### AUD-05 — Viewer-question arc and evidence-timed reveal
- Related: test-codex-04; independent IND-11 (pre-branch). Commit `6710099`; SKILL.md C/D,
  `visual-storytelling.md`, `concept-analysis.md`.
- Evidence (W): agreement of two independent analyses; no behavioural data (AUD-41).
- Verdict: Accept; merge with AUD-23 per AUD-43.

### AUD-06 — Review by defect and consequence
- Related: test-codex-04; BASE-11. Commit `6710099`; `quality-assurance.md`,
  `production-manifest.json`.
- Evidence (W): the 0–1 scores had no calibration and were judged by their author.
- Risk: weaker agents may lose a simple checklist; the four axes stay as a checklist.
- Verdict: Accept.

### AUD-07 — No-vision fallback
- Related: test-codex-04 (QA line); BASE-06/IND-17. Verdict: Accept; also add one line to
  SKILL.md rule 4 ("if you cannot view images, say so and mark visual checks unverified").

### AUD-08 — Stage H wording
- Commit `6710099`. `--midpoints` is the only automated check for in-move collisions (f13).
  Keep the baseline sentence; take "check 3D visually". Verdict: Prefer baseline.

### AUD-09, AUD-10, AUD-11 — Small documentation changes (codex)
- AUD-09 Accept. AUD-10 Accept. AUD-11 Accept with modification: keep runtime provenance short;
  details live in `research/`.

### AUD-12 — `MathTypst` guidance
- Related: AG-001; IND-04. Commits `4af4c79`, `0114955`.
- Evidence (S): e03 (`$x^2$` → 3 parts vs 2; `PF` TypstError; `.select` works); e03/e04:
  `TransformMatchingTex` raises on `MathTypst`; `TransformMatchingShapes` works but matches by
  shape (changed terms cross-fade; mid-morph overlap not flagged by inspect).
- Correction: document the `TransformMatchingTex` limit and recommend `MathTypst` for
  colouring/selecting, `MathTex` for derivations; move the four SKILL.md lines to references,
  leaving one line in SKILL.md.
- Verdict: Accept with modifications.

### AUD-13 — `self.say` bracket checks
- Related: AG-002. Source: `scene.py` `Scene.say` docstring and code (`anim.run_time =
  max(anim.run_time, end - start)`; "Without brackets, the animations play during the whole
  speech").
- Correction: describe as documented semantics; move the SKILL.md bullet to
  `narration-and-audio.md`. Keep validator error (count mismatch) and warning (stretch).
- Verdict: Accept with modifications.

### AUD-14 — `DecimalNumber.animate.set_value`
- Related: AG-003. Evidence (S): storyboard of A-3 (looked at): morphing glyphs at 0.5/1.0 s vs
  counting with `ChangeDecimalToValue`; `ty` and inspect silent.
- Verdict: Accept (validator warning, pitfall, one SKILL.md line).

### AUD-15 — Offline CE/GL method warnings
- Related: AG-004. Evidence (S): with ty on, the baseline already errors on all four GL/size
  idioms (cross-fixtures.txt); the warnings matter only with `--no-types`. Verdict: Accept.

### AUD-16 — Failure classification
- Related: AG-005. Correction: `MemoryError` → its own kind `resource` (report, suggest lighter
  settings), not `environment`. Verdict: Accept with modifications.

### AUD-17 — Stage timeout
- Related: AG-006. Commit `4af4c79`; `run()`, `STAGE_TIMEOUT`, `_run_pipeline`.
- Evidence (S): A-6 — `--timeout 2` on a scene that sleeps 4 s: `[FAIL] inspect — inspect timed
  out`, `error_kind: "scene"`.
- Impact: with the 600 s default, a correct but slow CPU render is reported as a scene defect
  and the skill's repair loop would edit a correct scene. Codex measured the test suite at
  527 s on CPU Vulkan versus 81–92 s on this GPU.
- Correction: no default timeout on render stages (opt-in `--timeout`); `error_kind: "timeout"`;
  pass the value as a parameter, not a module global.
- Verdict: Accept with modifications.

### AUD-18 — `M:SS` and timestamp-first revision
- Related: AG-007; IND-07. Evidence (S): A-7 — `--times 0:01` on f08: baseline
  `[FAIL] inspect:moments — error: '0:01' is not a time`, exit 1; Antigravity `[ok ]`, exit 0.
  Parser tests cover malformed input. Verdict: Accept.

### AUD-19 — Drift test coverage
- Related: AG-008; IND-15; BASE-08. Commit `4af4c79`; `tests/test_skill_structure.py`.
- Evidence (S): A-8 — regex `` `m\.(\w+)` `` with the backtick immediately after the name
  matches 15 of 59 documented names; `m.Fal` (wrong) passes; the branch's docs still contain it.
- Correction: match `\bm\.([A-Za-z_]\w*)` in SKILL.md, references and templates, with an
  explicit placeholder set; fix AUD-39 in the same change.
- Verdict: Accept with modifications.

### AUD-20 to AUD-28 — Antigravity documentation and small script items
- AUD-20 Accept. AUD-21 Reject numeric mandates (sources contradict each other: Hermes "fill
  the frame" vs ManimCat "no decorative grids"; nothing checks them); keep layout names.
  AUD-22 Accept (`Sound.of`, `.duck` read in `audio/sound.py`). AUD-23 Accept with
  modifications (AUD-43). AUD-24 Defer (untested). AUD-25 Accept introspection; anti-loop is
  already the baseline's three-round limit. AUD-26 Accept. AUD-27 Accept (A-5, f07). AUD-28
  Accept with modifications (short runtime pointer).

### AUD-29 — Tier-3 "live E2E" claims
- The handoff reports two agent sessions with storyboards "read by both evaluator and author"
  but stores no scenes, images, logs or hashes; scenario B seeded exactly the three new checks.
  Treated as an unverified demonstration, not as behavioural evidence. Not a defect in the
  skill.

### AUD-30 / AUD-44 — Accumulation in the always-loaded body
- SKILL.md 195 → 204 lines (AG); the "facts that bite" list now 15 bullets. Correction: keep
  in SKILL.md only facts that cause silent wrong output in common scenes (2D points crash
  loudly → reference; `DecimalNumber` and white-on-light → SKILL.md; `say` and `MathTypst` →
  references). Target: SKILL.md ≤ 200 lines after integration.

### AUD-31 — Motion must keep the invariants it claims (new)
- Source: ManimCat `shared/specification.md` (principle) + this audit's experiments.
- Evidence (S): e02 — rod length 1.414 mid-`Transform`, 2.000 with `Rotate`; updaters on the
  transformed mobject are suspended; e01 — an `assert` in an `always_redraw` factory is checked
  at every frame by a default `manimgx inspect` (122 calls for a 2 s play at 60 fps).
- Fixture f05 passes every check on all three versions.
- Proposal: geometry-and-graphs/mathematical-reasoning: drive invariant-bearing motion from one
  tracker or a rigid motion (`Rotate`, `shift`), not `Transform` between two states; assert the
  invariant in an observer (`always_redraw` factory or a watcher), never on the mobject being
  transformed. Every inspect then checks it per frame at no extra cost.
- Regression risk: none (guidance + example). Verdict: Accept.

### AUD-32 — Frontmatter and the Agent Skills spec (new)
- Evidence (S): spec `ALLOWED_FIELDS` (`skills-ref/src/skills_ref/validator.py`) excludes
  `when_to_use`, `argument-hint`; Codex's handoff independently reports the Codex
  `quick_validate.py` rejecting the same keys. Description 668 + when_to_use 264 = 932 ≤ 1,024.
- Proposal: fold `when_to_use` into `description`; drop `argument-hint` or keep it as a
  documented Claude-Code-only deviation (decide at integration; dropping loses only the
  slash-command hint).
- Verdict: Accept.

### AUD-33 — Front-load the description (new)
- Evidence (S): Hermes `SKILL_PROMPT_DESC_LIMIT = 60`. First 60 characters today do not name
  ManimGX or video. Proposal: start with "ManimGX math and science animation videos: …".

### AUD-34 — Two-component points (new)
- Evidence (S): e03, f01 (validator passes, inspect fails with a NumPy broadcast error). Proposal:
  pitfall line; optional AST warning on 2-tuples passed to `Dot`, `Line`, `Arrow`, `move_to`.

### AUD-35 — Non-mathematical technical content (synthesize)
- Evidence (M): `grep -ri algorithm` → nothing in the baseline; AG adds architecture/paper
  guidance only. Proposal: a short reference section for algorithms and data structures (state
  as computed geometry, one operation per beat, invariant readouts such as "lo ≤ target ≤ hi"),
  plus AG's architecture guidance. Behavioural prompt B7 tests it.

### AUD-36 — Seeding Python's `random` (new)
- Evidence (S): f10 — no warning on any version. Proposal: treat `random.<fn>` like `np.random`.

### AUD-37 — Stage status semantics (synthesize)
- Evidence (S): f13 — `[ok ] inspect:midpoints — 1 problem`, exit 0, on all three versions;
  AUD-01's render findings inherit this. Proposal: three states — `ok` (clean), `warn`
  (completed with layout problems), `FAIL` — and a closing line "N layout problems — review
  before delivery"; keep exit 0 for `warn` (layout problems can be intended notes) but put
  `problems_total` in the manifest. Tests must assert the `warn` label, not only exit codes.

### AUD-38 — Route fidelity (new)
- Source: ManimCat problem framing. Proposal: Stage A — a method, proof or route the user names
  is a hard requirement; if it is wrong or weaker, say so and ask. Evidence W (instructional).

### AUD-39 — `m.Fal` (new)
- Evidence (S): e03. Fix `manimgx-api.md:91`, `narration-and-audio.md:20` → `m.voices.Fal`.

### AUD-40 — "Did you mean" (new, proposed)
- Source: ManimCat `[[API_REQUEST]]`. Proposal: on a missing `m.X`, the validator prints up to
  three nearest exports (`difflib.get_close_matches` over the export list it already loads)
  and their signatures. Not implemented in this audit.

### AUD-41 — Behavioural evaluation
- Neither branch produced reproducible agent-behaviour evidence (Codex: both trials failed to
  start; Antigravity: AUD-29). This audit did not run one either (see 05). Instruction changes
  (AUD-05/06/20–23/38) are therefore recommended on reasoning, not measured benefit.
- Defer: run `evidence/evaluation-suite.md` B1–B9, ≥ 3 runs per version, blind review.

### AUD-42 — Long-form production
- Defer: per-act scenes plus an optional join, or sections; needs an experiment on films of
  several minutes.

### AUD-43 — One narrative structure (synthesize)
- Conflict: Codex removes the fixed reveal position and chooses the arc by the viewer's question;
  Antigravity adds four named arcs above an unchanged skeleton that keeps "60–70 %".
- Resolution: a question → arc table (why → prediction vs observation or discovery; how →
  operation then verification; what → contrasting examples; worked result → state early, then
  justify), the four named arcs as vocabulary, the discovery skeleton as one option, and no
  fixed reveal percentage.

### AUD-45 — Pre-registered fixtures
- Evidence (S): `results/*.json` — identical outcomes on f01–f13 for all three versions; no
  false positives on f08 or the seven examples. Each branch improves detection only on defect
  classes it chose itself (Codex: C1–C3; Antigravity: its `trap_scene.py`, 3 warnings vs 0).
  Defects that need judgment (f05 invariants, f07 contrast, f12 stale label) are caught by no
  version's tools.
