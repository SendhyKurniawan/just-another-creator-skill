# reel

A user joins time ranges from one video into a single clip. A bad cut list is refused before anything renders.

## Sub-features

- `reel-good` two ranges become one clip.
- `reel-bad` a bad list exits 1 with cut list findings and writes no file.

## How to get to it (user POV)

- `creator-skills reel VIDEO --cuts FILE --target NAME --out OUT`
- `skills/highlight-reel/SKILL.md`

## Driving it with vcs.py

Preconditions: fixtures made.

- **Good list.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" reel-good -- creator-skills reel landscape.mp4 --cuts cuts.txt --target youtube-1080p --out ../evidence/reel.mp4`. Exit 0.
- **Second view.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" reel-probe -- creator-skills probe ../evidence/reel.mp4`. Duration about 1.6 s (0.8 + 0.8).
- **Bad list.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" reel-bad -- creator-skills reel landscape.mp4 --cuts bad_cuts.txt --target youtube-1080p --out ../evidence/reel-bad.mp4`. Exit 1, `inside` is `ok: false`, and `evidence/reel-bad.mp4` does not exist.

## Gotchas

- The reel keeps the source shape; landscape vs a vertical target fails `resolution`. Chain `vertical` for shorts.
