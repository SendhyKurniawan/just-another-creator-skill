# Stream scenes kit: stinger, loop scene and alert checks (core.stream_scenes, adapters.frames.seam, adapters.alpha.coverage, adapters.effects.stinger/scene/alert)

Status: proposed (2026-12-21, stream-graphics-designer)

Builds on ADR 0018 (accepted, being built): `AlphaInfo`, `Box`, `adapters.alpha.probe/box`, `adapters.effects.build_template/render_template/lower_third`. Their signatures are used as given. This ADR only adds new functions and types.

## Facts checked
Run on this machine, 2026-12-21, `effectcraft-cli` 0.26.0 (headless), ffmpeg 9.0.2.
- `commands` has what a stinger needs: `comp.new {name,width,height,frameRate,duration}`, `layer.newSolid {name,color}`, `layer.newText`, `layer.newShape`, `anim.applyBuiltinPreset {preset}`, `renderQueue.add {format,proresProfile,channels,output}`, `renderQueue.render`, `comp.addMarker`, and the render flags from ADR 0018 (`--channels rgb|rgba|alpha`, `--webm-codec`, `--prores`).
- `exec templates.list` has 8 built-ins: `lower-third`, `title-card`, `logo-reveal`, `kinetic-type`, `social-square`, `vertical-story`, `slideshow`, `text-orbit-3d`. All 30 fps; 4 to 9 s. **No stinger, transition, starting-soon, BRB or alert template.** Closest: `title-card` (Title, Subtitle), `kinetic-type` (Word 1..3), `logo-reveal` (Brand Name, Logo Color). They are 1920x1080 only; none is a loop.
- `exec anim.builtinPresets` has 23 `Transitions` (fadeIn, wipeInFromLeft/Right/Top/Bottom, diagonalSweepIn, clockReveal, fanOpen, blindsOpen/Close, pixelDissolveIn, cardFlipIn, gridDoorsIn, lensPopIn, lineSweepIn, jawsCloseIn ...), 23 `Backgrounds` (auroraVeil, slowFog, pulseRings, bokehDrift, scrollingStripes ...) and `Behaviors` (floatUpDown, pulse, sway, spinSlow ...). So a stinger and a scene are built from presets, not from a built-in template.
- **Stinger built headless, one `run --commands` file** (JSON Lines): `comp.new {1920x1080, 30 fps, 1.5 s}`, `layer.newSolid {#7a2cff}`, `anim.applyBuiltinPreset {wipeInFromLeft}`, `renderQueue.add {format:prores, proresProfile:4444, channels:rgba, output}`, `renderQueue.render`. Result: 45 frames, `prores yuva444p12le`, 7.7 MB. Same trap as ADR 0018: state lives in one process, so build and render share a file.
- Alpha coverage per frame (`alphaextract,signalstats` mean luma, 12-bit): 256 at frame 0 (clear), rising, plateau 3773 from frame 30 (1.0 s). 3773 is not 4095: alpha is limited range (16..235 scaled to 12 bit), so "fully covered" is NOT `YAVG == max`. The core must compare to the file's own plateau, or use `signalstats` YMIN (the lowest alpha on the frame) against the limited-range white, with a tolerance.
- Not run: loop scene render, alert render, WebM stinger (WebM path is proven in ADR 0018; VP9 alpha needs `-c:v libvpx-vp9` before `-i`).

## Rules and numbers
Official (OBS source, https://github.com/obsproject/obs-studio/blob/master/plugins/obs-transitions/data/locale/en-US.ini, read 2026-12-21; the OBS knowledge-base pages for stingers returned 404, so no official prose):
- OBS Stinger has "Transition Point", with a "Transition Point Type" of **Time** or **Frame**. Audio fade style: fade out to the point then in, or crossfade. Optional track matte (side-by-side, stacked, or separate file). "Preload Video to RAM" warns a 5 s 1080p60 stinger is about 1 GB in RAM.
Third party [3P] (guides agree; no official page): WebM with alpha (VP8/VP9) is the common stinger format, MOV also works but is heavy and can stutter (https://streamish.org/how-to-use-custom-stinger-transitions-in-obs/, https://www.chipscat.com/en/blog/obs-stinger-transition/, read 2026-12-21). Set the point where the screen is fully opaque.
Ours, all [guess] unless marked (research E11, E13, E15):
- Stinger: 0.5 to 2.0 s. Alpha required. Declared point: `--point S` seconds (our CLI argument, not an OBS file field: a media file stores no point). Measured full-cover frame must sit within +-2 frames of the point (2 frames [guess]). Full cover: lowest alpha on the frame at or above 98% of the clip's own limited-range white (98% [guess]). Size cap 50 MB [guess]; ProRes 4444 is 7.7 MB for 1.5 s, so WebM VP9 is the default for OBS.
- Loop scene (starting soon, BRB, ending): 10 to 60 s. Canvas = stream size: `--target` 1920x1080 (or 1280x720). Seam: mean absolute pixel difference between the last frame and the first frame must be at most the difference between two neighbouring frames in the clip's middle, times 2 [guess]. This avoids a fixed number, because moving backgrounds differ.
- Alert with a name: alpha, 3 to 8 s, hold-frame bbox with the 25-char name may not grow past the empty render's plate (same rule and 2 px tolerance as ADR 0018). 25 chars: Twitch usernames are 4 to 25 characters (https://help.twitch.tv/s/article/changing-your-twitch-username, not re-read this session: [3P], unverified).
- A frame size or fps mismatch between files of one set is a finding (set rule, as ADR 0018 `check_batch`).

## Decision
- Domain, appended to `domain.py`, frozen: none new. `Box`, `AlphaInfo`, `MediaInfo` and `Report` from 0018 are enough. The measured numbers go to core as plain floats and tuples.
- `core.stream_scenes` (pure), new module:
  - Constants: `STINGER_MIN_S = 0.5`, `STINGER_MAX_S = 2.0`, `POINT_FRAMES = 2`, `COVER = 0.98`, `LOOP_MIN_S = 10.0`, `LOOP_MAX_S = 60.0`, `SEAM_X = 2.0`, `ALERT_MIN_S = 3.0`, `ALERT_MAX_S = 8.0`, `ALERT_NAME_CHARS = 25`, `FIT_PX = 2`, `STINGER_MAX_BYTES = 50_000_000`.
  - `cover_frame(coverage: Sequence[float]) -> int | None`: the first index whose coverage is at least `COVER` times the clip's largest value; `None` when the clip never covers (largest value too low to tell is the caller's `alpha` finding).
  - `check_stinger(info: MediaInfo, alpha: AlphaInfo, coverage: Sequence[float], point_s: float) -> Report`. Target `stinger`. Findings: `alpha` (claims alpha AND frame 0 coverage is near the minimum, i.e. starts clear; catches the opaque trap), `duration`, `size`, `cover` (a full-cover frame exists), `point` (cover frame time within `POINT_FRAMES` frames of `point_s`; the fix hint says the time to type into OBS in ms).
  - `check_loop(info: MediaInfo, seam: float, steady: float, canvas: tuple[int, int]) -> Report`. Target `loop-scene`. Findings: `size` (equals canvas), `duration`, `seam` (`seam <= SEAM_X * max(steady, 1.0)`), `audio` is not checked.
  - `check_alert(info: MediaInfo, alpha: AlphaInfo, first: Box | None, shown: Box | None, plate: Box | None) -> Report`. Target `alert`. Same findings as ADR 0018 `check_lower_third` (`alpha`, `duration` 3 to 8, `fit`; no `safe` finding, an alert may sit anywhere) with the long name already rendered by the caller.
  - `check_set(infos: Sequence[MediaInfo]) -> Report`: same width, height and fps across a set of stingers.
- `adapters.alpha` (0018), added function: `coverage(path: Path, rate: float | None = None) -> list[float]`: per-frame mean alpha, 0 to 1 of the file's limited-range white (ffmpeg `alphaextract,signalstats`, `-c:v libvpx-vp9` for VP9). Raises `ToolMissing`, `ToolFailed`. Hides the 12-bit limited-range scaling found above.
- `adapters.frames` (0016), added function: `seam(path: Path) -> tuple[float, float]`: (mean abs difference last frame vs first frame, median mean abs difference of neighbouring frames in the middle third), both 0 to 255, ffmpeg raw gray 64 px pipe. Raises `ToolMissing`.
- `adapters.effects` (0018), added functions only:
  - `stinger(preset: str, color: str, seconds: float, out: Path, fmt: str = "webm", backends: tuple[str, ...] = ("effectcraft", "ffmpeg")) -> Path`: EffectCraft: one `run --commands` file as in Facts (`comp.new`, `layer.newSolid`, `anim.applyBuiltinPreset`, `renderQueue.add`, `renderQueue.render`). ffmpeg: a plate that wipes across (`color` over a clear base, `geq` or `overlay` with a moving x, `prores_ks` 4444 or `libvpx-vp9 yuva420p`). Same `fmt` values as `render_template`. First backend that writes the file wins (ADR 0002).
  - `scene(kind: str, text: str, seconds: float, size: tuple[int, int], out: Path, backends=...) -> Path`: `kind` is `starting`, `brb` or `ending`. EffectCraft: `comp.new`, a `Backgrounds` preset (default `slowFog`), `layer.newText`, a `Behaviors` preset for movement; h264 output. ffmpeg: `gradients` or `color` plus `drawtext`. Loop-safe by construction: the motion is a whole number of cycles in `seconds` (the EffectCraft route needs a live check of the preset's cycle; see doubts).
  - `alert(name: str, out: Path, fmt: str = "webm", backends=...) -> Path`: EffectCraft: `build_template("title-card", [...], ...)` then `render_template` with `Title` = name; if the engine ships no better template, the template is made with `comp.new` and `layer.newText` in a `run` file. ffmpeg: plate + `drawtext`. Alert plate and text are one design; there is no "alert" built-in, so the look is ours and restyling is a live step.
- CLI, appended to `cli.py`:
  - `stinger-qa FILE --point S`: `probe`, `alpha.probe`, `alpha.coverage`, `check_stinger`.
  - `stinger PRESET --out OUT [--color HEX --seconds N --point S --format webm|prores]`: build, then the same QA. `--point` default = the measured cover frame time (so QA proves the file, and the command prints it for OBS).
  - `scene-qa FILE [--canvas 1920x1080]`: `probe`, `frames.seam`, `check_loop`.
  - `scene KIND --text T --out OUT [--seconds N --canvas WxH]`: build then QA.
  - `alert-qa FILE --empty FILE`, `alert NAME --out OUT`: build with the name, build an empty render (`""`), measure boxes as in 0018, `check_alert`. `alert` first builds a 25-char name clip when the given name is shorter, so the fit is always judged on the worst case (`--name-only` is not added).
  - `doctor` gains `can_stream_scenes` (EffectCraft or ffmpeg found).
- Skill `skills/stream-scenes-kit`: what makes a good stinger (cover frame, 0.5 to 2 s, no logo cut by the point), loop scene (no cut at the seam, canvas = stream size, a text is readable at 480p), alert (short plate, long names fit). The OBS steps by hand: Scene Transitions, +, Stinger, file, Transition Point Type Time, type the printed ms (official fields); format advice (WebM first, [3P]). Not an OBS plugin: the skill never touches OBS files.

## How this reuses the earlier ADRs
`adapters.alpha.probe/box`, `Box`, `AlphaInfo`, `Report`, `render_template`, `build_template` are called, not changed. `check_alert` repeats the 0018 fit rule in a new function instead of importing it, because core modules do not import each other here (layers rule); the shared bit is two lines.

## Rejected
- A new domain type for coverage or seam: both are plain numbers handed to core.
- Reading the transition point from the file: no container field exists; OBS stores it in its own scene collection. We take it as an argument.
- Fixed seam threshold: moving backgrounds differ, so the neighbour-difference baseline is used.
- Writing OBS scene-collection JSON (adding the stinger for the user): out of scope, an OBS file format we have not read from an official page.
- Track matte output: needs a second encode and two files; WebM alpha covers OBS. Add when a user asks.
- Countdown timers: OBS has its own text/timer sources; a baked countdown cannot be live. Skill text says to use OBS for it.
- Alert placement geometry (research E16): needs a webcam rectangle config; kept out now.
- Shipping `.ectemplate` or preset files: same reason as ADR 0018.
- Audio: stinger sound and loop audio are not checked; no clear rule found.

## Consequences
Additive: one core module, two adapter functions, three adapter render functions, six commands, one doctor flag. No existing interface changes. Open doubts: every number except the OBS fields is a [guess]; `COVER` and the limited-range handling are proven on one wipe only (a pixel-dissolve or a card flip may never reach 98%); the EffectCraft scene loop (does a `Backgrounds` preset cycle exactly over the comp length?) is not tested; the Twitch 25-char limit is unverified [3P]; OBS stinger prose is from source strings and 3P guides, not an official KB page.

## Floors for phase 2
Start only after ADR 0018 is merged.
1. `core.stream_scenes` (`cover_frame`, `check_stinger`, `check_loop`, `check_alert`, `check_set`), tests first with plain lists and boxes.
2. `adapters.alpha.coverage` and `adapters.frames.seam` with generated fixtures (wipe stinger, opaque trap, seamless and jumping loops, VP9 alpha skipped without libvpx).
3. `adapters.effects.stinger`, `scene`, `alert`: stub-CLI tests for the EffectCraft arguments, real ffmpeg tests for the fallback.
4. CLI commands and doctor flag with CLI tests; one manual run on real EffectCraft (stinger, a 10 s scene, a 25-char alert) via `verify-creator-skills`.
5. `skills/stream-scenes-kit`, glossary (Stinger, Transition point, Loop scene, Alert), foundation rows, feature map in CLAUDE.md.
