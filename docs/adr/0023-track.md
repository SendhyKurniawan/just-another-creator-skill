# Track: frames.motion_x, core.track, write_focus

Status: accepted (2026-12-21)

## Decision
- No new domain type. A sample is `(t_s, x)` with `x` the subject's place across the frame, 0 to 1, or `None` when nothing moved. The result is the focus keys `vertical --track` already reads (`list[tuple[float, float]]`). Reuses `Report` for the check.
- `adapters.frames.motion_x(path, every_s=0.5, min_area=0.01) -> list[tuple[float, float | None]]`: one ffmpeg pipe, `fps=1/every_s,scale=64:36,format=gray`, raw frames (stdlib only, ADR 0004). The background is the per-pixel median of at most 200 evenly spaced frames (`statistics.median`; long videos stay fast). Pixels that differ from it by more than 24 grey levels (0 to 255) count; the sample is the centre of mass of the counted pixels by column, divided by the width. `None` when fewer than `min_area` (1%) of the pixels count. (Tuned on the fixture: a mean-difference test was too blunt for a block that fills 3% of the frame; keys land within 0.04 of the block.) Time of a sample is its frame index times `every_s`. ffmpeg failure raises `tools.ToolFailed`, as `_grab`.
- `core.track.smooth(samples, max_speed=0.5) -> list[tuple[float, float]]`: a `None` holds the last known focus (0.5 before the first); a median of 3 removes single-frame jumps; then each key may move at most `max_speed` (focus units a second) from the one before. Keys are rounded to 3 decimals; times rise.
- `core.track.check_track(keys, max_speed) -> Report`: one finding for the fastest step (jitter and jumps show up as speed), with a fix hint (raise `--every` or lower `--max-speed`). Pure.
- `adapters.cutlist.write_focus(keys, path)`: one `TIME FOCUS` a line, so `read_focus` reads it back. `read_focus` is unchanged.
- CLI `track VIDEO --out FILE [--every 0.5] [--max-speed 0.5]`: `motion_x`, `smooth`, `write_focus`, then `check_track` on the result. Prints JSON `{keys, report}`. Exit 0 pass, 1 findings, 2 bad input or tool failure (as other commands). `--every` and `--max-speed` must be above 0 (exit 2). `--max-speed` is in focus widths (frame widths) a second.
- CLI `track-qa FILE --max-speed S`: `read_focus` then `check_track`, for a track edited by hand or made by the agent from looking at frames. Cheap (a few lines over existing parts) and it is the same check the user needs after hand edits.
- Skill `skills/shorts-vertical` gains one step: run `track`, read the keys, fix wrong ones by hand, `track-qa`, then `vertical --track`. No new skill.
- Tests, all on generated fixtures: a clip with a colour block moving left to right on a still background (`conftest.py`, lavfi `color` + `overlay` with `x=t*N`) and a static clip. The keys rise and stay within 0.15 of the block's true place; the static clip gives all `None`, so the keys sit flat at 0.5; `smooth` and `check_track` on hand-made samples (jump removed, speed capped, `None` held); a write then `read_focus` round trip; CLI exit codes.

## Rejected
- Face or person detection: needs a vision model, which CI cannot check (ADR 0003). The agent can still pick keys by eye and use `track-qa`.
- numpy or opencv: breaks the stdlib-only runtime (ADR 0004). 64x36 gray frames are small enough for pure Python.
- Frame-to-frame difference: gives the middle of the old and new place of the subject. The median background gives the subject itself.
- FilmCraft or EffectCraft tracking for live use: no tracking command exists in `filmcraft-cli commands` (checked). Nothing to document.
- A `Track` type: the focus list already says it all.

## Consequences
Additive: `frames` gains one function, `cutlist` one writer, one new core module, two commands. No existing interface changes. Limits: needs a still camera and one main moving subject; a panning camera or several movers gives a wandering track (the check and the skill say so).
