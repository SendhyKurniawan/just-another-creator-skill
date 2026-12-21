---
name: scenes
description: Find the shot boundaries (hard cuts) in a long recording and write them as a cut list. Use when the user wants to "find the scenes", "split this recording at the cuts", "list the shots", "detect scene changes", or needs a cut list for highlight-reel from a stream VOD, wedding, course or screen recording.
---

# Scenes

A long recording is hard to cut by eye. The tool finds where the picture changes, writes one shot a line, and you pick the shots worth keeping.

## 1. Is it the right video?

Hard cuts only: edited video, multi-camera, a recording with scene switches. A slow fade, a single static camera or a screen recording where little changes gives few or no cuts. Flashes and fast motion give false cuts.

## 2. Find the shots

```
uvx creator-skills scenes <video> --out <shots.txt> [--threshold 0.3] [--min-shot 1.0]
```
Output: JSON with `count` and `shots` (start, end in seconds). `shots.txt` is one `START END` a line. FilmCraft detects first when it is installed, FFmpeg's scene filter otherwise. Exit 0 on success, 2 for bad input or a missing tool. No cut found is still exit 0, with one shot.

| Setting | Default | Change when |
|---|---|---|
| `--threshold` | 0.3 | Lower toward 0.15 for soft cuts (dissolves, similar shots). Raise toward 0.5 if flashes or fast motion give false cuts. |
| `--min-shot` | 1.0 s | A cut that would leave a shot shorter than this is dropped. Raise to ignore flicker. |

## 3. Use the list

Open `shots.txt`, delete the shots you do not want, and give it to `highlight-reel`:
```
uvx creator-skills reel <video> --cuts <shots.txt> --target <name> --out <reel.mp4>
```
Keep the shots in time order; `reel` refuses overlap and shots under 0.5 s.

## 4. Craft the check cannot see

- **Wrong cuts**: a camera flash or a fast pan can be read as a cut. Scan the list against the video.
- **Missed cuts**: two similar shots join with a low score. Lower `--threshold` and run again.
- **Which shots matter**: the tool finds boundaries, not good moments. You choose.

## 5. Report

Done when `scenes` exits 0 and you scanned the list. Report in 2-3 lines: settings, shot count, which shots you keep.

Not checked: that every cut is a real scene change, and whether a shot is worth keeping.
