---
name: audio-cleanup-qa
description: Check a voice recording or a video's audio for noise, mains hum, clipping and DC offset, fix what can be fixed, and prove the fix did not hurt the voice. Use when the user says "clean up my audio", "remove background noise", "there is a hum", "my mic sounds hissy", "audio is distorted", or before publishing a podcast, course, stream VOD or voice-over.
---

# Audio clean-up QA

Bad audio loses viewers faster than bad picture. The tool measures four problems without any AI, fixes three of them, then measures again. You listen and judge.

## 1. Check

```
uvx creator-skills cleanup-qa <file> [--max-floor -50] [--max-hum 10]
```
Output: `passed`, `findings`, `before` (the raw numbers). Exit 0 pass, 1 fail, 2 for bad input or a missing tool. Works on audio files and on video files.

| Finding | What it means | Fixable |
|---|---|---|
| `noise_floor` | Level of the quietest 10% of the file, in dB. Hiss, fan, room. Needs some pauses in the recording; with none, speech reads as noise. | yes |
| `hum` | A 50 or 60 Hz tone standing out from the sound around it (mains buzz, bad cable). | yes |
| `dc_offset` | The wave sits off centre. Wastes headroom, makes clicks at cuts. | yes |
| `clipping` | Samples stuck at the maximum. The loud parts are flattened. | no: re-record at lower gain |

`--max-floor` and `--max-hum` tune the limits. -50 dB suits a quiet room; relax toward -45 for a field recording.

## 2. Fix

```
uvx creator-skills cleanup-qa <file> --fix <out.wav|out.mp4>
```
It plans only what failed, renders the copy (FilmCraft Essential Sound repair first, FFmpeg filters otherwise), measures the copy and reports `findings` for the repair:
- `noise_drop`: the floor fell by at least 6 dB.
- `speech_level`: the voice lost at most 3 dB.
- `hum`, `dc_offset`: gone, when they were there.

Exit 1 means the repair did not work: read the finding. Too little drop: run it again on the output, or denoise in the app by hand. Speech damaged: the file is too noisy for automatic repair; re-record or do it by hand.

Clipping alone gets no fix; the command checks and stops.

## 3. Live route: FilmCraft by hand

When the user wants to hear it while adjusting, drive the app with the `artcraft` skill: select the audio clips, `essentialSound.setType` dialogue, then `essentialSound.set` with `repair.noise.on`, `repair.noise.amount`, `repair.dehum.on`, `repair.humHz`. FilmCraft has no DC repair; the tool uses FFmpeg for that. Then check the export with `cleanup-qa` (no `--fix`).

## 4. Craft the check cannot hear

- **Underwater voice**: heavy denoise leaves watery, chirpy artefacts. Listen to 10 seconds of speech and of a pause.
- **Chopped word ends**: noise reduction can eat soft consonants.
- **Room echo and sibilance**: not measured. Fix in the app by ear (EQ, de-esser) or at the source.
- **Music or ambience on purpose**: a steady background is not "noise" to remove.

## 5. Report

Done when `cleanup-qa --fix` exits 0 and you have listened to the result. Chain `loudness-qa` for levels. Report in 2-3 lines: findings before, repair result, PASS/FAIL.

Not checked: how the voice sounds. The numbers show the floor fell and the level held; only listening shows artefacts.
