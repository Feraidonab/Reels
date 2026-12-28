# Tomorrow's You: Part 2 - review

Final file: `renders/tomorrows-you-part-2.mp4` (1080x1920, 73.3 s, about 55 MB).

- `check --safe-zone reels` passes. Every shot was looked at as a still, and the finished file was sampled.
- Loudness -13.1 LUFS, true peak -1.1 dB, no clipping. `tools/mixcheck.py` estimates that every spoken line is at least 9 dB above music and effects.
- Not done: nobody has listened to the mix or watched it at full speed.

Rebuild: `tools/voice.py` (needs the Kokoro voice model), then `tools/sound.py`, then `tools/build.py`, then render with `--crf 20`.
