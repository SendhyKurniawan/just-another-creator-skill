---
name: chapters-qa
description: Write and check YouTube chapters (the timestamp list in a video description). Use when the user wants "chapters", "timestamps", "a table of contents" for a YouTube video, or a chapter list checked before upload.
---

# Chapters

Chapters let a viewer jump to the part they came for. The tool checks YouTube's rules. You find the sections and write titles worth clicking.

## 1. Find the sections

Probe the video for its length, then get the section starts. If the video is in a FilmCraft project with markers, export the markers with the `artcraft` skill. Otherwise use a transcript, the script, or the user's own timestamps.
```
uvx creator-skills probe <video>
```

## 2. Write the list

A text file, one chapter a line, in the same form as the YouTube description:
```
0:00 Intro
1:05 What you need
12:30 Step 1: the base layer
1:02:03 Q&A
```
Times are `m:ss` or `h:mm:ss`. Other text in the file (a paragraph of description) is ignored; only lines that open with a clock time count.

## 3. Check

```
uvx creator-skills chapters-qa <chapters.txt> --video <video> [--fix <out.txt>]
```
Rules (YouTube's): the first chapter is at `0:00`, at least 3 chapters, times strictly rising, each chapter at least 10 s (the last one to the end of the video), a title on each. Findings: `first`, `count`, `order`, `min_length`, `titles`, `inside` (a start past the end of the video). Chapters are named by line order. Fix the list and run again.

`--fix` writes the list back clean (`m:ss`, or `h:mm:ss` when a chapter starts after an hour) and checks that file. It does not reorder or retime anything. Exit 0 pass, 1 fail, 2 for bad input or a missing tool.

Paste the passing list at the top of the video description in YouTube Studio. Manual chapters replace the automatic ones.

## 4. Craft the check cannot see

- **Title by payoff**: say what the viewer gets ("Fix the echo"), not what happens ("Part 3").
- **Short**: about 2-5 words, so it fits on the progress bar.
- **Cut on the topic change**, not in the middle of a sentence. Start each chapter 1-2 s before the new topic.
- **Even sizes**: if one chapter is 40 minutes and the rest 2, split the long one.
- **Consistent**: same case and tone on every title.

## 5. Report

Done when `chapters-qa` exits 0. Report in 2 lines: number of chapters, PASS/FAIL, and the final list.

Not checked: whether the times match the real topic changes or the titles are good. Scrub to each start and look.
