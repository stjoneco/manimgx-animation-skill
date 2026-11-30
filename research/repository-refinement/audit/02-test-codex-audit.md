# 02 — Audit of `test-codex`

Pinned revision: `644b6640f3709b35c42a50248c13902e18fdfe36` (tip of `origin/test-codex` when
fetched on 2026-11-30; unchanged at the end of the audit). Compared against the shared baseline
`78460de`. Audit finding IDs (`AUD-…`) are defined in [06-audit-findings.md](06-audit-findings.md).

## Branch integrity

- History: `b250e5a`, `5fe1b08` (an earlier experiment, already reviewed and merged into the
  baseline by `78460de`), then `245ef47`, a merge whose tree is **byte-identical** to `78460de`
  (`git diff 78460de 245ef47` is empty), then four implementation commits and one research
  commit (`1f9d5a9`, `dd61f0d`, `5d92871`, `6710099`, `644b664`). The bridge is sound: the
  pre-baseline commits contribute nothing to the audited diff.
- Handoff complete: all eight required files plus `manifest.json` (status `complete`) and five
  evidence files. Every commit SHA cited in the handoff resolves.
- Commit times (2026-11-30 16:55–17:14 −05:00) overlap the Antigravity branch's (17:02–17:13).
  This is consistent with parallel, independent work; it does not prove it.
- External revisions match this audit's, except Hermes (`1c99563…`); the
  `skills/creative/manim-video` tree there is identical to the one audited here, so the
  difference has no effect.

## Scope of the change

29 files, +761/−79; inside `skills/` +275/−73. Runtime skill: `render_pipeline.py` (+103/−46),
`test_render_pipeline.py` (+110/−1), SKILL.md (+7/−8: 195 → 194 lines, 14,420 → 14,323 bytes),
seven references (+53/−16), two templates. The always-loaded body shrank slightly. The rest is
research and documentation.

## Claims and verification

| Claim (implementation ID) | What I did | Result |
|---|---|---|
| test-codex-01: the baseline pipeline drops the draft/final render's own layout findings; a portrait render can clip a label that widescreen inspect passes | Ran `variants.py WideLabel` through both pipelines at 216×384 (evidence: `05`, C1) | **Reproduced.** Baseline manifest: `final.layout_problems` absent. Codex: `[1] t=1s … 'Reference': 1.58 past the right edge` printed and recorded |
| …and setting `m.config.pixel_width/height` in the file makes `inspect` see it | Same label with file-level portrait config | **Reproduced** (inspect exit 1, same problem) |
| test-codex-02: the baseline accepts an overlapping/overlong SRT; `--check-subtitles` fails it | `CleanCues` and `BrokenCues` with `--check-subtitles` | **Reproduced**: clean exit 0 (2 cues); broken exit 1 ("starts 300 ms before cue 1 ends; ends 450 ms after the video") |
| test-codex-03: the baseline carries an earlier run's title, review notes and limitations into a new run's manifest | Ran the baseline twice into one project, adding notes between runs and changing the source | **Reproduced**: the new-source manifest contains `OLD RUN` notes and limitation |
| test-codex-04: fixed 60–70 % reveal and numeric approval scores are uncalibrated | Read the diff; compared with my pre-branch BASE-11 and IND-11 | Agrees with my independent findings. No behavioural evidence either way (none claimed) |
| 82 tests pass on the revision | Ran the suite (`05`) | See `05` (count and time) |
| Agent trials | Both Codex CLI launches failed before an agent turn (read-only state) | Reported honestly; no behavioural claim is made. Correct |

## Finding-level review

**AUD-01 — Render-stage layout evidence (`1f9d5a9`). Accept.** It solves a real, verified
problem: the engine reports what it found in the format actually encoded, and the baseline
threw that away. The refactor into `stage_render` removes duplicated draft/final code. It does
not change pass/fail semantics: problems are printed and recorded, and the stage still shows
`[ok ]` (same weakness as the baseline's `--midpoints`, BASE-10). Combine with AUD-37.
Risk: parsing depends on the 0.1.1 stdout grammar, which the existing `parse_inspect` already
depends on; no new coupling.

**AUD-02 — "Draft at the delivery aspect" and the aspect note (`6710099`, `1f9d5a9`). Accept.**
Verified. This is the root-cause fix (inspect where you deliver); AUD-01 is the safety net.

**AUD-03 — `--check-subtitles` (`dd61f0d`). Accept.** Opt-in, ~50 lines, parser tolerant of
BOM and blank lines, tests for clean/overlapping/out-of-bounds/stale/malformed cases. It checks
timing only and says so. Value is limited to captioned films; it does not slow other paths.
Note: the SRT path and hash are now recorded for every render, which is useful on its own.

**AUD-04 — Run-scoped manifests (`5d92871`). Accept with modifications.** The defect is real
and goes against the skill's core rule ("evidence, not assurance"): review notes of one render
were attached to another. The fix (numbered `manifest-N.json`, exclusive create, symlink-aware
`free_path`) is correct and race-safe. Two costs: (a) it also stops carrying *project*-level
fields (`title`, `planning`, `scenes`) that describe the film rather than a run, so an agent
must re-add them on every rerun (Low); (b) "latest manifest" is no longer a fixed path.
Required modification: carry forward `title`, `planning` and `scenes` only; never carry
`validation_notes` or `known_limitations`; print the path (already done).

**AUD-05 — Arc chosen by the viewer's question; reveal placed when the viewer has the
evidence (`6710099`). Accept.** Independently reached the same conclusion (IND-11, pre-branch).
The baseline's "revelation at 60–70 %" is a film-structure heuristic from Math-To-Manim that
does not fit Quick mode, "how" questions or worked examples. Codex keeps the discovery arc as
one option. Suggested tightening: the four-line question → arc table in 07.

**AUD-06 — Review by defect and consequence instead of 0–1 scores (`6710099`). Accept.**
Matches BASE-11. The numbers were produced and judged by the same agent with no calibration;
naming the defect, its effect on the viewer and its evidence is more checkable. The template
change (`"findings": []`) is additive for consumers.

**AUD-07 — Harness without image or playback tools (`6710099`, QA reference). Accept.**
One sentence covers BASE-06/IND-17: mark appearance/motion unverified and hand the reviewer the
numbered storyboard and timestamps. Simple and harness-neutral.

**AUD-08 — Stage H wording softened (`6710099`). Prefer baseline (Low).** "then the middle of
every play (`--midpoints`)" became "use `--midpoints` for broad coverage". Since `--midpoints`
is the only automated check for mid-move collisions (fixture f13), making it sound optional is
a step backwards for Standard/Cinematic. Keep the baseline sentence; take "check 3D visually".

**AUD-09 — Harness-neutral wording in research-synthesis §5. Accept** (trivial, portability).

**AUD-10 — Narration wording ("let the subtitle track carry the speech"). Accept** (same intent
as the baseline line, clearer).

**AUD-11 — Provenance pointer to the repository's research folder. Accept with modification:**
the installed skill does not contain that folder; say "in the source repository" (as written)
and keep the per-source detail out of the runtime reference.

## Defects, gaps and missed opportunities

- **No fix for BASE-01/02/04/09/10** (pre-existing; not regressions). In particular the new
  render-layout findings inherit the `[ok ]`-with-problems status (BASE-10).
- **No engine-level work on typesetting, narration or numbers**: the `MathTypst`,
  `DecimalNumber` and `self.say` traps that Antigravity found (and this audit verified) are
  absent. Codex reviewed ManimCat but did not test its ManimGX API claims.
- **Missed the invariant problem** (IND-02) and the frontmatter/spec issue (BASE-02).
- **Research depth**: concise and accurate where checked (licences, the CC BY-NC-SA GL subtree,
  AGPL, the regex weakness of the generative-manim benchmark). Some coverage statements are
  unverifiable without the agent's session (e.g. "read assertions in the test file from the
  parent preceding its removal"); none was contradicted.

## Overall

A small, disciplined change set: three verified pipeline defects fixed with tests, and two
instruction simplifications that agree with independent analysis. Context cost is neutral.
The main omissions are engine traps and portability issues it did not look for.
