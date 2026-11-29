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
- Exit codes: ManimGX 0.1.1 can return 1 for layout findings or for an execution error. The
  pipeline continues on a completed report with layout findings and stops on an incomplete
  report. Read the diagnostic before deciding whether to repair layout or code.
- Default export 1920×1080 at 60 fps; draft `-r 1280x720 --fps 30`; tall `-r 1080x1920`;
  square `-r 1080x1080`. File-level: `m.config.pixel_width, m.config.pixel_height = 1080, 1920`.
- Quality: `--crf 18` for visibly cleaner gradients (larger file); `--preset slow` for smaller
  files at the same quality. Surfaces/gradients compress worse than flat 2D (11.5 MB vs
  ~0.6 MB for 25 s films in testing).
- The video is variable frame rate: identical consecutive frames are stored once with a long
  duration. A 29.5 s 60 fps film had 1,546 frames, not 1,770. Players and browsers handle it;
  if an editor needs constant frame rate, re-encode there.
- From Python: `MyScene().render("out.mp4")` (returns the `Film`; without a path it runs the
  scene without drawing — handy in tests).

## The pipeline script

`scripts/render_pipeline.py FILE [SCENE] [options]` runs validate → inspect → draft →
final → probe → manifest using the real CLI, numbers outputs instead of overwriting, and
prints paths:

- `--project DIR` → `DIR/previews`, `DIR/output`, `DIR/manifest.json`
- `--times 2.5,end` extra moments; `--sequence 10:13:6` motion strip (6 frames 10–13 s)
- `--final [--final-res 1920x1080 --final-fps 60 --crf 18 --preset slow]`, `--skip-draft`
- `--expect-duration 12` checks the scene clock against a firm brief (±0.01 s, accounting for
  inspect's displayed precision). A mismatch stops before encoding. Approximate briefs can
  use the storyboard's review tolerance instead.
- `--decode` requires every coded video frame to decode. The final is checked when present,
  otherwise the draft is checked. The script can use a system FFmpeg or GStreamer offline,
  or PyAV through uv. Unavailable or unsuccessful decode fails the requested check.
- `--contact-sheet 6` samples evenly. Use `--contact-times 0.5,2,3.75` instead when a beat or
  repair has known checkpoints. Both use PyAV and Pillow. Panels show the requested time
  and the presentation timestamp of the displayed frame. A hold can legitimately reuse a
  picture at several requested times. The manifest records those pairs under the contact-sheet stage.
- `--open` opens the result (`xdg-open`/`open`/`startfile`)

The MP4 probe is pure Python: it checks `ftyp`/`moov`/`mdat`, an `avc1` video track with
samples, that the sample-timing table adds up to the declared duration, dimensions, duration and
whether audio exists. It then checks the file matches the render settings for resolution, timeline rate
(the track timescale) and duration (scene duration rounded up to the frame grid + one closing
frame). Odd render sizes are refused before rendering. `--decode` is the strongest proof.

For exact reproducibility, pin the engine: `uv tool install --python 3.14 'manimgx==0.1.1'`.

## Performance notes (integrated laptop GPU, Vulkan; 2026-11-27)

2D films of 20–30 s: 1080p60 in 6–10 s. 3D 48×48 surface, 26.6 s: 1080p60 in ~31 s. Smoke
scenes: < 1 s. Inspection: ~1 s. Use the speed for more inspection passes, not fewer.
