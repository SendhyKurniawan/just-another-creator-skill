# creator-skills — foundation

Open-source agent skills for creator work (video first, design later). ArtCraft apps first, FFmpeg as the fallback. Every skill ships with an automatic check that runs in CI with no AI.

## Domain (see GLOSSARY.md)

- **MediaInfo**: what a media file is: path, width, height, fps, duration_s, video_codec, audio_codec (None = no audio), size_bytes.
- **Target**: what a platform wants: name, width, height, allowed fps, max_duration_s, allowed codecs, audio required, loudness window (I, peak, LRA). Loaded from `platforms.json`.
- **Finding**: one check result: check id, ok, expected, actual, fix hint.
- **Report**: file + target + findings; `passed` is true only when every finding is ok. Built only through core functions, never by hand in features.
- **LoudnessInfo**: path, integrated_lufs, true_peak_db, lra (read with ffmpeg loudnorm; silence floored at -70).
- **Cue**: start_s, end_s, text (lines split by newline). **Captions**: path + cues (ADR 0006). Target also carries caption limits (line chars, lines, chars a second, cue length).
- **CropPlan**: source, crop size w/h (source pixels), out_w/out_h, keys: CropKey(t_s, x, y) in time order; one key = fixed crop, straight-line moves between keys (ADR 0007, 0009).
- **Chapter**: start_s, title (ADR 0010).
- **Segment**: start_s, end_s. **CutList**: source + segments, in play order (ADR 0008).
- **ArtKind**: name, width, height (None = any), minimum size, max bytes, formats, safe box fractions, exact width flag; loaded from `channel_art.json` (ADR 0020).
- **Levels**: path, step_s, rms_db per window of a stem (ADR 0013).
- **Word**: text, start_s, end_s (ADR 0021; derived from a Cue, not stored on it).
- **AlphaInfo**: path, codec, pix_fmt, has_alpha (what a file claims). **Box**: x0, y0, x1, y1 pixels, edges inclusive (ADR 0018).

## Modules (layers import only downward)

| Layer | Module | Owns | Interface | Hides |
|---|---|---|---|---|
| domain | `creator_skills.domain` | the types above | dataclasses (frozen) | nothing |
| core | `creator_skills.core.export_qa` | export rules | `check_export(info: MediaInfo, target: Target) -> Report` | how each rule compares |
| core | `creator_skills.core.loudness_qa` | loudness rules | `check_loudness(info: LoudnessInfo, target: Target) -> Report` | window compares, fix hints |
| core | `creator_skills.core.subtitles` | caption rules | `lint(caps: Captions, target: Target) -> Report`, `split(cue: Cue, max_chars: int) -> list[Cue]`, `fix(caps: Captions, target: Target) -> Captions` | wrapping, time sharing on split |
| core | `creator_skills.core.vertical` | crop maths | `crop_plan(info: MediaInfo, target: Target, focus: Sequence[tuple[float, float]] = ((0.0, 0.5),)) -> CropPlan` | aspect fit, clamping, even sizes, key checks |
| core | `creator_skills.core.chapters` | YouTube chapter rules | `check_chapters(chapters: list[Chapter], info: MediaInfo) -> Report` | rule numbers |
| core | `creator_skills.core.scenes` | shot rules | `shots(times: Sequence[float], info: MediaInfo, min_shot_s: float = 1.0) -> CutList` | min shot length |
| core | `creator_skills.core.silence` | pause rules | `keep_segments(silences: list[Segment], info: MediaInfo, keep_s: float = 0.15) -> CutList`, `check_pauses(silences: list[Segment], info: MediaInfo, max_pause_s: float) -> Report` | padding, longest pause |
| core | `creator_skills.core.track` | subject track rules | `smooth(samples: list[tuple[float, float \| None]], max_speed: float = 0.5) -> list[tuple[float, float]]`, `check_track(keys: list[tuple[float, float]], max_speed: float) -> Report` (ADR 0023) | hold, median, speed cap, speed check |
| core | `creator_skills.core.reel` | cut list rules | `check_cutlist(cuts: CutList, info: MediaInfo, target: Target, words: list[Word] | None = None) -> Report` (ADR 0022: with words also `no_setup`, `no_aftermath`, `mid_word`) | order, bounds, min length, total length, sentence edges |
| core | `creator_skills.core.moments` | moment scores | `rank(words: list[Word], levels: Levels, keywords: tuple[str, ...] = (), window_s=8.0, step_s=2.0, top=10) -> list[Moment]` | weights, windows |
| core | `creator_skills.core.shape` | sentence-edge shaping | `sentences(words) -> list[list[Word]]`, `shape(moment, words, info, max_s=60.0, lead_s=0.4, tail_s=0.6) -> Segment`, `shape_all(moments, words, info, **kw) -> CutList` | sentence breaks, padding |
| adapters | `creator_skills.adapters.transcript` | transcript file and FilmCraft speech-to-text | `read(path) -> list[Word]`, `write(path, source, words) -> Path`, `generate(video, model, language) -> list[Word]` (FilmCraft `transcript.generate` + `transcript.inspect`, live only) | file shape, tick conversion |
| adapters | `creator_skills.adapters.moments` | moments file | `read(path) -> list[Moment]`, `write(path, source, moments) -> Path` | file shape |
| core | `creator_skills.core.ducking` | music-under-voice rules | `check_ducking(voice: Levels, music: Levels, min_gap_db=10.0, min_recover_db=6.0, gate_db=-45.0, min_gap_s=1.0) -> Report` | speech gate, power means, gap finding |
| adapters | `creator_skills.adapters.audio` (ducking) | stem levels, ducking | `levels(path, step_s=0.1) -> Levels`, `duck(voice, music, out, ratio=8.0) -> Path` (ffmpeg astats, sidechaincompress) | filter graphs, log parsing |
| adapters | `creator_skills.adapters.artcraft` | the ArtCraft app registry (install dirs, CLI names, ports, MCP args for FilmCraft, PhotoCraft, VectorCraft, EffectCraft) remade from Vinciux99/artcraft-claude-skills (MIT) | `cli(app: str) -> Path \| None`, `run(app: str, *args) -> str` (raises `ToolMissing`) | per-OS paths, ports |
| adapters | `creator_skills.adapters.tools` | finding non-ArtCraft binaries (ffmpeg, ffprobe) | `find(name: str) -> Path \| None` (env `CREATOR_SKILLS_<NAME>`, then PATH), `run(exe, *args, stderr=False) -> str` | OS paths |
| adapters | `creator_skills.adapters.probe` | reading media | `probe(path: Path) -> MediaInfo` (FilmCraft `probe` first, ffprobe fallback; raises `ToolMissing` if neither) | both JSON shapes |
| adapters | `creator_skills.adapters.specs` | platform data | `target(name: str) -> Target`, `names() -> list[str]` | JSON file |
| adapters | `creator_skills.adapters.audio` | loudness I/O | `measure(path) -> LoudnessInfo`, `normalize(path, target, out) -> Path` (ffmpeg loudnorm, two-pass linear), `silences(path, noise_db=-35.0, min_s=0.5) -> list[Segment]` (ffmpeg silencedetect) | ffmpeg filters, log parsing |
| adapters | `creator_skills.adapters.scenes` | shot boundaries | `cut_times(path, threshold=0.3, backends=BACKENDS) -> list[float]` (FilmCraft first, ffmpeg `select=gt(scene,T)` fallback; ADR 0024) | tick and log parsing |
| adapters | `creator_skills.adapters.image` | reading still images | `probe(path) -> ImageInfo` (ffprobe; ADR 0012) | pixel formats |
| adapters | `creator_skills.adapters.captions` | caption files | `read(path) -> Captions`, `write(caps, out) -> Path` (SRT) | SRT format |
| adapters | `creator_skills.adapters.chapters` | chapter list files | `read(path) -> list[Chapter]`, `write(chapters, out) -> Path` | description format |
| adapters | `creator_skills.adapters.cutlist` | cut list files | `read(path, source) -> CutList` (one `START END` a line), `read_focus(path) -> list[tuple[float, float]]` (one `TIME FOCUS` a line) | time formats |
| adapters | `creator_skills.adapters.render` | making files | `burn_in(video, srt, out) -> Path`, `reframe(plan: CropPlan, out) -> Path`, `cut(cuts: CutList, out) -> Path` (FilmCraft `run` script first, ffmpeg fallback; ADR 0006, 0007, 0008, 0009) | both backends |
| core | `creator_skills.core.end_screen` | YouTube end screen rules | `check_end_screen(info: MediaInfo, outro_start_s: float, stats: Sequence[SlotStats]) -> Report`, `DEFAULT_SLOTS` | outro window, quiet limits |
| adapters | `creator_skills.adapters.frames` | pixel reads | `slot_stats(path, slots, start_s, rate=2.0) -> list[SlotStats]` (ffmpeg pipe) | crop, sampling, motion and edge maths |
| adapters | `creator_skills.adapters.render` (outro) | appending an outro | `outro(video, out, seconds) -> Path` (ffmpeg only, ADR 0016) | matte and concat graph |
| core | `creator_skills.core.channel_art` | channel art rules | `check_art(info: ImageInfo, kind: ArtKind) -> Report`, `crop_box(width, height, kind, focus=0.5)`, `output_size(box, kind)`, `safe_box(width, height, kind)` | ratio, minimum, safe fractions |
| adapters | `creator_skills.adapters.channel_art` | channel art data | `load_kinds() -> dict[str, ArtKind]` (building reuses `thumbnail.build`) | JSON file |
| core | `creator_skills.core.animated_captions` | animated caption rules | `words(cue) -> list[Word]`, `to_ass(caps, size, style) -> str`, `check_animated(caps, size, mid, gap) -> Report`, `safe_box`, `mid_times`, `gap_times` | word-time split, ASS text, safe zone, visible/safe/lingers/overlap |
| core | `creator_skills.core.lower_third` | lower third rules | `check_lower_third(info, alpha: AlphaInfo, first: Box \| None, shown: Box \| None, plate: Box \| None) -> Report`, `check_batch(rows, infos) -> Report`, `parse_rows(text) -> list[tuple[str, str]]` | alpha truth, safe area, fit, CSV |
| adapters | `creator_skills.adapters.alpha` | reading alpha | `probe(path) -> AlphaInfo`, `box(path, at_s) -> Box \| None` (ffprobe, ffmpeg alphaextract+bbox; libvpx for VP9; ADR 0018) | pixel formats, decoder choice, log parsing |
| adapters | (alpha) | | `diff_box(video, base, at_s) -> Box \| None` (ADR 0021) | blend difference, bbox |
| adapters | `creator_skills.adapters.animate` | animated caption files | `burn(video, ass_text, out) -> Path` (ffmpeg ASS), `overlay(caps, out, size, safe, style) -> Path` (EffectCraft cue clips + ffmpeg placement; ADR 0021, exception to 0002) | libass call, cue template, placement graph |
| adapters | `creator_skills.adapters.effects` | shared EffectCraft render | `build_template(builtin, drop, out) -> Path`, `render_template(template, values, out, fmt="prores") -> Path`, `lower_third(name, title, out, fmt="prores", backends=...) -> Path` (EffectCraft first, ffmpeg fallback; ADR 0018) | run scripts, render flags, fallback graph |
| core | `creator_skills.core.stream_scenes` | stinger, loop scene and alert rules | `check_stinger(info, alpha, coverage, point_s) -> Report`, `check_loop(info, seam, steady, canvas) -> Report`, `check_alert(info, alpha, first, shown, plate) -> Report`, `check_set(infos) -> Report`, `cover_frame(coverage) -> int \| None` | cover frame, seam limit, fit (ADR 0019) |
| adapters | `creator_skills.adapters.alpha` / `frames` / `effects` (stream scenes) | alpha coverage, loop seam, stinger/scene/alert renders | `alpha.coverage(path) -> list[float]`, `frames.seam(path) -> tuple[float, float]`, `effects.stinger(preset, color, seconds, out, fmt, backends)`, `effects.scene(kind, text, seconds, size, out, backends)`, `effects.alert(name, out, fmt, seconds, backends)` (ADR 0019) | limited-range alpha, run scripts, loop-safe preset |
| features | `creator_skills.cli` | the command line | `creator-skills <skill> ...` prints ONE JSON line, exit 0 pass / 1 fail / 2 tool missing | argparse |
| skills | `skills/artcraft/SKILL.md` | HOW to drive ArtCraft: setup, MCP connect, live vs headless, ground rules, troubleshooting (remade, compact, credited) | text | — |
| skills | `skills/<name>/SKILL.md` | WHAT good work is: workflow, craft rules, checks. Says "drive the app with the artcraft skill" and never repeats control details | text; calls the CLI | — |

Every piece of state has one owner: platform data → `specs`; ArtCraft paths/ports → `artcraft`; other tool paths → `tools`; nothing else is stateful.

## Seams

All I/O (subprocess, disk, JSON files) is in `adapters/`. Adapters parse tool output into domain types and raise clear errors at the edge. Core is pure and trusts its types. ArtCraft command names live only in `adapters/`.

## Load-bearing choices (ADRs)

- 0001 One Python package, run by skills as `creator-skills` (install and name: ADR 0025) (rejected: standalone scripts copied into each skill folder).
- 0002 ArtCraft first, FFmpeg fallback, both behind adapters (rejected: ArtCraft only; FFmpeg only).
- 0003 Checks run on generated fixtures in CI, no AI (rejected: agent evals in CI).
- 0005 Control know-how lives in one `artcraft` skill + adapter, remade from Vinciux99/artcraft-claude-skills (MIT, credited); craft skills never repeat it (rejected: depend on the other plugin; repeat control steps in every skill).
- 0004 Runtime is stdlib only; dev uses pytest, ruff, static-ffmpeg (rejected: runtime deps like ffmpeg-python).
- 0006 Captions carry their path; SRT I/O in `adapters.captions`; render starts as `burn_in` (rejected: loose path argument; a general render plan before it is needed).
- 0007 One fixed crop a clip: CropPlan, `core.vertical.crop_plan`, `render.reframe` (rejected: general render plan; subject tracking; moving crops).
- 0012 Images: ImageInfo, `adapters.image.probe` via ffprobe (rejected: PhotoCraft info first, no format or alpha; reuse MediaInfo).
- 0010 Chapters: Chapter, `core.chapters.check_chapters`, `adapters.chapters` (rejected: FilmCraft project markers; metadata chapters; a target).
- 0009 Moving crop from focus keys: CropKey, CropPlan.keys, `crop_plan(focus=...)`, `cutlist.read_focus`, keyframed reframe (rejected: automatic tracking; a second plan type; eased motion).
- 0011 Silence cut: `audio.silences`, `core.silence`, reuse `render.cut` (rejected: FilmCraft transcript route in CLI; filler words in CLI; a target; a Silence type).
- 0024 Scenes: `core.scenes`, `adapters.scenes` (rejected: FilmCraft marker export; PySceneDetect; merging short shots; cutting inside `scenes`) — accepted.
- 0016 End screen and outro: Slot/SlotStats, `core.end_screen`, `adapters.frames`, `render.outro` (rejected: EffectCraft adapter function; custom slots; scene detection for the outro start; a target) — accepted.
- 0022 Transcribe, moments, shape: Moment, `adapters.transcript`, `core.moments`, `core.shape`, `check_cutlist(words=)` (rejected: Transcript class, own speech recognition, laughter score, required words, shaping inside reel).
- 0021 Animated captions: Word, `core.animated_captions`, `adapters.animate` (burn = ffmpeg ASS, overlay = EffectCraft pop only), `alpha.diff_box` (exception to 0002; rejected: ffmpeg alpha route, word times from audio, word times on Cue) — accepted.
- 0023 Track: `frames.motion_x`, `core.track`, `cutlist.write_focus`; focus keys stay `list[tuple[float, float]]` (rejected: face/person detection, numpy/opencv, frame-to-frame difference, a Track type) - accepted.
- 0018 Lower thirds and the shared EffectCraft render adapter: AlphaInfo/Box, `core.lower_third`, `adapters.alpha`, `adapters.effects` (rejected: shipping a template file; trusting pix_fmt for alpha; extending MediaInfo; FilmCraft for alpha) — accepted.
- 0019 Stream scenes kit: `core.stream_scenes`, `alpha.coverage`, `frames.seam`, `effects.stinger/scene/alert` (rejected: new domain types; reading the point from the file; a fixed seam limit; writing OBS scene files; track matte; baked countdowns; placement geometry) — accepted.
- 0014 Audio clean-up QA: `AudioHealth`, `FixPlan`, `audio.health`/`audio.clean`, `core.cleanup`, `render.clean_audio` (rejected: FFT in Python; auto declip; sibilance/echo checks; a target; AI denoise).
- 0025 Rename to just-another-creator-skill; skills call the installed `creator-skills` command, not `uvx` (rejected: renaming the command too) — accepted.
- 0013 Music ducking QA: Levels, `core.ducking`, `audio.levels`/`duck`, two stems in (rejected: mixed-file input, which needs AI; FilmCraft generateDucking in the CLI).
- 0020 Channel art: ArtKind in data, `core.channel_art`, reuse `thumbnail.build` (rejected: a pixel check for the safe box; the old 2048x1152 minimum; a new build function; copying a core import across core modules).
- 0008 Cut lists: CutList, `adapters.cutlist`, `core.reel.check_cutlist(cuts, info, target)`, `render.cut` (rejected: several sources; transitions; automatic highlight picking; reordering).

## Feature map

| Feature | Modules | Status |
|---|---|---|
| artcraft (control) | adapters.artcraft, skills/artcraft | built |
| export-qa | domain, core.export_qa, adapters.probe/specs/tools/artcraft, cli, skills/export-qa | built |
| loudness-qa | + core.loudness_qa, adapters.audio/tools/specs, cli, skills/loudness-qa | built |
| subtitle-cutting | + domain Cue/Captions, core.subtitles, adapters.captions, adapters.render (burn_in), cli `subtitles-qa`, `burn-in`, skills/subtitle-cutting | built |
| shorts-vertical | + domain CropPlan, core.vertical, adapters.render (reframe), cli `vertical`, skills/shorts-vertical; reuses check_export | built |
| crop tracking | domain CropKey/CropPlan, core.vertical, adapters.cutlist (read_focus), adapters.render (reframe), cli `vertical --track`, skills/shorts-vertical | built |
| track | core.track, adapters.frames (motion_x), adapters.cutlist (write_focus), cli `track`, `track-qa`, skills/shorts-vertical | built |
| highlight-reel | + domain Segment/CutList, core.reel, adapters.cutlist, adapters.render (cut), cli `reel`, skills/highlight-reel; reuses check_export | built |
| chapters-qa | + domain Chapter, core.chapters, adapters.chapters, cli `chapters-qa`, skills/chapters-qa; reuses probe | built |
| scenes | core.scenes, adapters.scenes (FilmCraft `clip.sceneEditDetection` first, ffmpeg scene filter fallback), adapters.cutlist (write), cli `scenes`, skills/scenes; reuses Segment/CutList | built |
| transcribe-moments | domain Moment, core.moments, core.shape, core.reel (words), adapters.transcript, adapters.moments, adapters.audio (levels), adapters.cutlist (write), cli `transcribe`, `moments`, `shape`, `reel --transcript`, skills/transcribe-moments | built |
| silence-cut | core.silence, adapters.audio (silences), adapters.render (cut), cli `silence-cut`, `silence-qa`, skills/silence-cut | built |
| emote-pack | domain.EmoteKind, data/emotes.json, core.emote, adapters.emotes, cli `emote-pack`, `emote-qa`, skills/emote-pack | built |
| end-screen-and-outro-kit | domain Slot/SlotStats, core.end_screen, adapters.frames, adapters.render (outro), cli `end-screen-qa`, `end-screen-build`, skills/end-screen-and-outro-kit | built |
| audio-cleanup-qa | domain AudioHealth/FixPlan, core.cleanup, adapters.audio (health, clean), adapters.render (clean_audio), cli `cleanup-qa`, skills/audio-cleanup-qa | built |
| music-ducking-qa | domain Levels, core.ducking, adapters.audio (levels, duck), adapters.probe, cli `ducking-qa`, `duck`, skills/music-ducking-qa | built |
| channel-art | domain ArtKind, data/channel_art.json, core.channel_art, adapters.channel_art, adapters.thumbnail (build), cli `channel-art-qa`, `channel-art`, skills/channel-art (ADR 0020) | built |
| animated-captions | domain Word, core.animated_captions, adapters.animate, adapters.alpha (diff_box), adapters.effects (render_template), cli `captions-animate`, `captions-animate-qa`, skills/animated-captions; reuses core.subtitles.lint | built |
| design skills | later: adapters.playwright, core.layout checks | later |
| thumbnail-pack | core.thumbnail, adapters.thumbnail (build), adapters.image, cli `thumbnail-qa`, `thumbnail`, skills/thumbnail-pack (ADR 0015); PhotoCraft first, ffmpeg fallback | built |

## Load test (2026-12-20)

- export-qa: probe → check_export → Report → CLI JSON. Fits.
- loudness-qa: new LoudnessInfo + audio adapter + core module; Target already carries the loudness window. Fits, additive only.
- subtitle-cutting: Cue + lint/split reuse Report/Finding; burn-in through render. Fits.
- 2026-12-21 recheck: did not fit (lint had no path, no SRT adapter, render plan undefined). Fixed by ADR 0006, approved by owner.
- shorts-vertical: CropPlan + render; result checked by check_export with target `youtube-shorts`. Fits.
- highlight-reel: CutList validated by core, rendered by render, checked by check_export. Fits.
No interface above has to change for these; each adds a module. Passes.
- 2026-12-21 recheck: shorts-vertical needed a plan type and a render call. Added by ADR 0007, approved by owner.
- 2026-12-21 recheck: highlight-reel needed Segment/CutList, a cut list reader, a target on check_cutlist and a render call. Added by ADR 0008, approved by owner.
- 2026-12-21 recheck: crop tracking needed a moving crop. CropPlan gets keys by ADR 0009, approved by owner.
- 2026-12-21: chapters-qa needs a Chapter type, a reader and a rule module. Added by ADR 0010, approved by owner.
- 2026-12-21: silence-cut needs a silence reader and pause rules; reuses Segment, CutList, render.cut. Added by ADR 0011, approved by owner.
- 2026-12-21: emote-pack needs EmoteKind data, a set checker and a PhotoCraft/ffmpeg builder; reuses ImageInfo and probe. Added by ADR 0017, approved by owner.
- 2026-12-21: thumbnail-pack adds one core module, one adapter module (reuses `render._first_working`) and two commands; ImageInfo unchanged. ADR 0015, accepted by the COO.
- 2026-12-21: channel-art adds one type, one data file, one core module, one small adapter module and two commands; reuses ImageInfo and `thumbnail.build`. ADR 0020, accepted by the COO.
- 2026-12-21: stream-scenes-kit adds one core module, functions in alpha, frames and effects, six commands; no new types. ADR 0019, accepted by the COO.
