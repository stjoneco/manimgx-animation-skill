# Rendering and export

## Commands (manimgx 0.1.1)

| Command | Use | Key options |
|---|---|---|
| `manimgx inspect FILE [SCENE]` | storyboard + timeline + 2D layout, no video; ~1 s | `-t 1.5,8,end` (repeat or comma-separate), `-o out.png` |
| `manimgx render FILE [SCENE]` | MP4 (+ storyboard, + `.srt` if speech/subcaptions) | `-o out.mp4`, `-r WxH`, `--fps N`, `--preset ultrafast…placebo` (default medium), `--crf 0–51` (default 23) |
| `manimgx preview FILE [SCENE]` | live window, reloads on save (needs a display) | `-t start`, `-r`, `--fps` |
| `manimgx present FILE [SCENE]` | sections as slides in the browser | `--pdf`, `--no-open`, `-o` |

- `SCENE` is required when the file defines several scenes.
- **Paths**: outputs default to `<Scene>.mp4` *beside the scene file*; an explicit relative
  `-o` is resolved against the **current directory**, and the storyboard (`<name>.storyboard.png`)
  and `.srt` are written beside the output. Use absolute paths in scripts.
- Exit codes: `inspect` returns 1 for layout problems (notes don't count) *and* for a scene
  error (which prints the failing line and a hint for renamed APIs) or a `-t` past the end.
  Read the output before deciding whether to fix layout or code.
- Default export 1920×1080 at 60 fps; draft `-r 1280x720 --fps 30`; tall `-r 1080x1920`;
  square `-r 1080x1080`. File-level: `m.config.pixel_width, m.config.pixel_height = 1080, 1920`.
  On 0.1.1, `inspect` uses the file's configuration and `render -r` can override it.
  For portrait or square delivery, set the file-level aspect, match the draft aspect to
  the final, and review the render's own storyboard and layout findings. Landscape
  inspection can miss text clipped in a portrait render.
- Quality: `--crf 18` for visibly cleaner gradients (larger file); `--preset slow` for smaller
  files at the same quality. Surfaces/gradients compress worse than flat 2D (11.5 MB vs
  ~0.6 MB for 25 s films in testing).
- The video is variable frame rate: identical consecutive frames are stored once with a long
  duration. A 29.5 s 60 fps film had 1,546 frames, not 1,770. Players and browsers handle it;
  if an editor needs constant frame rate, re-encode there. (Reported elsewhere, untested here:
  FFmpeg filters such as subtitle burn-in may drop the held tail unless `fps=<rate>` comes
  first.)
- From Python: `MyScene().render("out.mp4")` (returns the `Film`; without a path it runs the
  scene without drawing — handy in tests).

## The pipeline script

`scripts/render_pipeline.py FILE [SCENE] [options]` runs validate → inspect → draft →
final → probe → manifest using the real CLI, numbers outputs instead of overwriting, and
prints paths:

- `--project DIR` → `DIR/previews`, `DIR/output` and `DIR/manifest.json`. Later runs
  write numbered manifests (also with `--manifest PATH`) unless `--overwrite` is set.
  Use the path printed by your run. Add manual review to that manifest only.
- `--midpoints` also inspects the middle of every play that is not a wait (play endings alone
  miss mid-move collisions); `--times 2.5,1:15,end` extra moments (seconds or `M:SS`, as read
  off a player); `--sequence 10:13:6` motion strip (6 frames 10–13 s). Any of these that fails
  to complete stops the run before rendering.
- Stage marks: `[ok ]` completed and clean, `[warn]` completed with layout problems (look at
  them: warn is not a pass; the manifest counts them in `problems_total`), `[FAIL]` stopped.
- `--expect-duration 12` fails before encoding unless the scene clock is 12 s ± 0.01 s (for a
  firm brief; approximate briefs use the storyboard's tolerance).
- `--timeout SECONDS` stops any stage that runs longer (off by default: long films on a CPU
  renderer can take many minutes). A stopped stage reports `error_kind: "timeout"`.
- `--final [--final-res 1920x1080 --final-fps 60 --crf 18 --preset slow]`, `--skip-draft`
  Draft and final stages each record their render storyboard and layout findings.
- `--decode` must decode every frame of the final (or the draft if there is no final), with a
  system FFmpeg or GStreamer if present (offline), otherwise PyAV via uv (network on first
  use); no decoder, or a failed decode, fails the run.
- `--check-subtitles` requires a fresh ManimGX SRT for the final (or draft), with a
  nonempty, non-overlapping caption lane within the MP4 duration. Timing or file errors
  fail the run. The manifest records the sidecar path and checksum. See
  [narration and audio](narration-and-audio.md) for playback review.
- `--contact-sheet 6` tiles evenly spaced pictures from the *encoded* video (what viewers get);
  `--contact-times 0.5,1:05,3.75` tiles chosen moments instead (seconds or `M:SS`). Each panel
  shows the requested time and the timestamp of the picture actually on screen (a hold reuses
  one picture), and a picture with almost no tonal range is reported as blank in the manifest.
- Failed stages carry `error_kind`. Only `"scene"` means repair the scene. `"environment"` (no
  GPU adapter, read-only or permission errors, missing command, disk full, killed by a signal):
  report it. `"resource"` (out of memory): lower resolution, sample counts or surface density,
  or report it. `"timeout"`: raise `--timeout` for a long render, or look for a runaway updater.
- `--open` opens the result (`xdg-open`/`open`/`startfile`)

The MP4 probe is pure Python: it checks `ftyp`/`moov`/`mdat`, an `avc1` video track with
samples, that the sample-timing table adds up to the declared duration, dimensions, duration and
whether audio exists. It then checks the file **matches the request**: resolution, timeline rate
(the track timescale) and duration (scene duration rounded up to the frame grid + one closing
frame). Odd render sizes are refused before rendering. `--decode` is the strongest proof.

For exact reproducibility, pin the engine: `uv tool install --python 3.14 'manimgx==0.1.1'`.

## Performance notes (integrated laptop GPU, Vulkan; 2026-11-27)

2D films of 20–30 s: 1080p60 in 6–10 s. 3D 48×48 surface, 26.6 s: 1080p60 in ~31 s. Smoke
scenes: < 1 s. Inspection: ~1 s. Use the speed for more inspection passes, not fewer.
