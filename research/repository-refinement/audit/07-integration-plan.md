# 07 — Integration plan

Status: **plan only on `main`.** It was carried out on the branch `integrate/repository-refinement`;
what was done, the differences and the gate results are in [09](09-integration-record.md).
Nothing below has been applied to `main`. Integration needs separate
authorization. The order was dry-run with `git cherry-pick` in a scratch worktree on `937da07`
(results in §1); the integrated result has not been built or tested.

Work on a branch from `main` (e.g. `integrate/repository-refinement`), one commit per step, so
each step can be reverted alone. Run the gate in §4 after every script step.

## 1. Order and mechanics (dry-run results)

| Order tried | Result |
|---|---|
| Codex `1f9d5a9` → `dd61f0d` → `5d92871` → `6710099`, then Antigravity `4af4c79`, `0114955` | Codex: **4/4 clean**. Antigravity: conflicts in `render_pipeline.py`, `test_render_pipeline.py` (`4af4c79`) and `SKILL.md`, `animation-pipeline.md`, `narration-and-audio.md`, `visual-storytelling.md` (`0114955`) |
| Antigravity first, then Codex | Antigravity clean; **all four** Codex commits conflict |

Therefore: cherry-pick Codex, take Antigravity's validator files whole (Codex does not touch
them), and re-implement Antigravity's pipeline and documentation items by hand.

## 2. Steps

### Step 1 — Render-stage layout evidence (AUD-01). `git cherry-pick -x 1f9d5a9`
Clean. No modification.

### Step 2 — SRT timing gate (AUD-03). `git cherry-pick -x dd61f0d`
Clean. No modification.

### Step 3 — Run-scoped manifests (AUD-04). `git cherry-pick -x 5d92871`, then a follow-up commit
- In `finish()`: when an earlier manifest exists at the requested path (before numbering), copy
  `title` (unless `--title`), `planning` and `scenes` from it; never copy `validation_notes` or
  `known_limitations`.
- Test: `test_manifest_carries_project_fields_not_review` — first run gets `planning` and a
  `validation_notes` entry; second run (changed source) has the same `planning`, no
  `validation_notes`, and its own path.
- Keep Codex's `test_manifests_keep_review_with_its_run` unchanged.

### Step 4 — Narrative and review simplification (AUD-05/06/07). `git cherry-pick -x 6710099`, then a follow-up
- Restore the baseline Stage H sentence in SKILL.md ("then the middle of every play
  (`render_pipeline.py --midpoints`) and `-t` moments for camera moves and crowded beats")
  and keep Codex's "Check 3D visually" and stage I "draft at the delivery aspect" (AUD-08, AUD-02).
- Keep Codex's QA "Review by defect and consequence" and the no-vision sentence.

### Step 5 — Antigravity validator checks (AUD-12 validator part, AUD-13, AUD-14, AUD-15)
```bash
git checkout 4af4c79 -- skills/manimgx/scripts/validate_scene.py skills/manimgx/tests/test_validate_scene.py
```
(Codex does not modify these files; the checkout is the exact Antigravity version.)
Optional modification: scope `decimal_vars` per `FunctionDef` (the branch's own open question).

### Step 6 — Pipeline items from Antigravity, re-implemented on the Codex pipeline
In `render_pipeline.py` (now containing Codex's `stage_render`):
1. **`M:SS` times (AUD-18):** port `parse_seconds()` and `parse_inspect_times()`; use them for
   `--times` and `--contact-times`. Port the parser tests from `4af4c79`'s
   `test_render_pipeline.py` (`test_parse_timestamps_and_timeout`, invalid-arg cases).
2. **Failure kinds (AUD-16):** `classify_failure(stderr, stdout, returncode)`; negative return
   code, disk-full and signal markers → `environment`; `MemoryError`/out-of-memory → new kind
   `resource` ("report; reduce resolution, samples or surface density"); keep `scene` otherwise.
3. **Timeout (AUD-17), redesigned:** `--timeout SECONDS` with **no default** (None); pass it to
   `run(cmd, cwd, timeout=…)` explicitly — no module global; on expiry return
   `error_kind: "timeout"` with the summary "stage exceeded --timeout N s: raise it for long
   renders, or look for runaway updaters". Test: stub `subprocess.run` raising
   `TimeoutExpired` → stage `FAIL`, `error_kind == "timeout"`.
4. Update `rendering-and-export.md` (times, timeout, failure kinds) and SKILL.md stage I
   (`error_kind: "environment"`/`"resource"`/`"timeout"` → report, don't edit the scene).

### Step 7 — Stage status that means what it says (AUD-37, new)
- Stage marks: `ok` (completed, no problems) · `warn` (completed with layout problems) ·
  `FAIL`. Apply to `inspect`, every `inspect:*` sub-stage and the render stages from Step 1.
- Manifest: `problems_total` at top level; final printed line
  `N layout problems in M stages — look at them before delivery` when N > 0.
- Exit code unchanged for `warn` (layout notes can be intended); `FAIL` still exits 1.
- Tests: update `test_pipeline_midpoints_catches_midway_collision` to assert the `warn` mark
  and `problems_total == 1`; same for a render-stage problem (reuse Codex's
  `test_render_layout_evidence_stays_separate_from_inspection`).
- SKILL.md stage H: "`warn` means look; it is not a pass".

### Step 8 — Small validator fixes (AUD-36, AUD-34, AUD-40, new)
- `random.<fn>` without `random.seed(...)` → same warning as unseeded `np.random`.
- Warning for a literal 2-tuple passed as the first argument of `Dot`, `Line`, `Arrow`,
  `Vector`, `DashedLine` or to `move_to` (message: "points are 3D: (x, y, 0)").
- Missing `m.X` error appends `did you mean: A, B, C` (`difflib.get_close_matches(name,
  exports, n=3, cutoff=0.6)`) — the export list is already loaded by `engine_facts`.
- Tests: one per check, plus f08 and the seven examples stay at 0 warnings.

### Step 9 — Documentation drift test with full coverage (AUD-19, AUD-39)
- Replace Antigravity's regex with `\bm\.([A-Za-z_][A-Za-z0-9_]*)` over SKILL.md,
  `references/*.md` and `templates/*`; placeholders `{"X", "y", "Name"}`; attribute chains
  such as `m.voices.Fal` resolve via `getattr` on the first segment only (the test checks root
  names).
- Fix `m.Fal` → `m.voices.Fal` in `manimgx-api.md` and `narration-and-audio.md` in the same
  commit (the new test fails without it — that is the point).

### Step 10 — Documentation synthesis from Antigravity `0114955` (manual)
Take, with the listed edits:
- `manimgx-api.md` pitfalls 28–33. Edit 28: add "`TransformMatchingTex` does not accept
  `MathTypst`; derive with `MathTex`, or use `TransformMatchingShapes` (matches by shape)".
  Edit 30: describe as documented `say` behaviour.
- `mathematical-typesetting.md`: `MathTypst` `.select`, dim-and-reveal, `ChangeDecimalToValue`,
  light-background ink.
- `narration-and-audio.md`: dual channel; `[]` trigger vs spans; "see then hear" as a default
  ("usually"); `Sound.of`, `.duck`; per-line cache refresh; local TTS wrapper. Keep Codex's
  `--check-subtitles` paragraph.
- `art-direction.md`: the light-theme ink sentence; layout names (`FULL_CENTER`, `LEFT_RIGHT`,
  `TOP_BOTTOM` for 9:16, `GRID`, `PROGRESSIVE`, `ANNOTATED_DIAGRAM`) **without** the opacity
  numbers, element cap or negative-space percentage (AUD-21).
- `scene-choreography.md`: foreground ≠ fixed note; annotation lifecycle; informative ending.
- `compatibility.md`: ManimGL rows.
- `quality-assurance.md`: timestamp-first; introspect before patching (drop the anti-loop
  bullet: the retry policy already caps rounds).
- `animation-pipeline.md`: outside-the-repository rule; shared helpers first; Codex's
  per-run evidence line.
- `troubleshooting.md`: the three symptom rows.
- Omit the FFmpeg `fps=` sentence or mark it "(untested)" (AUD-24).
- SKILL.md §4: keep **one** line for `DecimalNumber` + white-on-light text; move the `say` and
  `MathTypst` bullets to the references above (AUD-44). Revision row: "for a time the user
  names, inspect that moment first (`--times M:SS`)".

### Step 11 — Narrative structure, one version (AUD-43, AUD-23, AUD-35, AUD-38)
In `visual-storytelling.md` replace both branches' arc text with:

| The viewer's question | Shape |
|---|---|
| Why is this true? | prediction vs observation, or the discovery arc (hook → … → reveal when the evidence is on screen) |
| How do I do it? | the operation, then a check of its result; no hook needed |
| What is it? | two contrasting examples that fix the boundary, then the definition |
| I need the result early | state it first, then justify or test it |

Named shapes as vocabulary: mystery → resolution, wrong → less wrong → right, two
perspectives → unity, build-up → payoff. Add Antigravity's "should I animate this?",
composite decomposition, paper/architecture guidance, opt-in divergence, plus a new
**algorithms and data structures** paragraph: the state is computed geometry; one operation
per beat; show the invariant the algorithm keeps (e.g. "target ∈ [lo, hi]") as a live readout.
SKILL.md Stage A: "A method, proof or route the user names is a hard requirement; if it is wrong
or weaker, say so and ask before changing it" (AUD-38).

### Step 12 — Invariants during motion (AUD-31, new)
- `geometry-and-graphs.md` (and one line in `mathematical-reasoning.md`): "`Transform`
  interpolates points, so a rigid shape moved between two states changes size mid-move
  (a length-2 rod measures 1.41 halfway). Move rigid things with `Rotate`/`shift` or rebuild
  them from one tracker. Put the invariant's `assert` in an observer (`always_redraw` factory
  or a separate watcher), never on the mobject being transformed (its updaters pause): inspect
  then checks it at every frame."
- SKILL.md stage F: add "and `assert` the invariants of moving objects inside their
  `always_redraw` builders".
- Test (engine-behaviour guard for version drift): a fixture like
  `evidence/experiments/e01_invariant_assert_every_frame.py` must make `manimgx inspect` exit 1
  with the assertion text; mark `render`.

### Step 13 — Frontmatter and discoverability (AUD-32, AUD-33)
- Merge `when_to_use` into `description` (≤ 1,024 chars), starting with
  "ManimGX math and science animation videos (MP4): …".
- `argument-hint`: drop, or keep and document as a Claude-Code-only deviation. Recommended:
  drop (the description already lists the options; strict validators then pass).
- Test: `test_frontmatter_follows_agent_skills_spec` — top-level keys ⊆ {name, description,
  license, compatibility, metadata, allowed-tools}; description ≤ 1,024; "ManimGX" within the
  first 60 characters. Update `test_skill_structure.py`'s existing length test accordingly.

### Step 14 — Provenance, notices, changelog
- `research-synthesis.md` §7: one section covering both branches and this audit (what was kept,
  dropped, why), ≤ 20 lines.
- `source-provenance.md`: one short paragraph with the five repositories, SHAs and licences;
  point to `research/repository-refinement/` in the source repository for the rest.
- `THIRD_PARTY_NOTICES.md`: one combined "Comparative research references" section (both
  branches wrote one; keep a single list with licences).
- `CHANGELOG.md` under Unreleased.

## 3. Rejected or deferred at integration time

Rejected: numeric opacity/element/negative-space rules (AUD-21); the anti-loop bullet (AUD-25);
Codex's softened Stage H sentence (AUD-08); a default stage timeout (AUD-17 as shipped).
Deferred: FFmpeg `fps=` note (AUD-24); long-form production (AUD-42); behavioural evaluation
(AUD-41); a contrast check for light backgrounds; per-function `decimal_vars` scoping.

## 4. Validation gates

After each script step:
1. `uv run -q --no-project --with pytest --with pyyaml python -m pytest skills/manimgx/tests -q`
   — all pass (expected ≈ 95 tests).
2. `python3 research/repository-refinement/audit/evidence/run_fixture_suite.py --skill-dir
   skills/manimgx --label integrated --out /tmp/integrated.json`. Expected changes vs the
   baseline: f10 now warns (Step 8); f01 warns (Step 8); f02 error lists close matches
   (Step 8); f13 `--midpoints` stage `warn` (Step 7). Everything else identical; f08 clean.
3. Every bundled example: validator 0 errors/0 warnings; `manimgx inspect` 0 problems.

Before merging:
4. Render all seven examples at 1080p60 through the pipeline with `--decode`.
5. CI green on ubuntu, macOS and Windows.
6. SKILL.md ≤ 200 lines; references growth ≤ 12 % over `78460de` (measure with `wc`).
7. Run behavioural prompts B1–B9 (`evidence/evaluation-suite.md`) on the baseline and the
   integrated skill, ≥ 3 runs each, blind review. Instruction changes that show no benefit or
   harm are candidates for rollback.

## 5. Migration and rollback

- Manifest consumers: repeated runs now write `manifest-2.json`, … (print the path; Codex
  updated README). A `latest.json` pointer can be added later if needed.
- Stage marks: scripts parsing `[ok ]` should also accept `[warn]`.
- Frontmatter: runtimes that relied on `when_to_use` (Claude Code) read the merged
  description instead; check `/manimgx` still triggers in a fresh Claude Code session.
- Rollback: every step is one commit; script steps have their own tests; documentation steps
  can be reverted without touching scripts. Steps 1–3 and 5 are independent of each other;
  Step 6 depends on Step 1 (same function), Step 7 on Steps 1 and 6, Step 9 on Step 10's file
  list only for the `m.Fal` fix.

## 6. Open research questions

1. Do the instruction changes (Steps 4, 10–12) change agent output? (B1–B9.)
2. Is `MemoryError` better treated as `resource` or `scene` in practice?
3. Is a cheap text/background contrast warning feasible from the scene config without running
   the scene?
4. What is the best long-form structure on ManimGX (sections vs per-act scenes)?
5. Does Claude Code need `argument-hint` for a good slash-command experience?
