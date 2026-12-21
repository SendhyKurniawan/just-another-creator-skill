---
name: channel-art
description: Make and check channel art: YouTube banner, Twitch profile banner, Twitch offline screen, Twitch panels. Use when the user wants a banner, offline screen or panel image made, resized or checked, or asks for channel art size, safe area or file limits.
---

# Channel art

The tool crops and scales a picture to a kind's size and checks the numbers. You judge the picture. To make the picture itself (artboard, layers, text), drive PhotoCraft with the `artcraft` skill, then come back here for the final fit and the check.

## 1. The spec

Only one number is official. The rest are third-party [3P] or guesses; confirm on the upload screen and fix `data/channel_art.json` when you can.

| Kind (`--kind`) | Size | File | Source |
|---|---|---|---|
| `youtube-banner` | at least 2560x1440 (output 2560x1440) | 6 MB, JPG/PNG | minimum OFFICIAL https://support.google.com/youtube/answer/12950272 ; 16:9, 6 MB, formats [3P] |
| `twitch-banner` | 1200x480 | 10 MB, JPG/PNG/GIF | [3P] Elgato guide |
| `twitch-offline` | 1920x1080 | 10 MB, JPG/PNG/GIF | [3P] Elgato guide |
| `twitch-panel` | 320 wide, any height | 2.9 MB | width [3P]; size cap [guess] |

The Twitch Creator Camp page names no sizes (checked 2026-12-21). Safe box of the YouTube banner [3P]: 1546x423, centred in 2560x1440 (about 60% of the width, 29% of the height). TV and wide screens show the whole banner; phones and desktop show only that strip.

## 2. Build

```
uvx creator-skills channel-art <image> --kind <kind> --out <file.jpg|png> [--focus 0.5]
```
It crops the largest area of the kind's ratio (panels keep the whole image), scales it (PhotoCraft when installed, FFmpeg otherwise), then checks the new file. `--focus` 0..1 slides the crop along the free side. It never upscales: a small source fails `min_size`, so get a bigger one.

## 3. Check

```
uvx creator-skills channel-art-qa <file> --kind <kind>
```
Output: `passed`, `findings` (`format`, `ratio`, `min_size` or `exact_width`, `file_size`) and `safe_box` as `[x, y, w, h]` in pixels (null for kinds without one). Exit 0 pass, 1 fail, 2 bad input or a missing tool. Each failed finding has a `fix`.

## 4. Craft the check cannot see

The tool does not look for what sits outside the safe box: you do. Open the file, then check the `safe_box` rectangle by eye.
- **Safe box**: the name, logo, face and text all sit inside it. The rest is background that can be cut off.
- **Background**: art that continues to the edges, so a wide screen shows a full picture, not bare bars.
- **Panels**: at 320 px wide, text under about 16 px tall is hard to read. Keep one idea per panel.
- **Brand**: same colours and fonts as the thumbnails and the stream scenes.

## 5. Report

Done when `channel-art-qa` exits 0 for every file and you looked at the safe box. Report in 2-3 lines: kind, size, bytes, PASS/FAIL, and which numbers are still unconfirmed.

Not checked: what is inside or outside the safe box, legibility, contrast. The tool reads numbers, not pictures.
