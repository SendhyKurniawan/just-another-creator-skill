---
name: subtitle-cutting
description: Cut, check and burn in subtitles (SRT) so they are easy to read on a phone: line length, number of lines, reading speed, cue length and timing. Use when the user adds captions or subtitles, has an .srt file, asks for "open captions", "burn in subtitles", "captions too long" or "fix the subtitle timing".
---

# Subtitle cutting

Most short-form videos are watched with the sound off. A caption only works if the viewer can read it before it goes away. Good cutting means short lines, one idea per cue, and timing that follows the speech.

## 1. Get an SRT

Use the SRT the user has. If they only have the video, make a first draft from the transcript in FilmCraft and export it as SRT. Drive the app with the `artcraft` skill. Treat an automatic transcript as a draft: names, numbers and slang are often wrong.

## 2. Run the check

```
uvx creator-skills subtitles-qa <file.srt> --target <name>
```
It prints one JSON line with `passed` and `findings`. Each finding has `check`, `ok`, `expected`, `actual` (names the worst cue) and `fix`. Exit 0 pass, 1 fail, 2 for a broken file or bad input.

| Check | Limit (default; a target may override it, see `targets`) | Why |
|---|---|---|
| `line_length` | 42 chars a line (32 on 9:16 targets) | longer lines cross the face or the edge on phones |
| `lines` | 2 lines a cue | three lines cover too much of the picture |
| `reading_speed` | 17 chars a second | faster cues are gone before people finish reading |
| `duration` | 0.8 to 7 s a cue | shorter flashes; longer feels stuck |
| `timing` | in order, no overlap | overlapping cues stack or flicker |

## 3. Fix

Layout problems (`line_length`, `lines`) can be fixed by the tool:
```
uvx creator-skills subtitles-qa <file.srt> --target <name> --fix <fixed.srt>
```
It rewraps each cue to the line width and splits long cues, sharing the time by text length. Then it checks the new file. It never changes the words.

The rest needs judgment, so do it by hand in the SRT or in the app:
- **reading_speed**: cut filler words ("you know", repeated starts). Keep the meaning, not every word. Or give the cue time from a pause next to it.
- **duration**: merge a very short cue into its neighbour; split a long one at a natural pause.
- **timing**: end each cue before the next one starts. Move both edges to the speech.

Cutting craft the check cannot see:
- Break lines and cues where you would pause when speaking: after a comma, before "and", "but", "so". Never split a name, a number and its unit, or an article from its noun.
- One sentence per cue where possible. A cue should start when the speech starts, not early.
- Bottom-heavy is easier to read: if one line is longer, make it the lower one.

## 4. Burn in (open captions)

Only when the user wants the text drawn into the picture (for Shorts, TikTok and Reels, where caption files often get ignored). Check first, then:
```
uvx creator-skills burn-in <video> <fixed.srt> --out <out.mp4>
```
It uses FilmCraft when it is installed and falls back to FFmpeg. It prints `{"file": ...}`. For vertical video, keep the captions above the bottom fifth of the frame, where the app buttons and the description sit. If the default spot is too low, set the caption style margin in the app (see the `artcraft` skill) and export from there.

## 5. Re-check and report

Done only when `subtitles-qa` exits 0 and, after burn-in, `uvx creator-skills export-qa <out.mp4> --target <name>` also exits 0. Report in 2-3 lines: target, the checks that failed before and what was changed, PASS/FAIL.

Not checked: spelling, whether the text matches the speech, and whether the burned-in text is hidden by the platform's buttons. Watch the first seconds on a phone.
