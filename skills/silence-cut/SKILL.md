---
name: silence-cut
description: Cut the dead air out of talking video (talking head, course, podcast, tutorial, voice-over) so it moves faster, then check no long pause is left. Use when the user wants to "remove silences", "cut the pauses", "tighten this", "jump-cut a talking video", or to check a video for long gaps.
---

# Silence cut

Dead air is the cheapest thing to cut and the viewer feels it at once. The tool finds the pauses, joins the speech between them and checks the result. You choose the settings and judge the rhythm.

## 1. Is it the right video?

Cut talking video: a talking head, a course, a podcast, a tutorial. Do not cut music, gameplay or a scene with ambient sound or score: the pauses carry the mood, and the detector reads quiet music as silence.

## 2. Pick the settings

| Setting | Default | Change when |
|---|---|---|
| `--min-pause` | 0.5 s | Raise to 0.8-1.0 for a calm, thoughtful pace. Lower to 0.3 for a fast, punchy short. |
| `--keep` | 0.15 s | Silence kept on each side of a cut so words are not clipped. Raise if breaths or word ends are cut. `2 * keep` must stay below `--min-pause`. |
| `--noise` | -35 dB | Raise toward -30 if room noise or hiss stops pauses being found. Lower toward -45 if soft speech is cut. |

## 3. Cut and check

```
uvx creator-skills silence-cut <video> --out <out.mp4> [--min-pause 0.5] [--keep 0.15] [--noise -35]
```
It finds the pauses, joins the speech (FilmCraft when it is installed, FFmpeg otherwise), then looks for pauses again in the new file. Output: `passed`, `findings`. The `pause` finding names the longest pause left. Exit 0 pass, 1 fail, 2 for bad input or a missing tool.

If it fails, the pause is longer than `--min-pause` plus 0.1 s. Lower `--noise` toward the room level or lower `--min-pause`, and run again from the original.

The cut keeps the source shape. Chain `export-qa` for a platform check and `loudness-qa` for levels.

## 4. Optional: filler words

The tool cannot hear words. To also drop "um", "uh" and "you know", use the FilmCraft transcript tools live: they need a speech model, so the tool never runs them. Drive the app with the `artcraft` skill, run FilmCraft's transcript `removeFillers`, and `removePauses` if you want the app to cut the pauses instead. Then check the saved export:
```
uvx creator-skills silence-qa <video> --max-pause 0.8
```

## 5. Craft the check cannot see

- **Breath**: a tight cut with no breaths sounds robotic. Keep `--keep` at 0.12 s or more.
- **Dramatic pause**: a pause before a punchline or after a question is part of the line. Check those spots after the cut.
- **Jump cuts**: many cuts in one shot show as picture jumps. Punch in slightly on every second segment in an editor, or accept the style.
- **Sound at the joins**: listen for clicks and clipped consonants.

## 6. Report

Done when `silence-cut` exits 0 and you have listened to the joins. Report in 2-3 lines: settings used, length before and after, PASS/FAIL.

Not checked: whether a removed pause mattered. The tool hears loudness, not meaning. Listen.
