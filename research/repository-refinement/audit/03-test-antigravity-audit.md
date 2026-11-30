# 03 — Audit of `test-antigravity`

Pinned revision: `014113997bd09d13fd3e40d1b504a684248a2679` (tip of `origin/test-antigravity`
when fetched on 2026-11-30; unchanged at the end of the audit). Compared against the shared
baseline `78460de`. Audit IDs are defined in [06-audit-findings.md](06-audit-findings.md).

## Branch integrity

- History: three commits directly on `78460de` (`4af4c79` scripts and tests, `0114955` docs,
  `0141139` handoff). Clean linear history from the shared baseline.
- Handoff complete: eight files, `manifest.json`, three evidence fixtures. Commit references
  resolve. Implementation IDs `AG-001`…`AG-028`.
- External revisions match this audit's, except Hermes (`c1cd914…`); the skill tree there is
  identical to the one audited here.

## Scope of the change

33 files, +1,219/−71; inside `skills/` +489/−71. SKILL.md 195 → 204 lines (+767 bytes,
three new bullets in the always-loaded "facts that bite" list); references 90.9 kB → 105.5 kB
(+16 %); scripts +192 lines (`validate_scene.py` +105, `render_pipeline.py` +107/−17); tests
+74 lines.

## Claims and verification

| Claim | What I did | Result |
|---|---|---|
| AG-001: `MathTypst("$x^2$")` leaves math mode and shows literal text | Counted parts: `MathTypst("x^2")` → 2, `MathTypst("$x^2$")` → 3 | **Verified** (the extra part is the caret) |
| AG-001: unquoted multi-letter names raise `TypstError`; `.select("tag")` works with nested parts | e03 | **Verified** |
| AG-001 (implicit): `MathTypst` + `.select` "cleanly solves" the `{{…}}` pitfall | `TransformMatchingTex(MathTypst, MathTypst)` | **Incomplete**: it raises `AssertionError`. For derivations that use `TransformMatchingTex`, `MathTypst` is not a replacement. Not mentioned by the branch |
| AG-002: bracketless `self.say` stretches animations to the whole line; `[]` keeps their own run time | Read `scene.py` `Scene.say` | **Verified from source**, and it is the engine's *documented* behaviour ("Without brackets, the animations play during the whole speech"; "an empty `[]` starts one where it stands"). Not a bug: a pacing trap |
| AG-003: `DecimalNumber.animate.set_value` morphs glyphs instead of counting | Rendered both at t = 0.5, 1.0, 2.0 s and looked at the storyboard | **Verified**: `animate.set_value` shows "0.00" with a "1" outline bleeding in at 1.0 s; `ChangeDecimalToValue` reads 0.70 → 5.00 → 10.00; inspect reports no problem |
| AG-004: `set_width`/`set_height`/`stretch_to_fit` absent | e03 | **Verified** (ty already errors on the first two; the new warnings help only with `--no-types`) |
| AG-015: `Text("Hello World")` has 10 parts; text defaults to white on light backgrounds | e03; fixture f07 | **Verified**; no tool flags f07 on any version |
| AG-010: `Sound.of`, `.duck(dB)` | Read `audio/sound.py` docstrings | **Verified from source** |
| AG-026 (research only): two `.animate` on one mobject compose additively | Ran it | **Verified**: final centre (2, 2, 0) |
| AG-006: `--timeout` (default 600 s) prevents hangs | Ran a scene that sleeps 4 s with `--timeout 2` | Timeout works, but the stage gets **`error_kind: "scene"`** (see AUD-17) |
| AG-008: "every backticked `m.<Name>` in SKILL.md and references resolves" | Measured the test's regex against all `m.X` mentions | The regex matches only `` `m.Name` `` with the backtick right after the name: **15 of 59** documented names are checked; `` `m.Fal(model, …)` `` (wrong: it is `m.voices.Fal`) passes and is still in the branch's docs |
| AG-012: VFR MP4s need `fps=` before FFmpeg filters | Not re-tested (no FFmpeg path in the skill) | **Unverified**; the branch says so itself |
| 75 tests pass | Ran the suite | See `05` |
| Tier 3: "fresh-session Antigravity agent" passed two E2E scenarios | No artifacts (scenes, storyboards, logs, MP4 hashes) are in the branch | **Unverified.** Also confounded: scenario B's injected defects are exactly the three new checks, so it demonstrates the checks, not a general improvement in agent behaviour |

## Finding-level review

**AUD-12 — `MathTypst` guidance and the outer-`$` warning (AG-001). Accept with
modifications.** Correct and useful. Required: state that `TransformMatchingTex` does not accept
`MathTypst` (so derivations stay on `MathTex`), and keep the detail in
`mathematical-typesetting.md`/`manimgx-api.md` rather than adding four lines to SKILL.md.

**AUD-13 — `self.say` bracket checks (AG-002). Accept with modifications.** The static error for
span/animation count duplicates a runtime `ValueError`, but earlier and cheaper. The "stretched
discrete reveal" warning is a heuristic (≥ 4 words, list of discrete animations) that will fire
when a slow fade across the sentence is intended; acceptable as a warning. The SKILL.md bullet
should move to `narration-and-audio.md` (only narrated films need it) and describe the
behaviour as documented engine semantics, not as a defect.

**AUD-14 — `DecimalNumber.animate.set_value` (AG-003). Accept.** Verified, silent in every
existing check, common in readout-heavy films. The validator's per-module variable tracking has
the false negatives/positives the branch documents; fine for a warning.

**AUD-15 — Offline CE/GL method warnings (AG-004). Accept** (cheap; mostly redundant with ty).

**AUD-16 — Wider `classify_failure` (AG-005). Accept with modifications.** Disk-full and
signal-killed processes are environment problems. `MemoryError` is ambiguous (the branch says
so): a scene that allocates a huge array *is* repairable. Classify it as its own kind
(`resource`): report, and suggest lowering resolution/sample counts rather than editing logic.

**AUD-17 — Per-stage `--timeout`, default 600 s (AG-006). Accept with modifications;
regression as shipped (Medium).** Verified: a timed-out stage is labelled `error_kind:
"scene"`, which the skill tells the agent to repair. On CPU-only machines (CI lavapipe,
machines without a GPU) a long Cinematic final can legitimately exceed 600 s — Codex measured
the same test suite at 527 s on CPU versus 81 s on a GPU here. Required: no default timeout
for render stages (or a generous one only for inspect), a distinct `error_kind: "timeout"` whose
advice is "raise `--timeout` or check for runaway updaters", and pass the timeout as a
parameter instead of the module-global `STAGE_TIMEOUT` set inside `main()`.

**AUD-18 — `M:SS` timestamps and timestamp-first revision (AG-007). Accept.** Matches IND-07.
`parse_seconds` validates ranges; tests cover bad input.

**AUD-19 — Documentation drift test (AG-008). Accept with modifications; defect (Medium).**
The idea is right (IND-15) but the test gives false assurance: it checks a quarter of the names
and misses the only real error. Required: match every `m.X` in SKILL.md, references and
templates (`\bm\.([A-Za-z_]\w*)` with an explicit placeholder list), and fix `m.Fal` →
`m.voices.Fal` (BASE-01) in the same change.

**AUD-20 — Equation dim-and-reveal, annotation lifecycle, no blank `FadeOut(all)` ending
(AG-009). Accept** (references only, judgment-oriented).
**AUD-21 — Opacity tiers, "≤ 5–6 elements", "≥ 15 % negative space", six named layout
templates (AG-009). Reject the numbers; keep the vocabulary.** These are Hermes house rules;
other sources contradict them (Hermes itself says "fill the frame"; ManimCat forbids decorative
grids). Numeric mandates would impose an aesthetic and would be checked by nothing. The layout
names are a useful shared vocabulary without numbers.

**AUD-22 — Narration: dual channel, see-then-hear, `Sound.of`/`.duck`, per-line cache refresh,
local TTS wrapper (AG-010). Accept**, with "see then hear" phrased as a default, not a law
(IND-10: no evidence either way).

**AUD-23 — Named narrative arcs, composite-subject decomposition, paper/architecture
heuristics, opt-in creative divergence (AG-011). Accept with modifications.** The arcs are added
*above* an unchanged default skeleton that still prescribes "revelation at ~60–70 %": the
branch gives the agent two structures and no rule for choosing. Synthesize with AUD-05 (choose
by the viewer's question). The architecture-diagram guidance partly closes BASE-05; algorithms
and data structures remain uncovered.

**AUD-24 — VFR → FFmpeg `fps=` note (AG-012). Defer** (untested; outside the skill's own
workflow). If kept, label it untested.

**AUD-25 — Introspect before patching; anti-loop guard (AG-013). Accept the first, prefer the
baseline for the second.** The baseline already stops after three rounds on one defect. Better
than a prose rule for introspection: have the validator print the nearest exports and the
signature when a name is missing (AUD-40).

**AUD-26 — Write outside the user's repository when animating their code (AG-014). Accept**
(two sentences; softened correctly from Yusuke710's global rule).

**AUD-27 — Pitfalls 31–33: `Text` spaces, `add_foreground_mobjects`, white default text
(AG-015). Accept.** Verified. The light-background line in SKILL.md is worth its place (f07 is
caught by nothing automatic).

**AUD-28 — Provenance and notices (AG-016). Accept with a correction:** the runtime
`source-provenance.md` gains a long per-source paragraph; keep a short pointer there and put
the detail in `research/`.

## Defects, gaps and missed opportunities

- **Regression:** timeout misclassification (AUD-17).
- **False assurance:** drift test coverage (AUD-19); Tier 3 "live E2E" presented as validation
  without artifacts and with defects chosen to match the new checks.
- **Cumulative context:** +9 SKILL.md lines and +16 % reference text. Each item is small; the
  sum continues the trend in BASE-12. Three of the new SKILL.md lines (say, MathTypst detail)
  belong in references.
- **Not addressed:** stale manifests (Codex's AUD-04), render-format layout evidence (AUD-01),
  `[ok ]`-with-problems (BASE-10), unseeded `random` (BASE-09), 2D points (BASE-04),
  frontmatter spec (BASE-02), invariants during motion (IND-02).
- **Research depth:** broad and mostly accurate; it read more of ManimCat's ManimGX-specific
  material than Codex and turned it into verified checks. Some research-doc claims about
  external bugs (e.g. that generative-manim's `general_system_prompt` is never formatted) were
  not re-checked here; none affects a verdict.

## Overall

The most productive engine-level research of the three: four silent ManimGX traps found and
verified, three of them turned into validator checks. It also adds the most text, keeps two
conflicting narrative structures, ships one regression (timeout) and one test that claims
more than it checks.
