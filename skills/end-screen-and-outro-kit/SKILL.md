---
name: end-screen-and-outro-kit
description: Get a YouTube video ready for end screens: long enough, an outro of the right length, empty quiet slots for the elements. Use when the user wants an "end screen", an "outro", "end card", "outro with space for subscribe and next video", or to check a video ends right.
---

# End screen and outro kit

YouTube puts clickable elements (next video, playlist, subscribe) on top of the last seconds of a video. They only work if the video ends in the right shape. The tool checks the measurable part and can add a plain outro. You make it good.

## 1. The rules

Official, from https://support.google.com/youtube/answer/6388789:
- The video is at least 25 s long.
- Elements show only in the last 5 to 20 s.
- Up to 4 elements on a 16:9 video.
- Not available for videos made for kids.

The page names no safe area. The tool's slot layout (two video boxes, one subscribe box under the middle) and its "quiet" limits are this project's own choice, not YouTube rules.

## 2. Check a video you made

```
uvx creator-skills end-screen-qa <video> --outro-start <seconds>
```
`--outro-start` is the second where your outro begins. Output: `passed` and `findings`: `length` (25 s), `outro` (5 to 20 s to the end), `quiet` (the slots are flat and still; the finding names the busy ones). Exit 0 pass, 1 fail, 2 for bad input or a missing tool.

If `quiet` fails, move text, logos and motion out of the slot boxes, or make the background flat there.

## 3. Add a plain outro

```
uvx creator-skills end-screen-build <video> --out <out.mp4> [--seconds 10]
```
It appends a flat dark outro (silent if the video has sound) and runs the check with the outro start at the old end. `--seconds` is 5 to 20. Uses FFmpeg. If the video is under 25 s with the outro, `length` fails: lengthen the video.

## 4. Optional: a designed outro

For an animated outro (logo, music bar, channel art), make it live in EffectCraft with the `artcraft` skill, export it, append it to the video in FilmCraft or FFmpeg, then run `end-screen-qa`. Leave the slot boxes plain.

## 5. What to say and show

- Tell the viewer what to click: "next video on the left, subscribe below".
- Keep the voice or music going for the whole outro so it does not feel cut off.
- Match the outro's colours to the video.

## 6. Add the elements

The tool cannot add end screen elements. The user does it in YouTube Studio: video, Editor, End screen, then drops each element on a slot.

## 7. Report

Done when `end-screen-qa` exits 0. Report in 2-3 lines: outro length, PASS/FAIL, and that the elements still need to be added in Studio.

Not checked: whether the outro is good, or whether the picture looks right under the elements. Look at it.
