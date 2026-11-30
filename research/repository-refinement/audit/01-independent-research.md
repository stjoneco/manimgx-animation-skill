# 01 — Independent research

**Part A** was written before either experimental branch was checked out or its handoff read,
and committed to `main` on its own. The only exposure to the branches before that commit was
the commit titles shown by `git log --graph --all` while pinning the baseline. **Part B**
(appended later) records what changed in this research after reading the branches.

Baseline audited: `78460de297a3fc2ca1713cc5dc0fe62752de7d78` (= `main` at audit start; merge base
of both experimental branches). Environment: [05-independent-validation.md](05-independent-validation.md).

---

## Part A — before reading the experimental branches

### A1. External sources and exact revisions

All cloned read-only into a scratch directory; no external code was executed (one attempt to run
the Agent Skills reference validator from its clone was blocked by the harness and not retried;
its rules were read from source instead).

| Source | Revision (HEAD at research time) | License | Coverage |
|---|---|---|---|
| adithya-s-k/manim_skill | `cef045011722d285692e3381d12d4d637da56e18` (2026-01-24), 23 commits | MIT at root; **`skills/manimgl-best-practices/` is CC BY-NC-SA 4.0** (adapted 3b1b/videos code) | 3 skills (composer, CE, GL), all composer references, CE rule index, test harness (`tests/manimce/test_utils.py`), licence files, history |
| marcelo-earth/generative-manim | `f681cc78a6b1cad8443b6af4b3a1adbfed9d3e0e` (2026-09-17), 410 commits | Apache-2.0 | API prompts (`api/prompts/`), render/stream route, validation, benchmark (`training/benchmarks/`: README, task suite, pass@k), GRPO reward + verifier, `docs/manim-prompt-context.md`, `experiments/manim-skills-comparison/`, security-fix history (#91, #92), issues |
| Wing900/ManimCat | `378e4dc31bdac4c8799ecc236db644ff7c3ebc25` (2026-11-11), 499 commits | **AGPL-3.0-or-later** | README; all `src/prompts/templates/en-US/` (problem framing, concept designer, code generation/retry/edit, shared spec, API index, visual style, narration); `src/workflow/code-retry/render-failure-policy.ts`; `src/rendering/manim/narration_runtime.py`; tool registry; history of prompts/rendering; issues. **Built on ManimGX 0.1.1** — the only external source that targets our engine |
| Yusuke710/manim-skill | `a0048d9e265499038f34a9aa58ff16d306b5034c` (2026-10-07), 43 commits | MIT | SKILL.md, tools README, `lint-subtitles.py` (header and stub design), plugin metadata |
| NousResearch/hermes-agent `skills/creative/manim-video` | `c3e2ce5f2993534cb3da95a0abbbd90039723ba7` (2026-12-01 +05:30) | MIT | SKILL.md, every reference (design thinking and production quality in full; others by outline), `scripts/setup.sh`, the skill's history (11 commits), `skills/AGENTS.md` authoring standards, `agent/skill_utils.py` (description clipping), commit `1c9433897c` (standards sweep), `941608cdde` (creative divergence), issues #160822, #145276, #23969 |
| Additional: agentskills/agentskills | `83021e2be457a9b6679148719c1f6074f0ad975e` | — | `docs/specification.mdx`, `skills-ref/src/skills_ref/validator.py` (`ALLOWED_FIELDS`) |
| Re-checked: academa-labs/manimgx | HEAD still `1fb4dd7` (unchanged since the baseline's provenance); PyPI latest still 0.1.1 | MIT (+GPL wheels) | llms.txt reachable (17,036 bytes) |
| Re-checked: HarleyCoops/Math-To-Manim | HEAD still `0457f8c` (unchanged) | MIT | already incorporated (research-synthesis.md §1–6) |

Hermes: findings below are split into **skill** (inside `skills/creative/manim-video`) and
**harness** (Hermes infrastructure). Only the former can be transferable as written.

### A2. Baseline assessment (Phase I)

Measured on `78460de`: 69 tests pass (81 s, Linux, ManimGX 0.1.1). `SKILL.md` 195 lines,
≈3,200 tokens of body (spec recommends < 5,000); 17 references (≈1,400 lines), 6 templates,
3 scripts (validate 589, pipeline 681, doctor 177 lines), 7 examples.

**What the baseline does well (keep):** the five depth modes × A–J stages are a reasoning order,
not paperwork; installed-package-as-truth (ty + offline export check); computed geometry and
proves-vs-illustrates; evidence rules for review; bounded repair from the earliest responsible
stage; encoded-video checks and manifests; no mandatory network or keys; three-OS CI.

**Weaknesses found independently** (verified; IDs reused in 06-audit-findings.md):

| ID | Finding | Evidence | Severity |
|---|---|---|---|
| BASE-01 | `m.Fal` documented as a package-root export (manimgx-api.md:91, narration-and-audio.md:20); on 0.1.1 it is `m.voices.Fal` | `evidence/experiments/e03_api_claims.py`: `root export Fal: False / voices.Fal: True`; fixture f02 | Low (validator catches use) |
| BASE-02 | Frontmatter has `when_to_use` and `argument-hint`, which are not in the Agent Skills spec's `ALLOWED_FIELDS` (`name, description, license, allowed-tools, metadata, compatibility`); the reference validator reports "Unexpected fields". Runtimes that read only `description` never see the trigger phrases in `when_to_use` | `validator.py:15-22`; description 668 + when_to_use 264 = 932 chars (fits the spec's 1,024 if merged) | Medium (portability) |
| BASE-03 | The description's first 60 characters ("Plan, verify, write, inspect and render mathematical, scient") name neither ManimGX nor video; Hermes clips descriptions to 60 characters in its index (`SKILL_PROMPT_DESC_LIMIT = 60`, `clip_skill_description`) | `agent/skill_utils.py:846-890` (Hermes) | Low |
| BASE-04 | Two-component points (`m.Dot((1, 2))`, `m.Line((0,0),(1,1))`) raise `ValueError` at run time on 0.1.1; ty accepts them, so the validator passes them; not documented | e03; fixture f01 (validator exit 0, inspect exit 1) | Low (inspect catches it one step later) |
| BASE-05 | No guidance for algorithms, data structures, system/architecture diagrams or data stories, although the description promises "CS, engineering or data" | `grep -ri algorithm` → no hit in SKILL/references/templates; representation table (visual-storytelling.md) is all mathematics | Medium (scope gap) |
| BASE-06 | Visual review assumes the agent can read images; nothing says what to do in a harness without image input | SKILL.md rule 4, quality-assurance.md | Medium (universality) |
| BASE-07 | No behavioral evaluation: tests cover scripts and structure only, so no change to *instructions* can be shown to help | `skills/manimgx/tests/` | Medium (process) |
| BASE-08 | Names and snippets in references are not checked mechanically; BASE-01 is one result. Same failure class as Hermes #160822 (examples that don't run on the documented version) | 58 `m.X` names in docs → 1 real miss | Low–Medium |
| BASE-09 | The validator warns only on unseeded `np.random`/`default_rng`; Python's `random` module is not checked although the docs say "unseeded randomness" | `validate_scene.py:490-544`; fixture f10 (no warning) | Low |
| BASE-10 | `render_pipeline.py --midpoints` finds a mid-move collision but labels the stage `[ok ] … 1 problem` and exits 0; "ok" means "inspection completed", not "clean". The baseline test asserts exit 0. An agent that reads the status or exit code proceeds | fixture f13 run (evidence/results/baseline.json); `tests/test_inspection_gate.py:36-46` | Medium |
| BASE-11 | Self-scored 0–1 rubric with "ship at ≥ 0.8": uncalibrated numbers that the same agent produces and judges; no evidence they change behaviour | quality-assurance.md "Review rubric" | Informational (hypothesis) |
| BASE-12 | SKILL.md §4 "facts that most often bite" has grown to 12 bullets (≈40 lines); each research pass adds to the always-loaded body | SKILL.md lines 140–175 | Informational |

### A3. Independently verified engine facts (new)

1. **`manimgx inspect` executes scene code at every frame**, not only at sampled play endings.
   An `assert` inside an `always_redraw` factory that fails only for 0.5 < θ < 1.0 (mid-play)
   stops a *default* inspect with the assertion message (e01). A watcher counted 122 calls for a
   2-second play (60 fps). Layout checks are sampled; scene code is not.
2. **`Transform` breaks rigid invariants.** A length-2 rod transformed from horizontal to vertical
   measures 1.414 at the midpoint inside the engine; `Rotate` keeps 2.000 (e02).
3. **Updaters attached to a mobject are suspended while that mobject is being transformed**: an
   invariant check placed on the rod itself never ran during the `Transform`; the same check on
   a separate watcher did (e02 and its variant).
4. `MathTypst` named groups work (`{{ a^2 : a }}` + `.select("a")`, nested parentheses inside a
   group fine) but **`TransformMatchingTex` asserts on `MathTypst`**, and multi-letter
   identifiers must be quoted (`"PF"`; unquoted → `TypstError: unknown variable: PF`) (e03).
5. `set_width`, `set_height`, `stretch_to_fit` do not exist on 0.1.1 (`scale_to_fit_width`,
   `stretch_to_fit_width` do); ty reports the first two (fixture run and e03).

### A4. Findings from the external sources

Format: **ID — title** · source (path) · baseline today · principle · proposal · evidence and
risk · classification. Revisions as in A1.

**IND-01 — Honour a user-specified route.** ManimCat `roles/problem-framing.system.md` (clarify vs
invent: develop the user's route faithfully; alternatives explain trade-offs, not replace it;
report contradictions instead of silently changing the proof). *Baseline:* hard requirements
cover values, wording, order and prohibitions, not *method*. *Proposal:* one clause in Stage A —
a named method/proof/route is a hard requirement; if it is wrong or weaker, say so and ask, never
swap silently. *Risk:* none measurable; costs one line. **Adapt.**

**IND-02 — Motion must keep the invariants the picture claims (verified synthesis).** ManimCat
`shared/specification.md` ("derive dependent geometry from one state variable; constant
length/area/contact must hold throughout motion"), combined with A3.1–A3.3. *Baseline:* computed
geometry and module-level `assert`s; rigid moves for dissections (geometry-and-graphs.md); no
statement that `Transform` breaks invariants mid-move, and asserts are only checked at module
level. *Proposal:* (a) drive invariant-bearing motion from a tracker/`Rotate`, not `Transform`
between two states; (b) put the invariant `assert` in an `always_redraw` factory or watcher
(never on the mobject being transformed); every `inspect` then checks it at every frame, for
free. *Evidence:* e01, e02 (experimentally verified on 0.1.1). *Risk:* asserts in per-frame code
add a little run time; a too-tight tolerance fails on float noise (use 1e-6 relative).
**Synthesize — verified.**

**IND-03 — Honest timing.** ManimCat `shared/visual-style.md` ("linear for uniform motion and
equal-time sampling so easing never distorts mathematical meaning"). *Baseline:* says so for
simulation clocks only (simulations-and-updaters.md:41). *Proposal:* widen to any motion whose
speed carries meaning (uniform motion, equal-time samples, rates). **Adapt (one line).**

**IND-04 — Typst-native math as an option.** ManimCat uses `MathTypst`/`Typst` exclusively.
*Baseline:* MathTex first; ~10 pitfalls and ~150 validator lines exist because LaTeX is
translated (nested `{{…}}`, `tex_to_color_map` and `\text`, `\frac` form feed, silent empty
arguments). *Principle:* addressing parts by name avoids the translation layer. *Limits found:*
`TransformMatchingTex` does not accept `MathTypst`; multi-letter identifiers need quotes; agents
know LaTeX far better than Typst math. *Proposal:* recommend `MathTypst` named groups when a
formula's parts must be coloured/selected and no `TransformMatchingTex` is needed; keep MathTex
for derivations and conversions. **Adapt — partly verified; needs a derivation test with
`TransformMatchingShapes` before integration.**

**IND-05 — Ask the installed package before patching.** ManimCat `roles/code-retry.system.md`
(`[[API_REQUEST]]` with intended symbols → exists/ambiguous/missing + nearest real APIs with
signatures; `src/knowledge/api-rag`). *Baseline:* the validator reports a missing `m.X` but gives
no nearest match; ty gives none for root exports; inspect sometimes adds "hint: did you mean"
(fixture f11). *Proposal:* add nearest-name suggestions (difflib over the export list, plus the
signature) to the export-check error. No retrieval index is needed: the installed package is
the index. **Adapt (small).**

**IND-06 — Non-repairable failure classes.** ManimCat `render-failure-policy.ts` (resource,
timeout, environment, cancelled → no AI repair). *Baseline:* `error_kind` environment vs scene.
*Proposal:* none needed beyond adding memory/disk-full markers if they are missing. **Already
covered (minor extension).**

**IND-07 — Look at the exact moment the user names.** Yusuke710 SKILL.md Phase 6 (viewer capture →
`[0:07] Scene3: …`; "extract that exact frame and Read it before touching code"). *Baseline:*
Revision mode reads source and inspects existing output, but does not say to sample the
user's timestamp from the encoded video. *Proposal:* Revision: when feedback names a time,
look at that time in the delivered MP4 (`--contact-times t`) and in the scene (`inspect -t`)
before editing. The browser viewer itself is not adopted (48 KB UI, harness-neutral but out of
scope). **Adapt.**

**IND-08 — Narration first.** Yusuke710 (narration → TTS → measured durations → code), Hermes
design thinking ("write the narration first"). *Baseline:* `self.say` ties animations to
bracketed words natively, so measured budgets are not needed. **Already covered** (ManimGX
removes the problem these workflows solve).

**IND-09 — Animate or show static?** Hermes `references/animation-design-thinking.md` ("first X,
then Y" → animate; "point at parts of one picture" → static; motion adds cognitive load).
*Baseline:* only for image inputs ("a static diagram re-drawn is not an animation"). *Proposal:*
one rule of thumb in Stage C. **Adapt.**

**IND-10 — See, then hear.** Hermes design thinking (visual slightly before the words that name
it). *Baseline:* `self.say` starts an animation on the first bracketed word. Whether a lead is
better is a pedagogical claim without evidence in the source; ManimGX offers bracket placement
as the lever. **Investigate further (no change now).**

**IND-11 — Narrative shape chosen by the question.** adithya-s-k
`manim-composer/references/narrative-patterns.md` (mystery→resolution, build-up→payoff, two
perspectives→unity, wrong→less wrong→right, specific→general, history), Hermes
`scene-planning.md` (discovery, problem-solution, comparison, build-up), ManimCat problem framing
(what / why / how questions → demonstration / derivation / goal-action-verification; "do not
force suspense"). *Baseline:* one arc (hook → … → payoff, revelation at 60–70 %). *Proposal:* a
four-line table: question type → arc; keep the baseline arc as the default for "why" films;
explicitly allow no hook for "how" tasks. Three sources converge. **Synthesize.**

**IND-12 — Opt-in creative divergence.** Hermes SKILL.md "Creative Divergence" (SCAMPER,
assumption reversal; only on request; commit `941608cdde`). *Baseline:* Cinematic Stage C
"alternatives considered"; no method. *Proposal:* when the user asks for an unconventional take,
generate 2–3 representation alternatives by reversing one standard assumption, then pick by the
same correctness/clarity test. Must not override proves-vs-illustrates. **Adapt (small,
conditional).**

**IND-13 — Fixed palettes, timing tables, typography scales, per-scene variation.** Hermes
(4 palettes, run_time/wait table, 5-size type scale, "different dominant colour per scene",
"fill the frame", "6 elements max"); ManimCat (one fixed paper palette, "no decorative grids");
adithya (input=blue, output=green). The sources **contradict each other** (fill the frame vs
negative space; colour per scene vs colour as identity), which marks these as house styles, not
principles. *Baseline:* semantic colour identity, reading budget, house palette as default only.
**Reject as rules**; keep the one transferable part — vary layout, density and tempo between
beats, never semantic colour.

**IND-14 — Content genres.** Hermes modes (concept explainer, equation derivation, algorithm
visualisation, data story, architecture diagram, paper explainer, 3D). *Baseline:* modes are
depth (Quick…Cinematic), which is orthogonal and better for routing effort; genres are absent
(BASE-05). *Proposal:* keep depth modes; add a short reference for algorithm/data/system
diagrams (box granularity: "five clear boxes beat twelve abbreviations"; zoom-and-return; data
flowing along arrows; state of a data structure as computed geometry). **Adapt.**

**IND-15 — Executable documentation.** adithya-s-k `tests/manimce/test_utils.py` extracts every
Python block from the rule files and renders it; Hermes issues #160822/#145276 show the cost of
not doing so. *Baseline:* `test_skill_structure.py` checks links and structure only (BASE-08).
*Proposal:* a test that checks every `m.X` in SKILL.md/references/templates against the
installed exports (would have caught BASE-01) and runs the validator over fenced `python`
blocks that are complete scenes. **Adopt (cheap, tests only).**

**IND-16 — Frozen behavioural benchmark.** generative-manim `training/benchmarks/README.md`
(frozen task suite, execution-based metric, domain checks, pass@k, versioned reports).
*Weakness of the source:* its domain checks are regexes over code (`Axes\(`), which reward
superficial API use; 70 % of the score is "it rendered". *Proposal:* the behavioural layer in
[evidence/evaluation-suite.md](evidence/evaluation-suite.md): frozen prompts, evidence-based
criteria, ≥ 3 runs per version, blind visual review. Lives in `research/`, never in the
runtime skill. **Synthesize (BASE-07).**

**IND-17 — Graceful degradation without vision.** Hermes standards name a `vision_analyze` tool;
Yusuke710 and Hermes rely on the agent or the user watching. *Baseline:* assumes image reading
(BASE-06). *Proposal:* if the agent cannot read images: rely on inspect's numbered problems,
encoded-video probes and in-code asserts; mark every visual verdict "unverified"; ask the user
to review the storyboard/contact sheet; never claim visual quality. **Adapt.**

**IND-18 — Hermes harness conventions** (≤ 60-character descriptions, Hermes tool names in
prose, `platforms:` gating, curator lifecycle, required section order). Harness-specific;
adopting them would hurt Claude Code triggering (descriptions feed auto-activation there).
Transferable residue only: put the discriminating words in the first 60 characters (BASE-03),
keep scripts cross-platform (already true). **Reject (except the front-loading).**

**IND-19 — Session folder outside the user's workspace.** Yusuke710 (`~/.manim-skill/<slug>`,
"never write artifacts into the user's working directory"). *Baseline:* a new topic folder in
the workspace unless the user names a place; never overwrite. Both are defensible; the
baseline keeps deliverables where the user can see them. **Prefer baseline.**

**IND-20 — Narration cue runtime with frame-quantised sync reports.** ManimCat
`narration_runtime.py` (external TTS manifest is the only source of truth; overdue cue = hard
error; uses the internal `manimgx.animation.clock.frame_at`). Needed because ManimCat uses an
external TTS outside `self.say`. **Reject for the core** (depends on internal API; `self.say`
covers the case); informational for anyone adding external voices.

**IND-21 — Sandbox generated code.** ManimCat (mandatory bubblewrap for server renders),
generative-manim (#91 path traversal, #92 `shell=True`). Server-side threats; the baseline runs
the user's own scene locally, uses argument lists (no `shell=True` in any script, verified by
grep) and states the validator is not a security boundary. **Already covered / not applicable.**

**IND-22 — Multi-scene, long-form production.** Yusuke710 and Hermes: one class per scene,
selective re-render, ffmpeg concat. ManimGX renders one scene per call and the baseline forbids
an ffmpeg dependency. *Gap:* the baseline has no partial-re-render story for films of several
minutes. **Investigate further** (sections + `present`, or one scene per act with a documented
optional join).

**IND-23 — Licensing hazards for any future copying.** adithya-s-k's GL examples are CC BY-NC-SA
4.0 (non-commercial, share-alike); ManimCat is AGPL-3.0. Neither may be copied into this MIT
repository; ideas only, re-expressed. Hermes, Yusuke710 and generative-manim are MIT/Apache-2.0
(attribution required if text is copied). **Informational — a gate for the branch audits.**

### A5. Preliminary audit criteria (fixed before reading the branches)

A proposed change earns a place only if:

1. It addresses a problem that exists in the baseline (or a verified engine behaviour).
2. Its engine claims are true on ManimGX 0.1.1 (checked here, not taken from the handoff).
3. It improves judgment or catches defects without adding always-loaded text out of
   proportion to its value (SKILL.md body growth must be justified line by line).
4. It does not impose an aesthetic, a harness or a network dependency.
5. Its tests would fail if the behaviour regressed (not tests of implementation details).
6. Copied or adapted material has a compatible licence and correct attribution.
7. It does not conflict with another accepted change.

Expected from a strong branch (predictions to check): fixes for BASE-01/02/04/09/10; executable
documentation; invariant-preserving motion; route fidelity; algorithm/diagram coverage; no
fixed palettes; no CE-only advice (Pango monospace fonts, LaTeX installs).

---

## Part B — after reading the experimental branches

Part A was committed as `937da07` before either branch was checked out. Everything below was
learned or done afterwards.

### B1. Sequencing record

- Before Part A: only commit titles of both branches (visible in `git log --graph --all`).
- After Part A: handoffs, diffs, reproductions C1–C3 and A-1…A-9, experiment e04, and the
  fixture-suite runs on both branches.
- No Part A text, fixture or expectation was edited after `937da07` (`git diff 937da07 --
  research/repository-refinement/audit/01-independent-research.md` shows only this Part B
  appended).

### B2. Predictions from A5 vs what the branches did

| Prediction ("a strong branch would…") | Codex | Antigravity |
|---|---|---|
| fix BASE-01 (`m.Fal`) | no | no (its drift test misses it, AUD-19) |
| fix BASE-02 (spec frontmatter) | no — but its handoff reports Codex's `quick_validate.py` rejecting the same keys, an independent confirmation | no |
| fix BASE-04 (2D points) | no | no |
| fix BASE-09/10 (seeding, `[ok ]` status) | no / no (inherits it in AUD-01) | no / no |
| executable documentation | no | partly (narrow test) |
| invariants during motion | no | no |
| route fidelity | researched (ManimCat), not implemented | no |
| algorithm / diagram coverage | no | architecture and papers only |
| no fixed palettes or house numbers | yes (removed fixed reveal and scores) | added numeric hierarchy rules |
| no CE-only advice | yes | yes |

The branches' strongest work lies elsewhere — pipeline evidence (Codex) and engine traps
(Antigravity) — which is why their findings complement this research more than they overlap.

### B3. Discoveries this audit did not make independently

From Codex: render-format layout evidence lost (C1); stale review copied into new manifests
(C3); SRT timing problems pass (C2). From Antigravity: `DecimalNumber.animate.set_value`
morphing (A-3); bracketless `say` stretching (A-2, documented engine behaviour); `Text` spaces;
`Sound.of`/`.duck`; `M:SS` times; additive `.animate` (A-9). All re-verified here before use.

### B4. Changes to Part A classifications

- IND-04 (`MathTypst`): strengthened and bounded by e04 — `TransformMatchingShapes` works but
  matches by shape; keep `MathTex` for derivations.
- IND-07 (timestamp-first): now implemented by Antigravity (AUD-18).
- IND-11 (question → arc): matched by Codex (AUD-05); conflicts with Antigravity's additions,
  resolved in AUD-43.
- IND-13 (no fixed house numbers): contradicts Antigravity's AUD-21; kept.
- IND-15 (executable documentation): Antigravity's test shows why coverage must be measured
  (AUD-19).
- IND-17 (no-vision fallback): matched by Codex (AUD-07).
- New after reading Antigravity's pipeline: timeouts misclassified as scene defects (AUD-17),
  found by testing its feature, not from its documentation.
