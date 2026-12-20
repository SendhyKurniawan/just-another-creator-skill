---
name: loudness-qa
description: Check a video's or audio file's loudness (integrated LUFS, true peak, loudness range) against a platform target before upload, and fix it. Use after mixing or exporting, or when the user says "too quiet", "too loud", "audio clips", "normalize", "LUFS", or asks if the sound is ready to upload.
---

# Loudness QA

Platforms turn loud videos down and leave quiet ones quiet. A mix that is too quiet sounds weak next to the video before it; one that peaks over 0 dBTP distorts after the platform re-encodes it. Measure the file, not the meters in the editor.

## 1. Pick the target

Same names as `export-qa`: `uvx creator-skills targets`. The loudness window is the same for all of them today: -16 to -12 LUFS integrated, true peak at most -1 dBTP, loudness range at most 12 LU. This is common practice (about -14 LUFS), not a published platform rule.

## 2. Run the check

```
uvx creator-skills loudness-qa <file> --target <name>
```
One JSON line: `passed` plus `findings` (`check`, `ok`, `expected`, `actual`, `fix`). Exit 0 pass, 1 fail, 2 no FFmpeg, no audio track or bad input (run `uvx creator-skills doctor`).

Checks: `loudness` (integrated LUFS), `true_peak` (dBTP), `lra` (loudness range, LU).

## 3. Fix it in the mix first

| Failed | Usual cause | Fix in the editor (drive it with the `artcraft` skill) |
|---|---|---|
| loudness, too low | voice recorded quiet, no master gain | raise the master by the dB in `fix`; keep the voice the loudest steady thing |
| loudness, too high | music bed or limiter pushed too hard | lower the music under the voice first, then the master |
| true_peak | no limiter, or gain added after the limiter | true-peak limiter last on the master, ceiling -1.5 dBTP |
| lra | whispers and shouts in one take, music swells | compress the dialogue, duck music under speech, ride loud parts down |

No project file, or only gain is wrong: let the tool make a fixed copy.
```
uvx creator-skills loudness-qa <file> --target <name> --fix <out.mp4>
```
It does a two-pass linear normalize to the middle of the window (about -14 LUFS), copies the video untouched, writes AAC audio, then checks the new file. It changes gain only: it cannot fix a too-wide `lra`, and a file that is far too quiet with loud peaks may still fail `true_peak`. Those go back to the mix.

## 4. Re-check and report

Done only when the check exits 0. Then run `export-qa` on the same file: a fix that re-encodes audio must still pass delivery. Report in 2-3 lines: target, the three numbers before and after, PASS/FAIL.

Not checked: whether the voice is clear over the music, and clipping that is already baked into the recording.
