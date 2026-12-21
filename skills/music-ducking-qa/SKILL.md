---
name: music-ducking-qa
description: Check that background music sits under the voice while someone talks and comes back up in the pauses, and fix it when it does not. Use when the user says "music too loud", "can't hear the voice", "duck the music", "add ducking", or wants a voice-and-music mix checked before export.
---

# Music ducking QA

A good mix keeps the voice clear and lets the music breathe in the pauses. The tool measures two stem files. You judge the taste.

## 1. Get two stems

The tool needs the voice alone and the music alone, as two audio files over the same time range (same start, same length). It cannot split a mixed file: that needs AI, and the tool never uses AI. Export the stems from the editor by soloing each track (drive the app with the `artcraft` skill). The same range matters: files of different length are refused.

## 2. Check

```
uvx creator-skills ducking-qa <voice.wav> <music.wav> [--min-gap-db 10] [--min-recover-db 6] [--gate -45]
```
Output: `passed`, `findings`. Exit 0 pass, 1 fail, 2 bad input (no speech in the voice stem, different lengths, missing tool).

| Finding | Meaning | Default |
|---|---|---|
| `duck-depth` | Under speech, the music is this far below the voice. | 10 dB |
| `duck-recover` | In pauses of 1 s or more, the music is this much louder than under speech. | 6 dB |

The defaults are common practice, not a platform rule. Raise `--min-gap-db` toward 15 for talk and podcasts. Lower it for a music-led intro. `--gate` is the voice level that counts as speaking: raise it if room noise in the voice stem counts as speech.

## 3. Fix

Route 1, FilmCraft (live, with the `artcraft` skill): open the project, run `essentialSound.generateDucking` on the music clips, then tune the depth with `essentialSound.set` key `ducking.reduceDb`. Both report disabled until a project is open. Export the stems again and re-run step 2.

Route 2, FFmpeg:
```
uvx creator-skills duck <voice.wav> <music.wav> --out <music_ducked.wav> [--ratio 8]
```
It writes the ducked music stem and checks it against the voice in one go. Raise `--ratio` to duck deeper. Put the new stem back under the voice in the editor, or mix with FFmpeg `amix`.

When `duck-recover` fails, the music stays down in pauses: shorten the release in the app, or use `duck`.

## 4. After

Check the final mix level with `loudness-qa`.

## 5. Report

Report in 2-3 lines: stems used, depth and recovery in dB, PASS/FAIL, which fix route.

Not checked: the final mix (only stems), music with its own vocals, two voices talking over each other, and how it sounds. Windows are 0.1 s, so attack and release timing is not judged. Listen on speakers and headphones.
