# Scenes: adapters.scenes, core.scenes, cutlist.write

Status: proposed (2026-12-21, COO to decide)

## Decision
- No new domain type. A shot is a `Segment`; the shot list is a `CutList` (the same shape `reel --cuts` reads).
- `adapters.scenes.cut_times(path, threshold=0.3) -> list[float]`: ffmpeg `select='gt(scene,T)',showinfo`; the `pts_time` of each selected frame, ascending. `FileNotFoundError` if missing, `ToolMissing` without ffmpeg. One backend only (see Rejected).
- `core.scenes.shots(times: Sequence[float], info: MediaInfo, min_shot_s=1.0) -> CutList`: cuts at `times` split `0..duration` into shots. A cut that would make a shot shorter than `min_shot_s` (from the previous kept cut, or from the end) is dropped. Source is `info.path` name; no cut leaves one shot for the whole file.
- `adapters.cutlist.write(cuts: CutList, path: Path) -> Path`: one `START END` line per segment in seconds (3 decimals), so `cutlist.read` round-trips it. Appended to the existing module.
- CLI `scenes VIDEO --out FILE [--threshold 0.3] [--min-shot 1.0]`: probe, `cut_times`, `shots`, `cutlist.write`. Prints JSON `{count, shots: [[start, end], ...], threshold, min_shot_s, out}`. Exit 0 on success, 2 on a bad flag (`--threshold` outside 0 to 1, `--min-shot` below 0), a missing file or missing ffmpeg. Never exit 1: finding no cut is a result (count 1), not a failure.
- `doctor` gains no flag (ffmpeg is already reported).
- Skill `skills/scenes`: when to split (long recording, stream VOD, wedding, course), picking `--threshold` (lower finds soft cuts and false hits on fades or flashes), then `reel --cuts` on the list. FilmCraft `clip.sceneEditDetection` is a live step only (below).

## FilmCraft
`clip.sceneEditDetection {sensitivity,minShotFrames,applyCuts,createSubclips,generateMarkers}` edits the project (cuts, subclips or markers). Whether a headless `run` can read the shot times back is not known: `filmcraft-cli` was not installed where this ADR was drafted, so `describe` could not be run. Until someone confirms a read-back (for example `markers.exportCsv` after `generateMarkers`), it is a live skill step like ADR 0016: the agent runs it in the app to cut the timeline there. The `scenes` command does not call it. If a read-back is confirmed, a later ADR may add FilmCraft first to `cut_times` with the `render._first_working` pattern.

## Check (CI, no AI)
`tests/test_scenes_core.py`: pure cases for `shots` (no cuts, two cuts, a cut under `min_shot_s` dropped, cut at the very start or end ignored). `tests/test_scenes_adapter.py`: a generated clip of flat colour blocks (e.g. red 0-2 s, green 2-5 s, blue 5-8 s, via ffmpeg `color` concat) gives the same count of cuts as built, each time within 0.1 s (about 2 frames at 25 fps) of the known cut; `cutlist.write` then `read` round-trips. `tests/test_cli.py`: exit 0, JSON count, file readable by `cutlist.read`, exit 2 on `--threshold 2`.

## Rejected
- Reading shot times from FilmCraft in the CLI: unconfirmed, and CI cannot run it (ADR 0003). Live step only.
- PySceneDetect: a new dependency for what the ffmpeg filter already does.
- Writing the cut list to the report only: the point is that `reel --cuts` can take the file.
- Dropping short shots by merging them into a neighbour: the cut list stays complete and in order; a creator can edit the file. Only the cut is dropped, never footage.
- Cutting the video in `scenes`: that is `reel`.
- Audio-based or AI shot grouping: not asked for, and not checkable in CI.

## Consequences
Additive: one adapter module, one core module, one function appended to `cutlist`, one command, one skill. No existing interface changes. The default threshold 0.3 is a heuristic, tunable without an ADR. The site `SKILLS` list and the feature map gain one row each at build time.
