# Tomorrow's You: Part 2 - review

Current file: `renders/tomorrows-you-part-2-v2.mp4` (1080x1920, 90.1 s, about 64 MB). `tomorrows-you-part-2.mp4` is the first version, with the other storyteller voice.

- Storyteller: exactly Part 1's voice (Kokoro am_michael, speed 0.95, no effects).
- No spoken lines overlap; at least 0.3 s between speakers. Big sounds sit in pauses, music and beds drop under every line.
- `check --safe-zone reels` passes. Every shot was looked at as a still, and the finished file was sampled.
- Loudness -13.6 LUFS, true peak -1.1 dB, no clipping. `tools/mixcheck.py` estimates every line at least 12 dB above music and effects.
- Not done: nobody has listened to the mix or watched it at full speed.

Rebuild: `tools/voice.py` (needs the Kokoro voice model), then `tools/sound.py`, then `tools/build.py`, then render with `--crf 20`.
