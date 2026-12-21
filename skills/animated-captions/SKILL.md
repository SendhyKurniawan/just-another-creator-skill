---
name: animated-captions
description: Make animated captions (word pop or karaoke) for 9:16 Shorts, TikTok and Reels from an SRT, burned into the video or as a see-through clip, and check they show and stay in the safe zone. Use when the user wants "animated captions", "karaoke captions", "word by word captions", "pop captions", "TikTok style subtitles" or "captions that move".
---

# Animated captions

Short-form viewers watch with the sound off. Captions that pop word by word hold the eye. The tool makes them and checks the measurable part. You make the text good.

## 1. Get a clean SRT first

Use the `subtitle-cutting` skill. Short cues work best: 3 to 5 words, 0.8 to 3 s. The tool runs the same checks first (`subtitles-qa` rules) and stops if the SRT fails them.

Word times are a guess. An SRT has only cue times, so each cue's time is shared between its words by length. If a word lands wrong, split the cue in the SRT at the pause.

## 2. Pick the output

| You want | Command | Needs |
|---|---|---|
| Captions drawn into the video (upload ready) | `uvx creator-skills captions-animate <file.srt> --target youtube-shorts --video <video> --out <out.mp4> --style karaoke` | FFmpeg |
| A see-through clip to lay over the video in an editor | `uvx creator-skills captions-animate <file.srt> --target youtube-shorts --out <out.mov>` | EffectCraft (see the `artcraft` skill), FFmpeg |

- `--style karaoke`: a colour sweeps over each word on its time. `--style pop`: each word appears on its time with a small bounce. The see-through clip supports only `pop`, and its pop runs about 1 s from the cue start, not on word times.
- No EffectCraft? Use the burned version. The command exits 2 with that hint.
- The see-through clip is slow past about 20 cues (one render per cue).

It prints one JSON line with `passed` and `findings`. Exit 0 pass, 1 fail, 2 missing tool or bad input.

## 3. The checks

| Check | Meaning |
|---|---|
| `visible` | something is drawn at the middle of every cue |
| `safe` | the drawn text is inside the safe zone: not under the app buttons or the description |
| `lingers` | nothing is left on screen in a gap longer than 0.2 s |
| `overlap` | each cue ends before the next one starts |

The safe zone is left 10%, right 15%, top 15%, bottom 25% of the frame. These are third-party figures (not official: Google shows its numbers only as a picture, TikTok publishes none). Treat them as a safe default.

Check a file you already have:
```
uvx creator-skills captions-animate-qa <out.mp4> <file.srt> --base <video-without-captions>
uvx creator-skills captions-animate-qa <out.mov> <file.srt>
```

## 4. Fix a failure

- `safe`: the text is too long or too big. Shorten or split the cue.
- `visible`: the cue time is outside the video, or the text is empty.
- `lingers`: the cue ends late. Fix the end time.

## 5. Report

Done when the command exits 0. Report in 2 lines: style, output file, PASS/FAIL and what was changed.

Not checked: spelling, whether the words match the speech, colour contrast on busy footage, or bounce overshoot past the safe box. Watch it once on a phone.
