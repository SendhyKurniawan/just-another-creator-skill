# End screen and outro: Slot, core.end_screen, adapters.frames, render.outro

Status: accepted (2026-12-21, COO)

## Rules checked (official, read 2026-12-21)
Source: https://support.google.com/youtube/answer/6388789
- The video is at least 25 seconds long.
- End screen elements sit in the last 5 to 20 seconds.
- Up to four elements on a 16:9 video; other shapes may allow fewer.
- Not available for videos made for kids. The page names no safe area or margins.

Not official (this repo's choice, marked in code and skill): where the slots sit, and how quiet is "quiet". The slot layout in `DEFAULT_SLOTS` is common practice, not a YouTube rule.

## Decision
- Two domain types, frozen, appended to `domain.py`:
  - `Slot(x: float, y: float, w: float, h: float)`: a rectangle in fractions of the frame, each 0 to 1.
  - `SlotStats(slot: Slot, motion: float, edge: float)`: measured over the outro. `motion` = mean absolute pixel change between samples (0 to 255). `edge` = mean absolute neighbour pixel step (0 to 255). Both 0 means a flat, still area.
- `core.end_screen` (pure), new module:
  - `DEFAULT_SLOTS: tuple[Slot, ...]`: two video slots left and right, one subscribe slot under the middle (three of the four allowed).
  - `MIN_VIDEO_S = 25.0`, `OUTRO_MIN_S = 5.0`, `OUTRO_MAX_S = 20.0` (official). `MAX_MOTION`, `MAX_EDGE` (our thresholds, tuned on fixtures).
  - `check_end_screen(info: MediaInfo, outro_start_s: float, stats: Sequence[SlotStats]) -> Report`. Target name `youtube-end-screen`. Findings: `length` (duration >= 25 s), `outro` (outro from `outro_start_s` to the end is 5 to 20 s, start >= 0), `quiet` (every slot has motion <= MAX_MOTION and edge <= MAX_EDGE; names the loud slots; fails with "not measured" when `stats` is empty). Each finding has a fix hint.
- `adapters.frames` (new, all I/O): `slot_stats(path: Path, slots: Sequence[Slot], start_s: float, rate: float = 2.0) -> list[SlotStats]`. ffmpeg decodes each slot (crop, scale to 32 px wide, gray, `rate` samples a second from `start_s`) as raw bytes through a pipe; stdlib maths gives motion and edge. Raises `ToolMissing` without ffmpeg. FilmCraft has no cheap pixel read, so one backend only.
- `adapters.render.outro(video: Path, out: Path, seconds: float) -> Path`: the source followed by `seconds` of flat dark matte (silent if the source has sound), same size and frame rate. ffmpeg only (`color`, `anullsrc`, `concat`); see Consequences. Appended at the end of `render.py`.
- CLI, appended to `cli.py`:
  - `end-screen-qa FILE --outro-start S`: `probe`, `slot_stats` (only when `outro_start` is inside the video), `check_end_screen`.
  - `end-screen-build VIDEO --out OUT [--seconds 10]`: refuse `--seconds` outside 5 to 20 (exit 2), `render.outro`, then the same QA on OUT with `outro_start` = the source duration.
  - `doctor` gains `can_end_screen` (ffmpeg found).
- Skill `skills/end-screen-and-outro-kit`: outro length, what to put in the outro (talk to the viewer, music bed), keeping the slots empty, then the `end-screen-build` or `end-screen-qa` command. An animated outro made in EffectCraft is an optional live step (drive it with the artcraft skill; `comp.new`, `layer.newSolid`, `renderQueue.add`), then append it with FilmCraft or ffmpeg by hand and run `end-screen-qa`.
- The end screen elements themselves are added in YouTube Studio. No tool here can do that; the skill says so.

## Rejected
- A new EffectCraft adapter function: its comp and render ids are only needed for an animated outro, which still needs a join step. Skill-only, so no new adapter code and no new interface.
- Custom slot layouts (`--slots FILE`): more surface for no check gain now. Add it when a user needs it.
- Finding the outro start by scene detection: fragile, and needs tuning. The creator knows where the outro starts, so it is an argument.
- Reading stats through FilmCraft: no pixel read command; the ffmpeg pipe is simpler and the same in CI.
- Checking audio quiet in the slots, or text and face detection: needs AI or has no clear rule.
- A `Target` entry: the rules are about the end of one video, not a delivery format. `check_export` is not reused for the same reason; chain `export-qa` for the format.

## Consequences
Additive: two types, one core module, one adapter module, one render function, two commands, one doctor flag. No existing interface changes. The motion and edge thresholds are heuristics and can be tuned without an ADR. FilmCraft route dropped (COO ruling): `file.newColorMatte` makes a bin item whose id a `run` script cannot read back, and a guessed id is not allowed. `render.outro` is therefore ffmpeg only, with no `backends` argument. It can return when FilmCraft can name the matte id.
