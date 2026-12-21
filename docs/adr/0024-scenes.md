# Scenes: adapters.scenes, core.scenes, cutlist.write

Status: accepted (2026-12-21, COO)

## Decision
- No new domain type. A shot is a `Segment`; the shot list is a `CutList` (the same shape `reel --cuts` reads).
- `adapters.scenes.cut_times(path, threshold=0.3, backends=BACKENDS) -> list[float]`: cut times in seconds, ascending. FilmCraft first, ffmpeg `select='gt(scene,T)',showinfo` (the `pts_time` of each selected frame) as fallback and CI path, via `render._first_working`. `FileNotFoundError` if missing, `ToolMissing` only when neither is installed.
- `core.scenes.shots(times: Sequence[float], info: MediaInfo, min_shot_s=1.0) -> CutList`: cuts at `times` split `0..duration` into shots. A cut that would make a shot shorter than `min_shot_s` (from the previous kept cut, or from the end) is dropped. Source is `info.path` name; no cut leaves one shot for the whole file.
- `adapters.cutlist.write(cuts, path)` already exists (master); the CLI uses it.
- CLI `scenes VIDEO --out FILE [--threshold 0.3] [--min-shot 1.0]`: probe, `cut_times`, `shots`, `cutlist.write`. Prints JSON `{count, shots: [[start, end], ...], threshold, min_shot_s, out}` to stdout only; no other file. Exit 0 on success, 2 on a bad flag (`--threshold` outside 0 to 1, `--min-shot` below 0), a missing file or missing ffmpeg. Never exit 1: finding no cut is a result (count 1), not a failure.
- `doctor` gains `can_scenes` (FilmCraft or ffmpeg found).
- Skill `skills/scenes`: when to split (long recording, stream VOD, wedding, course), picking `--threshold` (lower finds soft cuts and false hits on fades or flashes), then `reel --cuts` on the list.

## FilmCraft
Checked live 2026-12-21 on a black/white/gray fixture with cuts at 2 s and 5 s. A `run` script: `file.import`, `file.newSequenceFromClip`, `clip.sceneEditDetection {clips:[5], sensitivity, generateMarkers:true, wait:true}`. The command refuses to run with none of `applyCuts`, `createSubclips`, `generateMarkers` true, so `generateMarkers` stays on (the project is throwaway). Its result line holds `mediaCuts` in ticks (254016000000 a second): 2.0 s and 5.0 s, equal to ffmpeg. The markers it makes were not read back: `markers.exportCsv` gave 0 markers, so the times come from the result line, not from a marker export. Clip id 5 is what a fresh headless project gives (same assumption as `render.cut`).
`--threshold T` maps to FilmCraft `sensitivity = round(100 * (1 - T))`, one line in the adapter. The direction (higher sensitivity finds more cuts) is assumed, not proven: two sensitivities gave the same cut on a faint test clip.

## Check (CI, no AI)
`tests/test_scenes_core.py`: pure cases for `shots` (no cuts, two cuts, a cut under `min_shot_s` dropped, cut at the very start or end ignored). `tests/test_scenes_adapter.py`: a generated clip of flat blocks of very different brightness (black 0-2 s, white 2-5 s, gray 5-8 s, via ffmpeg `color` concat; hues of equal brightness score too low) gives the same count of cuts as built, each time within 0.1 s (about 2 frames at 25 fps) of the known cut; The FilmCraft path is tested only when FilmCraft is installed. `tests/test_cli.py`: exit 0, JSON count, file readable by `cutlist.read`, exit 2 on `--threshold 2`.

## Rejected
- Reading FilmCraft markers through `markers.exportCsv`: it exported none; the result line is enough.
- PySceneDetect: a new dependency for what the ffmpeg filter already does.
- Writing the cut list to the report only: the point is that `reel --cuts` can take the file.
- Dropping short shots by merging them into a neighbour: the cut list stays complete and in order; a creator can edit the file. Only the cut is dropped, never footage.
- Cutting the video in `scenes`: that is `reel`.
- Audio-based or AI shot grouping: not asked for, and not checkable in CI.

## Consequences
Additive: one adapter module, one core module, one function appended to `cutlist`, one command, one skill. No existing interface changes. The default threshold 0.3 is a heuristic, tunable without an ADR. The site `SKILLS` list and the feature map gain one row each at build time.
