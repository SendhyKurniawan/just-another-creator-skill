# export-qa

A user checks a finished export against a platform target and gets one finding per check, each with a fix hint.

## Sub-features

- `eqa-good` a correct file passes every check.
- `eqa-fps` a wrong frame rate fails `fps`.
- `eqa-audio` a file with no audio fails `audio`.

## How to get to it (user POV)

- `creator-skills export-qa FILE --target NAME`
- `skills/export-qa/SKILL.md` (an agent following the skill runs the same command).

## Driving it with vcs.py

Preconditions: fixtures made.

- **Pass.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" eqa-good -- creator-skills export-qa good.mp4 --target tiktok`. Exit 0, `"passed": true`, five findings all `ok: true` (resolution, fps, duration, video_codec, audio).
- **Wrong fps.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" eqa-fps -- creator-skills export-qa fps15.mp4 --target tiktok`. Exit 1, `fps` is `ok: false` with a non-empty `fix`.
- **No audio.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" eqa-audio -- creator-skills export-qa noaudio.mp4 --target tiktok`. Exit 1, `audio` is `ok: false`.

## Gotchas

- An unknown target name is exit 2, not 1.
- `good.mp4` is vertical: against `youtube-1080p` it fails `resolution` on purpose.
