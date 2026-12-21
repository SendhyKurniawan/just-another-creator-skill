# vertical

A user turns a landscape video into the target's vertical shape with a fixed crop, then gets the export check on the result.

## Sub-features

- `vert-center` default centre crop.
- `vert-focus` `--focus 0..1` moves the crop box left or right.

## How to get to it (user POV)

- `creator-skills vertical VIDEO --target NAME --out OUT [--focus F]`
- `skills/shorts-vertical/SKILL.md`

## Driving it with vcs.py

Preconditions: fixtures made.

- **Centre.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" vert-center -- creator-skills vertical landscape.mp4 --target tiktok --out ../evidence/vert.mp4`. Exit 0, all findings ok, a `crop` object in stdout.
- **Focus.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" vert-focus -- creator-skills vertical landscape.mp4 --target tiktok --out ../evidence/vert-left.mp4 --focus 0`. Exit 0, `crop.x` is 0.
- **Second view.** `uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" vert-probe -- creator-skills probe ../evidence/vert.mp4`. 1080x1920.

## Gotchas

- `--focus` outside 0..1 is bad input (exit 2).
- FilmCraft path relies on a fresh project; a busy FilmCraft window can break it.
