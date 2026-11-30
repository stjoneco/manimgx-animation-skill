# Validation and evidence

## Setup and suite

The local environment was Linux x86-64, ManimGX 0.1.1, Python 3.14.8, uv 0.13.10 and CPU Vulkan. No CE/GL install or external service was used. The baseline ran on CPU cores 0–3 and the revised suite on 4–7, with `LP_NUM_THREADS=2` and a writable uv cache. Some work overlapped. The runs are suitable for behavioral comparison and do not provide an uncontended speed benchmark.

Run the following from the baseline and revised repo roots. Baseline is the exact shared main tree. Use an isolated scratch directory for artifacts. The manifest records the exact commits and test outcomes.

```sh
uv run --no-project --python 3.14 --with-requirements requirements-dev.txt \
  python -m pytest skills/manimgx/tests -q
```

Pytest reported 69/69 baseline passes in 527.37 s and 82/82 revised passes in 528.81 s. The suite includes typed validation and native inspect for each shipped example, a real equation draft/final pipeline render, the 2D/3D doctor's render, and the existing midway collision fixture. Tests do not encode each shipped example. Tests and manual runs exercise different guarantees.

A copy install to an isolated destination succeeded, and its pipeline help exposed the new option. The bundled Codex `quick_validate.py` returned 1 for both baseline and revised frontmatter. It flags the existing `argument-hint`, `when_to_use` and `compatibility` keys. Agent Skills documents `compatibility`. The frontmatter was preserved byte-for-byte and the repository's own structure checks passed.

Audit links and path/privacy checks passed. A `detect-secrets` scan identified 14 hex strings in the audit manifest. Each matched an independently recorded Git commit ID. The scan reported no other candidates.

## Requested-format evidence (test-codex-01)

From the revised repo root, set `REV=$PWD`, `AUDIT=$REV/research/repository-refinement/test-codex` and `SCRATCH=$(mktemp -d)`. Export the shared baseline into `$SCRATCH/baseline`.

```sh
mkdir -p "$SCRATCH/baseline"
git archive 78460de297a3fc2ca1713cc5dc0fe62752de7d78 | tar -x -C "$SCRATCH/baseline"
cp "$AUDIT/evidence/variants.py" "$SCRATCH/"
cd "$SCRATCH"
manimgx inspect variants.py WideLabel -o wide.png
manimgx render variants.py WideLabel -r 216x384 --fps 20 --preset ultrafast -o portrait.mp4
python3 "$REV/skills/manimgx/scripts/render_pipeline.py" variants.py WideLabel \
  --project revised-aspect --skip-draft --final --final-res 216x384 --final-fps 20 --preset ultrafast
```

Observed native wide inspect exit 0 and no problems. The portrait render exited 0 and reported the label 1.58 units past the right edge, which was present in the new manifest's final layout and absent from the inspect layout. The two independently produced portrait videos had the same local MP4 SHA-256, `2b422267593cb33b2717ad2e018b74d411eb44dddfbe099bca59a576817c9212`. MP4 hashes are observations with this encoder and fixture. To repair, set `m.config.pixel_width, m.config.pixel_height = 216, 384` at the top level (after the import) and replace the fixed x-position with `.to_edge(m.RIGHT, buff=0.5)`. Config alone exposed the clipping in inspect (exit 1), and the frame-relative placement passed inspect (exit 0). The wide, clipped and repaired portrait sheets were opened. The clipped sheet shows only the beginning of “Reference”. The repaired sheet shows the full word in its right-side position. These are still-image observations at a fixed hold.

## Caption fixtures (test-codex-02)

```sh
python3 baseline/skills/manimgx/scripts/render_pipeline.py variants.py BrokenCues \
  --project old-cues --skip-draft --final --final-res 384x216 --final-fps 20 --preset ultrafast
for scene in CleanCues BrokenCues; do
  python3 "$REV/skills/manimgx/scripts/render_pipeline.py" variants.py "$scene" \
    --project "$scene" --skip-draft --final --final-res 384x216 --final-fps 20 \
    --preset ultrafast --check-subtitles
  printf 'exit=%s\n' "$?"
done
```

Baseline returned 0 with a defective SRT. The revised clean case returned 0 with two cues. The revised broken case returned 1, with cue 2 beginning 300 ms before cue 1 ends and ending 450 ms after the 1.05 s MP4. Both revised MP4 probes were successful. The clean and broken cases produced the same video bytes, since their only difference is in the separate SRT. Both sidecars had separate manifest hashes. Tests also cover missing or stale sidecars, zero-length and malformed ranges and explicit draft selection. The fixtures are silent and establish no narration-sync or playback-engine behavior.

## Revision evidence (test-codex-03)

Repeat an inspection-only pipeline command with `--project revision`, add a `validation_notes` field to the first report, and run again after changing the source. The baseline direct `finish` reproduction carried old manual review/title/limitations into the new-source report. The revised `test_manifests_keep_review_with_its_run` covers the explicit-path and explicit-overwrite cases. The real pipeline integration test covers repeated rendering in the same project and checks that the old manifest stays byte-for-byte unchanged. Check the output path in run logs before attaching notes.

## Common tasks and agent trial (test-codex-04)

See [six scenario definitions](evidence/scenarios.md) and the [unmodified trial prompt](evidence/agent-prompt.md). Existing tests and fixture runs are deterministic evaluations of code and outputs. Direct scene authoring and conversion are separately labeled engineering checks.

Manually reviewed native storyboard samples for the unchanged geometric series at `8,10,12,end`, secant at `12,15,17,end`, and saddle at `3,8,12,end`. The equation highlights shared terms then holds the quotient, the secant readout approaches 2 and gives way to the distinct tangent, and angled views expose the contrasting saddle directions. No 3D diagnostic was emitted. For the conversion, the validator reported two import errors on the original CE fixture. The manual native conversion asserted width 2, inspected with no problems, and rendered 384×216 at 20 FPS with a 1.05 s container (11 coded pictures). From scratch, copy `evidence/ce-source.txt` as `ce_source.py` and `evidence/converted.py` as `converted.py`, then use the following.

```sh
python3 "$REV/skills/manimgx/scripts/validate_scene.py" ce_source.py --no-types
python3 "$REV/skills/manimgx/scripts/render_pipeline.py" converted.py TwoUnitCircle \
  --project conversion --skip-draft --final --final-res 384x216 --final-fps 20 --preset ultrafast
```

The paired Codex CLI launches used the same prompt with only the explicit skill path changed, two empty scratch directories, and `codex exec --ephemeral --skip-git-repo-check --sandbox workspace-write --json -`. Both stopped before an agent turn with `failed to initialize in-process app-server client: Read-only file system`. A file-system trace confirmed the CLI attempted write access to its installation-state file and SQLite files. App state and permissions were left as they were. No agent outcomes, creative quality scores, or behavioral improvement claims follow from these attempts. Use a normal, authorized local Codex session and the same prompt and settings for independent repeat trials.
