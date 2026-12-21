# creator-skills

Site: https://sendhykurniawan.github.io/creator-skills/

Agent skills for creator work that **prove their own output**. Every skill ships with a check that runs on the real file, with no AI, so "done" means the file passes, not that the model says so.

Works with the free, open-source [ArtCraft](https://github.com/storytold) apps (FilmCraft, EffectCraft, PhotoCraft, VectorCraft: Adobe-style, Apache-2.0) and falls back to FFmpeg when they are not installed.

## Skills

| Skill | What it does | Check |
|---|---|---|
| `artcraft` | How to drive the ArtCraft apps: MCP setup, live vs headless, ground rules, troubleshooting | — |
| `export-qa` | Is this export ready for Shorts / TikTok / Reels / YouTube? Finds and fixes size, fps, length, codec and audio problems | `creator-skills export-qa` |
| `loudness-qa` | Is the sound too quiet, too loud or clipping? Checks LUFS, true peak and loudness range, and can make a normalized copy | `creator-skills loudness-qa` |
| `subtitle-cutting` | Are the captions easy to read on a phone? Checks line length, lines, reading speed and timing, rewraps long cues, and burns captions into the video | `creator-skills subtitles-qa`, `creator-skills burn-in` |
| `shorts-vertical` | Turn a 16:9 video into a 9:16 Short / TikTok / Reel: crops where you point it, scales to the platform size, then checks the result | `creator-skills vertical` |
| `highlight-reel` | Join the best moments of a long video into one short clip from a list of time ranges, then check the result | `creator-skills reel` |
| `silence-cut` | Cut the dead air out of talking video, then check no long pause is left | `creator-skills silence-cut`, `creator-skills silence-qa` |
| `chapters-qa` | Write and check YouTube chapters (the timestamp list in a description) | `creator-skills chapters-qa` |
| `end-screen-and-outro-kit` | Check a video ends right: outro length and empty, quiet slots for end screen elements | `creator-skills end-screen-qa`, `creator-skills end-screen-build` |
| `animated-captions` | Word pop or karaoke captions for vertical video, burned in or as a see-through clip | `creator-skills captions-animate`, `creator-skills captions-animate-qa` |
| `music-ducking-qa` | Music sits under the voice while someone talks and comes back up in the pauses | `creator-skills ducking-qa`, `creator-skills duck` |
| `audio-cleanup-qa` | Finds and fixes noise, mains hum, clipping and DC offset, and proves the voice was not hurt | `creator-skills cleanup-qa` |
| `thumbnail-pack` | Make and check YouTube thumbnails, with variants for A/B tests | `creator-skills thumbnail-qa`, `creator-skills thumbnail` |
| `channel-art` | YouTube banner, Twitch profile banner, offline screen and panels at the right size and safe area | `creator-skills channel-art-qa`, `creator-skills channel-art` |
| `emote-pack` | One square image to a spec-correct Twitch emote or sub-badge set | `creator-skills emote-pack`, `creator-skills emote-qa` |
| `lower-third-pack` | Name-and-title lower thirds as transparent clips, one or a guest list from a CSV | `creator-skills lower-third`, `creator-skills lower-third-qa` |
| `stream-scenes-kit` | OBS stinger transitions, looping starting soon / BRB / ending screens, follow and sub alerts | `creator-skills stinger`, `creator-skills scene`, `creator-skills alert` |

## Install

1. Copy the folders you want from `skills/` into `~/.claude/skills/` (or your agent's skills folder).
2. Install [uv](https://docs.astral.sh/uv/). Skills call the checker with `uvx`; before the PyPI release use:
   ```
   uvx --from git+https://github.com/SendhyKurniawan/creator-skills creator-skills doctor
   ```
3. Have ArtCraft (FilmCraft) or FFmpeg installed. `creator-skills doctor` shows what it found.

## Use the checker directly

```
creator-skills export-qa video.mp4 --target youtube-shorts
creator-skills targets
creator-skills probe video.mp4
```
One JSON line out. Exit 0 pass, 1 fail, 2 missing tool or bad input.

## Develop

```
uv sync
uv run python tools/verify.py   # lint, layer check, tests on generated clips, smoke run
```
Design: `docs/foundation.md`. Credits: `THIRD_PARTY_NOTICES.md`. License: MIT.
