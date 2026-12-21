---
name: emote-pack
description: Turn one square image into a spec-correct Twitch emote set (112/56/28 px) or sub-badge set (72/36/18 px) and check it. Use when a streamer or VTuber wants emotes or badges made from art, or wants a folder of emote files checked for size, PNG, transparency and file size.
---

# Emote pack

The tool resizes and checks. You judge whether the art still reads when tiny.

## Numbers are not confirmed

The sizes and byte limits are third-party figures (emote 1 MB, badge 25 KB). Twitch's own pages could not be read. Tell the user to confirm them on the Twitch upload screen before they rely on a pass.

## 1. Check the source art

Needs a square image, at least 112 px, with a transparent background (RGBA PNG). If the background is solid, cut it out first. This is app work: use the `artcraft` skill to drive PhotoCraft (`layer.removeBackground`, then `image.trim` and `image.canvasSize` to square it) and save an RGBA PNG.

Art that reads at 28 px: one bold shape, thick outline, three or four flat colours, a big face or one big word. Thin lines, small text and soft gradients turn to mud.

## 2. Build and check

```
uvx creator-skills emote-pack <source.png> --kind twitch-emote --out <folder>
uvx creator-skills emote-pack <source.png> --kind twitch-badge --out <folder>
```
It checks the source first and builds nothing if the source fails (`square`, `min-size`, `alpha`). Then it writes `<name>-<size>.png` per size (PhotoCraft when installed, FFmpeg otherwise) and checks the set. Output: `passed`, `findings`. Exit 0 pass, 1 fail, 2 bad input or a missing tool.

Check hand-made files with:
```
uvx creator-skills emote-qa <folder> --kind twitch-emote
```
Files must end in `-<size>.png`, for example `wave-112.png`.

Fixes by finding: `sizes` supply exactly the three sizes; `alpha` re-export as RGBA PNG (a palette PNG reads as no alpha); `bytes` fewer colours or simpler art.

## 3. Look at the smallest one

Read the smallest PNG (`-28.png` or `-18.png`) as an image. If you cannot tell what it is, simplify the art and build again.

Not covered: animated GIF emotes, YouTube membership emoji, Discord emoji (no confirmed limits).
