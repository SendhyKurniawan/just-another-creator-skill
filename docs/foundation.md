# creator-skills — foundation

Open-source agent skills for creator work (video first, design later). ArtCraft apps first, FFmpeg as the fallback. Every skill ships with an automatic check that runs in CI with no AI.

## Domain (see GLOSSARY.md)

- **MediaInfo**: what a media file is: path, width, height, fps, duration_s, video_codec, audio_codec (None = no audio), size_bytes.
- **Target**: what a platform wants: name, width, height, allowed fps, max_duration_s, allowed codecs, audio required, loudness window (I, peak, LRA). Loaded from `platforms.json`.
- **Finding**: one check result: check id, ok, expected, actual, fix hint.
- **Report**: file + target + findings; `passed` is true only when every finding is ok. Built only through core functions, never by hand in features.
- **LoudnessInfo**: path, integrated_lufs, true_peak_db, lra (read with ffmpeg loudnorm; silence floored at -70).
- Later floors add: **Cue** (start, end, text), **CutList** (ordered segments, no overlap), **CropPlan**.

## Modules (layers import only downward)

| Layer | Module | Owns | Interface | Hides |
|---|---|---|---|---|
| domain | `creator_skills.domain` | the types above | dataclasses (frozen) | nothing |
| core | `creator_skills.core.export_qa` | export rules | `check_export(info: MediaInfo, target: Target) -> Report` | how each rule compares |
| core | `creator_skills.core.loudness_qa` | loudness rules | `check_loudness(info: LoudnessInfo, target: Target) -> Report` | window compares, fix hints |
| core | `creator_skills.core.subtitles` (floor 3) | caption rules | `lint(cues: list[Cue], target: Target) -> Report`, `split(cue: Cue, max_chars: int) -> list[Cue]` | |
| core | `creator_skills.core.vertical` / `.reel` (floors 4-5) | plans | `crop_plan(info, target) -> CropPlan`, `check_cutlist(cuts: CutList, info) -> Report` | |
| adapters | `creator_skills.adapters.artcraft` | the ArtCraft app registry (install dirs, CLI names, ports, MCP args for FilmCraft, PhotoCraft, VectorCraft, EffectCraft) remade from Vinciux99/artcraft-claude-skills (MIT) | `cli(app: str) -> Path \| None`, `run(app: str, *args) -> str` (raises `ToolMissing`) | per-OS paths, ports |
| adapters | `creator_skills.adapters.tools` | finding non-ArtCraft binaries (ffmpeg, ffprobe) | `find(name: str) -> Path \| None` (env `CREATOR_SKILLS_<NAME>`, then PATH), `run(exe, *args, stderr=False) -> str` | OS paths |
| adapters | `creator_skills.adapters.probe` | reading media | `probe(path: Path) -> MediaInfo` (FilmCraft `probe` first, ffprobe fallback; raises `ToolMissing` if neither) | both JSON shapes |
| adapters | `creator_skills.adapters.specs` | platform data | `target(name: str) -> Target`, `names() -> list[str]` | JSON file |
| adapters | `creator_skills.adapters.audio` | loudness I/O | `measure(path) -> LoudnessInfo`, `normalize(path, target, out) -> Path` (ffmpeg loudnorm, two-pass linear) | ffmpeg filters, log parsing |
| adapters | `creator_skills.adapters.render` (floors 3-5) | making files | `render(plan, out) -> Path` (FilmCraft `run` script first, ffmpeg fallback) | both backends |
| features | `creator_skills.cli` | the command line | `creator-skills <skill> ...` prints ONE JSON line, exit 0 pass / 1 fail / 2 tool missing | argparse |
| skills | `skills/artcraft/SKILL.md` | HOW to drive ArtCraft: setup, MCP connect, live vs headless, ground rules, troubleshooting (remade, compact, credited) | text | — |
| skills | `skills/<name>/SKILL.md` | WHAT good work is: workflow, craft rules, checks. Says "drive the app with the artcraft skill" and never repeats control details | text; calls the CLI | — |

Every piece of state has one owner: platform data → `specs`; ArtCraft paths/ports → `artcraft`; other tool paths → `tools`; nothing else is stateful.

## Seams

All I/O (subprocess, disk, JSON files) is in `adapters/`. Adapters parse tool output into domain types and raise clear errors at the edge. Core is pure and trusts its types. ArtCraft command names live only in `adapters/`.

## Load-bearing choices (ADRs)

- 0001 One Python package, run by skills as `uvx creator-skills` (rejected: standalone scripts copied into each skill folder).
- 0002 ArtCraft first, FFmpeg fallback, both behind adapters (rejected: ArtCraft only; FFmpeg only).
- 0003 Checks run on generated fixtures in CI, no AI (rejected: agent evals in CI).
- 0005 Control know-how lives in one `artcraft` skill + adapter, remade from Vinciux99/artcraft-claude-skills (MIT, credited); craft skills never repeat it (rejected: depend on the other plugin; repeat control steps in every skill).
- 0004 Runtime is stdlib only; dev uses pytest, ruff, static-ffmpeg (rejected: runtime deps like ffmpeg-python).

## Feature map

| Feature | Modules | Status |
|---|---|---|
| artcraft (control) | adapters.artcraft, skills/artcraft | built |
| export-qa | domain, core.export_qa, adapters.probe/specs/tools/artcraft, cli, skills/export-qa | built |
| loudness-qa | + core.loudness_qa, adapters.audio/tools/specs, cli, skills/loudness-qa | built |
| subtitle-cutting | + core.subtitles, adapters.render (burn-in) | planned |
| shorts-vertical | + core.vertical, adapters.render; reuses check_export with a Shorts target | planned |
| highlight-reel | + core.reel, adapters.render; reuses check_export | planned |
| design skills | later: adapters.playwright, core.layout checks | later |

## Load test (2026-12-20)

- export-qa: probe → check_export → Report → CLI JSON. Fits.
- loudness-qa: new LoudnessInfo + audio adapter + core module; Target already carries the loudness window. Fits, additive only.
- subtitle-cutting: Cue + lint/split reuse Report/Finding; burn-in through render. Fits.
- shorts-vertical: CropPlan + render; result checked by check_export with target `youtube-shorts`. Fits.
- highlight-reel: CutList validated by core, rendered by render, checked by check_export. Fits.
No interface above has to change for these; each adds a module. Passes.
