---
name: shorts-vertical
description: Turn a landscape (16:9) video into a vertical 9:16 short for YouTube Shorts, TikTok or Instagram Reels by cropping it, then check it against the platform. Use when the user wants a "vertical version", "make it a Short/Reel/TikTok", "crop to 9:16", or reframes a horizontal clip for phones.
---

# Shorts vertical

A vertical crop keeps about a third of a 16:9 frame. The craft is picking which third: the subject, the action, the face that is talking. The tool does the maths and the render. You choose where the crop sits.

## 1. Look before you crop

Probe the source and watch it once:
```
uvx creator-skills probe <video>
```
Find where the subject sits across the frame for most of the clip. Write it as a **focus** from 0 (left edge) to 1 (right edge): 0.5 is the centre, 0.3 is a speaker just left of centre.

If the subject stays put, one focus is enough. If it moves across the frame, write a **track**: look at frames (for example at the start, at each move, at the end), and write one `TIME FOCUS` line per key. Time is seconds or `m:ss`; `#` starts a comment; times must rise and stay inside the clip.
```
# pan from the speaker to the guest
0    0.3
4.5  0.3
6    0.75
```
For a still camera with one moving subject, let the tool draft the track, then check it by eye:
```
uvx creator-skills track <video> --out track.txt [--every 0.5] [--max-speed 0.5]
uvx creator-skills track-qa track.txt --max-speed 0.5
```
`--every` is seconds between samples; `--max-speed` is the fastest the focus may move, in frame widths a second. It follows whatever differs from the median frame, so a panning camera or several movers gives a wandering track: fix those keys by hand. Exit 0 pass, 1 too fast, 2 bad input.

The crop holds before the first key and after the last, and moves in a straight line between keys. To switch fast, put two keys close together.

## 2. Crop and check

```
uvx creator-skills vertical <video> --target <name> --out <out.mp4> [--focus 0.5 | --track track.txt]
```
Targets: `youtube-shorts`, `tiktok`, `instagram-reels` (see `uvx creator-skills targets`). It uses FilmCraft when it is installed and falls back to FFmpeg. It prints the export check of the new file: `passed`, `findings`, plus `crop` (box size `w`, `h` and the `keys` it used, each `t`, `x`, `y` in source pixels). Exit 0 pass, 1 fail, 2 for bad input or a missing tool.

A failed finding is about the source, not the crop: `duration` (cut the clip shorter), `fps` (re-export the source at a listed rate), `audio` (add a sound track).

## 3. Craft the check cannot see

- **Headroom**: keep the eyes about one third down the frame. Don't cut off the chin or the top of the head.
- **Look room**: if the subject looks or moves to one side, give that side more space. Set the focus a little away from the face, toward where they look.
- **Safe zones**: the bottom fifth (caption, buttons) and a strip on the right (like, share) are covered by the app. Keep faces and on-screen text out of them.
- **Text in the source**: titles, scores or charts across the full 16:9 width will be cut. Rebuild them for the vertical frame, or pick a focus that keeps the part that matters.
- **Sharpness**: a 1080p source cropped to 9:16 is upscaled about 1.8x. Use a 4K source when there is one.

Captions go on after the crop, never before, or they get cut. Use the `subtitle-cutting` skill on the vertical file.

## 4. Report

Done when `vertical` exits 0 and you have watched the start, middle and end of the output. Report in 2-3 lines: target, the focus you chose and why, PASS/FAIL.

Not checked: whether the subject is in the frame. The tool cannot see the picture. Look at it.
