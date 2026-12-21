---
name: thumbnail-pack
description: Make and check a YouTube thumbnail (video, Shorts or podcast), with 2-3 variants for the A/B "Test and compare" feature. Use when the user wants a thumbnail made, resized or checked, asks for thumbnail size or specs, or wants variants to test.
---

# Thumbnail pack

The tool crops and scales a picture into a file YouTube accepts, and checks the numbers. You judge the picture. To make the picture itself (cut-out, text, glow), drive PhotoCraft with the `artcraft` skill, then come back here for the final fit and the check.

## 1. The spec

Source: https://support.google.com/youtube/answer/72431 (checked 2026-12-21).

| Kind (`--kind`) | Ratio | Official size | Minimum |
|---|---|---|---|
| `video` (default) | 16:9 | 3840x2160 | 640 px wide |
| `shorts` | 9:16 | 2160x3840 | 640 px high |
| `podcast` | 1:1 | square | 640 px wide |

JPG or PNG, 50 MB at most. The page names no safe zone. The build default is 1920 px wide: sharp enough and small. Use `--width 3840` for the full size.

## 2. Build

```
uvx creator-skills thumbnail <image> --out <thumb.jpg> [--kind video] [--width 1920] [--focus 0.5]
```
It crops the largest area of the right ratio, scales it (PhotoCraft when installed, FFmpeg otherwise), then checks the new file. `--focus` 0..1 moves the crop along the free side: 0 = left or top, 1 = right or bottom. Pick it so the face and the subject stay in. Never upscale a small source: get a bigger one.

## 3. Check

```
uvx creator-skills thumbnail-qa <file> [--kind video]
```
Output: `passed` and four `findings`: `format`, `ratio`, `min_size`, `file_size`. Exit 0 pass, 1 fail, 2 bad input or a missing tool. Each failed finding has a `fix`.

## 4. Variants for A/B

YouTube tests up to 3 thumbnails (https://support.google.com/youtube/answer/16391400). Make 2-3 that differ in one clear thing: the face, the text, or the colour. Build each with `thumbnail` (another source, or another `--focus`), name them `a`, `b`, `c`, and run `thumbnail-qa` on each. Two thumbnails that look alike teach nothing.

## 5. Craft the check cannot see

Open the file at the size of a phone feed (about 168 px wide) and look.
- **Subject**: one clear subject, a face with a readable expression fills a third of the frame.
- **Text**: 3-4 words, large, high contrast against its background. If you cannot read it small, cut words.
- **Corner**: the video length badge covers the bottom-right corner. Keep text and faces out of it (common practice, not an official rule).
- **Not a copy of the title**: the thumbnail adds a hook; the title says the topic.
- **Brand**: same fonts, colours and logo spot as the channel's other thumbnails.

## 6. Report

Done when `thumbnail-qa` exits 0 for every variant and you checked the small-size look. Report in 2-3 lines: kind, size, bytes, PASS/FAIL per variant.

Not checked: legibility, contrast, face position and the timestamp corner. The tool reads numbers, not pictures.
