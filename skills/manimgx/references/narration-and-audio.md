# Narration and audio

Silent films are the default. Narration is optional and never requires a paid service.

## What ManimGX provides (0.1.1)

- `self.play(anim, m.Sound("click.wav"))` — a sound starting with an animation (the play lasts
  until the sound ends). `m.Sound.of(fn, duration)` synthesizes procedural audio from numpy
  samples (T). `music = self.add_sound(m.Sound("theme.mp3").gain(-18).fade_in(2).duck(12).loop())`
  — background that dips automatically during speech (`.duck(dB)`, T); `music.stop(fade=2)`.
  Formats: WAV, MP3, AAC, FLAC, Opus, Vorbis… (decoded by the bundled FFmpeg). (D for files)
- `self.say("The derivative of [x squared] is [two x].", m.Indicate(a), m.Write(b))` — speaks a
  line; each animation starts on the first of its bracketed words and lasts at least as long
  as they take (`max(anim.run_time, span_duration)`); the scene waits for the line. An empty
  `[]` triggers an animation at that word while keeping its own `run_time`. Brackets pair,
  don't nest. (T)
- A **voice** is any function `text -> m.Speech`. The scene's voice is the class attribute
  `voice = …` (wrap plain functions in `staticmethod`), or per line `self.say(..., voice=v)`.
- Speech is cached in `voice/` beside the scene (`<slug>-<digest>.wav` + `.json` of word
  times). Re-renders do not speak again. Delete a single `<slug>-<digest>.{json,wav}` pair to
  regenerate just that line; **replacing the cached audio file with a recording of the same
  words** makes ManimGX re-time the words from that audio. (T: cache created)
- `render` writes captions from speech (and `add_subcaption`) as `.srt` beside the video. (T)
- Built-in TTS: `m.voices.Fal(...)` (fal.ai; default ElevenLabs Eleven v3) needs `FAL_KEY`. It sends the
  script text to a third party: **ask the user before using it**, never set or print keys.

## Keyless workflows (tested)

**1. Silent timing voice** — design narration timing and captions with no audio service:

```python
import re
import numpy as np
import manimgx as m

RATE, SECONDS_PER_WORD = 48_000, 0.38

def timing_voice(text: str) -> m.Speech:
    """Silent placeholder: paces words at a speaking rate; captions and sync, no sound."""
    words, t = [], 0.25
    for w in re.findall(r"\S+", text):
        words.append(m.voices.Word(w, t, t + SECONDS_PER_WORD))
        t += SECONDS_PER_WORD + (0.18 if w[-1] in ",.;:?!" else 0.0)
    return m.Speech(np.zeros(int((t + 0.3) * RATE), dtype=np.float32), text=text, words=words, rate=RATE)

class Lesson(m.Scene):
    voice = staticmethod(timing_voice)
    ...
```

Then the user records each line and drops the files over the cached ones in `voice/`
(same names; any format the engine decodes), or switches `voice` to a real TTS function.

**2. User recordings directly**: `voice=lambda text: m.Speech("assets/line3.wav", text=text)`
— word times are estimated from the audio's voiced span.

**3. Local keyless TTS you already have**: wrap any local synthesizer (e.g. Kokoro-82M or
Piper if installed in the manimgx env) in a function returning
`m.Speech(samples_or_path, text=text, rate=24_000)` (provide `words=` if it emits timestamps;
otherwise ManimGX estimates them from the voiced span).

## Writing and pacing narration

- **Two channels**: the screen owns exact notation and step-by-step algebra; the voice says
  *why* each step or change of picture happens, in spoken words ("pi over three", not symbols
  read aloud). Let the subtitle track carry the speech so on-frame labels can stay concise.
- **Reveals vs continuous motion**: a bracketless `self.say()` line plays its animations over
  the whole sentence (manimgx-api.md pitfall 30). Put `[]` at the trigger word so an entrance
  or exit (`FadeIn`, `FadeOut`, `Indicate`) keeps its own short run time and holds while the
  voice explains; keep `[bracketed spans]` for motion that should last as long as the words
  (`ValueTracker` sweeps, transforms).
- Put brackets on the words where the viewer's eye should move ("now [this term] doubles").
  Usually let the picture arrive on or just before the words that name it, not after.
- Leave silence after a revelation; let a transformation finish before the next sentence.
- ≈ 150 words/min for explanation; one sentence per beat; re-check total duration.
- Keep the voice and on-screen notation consistent ("x squared" ↔ `x^2`).
- For a single caption lane, run `render_pipeline.py --check-subtitles`. ManimGX 0.1.1
  writes overlapping and overlong cues as authored. For intentional overlap, review the
  SRT in the target player. Listen across cue changes to verify that speech, pictures and
  captions agree. A timing check cannot verify wording, sync with speech or audibility.
