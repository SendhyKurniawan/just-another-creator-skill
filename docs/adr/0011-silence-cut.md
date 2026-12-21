# Silence cut: audio.silences, core.silence, reuse render.cut

Status: accepted (2026-12-21)

## Decision
- No new domain type. A silent range is a `Segment`; the kept speech is a `CutList`.
- `adapters.audio.silences(path, noise_db=-35.0, min_s=0.5) -> list[Segment]`: ffmpeg `silencedetect`. A silence still open at the end of the file ends at the file's duration (read from the same ffmpeg log).
- `core.silence.keep_segments(silences, info: MediaInfo, keep_s=0.15) -> CutList`: the speech between silences, each silence shrunk by `keep_s` on both sides so words are not clipped. A silence no longer than `2 * keep_s` is left in. The CLI refuses `--keep` when `2 * keep` is not below `--min-pause` (exit 2 with a message).
- `core.silence.check_pauses(silences, info: MediaInfo, max_pause_s) -> Report`: one finding, the longest pause (start and end of file included), with a fix hint.
- CLI `silence-cut VIDEO --out OUT [--min-pause 0.5] [--keep 0.15] [--noise -35]`: detect, keep_segments, `render.cut` (FilmCraft first, ffmpeg fallback, as ADR 0008), then detect again on OUT and `check_pauses(max = min_pause + 0.1)`.
- CLI `silence-qa FILE --max-pause S [--noise -35]`: the check alone, for a cut made in the app by hand or by FilmCraft `transcript.removePauses`.
- Skill `skills/silence-cut`: when to cut (talking head, course, podcast; not music or gameplay), picking `--min-pause` and `--keep`, the FilmCraft transcript route for filler words as an optional live step, then `silence-qa`.

## Rejected
- FilmCraft `transcript.removePauses` as the CLI route: needs a whisper model, so it cannot run in CI (ADR 0003). It stays a live agent step in the skill.
- Filler-word removal in the CLI: needs speech recognition (AI). Skill-only, optional.
- A `--target` and `check_export`: the cut keeps the source shape; chain `export-qa` when needed.
- A new Silence type: `Segment` already says start and end.

## Consequences
Additive: `audio` gains one function, one new core module, two commands. No existing caller changes. Owner OK 2026-12-21.
