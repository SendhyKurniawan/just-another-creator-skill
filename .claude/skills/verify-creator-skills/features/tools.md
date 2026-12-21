# doctor, probe, targets

Helper commands a user runs before the real work: which backends exist, the facts of a file, the list of targets.

## Sub-features

- `doctor` tool paths and `can_*` flags.
- `probe` media facts JSON.
- `targets` every target from platforms.json.

## How to get to it (user POV)

- `creator-skills doctor`, `creator-skills probe FILE`, `creator-skills targets`
- `skills/artcraft/SKILL.md` starts with doctor.

## Driving it with vcs.py

Preconditions: fixtures made.

- **Doctor.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" doctor -- creator-skills doctor`. Exit 0, `ffmpeg` and `ffprobe` not null (helper sets them).
- **Probe.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" probe -- creator-skills probe good.mp4`. 1080x1920, 30 fps, h264, aac.
- **Targets.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" targets -- creator-skills targets`. Lists tiktok, instagram-reels, youtube-shorts, youtube-1080p, youtube-4k.

## Gotchas

- `doctor` run without the helper may show ffmpeg `null` on a machine with no system ffmpeg; that is not a bug.
