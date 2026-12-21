# creator-skills

**Agent skills for YouTubers, TikTokers and Twitch streamers that prove their own output.**

Every skill comes with a check that measures the real file, with no AI in the loop. A job is done when the file passes the check, not when the model says it is done.

Site: https://sendhykurniawan.github.io/creator-skills/ · License: MIT

## Why

An AI agent can export a video, cut a Short or make an emote. It can't see whether the result is right: wrong size, too quiet, captions off screen, a file too big for Twitch. So each skill here has two parts:

1. **`skills/<name>/SKILL.md`**: what to make and what "good" means for that job, written for the agent.
2. **A `creator-skills` command**: measures the file against the platform's rules and prints one JSON line. The agent fixes things until the check passes.

The work itself runs in the free, open-source [ArtCraft](https://github.com/storytold) apps (FilmCraft, EffectCraft, PhotoCraft, VectorCraft), with FFmpeg as the fallback when they are not installed.

## Quick start

You need [uv](https://docs.astral.sh/uv/), plus ArtCraft or FFmpeg.

```sh
# 1. Install the checker (the skills call it as `uvx creator-skills`)
uv tool install git+https://github.com/SendhyKurniawan/creator-skills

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
| [`shorts-vertical`](skills/shorts-vertical/SKILL.md) | Turns a 16:9 video into a 9:16 Short, TikTok or Reel by cropping where you point, then checks it | `vertical` |
| [`highlight-reel`](skills/highlight-reel/SKILL.md) | Joins the best moments of a long stream or podcast into one short clip from a list of time ranges | `reel` |
| [`silence-cut`](skills/silence-cut/SKILL.md) | Cuts the dead air out of talking video, then checks no long pause is left | `silence-cut`, `silence-qa` |
| [`scenes`](skills/scenes/SKILL.md) | Finds the shot boundaries in a long recording and writes them as a cut list for `reel` | `scenes` |
| [`chapters-qa`](skills/chapters-qa/SKILL.md) | Writes and checks YouTube chapters (the timestamp list in a description) | `chapters-qa` |
| [`end-screen-and-outro-kit`](skills/end-screen-and-outro-kit/SKILL.md) | Makes sure a video ends right: outro length, empty and quiet slots for end screen elements | `end-screen-qa`, `end-screen-build` |

### Captions

| Skill | What it does | Commands |
|---|---|---|
| [`subtitle-cutting`](skills/subtitle-cutting/SKILL.md) | Captions that are easy to read on a phone: line length, lines, reading speed, timing. Rewraps and burns them in | `subtitles-qa`, `burn-in` |
| [`animated-captions`](skills/animated-captions/SKILL.md) | Word-pop or karaoke captions for vertical video, burned in or as a see-through clip, kept in the safe zone | `captions-animate`, `captions-animate-qa` |

### Audio

| Skill | What it does | Commands |
|---|---|---|
| [`loudness-qa`](skills/loudness-qa/SKILL.md) | Too quiet, too loud or clipping? Checks LUFS, true peak and loudness range, and makes a normalized copy | `loudness-qa` |
| [`music-ducking-qa`](skills/music-ducking-qa/SKILL.md) | Music sits under the voice while someone talks and comes back up in the pauses | `ducking-qa`, `duck` |
| [`audio-cleanup-qa`](skills/audio-cleanup-qa/SKILL.md) | Finds and fixes noise, mains hum, clipping and DC offset, and proves the fix did not hurt the voice | `cleanup-qa` |

### Graphics

| Skill | What it does | Commands |
|---|---|---|
| [`thumbnail-pack`](skills/thumbnail-pack/SKILL.md) | Makes and checks YouTube thumbnails, with variants for A/B "Test and compare" | `thumbnail`, `thumbnail-qa` |
| [`channel-art`](skills/channel-art/SKILL.md) | YouTube banner, Twitch profile banner, offline screen and panels at the right size and safe area | `channel-art`, `channel-art-qa` |
| [`emote-pack`](skills/emote-pack/SKILL.md) | One square image to a spec-correct Twitch emote set (112/56/28 px) or sub-badge set (72/36/18 px) | `emote-pack`, `emote-qa` |
| [`lower-third-pack`](skills/lower-third-pack/SKILL.md) | Name-and-title lower thirds as transparent clips, one or a whole guest list from a CSV | `lower-third`, `lower-thirds`, `lower-third-qa` |

### Live streaming

| Skill | What it does | Commands |
|---|---|---|
| [`stream-scenes-kit`](skills/stream-scenes-kit/SKILL.md) | OBS stinger transitions, looping starting soon / BRB / ending screens, follow and sub alerts | `stinger`, `scene`, `alert` and their `-qa` checks |

### Tools

| Skill | What it does | Commands |
|---|---|---|
| [`artcraft`](skills/artcraft/SKILL.md) | How the agent drives the ArtCraft apps: MCP setup, live vs headless, troubleshooting | `doctor` |

## The checker

You can also run every check yourself, without an agent:

```sh
creator-skills export-qa video.mp4 --target youtube-shorts
creator-skills loudness-qa video.mp4 --target youtube-1080p --fix fixed.mp4
creator-skills targets        # platform rules: youtube-shorts, tiktok, instagram-reels, youtube-1080p, youtube-4k
creator-skills --help         # all commands
```

Each command prints one JSON line. Exit code `0` = pass, `1` = fail, `2` = missing tool or bad input. For example, a 16:9 clip checked as a Short:

```json
{"target": "youtube-shorts", "passed": false, "findings": [
  {"check": "resolution", "ok": false, "expected": "1080x1920", "actual": "1920x1080", "fix": "scale or crop to 1080x1920"},
  {"check": "fps", "ok": true, "expected": "23.976 | 24 | 25 | 29.97 | 30 | 50 | 59.94 | 60", "actual": "30", "fix": ""}
]}
```

(Shortened. The real output also lists duration, codec and audio checks.)

**Backends.** Each command uses the ArtCraft app CLI when it is installed and falls back to FFmpeg. `creator-skills doctor` shows what was found. To point at a different copy, set `CREATOR_SKILLS_FFMPEG`, `CREATOR_SKILLS_FFPROBE` or `CREATOR_SKILLS_<APP>_CLI`.

**Platform numbers.** Sizes, limits and loudness targets come from platform docs where they exist. Where a platform publishes none, the skill marks the number as third-party or a best guess, so you know how far to trust it.

## Develop

```sh
uv sync
uv run python tools/verify.py   # lint, layer check, tests on generated clips, smoke run
```

- Website: `site/` is generated. Edit `tools/build_site.py`, then run `uv run python tools/build_site.py`. GitHub Pages deploys it on push.
- Tests run on clips and images generated at test time, never real footage. CI runs on Ubuntu and Windows.
- Code layers import only downward: `domain` → `core` (pure rules) → `adapters` (all I/O) → `cli`.
- Design: [`docs/foundation.md`](docs/foundation.md), decisions in [`docs/adr/`](docs/adr/), terms in [`GLOSSARY.md`](GLOSSARY.md).
- Working on this repo with Claude Code: [`CLAUDE.md`](CLAUDE.md) holds the rules, and `.claude/` has the edit hook and a `verify-creator-skills` skill that runs the commands end to end.

Issues and pull requests are welcome. Please run `tools/verify.py` before you open a PR.

## Credits

ArtCraft apps by storytold (Apache-2.0). FFmpeg. Full list in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
