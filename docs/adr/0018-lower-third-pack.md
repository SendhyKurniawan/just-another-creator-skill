# Lower thirds and the shared EffectCraft render adapter: AlphaInfo, Box, adapters.alpha, adapters.effects, core.lower_third

Status: accepted (2026-12-21, COO)

## Facts checked
Run on this machine, 2026-12-21, `effectcraft-cli` 0.26.0 (headless) at `C:/Program Files/EffectCraft/`, ffmpeg 9.0.2, ffprobe.
- Help and `commands` list: `render [--comp C] --out FILE [--format F] [--prores PROFILE] [--webm-codec vp9|av1] [--channels rgb|rgba] ... | --template T.ectemplate [--values V.json]`; `render-frame ... --transparent`; `run --commands FILE` (JSON Lines `{"command":ID,"params":{}}`); `exec ID --params JSON`.
- Command ids used and seen working: `templates.list`, `templates.create {id}`, `edit.clear {layers}`, `essential.list`, `essential.exportTemplate {path}`, `essential.templateInfo {path}`, `comp.info`.
- `templates.list` has a built-in `lower-third` (1920x1080, 30 fps, 6 s, controls `Name`, `Title`, `Bar Color`). `templates.create {id:"lower-third"}` then `essential.exportTemplate {path}` in one `run --commands` file writes a real `.ectemplate` with no GUI (one process: state does not carry across separate calls).
- Trap: the built-in has a layer "Preview Background (delete over footage)". `render --channels rgba` on it still gives `yuva444p12le` but alpha is opaque everywhere (alpha bbox = whole frame). Deleting it with `edit.clear {layers:["Preview Background (delete over footage)"]}` before export fixes it: alpha bbox at t=3 s is x 140..899, y 785..934 (the bar), and the first frame is fully clear.
- `render --template T --values V.json --out X.mov --format prores --prores 4444 --channels rgba`: 5 s for 180 frames, 56 MB, `prores` `yuva444p12le`. `--format webm --webm-codec vp9 --channels rgba`: 19 s, 0.2 MB. V.json keys are the control names: `{"Name":"Ada Lovelace","Title":"Analyst"}`. `"Bar Color":"#ff0000"` is accepted (render ran; the colour was not looked at).
- Overflow: a 45-char name with a 37-char title widened the alpha bbox to x 0..1276: text leaves the bar. Empty values (`""`) render the bar alone, so "diff vs empty render" is measurable from alpha alone.
- ffprobe on the VP9 file: `pix_fmt=yuv420p` plus stream tag `alpha_mode=1`. The default ffmpeg decoder drops the alpha (a filter on `alphaextract` fails); `-c:v libvpx-vp9` before `-i` gives `yuva420p` and the right bbox.
- ffmpeg fallback proven: transparent `color` base, `overlay` of a coloured `color` plate (`drawbox` does NOT write alpha onto a clear base), `drawtext`, `prores_ks -profile:v 4444 -pix_fmt yuva444p10le`: alpha bbox equals the plate.

## Rules and numbers
No platform publishes a lower-third rule. Our numbers:
- Duration 4 to 8 s: [guess], from the research table (docs/research/deep/film-effect.md, E1).
- Title-safe: graphics inside the centre 90% of the frame (5% each side). EBU R 95 names a Graphics Safe Area (https://tech.ebu.ch/docs/r/r095.pdf, read 2026-12-21); I could not read its percentages from the PDF, so 90% is [guess] from common citation of that document. YouTube names no safe area.
- Fit: the alpha bbox of the named clip at its hold frame may not grow past the empty render's bbox (2 px tolerance [guess]). Hold frame = half the duration (3 s of 6, proven: the plate is fully in).
- Alpha: pixel format with alpha (`yuva*`, `gbrap*`, `rgba`, `bgra`, `argb`, `abgr`, `ya8`, `ya16*`) or, for vp8/vp9, tag `alpha_mode=1`. ProRes alpha needs profile 4444 (ffmpeg docs, prores_ks: https://ffmpeg.org/ffmpeg-codecs.html); the VP9 alpha side channel is in the WebM spec (https://www.webmproject.org/docs/container/). Both read as background; behaviour verified above.

## Decision
- Two domain types, frozen, appended to `domain.py`. `MediaInfo` has no pixel format or stream tags and `ImageInfo` is for stills; changing `MediaInfo` would break every caller.
  - `AlphaInfo(path: str, codec: str | None, pix_fmt: str | None, has_alpha: bool)`: what the file claims.
  - `Box(x0: int, y0: int, x1: int, y1: int)`: pixel rectangle, edges inclusive. `None` stands for "no visible pixel".
- `core.lower_third` (pure), new module:
  - `MIN_S = 4.0`, `MAX_S = 8.0`, `SAFE = 0.90`, `FIT_PX = 2`.
  - `check_lower_third(info: MediaInfo, alpha: AlphaInfo, first: Box | None, shown: Box | None, plate: Box | None) -> Report`. Target `lower-third`. Findings: `alpha` (the file claims alpha AND `first` is None, so it is really clear at frame 0; this catches the opaque trap), `duration` (4 to 8 s), `safe` (`shown` inside the centre 90% of `info` width and height; "not measured" fails), `fit` (`shown` within `plate` grown by `FIT_PX`; `plate` None fails). Each has a fix hint.
  - `check_batch(rows: Sequence[tuple[str, str]], infos: Sequence[MediaInfo]) -> Report`: rows = clips, names unique, durations equal.
  - `parse_rows(text: str) -> list[tuple[str, str]]`: CSV with header `name,title` (stdlib `csv`), blank names rejected.
- `adapters.alpha` (new, all I/O): `probe(path: Path) -> AlphaInfo` (ffprobe `pix_fmt` and `alpha_mode` tag); `box(path: Path, at_s: float) -> Box | None` (ffmpeg `alphaextract,bbox` on one frame, `-c:v libvpx-vp9` for VP9, parse the `bbox` log line). Raises `ToolMissing` without ffmpeg, `ToolFailed` when the decoder cannot show alpha.
- `adapters.effects` (new, the shared EffectCraft render adapter; `artcraft.run` and ADR 0006's `_first_working` are reused):
  - `build_template(builtin: str, drop: Sequence[str], out: Path) -> Path`: writes the `run --commands` file (`templates.create`, one `edit.clear` per name in `drop`, `essential.exportTemplate`) and runs it on `effectcraft`. Nothing ships in the repo: the template is made at run time from the built-in, so there is no binary asset to trust or update.
  - `render_template(template: Path, values: Mapping[str, str], out: Path, fmt: str = "prores") -> Path`: writes V.json and runs `render --template --values --channels rgba` (`--format prores --prores 4444`, or `--format webm --webm-codec vp9`). `fmt` is `prores` or `webm`.
  - `lower_third(name: str, title: str, out: Path, fmt: str = "prores", backends: tuple[str, ...] = ("effectcraft", "ffmpeg")) -> Path`: EffectCraft is `build_template("lower-third", ["Preview Background (delete over footage)"], ...)` then `render_template`; ffmpeg is overlay plate + `drawtext` + `prores_ks` 4444 or `libvpx-vp9 yuva420p`. First backend that writes the file wins (ADR 0002).
  - For a batch the CLI builds the template once: `lower_third` takes no template, so the batch path calls `build_template` then `render_template` per row, and uses `lower_third` only for single clips and the ffmpeg fallback.
- CLI, appended to `cli.py`:
  - `lower-third --name N --title T --out OUT [--format prores|webm]`: build, then QA (below). Also writes an empty render next to OUT (`OUT.empty.mov`, deleted after QA) to get the plate.
  - `lower-thirds CSV --out DIR [--format prores|webm]`: one clip per row (`NN-slug.mov`), each QA'd, then `check_batch`. Exit 1 if any finding fails.
  - `lower-third-qa FILE --empty FILE`: `probe`, `alpha.probe`, `alpha.box` at 0 s and at half duration on FILE, at half duration on the empty clip, then `check_lower_third`.
  - `doctor` gains `can_lower_third` (EffectCraft or ffmpeg found).
- Skill `skills/lower-third-pack`: what a good lower third is (short name and title, 4 to 8 s, inside safe area, in over the video, not covering the face), the three commands, which format for which editor (ProRes 4444 for Premiere/Resolve/Final Cut, WebM for OBS and the web), a size warning (56 MB a clip, so a 50-guest batch is about 3 GB), and the optional live step to restyle the template with the artcraft skill.
- CI: `tests/` builds clips with ffmpeg only: a clear-start overlay clip (prores_ks 4444), a "claims alpha but opaque" clip, an opaque h264 clip, a text-too-wide clip, a VP9 alpha clip (skipped when libvpx is missing). EffectCraft is tested with a stub CLI (env override) that records its arguments and writes a file; the real engine is a manual `verify-creator-skills` step. No AI.

## How later skills reuse this
`stinger-export`, `stream-scenes-kit` and `animated-captions` each get their own ADR. They would call `effects.render_template` with their own `.ectemplate` (made by their own `build_template` list, or a `run` script that uses `comp.new` and `layer.*`), `alpha.probe` and `alpha.box` for their checks (stinger: coverage frame; alerts: the 25-char name fit) and add only a core module and commands. A new template route or a new render format is a new function in `effects`, not a change to these. Nothing here is designed for them.

## Rejected
- Shipping a `.ectemplate` in the repo: a 125 KB binary we cannot review, tied to engine 0.26. Building it from the built-in each run is a few lines and always matches the installed engine. Cost: one extra `run`, about one second.
- Trusting `pix_fmt` for the alpha check: the built-in's background layer proved it lies (alpha flagged, opaque). Alpha is measured on frame 0.
- Adding `pix_fmt` and tags to `MediaInfo`: an interface change for one skill.
- FilmCraft for this: its `graphics.template.apply` puts titles on a sequence and exports with the video burned in, not an alpha clip. No alpha route found there.
- `--channels rgba` PNG sequences, EXR, GIF: not needed for editors or OBS. Add when a user asks.
- Animating the ffmpeg fallback: it is a static plate that appears at 0.5 s; the EffectCraft clip is the real thing.

## Consequences
Additive: two types, one core module, two adapter modules, three commands, one doctor flag. No existing interface changes. Open doubts: the 90% safe margin and 4 to 8 s are guesses; the `Bar Color` value format is unconfirmed; the fallback font path is a shortcut (Windows `arial.ttf`, else DejaVu) and needs a check on Linux; the built-in layer name can change with the engine, so `build_template` must fail loudly if `edit.clear` matches nothing.

## Floors for phase 2
1. Domain types and `core.lower_third` (checks, CSV rows), tests first.
2. `adapters.alpha` with generated alpha, opaque, trap and VP9 fixtures.
3. `adapters.effects`: `render_template` and `build_template` against the stub CLI, then `lower_third` with the ffmpeg fallback on real ffmpeg.
4. CLI commands, `doctor` flag, CLI tests; one manual run on real EffectCraft.
5. `skills/lower-third-pack`, glossary, foundation row, feature map in CLAUDE.md.
