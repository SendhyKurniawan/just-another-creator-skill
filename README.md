# creator-skills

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
