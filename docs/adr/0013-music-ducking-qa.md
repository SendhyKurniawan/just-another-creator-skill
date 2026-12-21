# Music ducking QA: Levels, core.ducking, audio.levels, audio.duck

Status: proposed (2026-12-21)

## Decision
Input is **two stems**: the voice track and the music track, as separate audio files of the same length. Telling voice from music in one mixed file needs source separation (AI), which CI forbids (ADR 0003), so the CLI does not accept a mixed file. The skill tells the agent to export stems from the editor first (solo each track).

- New domain type `Levels(path: str, step_s: float, rms_db: tuple[float, ...])`: loudness (RMS, dBFS) of consecutive windows of `step_s` seconds; silence floored at -70 (same floor as `LoudnessInfo`).
- `adapters.audio.levels(path, step_s=0.1) -> Levels`: ffmpeg `astats=length=<step>:metadata=1:reset=1` + `ametadata=print` on the first audio track; one value per window. No audio track: `ToolFailed`.
- `adapters.audio.duck(voice, music, out, ratio=8.0) -> Path`: ffmpeg `sidechaincompress` (music compressed by the voice, threshold 0.03, attack 20 ms, release 400 ms) then `amix` voice + ducked music into `out`. The codec follows the file suffix.
- `core.ducking.check_ducking(voice: Levels, music: Levels, min_gap_db=10.0, min_recover_db=6.0, gate_db=-45.0, min_gap_s=1.0) -> Report`, pure. A window is **speech** when the voice RMS is above `gate_db`; every other window is **gap**. Speech and gap windows come from the voice stem only. Two findings:
  - `duck-depth`: mean voice level (speech windows) minus mean music level (speech windows) is at least `min_gap_db`. Means are power means (dB averaged as energy).
  - `duck-recover`: mean music level in gaps of at least `min_gap_s` is at least `min_recover_db` above its mean level in speech. With no such gap the finding is ok and its actual says "no gap"; music that never comes back up in a gap longer than `min_gap_s` fails.
  - No speech window: `ValueError("voice stem has no speech")`. Different window counts beyond one window: `ValueError`. Each failing finding carries a fix hint (FilmCraft `essentialSound.set ducking.reduceDb`, or `creator-skills duck`).
- CLI `ducking-qa VOICE MUSIC [--min-gap-db 10] [--min-recover-db 6] [--gate -45]`: levels of both, `check_ducking`, JSON report, exit 0 / 1 / 2.
- CLI `duck VOICE MUSIC --out OUT [--ratio 8]`: the ffmpeg fix route: `audio.duck`, then `ducking-qa` on the ducked music stem is not possible (output is mixed), so the skill re-checks by ducking stems: the command also writes nothing else. See Consequences.
- Skill `skills/music-ducking-qa`: export the two stems; `ducking-qa`; fix route 1 (live, app, per the artcraft skill): FilmCraft `essentialSound.generateDucking` then `essentialSound.set key=ducking.reduceDb`; route 2: `creator-skills duck`; then export stems again and re-run `ducking-qa`. States plainly what is measured (stem levels, not what a listener hears) and what is not (mixed files, music with vocals, voice-over-voice).

## Thresholds (sources)
- Defaults are guesses to tune, not a standard. No platform publishes a voice-to-music gap.
- Platform loudness (YouTube about -14 LUFS, Spotify -14, EBU R128 -23) is about the whole mix and stays in `loudness-qa`. Ducking depth guidance is third-party: audio-mixing tutorials usually give music 10 to 20 dB below dialogue; the 10 dB default is the low end (third party, not verified on an official page).
- FilmCraft keys (`essentialSound.generateDucking`, `essentialSound.set ducking.reduceDb`): from `filmcraft-cli describe`, 2026-12-21, and docs/research/deep/film-effect.md. `enabled:false` until a project is open.
- ffmpeg filters: https://ffmpeg.org/ffmpeg-filters.html (`sidechaincompress`, `astats`, `ametadata`, `amix`).

## Rejected
- A mixed-file input with automatic separation: needs AI (ADR 0003).
- Guessing music level from a mixed file by band or by spectrum: not honest; it would pass bad mixes.
- FilmCraft `generateDucking` as the CLI route: needs an open project and a live app, so CI cannot run it. It is a live skill step, like ADR 0011.
- Sample-accurate envelope or attack/release timing checks: `step_s` of 0.1 s hides them; not claimed.
- Extra options (attack, release, threshold flags): `--ratio` is the one that sets depth; the rest stay fixed.

## Consequences
Additive: one domain type, one core module, two `audio` functions, two commands, one skill. No existing caller changes. `duck` has no automatic check of its own result (it returns a mix, not stems); the check runs on the stems the editor exports, or on `duck`'s music side if the user wants: to keep it honest `duck` stays a helper and the skill says to re-check by exporting stems from the final project.
