<div align="center">

# just-another-creator-skill

**AI agent skills for YouTubers, TikTokers and Twitch streamers that prove their own output.**

[![CI](https://github.com/SendhyKurniawan/just-another-creator-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/SendhyKurniawan/just-another-creator-skill/actions/workflows/ci.yml)
[![Pages](https://github.com/SendhyKurniawan/just-another-creator-skill/actions/workflows/pages.yml/badge.svg)](https://sendhykurniawan.github.io/just-another-creator-skill/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
[![Stars](https://img.shields.io/github/stars/SendhyKurniawan/just-another-creator-skill?style=flat)](https://github.com/SendhyKurniawan/just-another-creator-skill/stargazers)

[Website](https://sendhykurniawan.github.io/just-another-creator-skill/) ·
[Skills](#skills) ·
[Quick start](#quick-start) ·
[Roadmap](#roadmap) ·
[Contributing](CONTRIBUTING.md)

</div>

Every skill comes with a check that measures the real file, with no AI in the check. A job is done when the file passes, not when the model says it is done.

## Contents

- [Why](#why)
- [Quick start](#quick-start)
- [Skills](#skills)
- [The checker](#the-checker)
- [Roadmap](#roadmap)
- [Develop](#develop)
- [Star history](#star-history)
- [Credits](#credits)

## Why

An AI agent can export a video, cut a Short or make an emote. It can't see whether the result is right: wrong size, too quiet, captions off screen, a file too big for Twitch. So each skill has two parts:

1. **`skills/<name>/SKILL.md`**: what to make and what "good" means, written for the agent.
2. **A `creator-skills` command**: measures the file against the platform's rules and prints one JSON line. The agent fixes things until the check passes.

```mermaid
flowchart LR
  A[You ask the agent] --> B[Agent makes the file<br/>ArtCraft or FFmpeg]
  B --> C{creator-skills check}
  C -- pass --> D[Done]
  C -- fail + fix hint --> B
```

The work runs in the free, open-source [ArtCraft](https://github.com/storytold) apps (FilmCraft, EffectCraft, PhotoCraft, VectorCraft). When they are not installed, FFmpeg does it.

## Quick start

You need [uv](https://docs.astral.sh/uv/), plus ArtCraft or FFmpeg.

```sh
# 1. Install the checker. It adds the `creator-skills` command.
uv tool install git+https://github.com/SendhyKurniawan/just-another-creator-skill

# 2. See which apps it found
creator-skills doctor
```

3. Copy the skill folders you want from [`skills/`](skills/) into `~/.claude/skills/` (or your agent's skills folder). Always copy `artcraft` too: the other skills use it to drive the apps.
4. Ask your agent in plain words: "make this a vertical Short", "is my audio too quiet for YouTube?", "turn this art into Twitch emotes".

## Skills

### Video

| Skill | What it does | Commands |
|---|---|---|
| [`export-qa`](skills/export-qa/SKILL.md) | Is this export ready for Shorts, TikTok, Reels or YouTube? Finds and fixes size, fps, length, codec and audio problems | `export-qa` |
| [`shorts-vertical`](skills/shorts-vertical/SKILL.md) | Turns a 16:9 video into a 9:16 Short, TikTok or Reel, with a fixed focus or a moving track | `vertical`, `track`, `track-qa` |
| [`highlight-reel`](skills/highlight-reel/SKILL.md) | Joins the best moments of a long stream or podcast into one clip from a list of time ranges | `reel` |
| [`transcribe-moments`](skills/transcribe-moments/SKILL.md) | Transcribes a video, ranks its best moments and cuts each one on clean sentence edges | `transcribe`, `moments`, `shape` |
| [`silence-cut`](skills/silence-cut/SKILL.md) | Cuts the dead air out of talking video, then checks no long pause is left | `silence-cut`, `silence-qa` |
| [`scenes`](skills/scenes/SKILL.md) | Finds the shot boundaries in a long recording and writes them as a cut list | `scenes` |
| [`chapters-qa`](skills/chapters-qa/SKILL.md) | Writes and checks YouTube chapters (the timestamp list in a description) | `chapters-qa` |
| [`end-screen-and-outro-kit`](skills/end-screen-and-outro-kit/SKILL.md) | Checks the outro length and the empty, quiet slots for end screen elements | `end-screen-qa`, `end-screen-build` |

### Captions

| Skill | What it does | Commands |
|---|---|---|
| [`subtitle-cutting`](skills/subtitle-cutting/SKILL.md) | Captions easy to read on a phone: line length, lines, reading speed, timing. Rewraps and burns them in | `subtitles-qa`, `burn-in` |
| [`animated-captions`](skills/animated-captions/SKILL.md) | Word-pop or karaoke captions for vertical video, kept in the safe zone | `captions-animate`, `captions-animate-qa` |

### Audio

| Skill | What it does | Commands |
|---|---|---|
| [`loudness-qa`](skills/loudness-qa/SKILL.md) | Checks LUFS, true peak and loudness range, and makes a normalized copy | `loudness-qa` |
| [`music-ducking-qa`](skills/music-ducking-qa/SKILL.md) | Music sits under the voice and comes back up in the pauses | `ducking-qa`, `duck` |
| [`audio-cleanup-qa`](skills/audio-cleanup-qa/SKILL.md) | Finds and fixes noise, mains hum, clipping and DC offset without hurting the voice | `cleanup-qa` |

### Graphics

| Skill | What it does | Commands |
|---|---|---|
| [`thumbnail-pack`](skills/thumbnail-pack/SKILL.md) | Makes and checks YouTube thumbnails, with variants for A/B "Test and compare" | `thumbnail`, `thumbnail-qa` |
| [`channel-art`](skills/channel-art/SKILL.md) | YouTube banner, Twitch banner, offline screen and panels at the right size and safe area | `channel-art`, `channel-art-qa` |
| [`emote-pack`](skills/emote-pack/SKILL.md) | One square image to a Twitch emote set (112/56/28 px) or sub-badge set (72/36/18 px) | `emote-pack`, `emote-qa` |
| [`lower-third-pack`](skills/lower-third-pack/SKILL.md) | Name-and-title lower thirds as transparent clips, one or a whole guest list from a CSV | `lower-third`, `lower-thirds`, `lower-third-qa` |

### Live streaming

| Skill | What it does | Commands |
|---|---|---|
| [`stream-scenes-kit`](skills/stream-scenes-kit/SKILL.md) | OBS stingers, looping starting soon / BRB / ending screens, follow and sub alerts | `stinger`, `scene`, `alert` and their `-qa` checks |

### Tools

| Skill | What it does | Commands |
|---|---|---|
| [`artcraft`](skills/artcraft/SKILL.md) | How the agent drives the ArtCraft apps: MCP setup, live vs headless, troubleshooting | `doctor` |

## The checker

You can run every check yourself, without an agent:

```sh
creator-skills export-qa video.mp4 --target youtube-shorts
creator-skills loudness-qa video.mp4 --target youtube-1080p --fix fixed.mp4
creator-skills targets        # youtube-shorts, tiktok, instagram-reels, youtube-1080p, youtube-4k
creator-skills --help         # all commands
```

Each command prints one JSON line. Exit code `0` = pass, `1` = fail, `2` = missing tool or bad input. A 16:9 clip checked as a Short:

```json
{"target": "youtube-shorts", "passed": false, "findings": [
  {"check": "resolution", "ok": false, "expected": "1080x1920", "actual": "1920x1080", "fix": "scale or crop to 1080x1920"},
  {"check": "fps", "ok": true, "expected": "23.976 | 24 | 25 | 29.97 | 30 | 50 | 59.94 | 60", "actual": "30", "fix": ""}
]}
```

(Shortened. The real output also lists duration, codec and audio.)

- **Backends.** Each command uses the ArtCraft app CLI when it is installed and falls back to FFmpeg. `creator-skills doctor` shows what it found. To use another copy, set `CREATOR_SKILLS_FFMPEG`, `CREATOR_SKILLS_FFPROBE` or `CREATOR_SKILLS_<APP>_CLI`.
- **Platform numbers.** Sizes, limits and loudness targets come from platform docs where they exist. Where a platform publishes none, the skill says the number is third-party or a best guess.

## Roadmap

From checks to a creative editor: you give a video, you get finished, platform-ready videos back. You approve at checkpoints, or pass `--auto` and let the agent choose. Full plan: [`docs/roadmap.md`](docs/roadmap.md).

```mermaid
flowchart TB
  P0["<b>Phase 0 · done</b><br/>19 skills: checks and exact builds<br/>export, loudness, captions, vertical, reel,<br/>thumbnails, emotes, channel art, OBS kit"]
  P1["<b>Phase 1 · done</b><br/>Understand the footage<br/>transcribe · moments · shape · track · scenes"]
  P2["<b>Phase 2 · next</b><br/>The pipeline<br/>project folder + plan.json · make shorts · make reel<br/>checkpoints and --auto · style file · revise"]
  P3["<b>Phase 3</b><br/>Creative picture and sound<br/>layout · zoom · transitions · beats · look<br/>sfx · music · overlay · b-roll · hook"]
  P4["<b>Phase 4</b><br/>Package and learn<br/>best-frame thumbnails · pack all platforms<br/>meta-qa · learn-style · make talking-head / podcast-clips"]
  P0 --> P1 --> P2 --> P3 --> P4

  classDef done fill:#1f6f43,stroke:#7ee2a8,color:#fff
  classDef next fill:#0b5cad,stroke:#7cc4ff,color:#fff
  classDef later fill:#2a2f3a,stroke:#6b7385,color:#fff
  class P0,P1 done
  class P2 next
  class P3,P4 later
```

```mermaid
pie showData
  title Commands built vs planned
  "Built" : 40
  "Planned" : 21
```

Ideas and votes are welcome in [Issues](https://github.com/SendhyKurniawan/just-another-creator-skill/issues).

## Develop

```sh
uv sync
uv run python tools/verify.py   # lint, layer check, tests on generated clips, smoke run
```

- Tests run on clips and images made at test time, never real footage. CI runs on Ubuntu and Windows.
- Code layers import only downward: `domain` → `core` (pure rules) → `adapters` (all I/O) → `cli`.
- Website: `site/` is generated. Edit `tools/build_site.py`, then run `uv run python tools/build_site.py`. GitHub Pages deploys it on push.
- Design: [`docs/foundation.md`](docs/foundation.md), decisions in [`docs/adr/`](docs/adr/), terms in [`GLOSSARY.md`](GLOSSARY.md).
- Working with Claude Code: [`CLAUDE.md`](CLAUDE.md) holds the rules, and `.claude/` has the edit hook and a `verify-creator-skills` skill that runs the commands end to end.

See [CONTRIBUTING.md](CONTRIBUTING.md) to add a skill or fix a check.

## Star history

<a href="https://star-history.com/#SendhyKurniawan/just-another-creator-skill&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=SendhyKurniawan/just-another-creator-skill&type=Date&theme=dark" />
    <img alt="Star history chart" src="https://api.star-history.com/svg?repos=SendhyKurniawan/just-another-creator-skill&type=Date" />
  </picture>
</a>

## Credits

ArtCraft apps by storytold (Apache-2.0). FFmpeg. Full list in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). MIT licensed, see [`LICENSE`](LICENSE).
