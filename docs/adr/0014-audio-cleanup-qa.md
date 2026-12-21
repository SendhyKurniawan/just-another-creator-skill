# Audio clean-up QA: audio.health, core.cleanup, render.clean_audio

Status: accepted (2026-12-21, COO, command renamed cleanup-qa)

## Decision
Measure four clean-up problems with ffmpeg only (no AI, ADR 0003), fix them with FilmCraft first and ffmpeg second (ADR 0002), then measure again and prove the fix.

**Domain** (appended to `domain.py`):
- `AudioHealth(path: str, noise_floor_db: float, speech_db: float, hum_hz: int | None, hum_db: float, clipped_samples: int, dc_offset: float)`. `noise_floor_db`: mean RMS (dBFS) of the quietest 10% of 100 ms windows. `speech_db`: mean RMS of the loudest 10% of windows. `hum_hz`: 50 or 60 when a mains tone stands out, else `None`; `hum_db`: how far that tone sits above its neighbouring bands (0.0 when none). `clipped_samples`: samples stuck at the peak when the peak is at or above -0.1 dBFS, else 0. `dc_offset`: mean sample value (-1..1). Silence is floored at -90 dB (a new `NOISE_FLOOR_DB` constant in `adapters.audio`).
- `FixPlan(denoise: bool, noise_floor_db: float, hum_hz: int | None, remove_dc: bool, dc_offset: float)`.

**Adapters**
- `adapters.audio.health(path: Path) -> AudioHealth`: ffmpeg only, first audio track. Noise and speech: `asetnsamples=n=4410,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level`, parsed in Python. Clipping and DC: one `astats` pass (`Peak_level`, `Peak_count`, `DC_offset`). Hum: for F in 50 and 60, RMS of `bandpass=f=F:w=2` against the mean RMS of `bandpass` at F-10 and F+10 Hz; the larger excess wins.
- `adapters.audio.clean(path: Path, plan: FixPlan, out: Path) -> Path`: ffmpeg filters in this order: `dcshift=shift=-dc` (when `remove_dc`), `bandreject=f=H:w=2` at H, 2H, 3H (when `hum_hz`), `afftdn=nr=12:nf=<noise_floor_db clamped to -80..-20>` (when `denoise`). Video is copied. `.wav` out gets `pcm_s16le`, anything else `aac` 192k.
- `adapters.render.clean_audio(path: Path, plan: FixPlan, out: Path, backends=BACKENDS) -> Path`: `_first_working`, as `burn_in`/`cut`. FilmCraft job: `file.import`, `file.newSequenceFromClip`, `essentialSound.setType {type: dialogue}`, `essentialSound.set {values: {repair.noise.on, repair.noise.amount, repair.humHz}}`, `file.exportMedia`. ffmpeg job: `audio.clean`. A FilmCraft failure (for example audio-only input) falls through to ffmpeg.

**Core** (`core/cleanup.py`, pure):
- `check_health(h: AudioHealth, max_floor_db: float = -50.0, max_hum_db: float = 10.0) -> Report`: four findings: noise floor at or below `max_floor_db`; no hum (`hum_db` below `max_hum_db`); `clipped_samples == 0`; `abs(dc_offset) <= 0.01`. Each failing finding carries a fix hint. The clipping hint says "re-record at lower gain"; clipping is reported, never auto-fixed.
- `plan_fix(h: AudioHealth, max_floor_db: float = -50.0, max_hum_db: float = 10.0) -> FixPlan`: turns the failing findings into a plan.
- `check_fix(before: AudioHealth, after: AudioHealth, plan: FixPlan, min_drop_db: float = 6.0, max_speech_loss_db: float = 3.0) -> Report`: findings: noise floor dropped by at least `min_drop_db` (only when `plan.denoise`); speech level lost at most `max_speech_loss_db`; hum gone when `plan.hum_hz`; DC gone when `plan.remove_dc`.

**CLI**
- `cleanup-qa FILE [--max-floor -50] [--max-hum 10] [--fix OUT]`: measure, `check_health`. With `--fix OUT`: `plan_fix`, `render.clean_audio`, measure OUT, print `check_fix`. Output is JSON like `loudness-qa`: `Report` plus `passed`, `before`, and `after` when fixed. Exit 0 pass, 1 fail, 2 bad input. Clipping alone never gets a `--fix` (nothing to do); it stays a failing finding.
- Skill `skills/audio-cleanup-qa`: when to run it (voice, podcast, course, stream VOD), reading the four findings, the FilmCraft route as `essentialSound` keys (agent live step, control steps stay in `skills/artcraft`), `cleanup-qa --fix` as the CI-proven route, always listen to a 10 s sample (the check cannot hear "underwater" artefacts), then `loudness-qa`.

## Sources
- ffmpeg filters `astats`, `afftdn`, `bandpass`, `bandreject`, `dcshift`, `asetnsamples`, `ametadata` (primary): https://ffmpeg.org/ffmpeg-filters.html. Option names and ranges were also checked against `ffmpeg -h filter=NAME` on 2026-12-21 (`afftdn` nr 0.01..97, nf -80..-20; `bandreject` f, w; `dcshift` shift -1..1).
- FilmCraft keys `repair.noise.on`, `repair.noise.amount`, `repair.humHz`: `filmcraft-cli describe essentialSound.set` and `docs/research/deep/film-effect.md` (F16, row 6).
- Mains frequency 50 Hz or 60 Hz by country (third-party): https://en.wikipedia.org/wiki/Mains_electricity_by_country

## Rejected
- Pure-Python FFT/Goertzel for hum: needs decoding to raw PCM and slow loops; ffmpeg band filters give the same answer in one tool.
- Auto declipping (`adeclip`): output cannot be proven good without listening; report and advise.
- Measuring sibilance and room echo: no reliable non-AI measure; skill advice only.
- A target (`--target`): clean-up is not platform-specific; chain `loudness-qa` after.
- Whole-file noise floor: speech dominates it; the quietest windows are the floor.
- AI denoise (RNNoise, models): not in CI (ADR 0003).

## Consequences
Additive: `audio` gains `health` and `clean`, `render` gains `clean_audio`, one new core module, one command, two new domain types. No existing caller changes. Limits: the floor needs at least some pauses in the recording (a file with no quiet window reads speech as floor); hum above 3H is not removed. Needs the owner's OK (new types).

## Built notes (2026-12-21)
- FilmCraft route verified locally: `essentialSound.set` needs `edit.selectAll` first, keys `repair.noise.on`, `repair.noise.amount` (50 used), `repair.dehum.on`, `repair.humHz`. `repair.humHz` alone does nothing. FilmCraft has no DC repair: a plan with `remove_dc` fails that backend and falls through to ffmpeg. FilmCraft's hum repair is weaker than the ffmpeg notches (about 10 dB against 15 dB), so a FilmCraft hum fix can land near the 10 dB limit.
- `health` removes the DC offset before windowing, or an offset reads as a loud noise floor.
- Hum is reported (`hum_hz` set) only when the tone is at least 3 dB over its neighbours.
- The ffmpeg hum notch is two cascaded 2 Hz notches at 1x, 2x and 3x mains.
