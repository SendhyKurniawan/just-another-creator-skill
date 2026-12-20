---
name: export-qa
description: Check an exported video against a platform's delivery target (YouTube Shorts, TikTok, Instagram Reels, YouTube 1080p/4K) before upload, and fix what fails. Use after any video export, or when the user asks "is this ready to upload", "check my export", or names a platform for a finished video.
---

# Export QA

A video that looks fine in the editor can still be rejected, cropped or squashed by the platform. Check the file itself before every upload.

## 1. Pick the target

`uvx creator-skills targets` lists them. Map the user's words:
- "short", "shorts", "vertical" + YouTube → `youtube-shorts`; TikTok → `tiktok`; Reels / Instagram → `instagram-reels`
- normal YouTube upload → `youtube-1080p` (or `youtube-4k` when the source is 4K)

Several platforms named → check against each one. None named and you cannot tell → ask once.

## 2. Run the check

```
uvx creator-skills export-qa <file> --target <name>
```
It prints one JSON line: `passed`, plus `findings` (each with `check`, `ok`, `expected`, `actual`, `fix`). Exit 0 = pass, 1 = fail, 2 = no backend or bad input (run `uvx creator-skills doctor` and read the `artcraft` skill).

Checks: `resolution`, `fps`, `duration`, `video_codec`, `audio`.

## 3. Fix what failed, at the source

Fix it in the edit and export again. Don't patch the exported file, unless the user has no project file.

| Failed | Usual cause | Fix in the editor (drive it with the `artcraft` skill) |
|---|---|---|
| resolution | sequence or export preset is 16:9 for a vertical target | make a 1080x1920 sequence; reframe the subject, don't stretch. Crop/scale only, never non-uniform scale |
| fps | footage rate leaked into the export (15, 12, variable rate) | set the sequence to a listed rate (30 is safest); export at constant frame rate |
| duration | over the platform cap | trim the slowest part. Don't speed it up: sped-up voices hurt retention |
| video_codec | ProRes/DNxHR master sent for upload | export a delivery copy as H.264 (keep the master) |
| audio | no audio track, or an MP3/PCM track in MP4 | add music or room tone; export audio as AAC. Platforms push silent videos down and some reject them |

FFmpeg fallback, only when there is no project to re-export:
- fps: `ffmpeg -i in.mp4 -r 30 -c:a copy out.mp4`
- silent track: `ffmpeg -i in.mp4 -f lavfi -i anullsrc=r=48000:cl=stereo -shortest -c:v copy -c:a aac out.mp4`
- delivery codec: `ffmpeg -i in.mov -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k out.mp4`

## 4. Re-check and report

Run the check again on the new file. Report in 2-3 lines: the target, PASS/FAIL, and what you changed. Done only when the check exits 0.

What this does not check yet: loudness (use the `loudness-qa` skill), safe zones under platform buttons, and whether the content is any good.
