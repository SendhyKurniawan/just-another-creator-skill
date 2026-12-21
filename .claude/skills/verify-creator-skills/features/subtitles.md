# subtitles

A user checks an SRT against the target's caption limits, can rewrap it without changing words, and can burn it into a video.

## Sub-features

- `sqa-good` a clean SRT passes.
- `sqa-bad` a long, fast, short cue fails `line_length`, `reading_speed`, `duration`.
- `sqa-fix` `--fix` writes a rewrapped SRT.
- `burn` `burn-in` writes a video with captions drawn in.

## How to get to it (user POV)

- `creator-skills subtitles-qa FILE.srt --target NAME [--fix OUT]`
- `creator-skills burn-in VIDEO SRT --out OUT`
- `skills/subtitle-cutting/SKILL.md`

## Driving it with vcs.py

Preconditions: fixtures made.

- **Pass.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" sqa-good -- creator-skills subtitles-qa good.srt --target tiktok`. Exit 0.
- **Fail.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" sqa-bad -- creator-skills subtitles-qa bad.srt --target tiktok`. Exit 1; `line_length`, `reading_speed`, `duration` are `ok: false`.
- **Fix.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" sqa-fix -- creator-skills subtitles-qa bad.srt --target tiktok --fix ../evidence/fixed.srt`. Exit 1 (the split cue is still too short, see Gotchas); `evidence/fixed.srt` exists, `line_length` is ok, lines are 42 chars or less, same words as `bad.srt`.
- **Burn in.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" burn -- creator-skills burn-in good.mp4 good.srt --out ../evidence/burned.mp4`. Exit 0. Second view: `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" burn-probe -- creator-skills probe ../evidence/burned.mp4` shows 1080x1920. To see the text, grab a frame: `ffmpeg -ss 0.5 -i evidence/burned.mp4 -frames:v 1 evidence/burned.png` and look at it.

## Gotchas

- `--fix` cannot fix a cue that is too short in time; `duration` can still fail after the fix.
- burn-in tries FilmCraft first; with FilmCraft the caption style is its default.
