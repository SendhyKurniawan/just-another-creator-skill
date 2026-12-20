# Cut lists: CutList, core.reel, adapters.cutlist, render.cut

Status: accepted (2026-12-21)

## Decision
- Domain adds `Segment(start_s, end_s)` and `CutList(source, segments)`: ranges of one source video, kept in the order given.
- `adapters.cutlist.read(path, source) -> CutList`: a text file, one range a line (`START END`, seconds or `[h:]mm:ss[.ms]`), `#` comments.
- `core.reel.check_cutlist(cuts, info, target) -> Report`: ranges present, in order without overlap, inside the source, at least 0.5 s each, total within the target's max length. Takes `target` (the earlier sketch did not) because the length check needs it and a Report names a target.
- `adapters.render.cut(cuts, out) -> Path`: FilmCraft first, ffmpeg `trim`/`concat` fallback; shares the first-backend-wins loop with `burn_in` and `reframe`.
- CLI `reel VIDEO --cuts FILE --target T --out OUT`: read, check (stop with exit 1 if the list fails), cut, probe, `check_export`.

## Rejected
- Several source videos in one list: not asked for yet.
- Transitions and fades: not asked for yet.
- Picking highlights automatically: needs AI, which CI cannot check (ADR 0003).
- Reordering ranges: the order check is a guard against typos; reorder in an editor instead.

## Consequences
All additive. No existing caller changes.
