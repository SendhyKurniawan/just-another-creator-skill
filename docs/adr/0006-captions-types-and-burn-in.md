# Captions carry their path; SRT I/O and burn-in are their own adapter calls

Status: accepted (2026-12-21)

## Decision
- Domain adds `Cue(start_s, end_s, text)` and `Captions(path, cues)`. `Target` adds caption limits with defaults (42 chars a line, 2 lines, 17 chars a second, 0.8 to 7 s a cue).
- `core.subtitles`: `lint(captions, target) -> Report`, `split(cue, max_chars) -> list[Cue]`, `fix(captions, target) -> Captions`.
- New adapter `adapters.captions`: `read(path) -> Captions`, `write(captions, out) -> Path` (SRT, stdlib).
- `adapters.render` starts as `burn_in(video, srt, out) -> Path`: FilmCraft run script (import, `captions.import`, export) first, ffmpeg `subtitles` filter fallback.

## Rejected
- `lint(cues, target)` with the path as a loose extra argument: every other check gets one input type that already carries its path.
- A general `render(plan, out)` now: no plan type is needed until shorts-vertical; designing it early guesses.

## Consequences
All additive; no existing caller changes. `render` grows a plan-based call later with its own ADR.
