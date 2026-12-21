---
name: lower-third-pack
description: Make name-and-title lower thirds as transparent clips, one or a whole guest list from a CSV, and check them. Use when the user wants a "lower third", "name tag", "name and title on screen", "guest names", "caption plate", or a clip with a see-through background to lay over video.
---

# Lower third pack

A lower third is the name and title bar in the bottom left of the picture. Here it is a clip with a see-through background (alpha) that you lay over the video in the editor. The tool renders it and checks the measurable part. You make it good.

## 1. What good looks like

- Short. A name and a job title, not a sentence.
- On screen 4 to 8 s (this project's rule of thumb, not a platform rule).
- Inside the safe area: the centre 90% of the frame (house rule; EBU R 95 names a graphics safe area, YouTube names none).
- Text stays inside the plate. Long names are the usual failure.
- Placed where it does not cover the speaker's face.

## 2. One lower third

```
uvx creator-skills lower-third --name "Ada Lovelace" --title "Analyst" --out ada.mov [--format prores|webm]
```
EffectCraft renders it (its built-in Lower Third, background removed). Without EffectCraft, FFmpeg draws a plain bar. Then it checks the clip. Output: `passed` and `findings`: `alpha` (real alpha, clear at frame 0), `duration` (4 to 8 s), `safe` (inside the safe area), `fit` (text inside the plate). Exit 0 pass, 1 fail, 2 bad input or tool missing.

If `fit` fails, shorten the name or title.

## 3. A whole guest list

```
uvx creator-skills lower-thirds guests.csv --out clips/ [--format prores|webm]
```
The CSV has a header line `name,title`. One clip per row, named `01-ada-lovelace.mov`. Each clip is checked, and the batch is checked too: one clip per row, no repeated rows, same length. Fix the rows the report names, then run again.

## 4. Check a clip you made

```
uvx creator-skills lower-third-qa clip.mov --empty empty.mov
```
`empty.mov` is the same template rendered with empty text. It shows where the plate is.

## 5. Which format

- `prores` (`.mov`, ProRes 4444): Premiere, DaVinci Resolve, Final Cut. Large: about 15 to 55 MB a clip, so a 50-guest list is gigabytes.
- `webm` (VP9 with alpha): OBS and web pages. Small. Not every editor reads the alpha; check it in yours.

## 6. Make it your own

The look (colours, font, motion) is the EffectCraft template. To restyle it, edit the Lower Third live with the `artcraft` skill. This tool does not change the look.

## 7. Report

Done when the command exits 0. Report in 2-3 lines: how many clips, format, PASS/FAIL per clip, and the folder.

Not checked: whether the clip looks good, whether it covers a face, whether your editor reads the alpha. Look at it over real footage.
