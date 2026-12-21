# loudness-qa

A user measures integrated loudness, true peak and loudness range against a target, and can write a fixed copy.

## Sub-features

- `lqa-check` the quiet fixture fails `loudness`.
- `lqa-fix` `--fix` writes a copy that then passes.

## How to get to it (user POV)

- `creator-skills loudness-qa FILE --target NAME [--fix OUT]`
- `skills/loudness-qa/SKILL.md`

## Driving it with vcs.py

Preconditions: fixtures made; drives use the helper so ffmpeg is set.

- **Check.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" lqa-check -- creator-skills loudness-qa good.mp4 --target tiktok`. Exit 1, `loudness` `ok: false` (about -21.8 LUFS vs -16 to -12).
- **Fix.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" lqa-fix -- creator-skills loudness-qa good.mp4 --target tiktok --fix ../evidence/loud.mp4`. File `evidence/loud.mp4` exists.
- **Second view.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" lqa-fix-recheck -- creator-skills loudness-qa ../evidence/loud.mp4 --target tiktok`. Exit 0.

## Gotchas

- Run outside the helper and ffmpeg may be missing: `can_loudness false`, exit 2.
- `noaudio.mp4` has nothing to measure; expect exit 2 or a failed finding, not a pass.
