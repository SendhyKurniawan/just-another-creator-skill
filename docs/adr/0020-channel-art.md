# Channel art: channel-art-qa and channel-art, kinds in data

Status: accepted (2026-12-21, COO)

## Specs (checked 2026-12-21)
Official, read today: https://support.google.com/youtube/answer/12950272 gives ONE number: banner "at least 2560x1440 px to achieve the best display on all devices". It names no ratio, safe area, file size or format. https://www.twitch.tv/creatorcamp/en/paths/establish-your-brand/personal-branding lists chapter titles only: NO banner, offline, panel or 320 px number (the research rows A10, V11, V12 that call 320 px and 1080x720 "official" are wrong). help.twitch.tv and the Elgato guide URL gave 404 or a loading shell. So every number below except 2560x1440 is [3P] or [guess].
- YouTube banner: min 2560x1440 (official); 16:9 ratio, 6 MB, JPG or PNG [3P] https://wyzowl.com/youtube-banner-size/amp , https://async.com/blog/youtube-banner-size/ . Older [3P] minimum 2048x1152 is dropped: the official page now says 2560x1440.
- YouTube safe area [3P]: 1546x423 centred in 2560x1440 (all devices); 1235x338 is the same box at the old 2048x1152 minimum (ratio 0.604 x 0.294 both times). Stored as fractions.
- Twitch profile banner [3P]: 1200x480, 10 MB, JPG/PNG/GIF. Twitch offline screen [3P]: 1920x1080, 10 MB. Source: https://marketplace.elgato.com/learn/how-to/twitch-graphics-size-guide (not readable today; figures from research notes).
- Twitch panels: 320 px wide, any height [3P] (research says Creator Camp; not on the page). Panel file cap 2.9 MB is a [guess] from memory; flagged unconfirmed.

## PhotoCraft (photocraft-cli 0.24.6, `C:/Program Files/PhotoCraft/photocraft-cli.exe`, run today)
- `commands` listed: `image.crop`, `image.imageSize`, `image.canvasSize` (`anchor`, `extensionColor`), `layer.new.artboard`, `slice.fromGuides`, `file.generate.imageAssets`. `run --new '{"width":3000,"height":2000,"background":"#336699"}' --out s.png` made a source.
- Verified: `run s.png --cmd image.crop --params '{"x":0,"y":280,"width":3000,"height":1688,"targetWidth":2560,"targetHeight":1440}' --out b.png` and the same with `--out b.jpg --quality 85`: both returned `documentWidth 2560, documentHeight 1440`; `info` confirmed. Same call as ADR 0015.
- Not run: `slice.fromGuides`, `file.generate.imageAssets`, `image.canvasSize` (listed only). Not needed.

## Decision
- Domain, appended: `ArtKind(name: str, width: int, height: int | None, min_width: int, min_height: int, max_bytes: int, formats: tuple[str, ...], safe: tuple[float, float] | None, exact_width: bool)`. `height None` = any height (panel). `safe` = centred box as fractions of width and height.
- `src/creator_skills/data/channel_art.json`, like `emotes.json`: `youtube-banner` (2560x1440, min 2560x1440, 6 MB, jpeg/png, safe 0.604 x 0.294), `twitch-banner` (1200x480, 10 MB, jpeg/png/gif), `twitch-offline` (1920x1080, 10 MB, jpeg/png/gif), `twitch-panel` (width 320, `exact_width`, 2.9 MB, jpeg/png/gif). A `_about` line says which numbers are [3P] or [guess]. Adding a kind is a data-only change.
- `core/channel_art.py` (pure): `check_art(info: ImageInfo, kind: ArtKind) -> Report`, findings `format`, `ratio` (kinds with a height, within 1 %), `min_size` (or `exact_width` for panels), `file_size`; each with a fix hint; target name is the kind name. `crop_box(width, height, kind, focus=0.5) -> (x, y, w, h)`: largest box of the kind's ratio (the whole image when height is None); focus slides it along the free axis. `output_size(box, kind) -> (w, h)`: kind width, capped at the box width (no upscale), height by ratio. `safe_box(width, height, kind) -> (x, y, w, h) | None`. The ratio maths duplicates about 8 lines of `core.thumbnail.crop_box`: core modules import only domain (`tests/test_layers.py`), so `core.channel_art` cannot import `core.thumbnail`, and `core/thumbnail.py` stays unchanged (COO ruling).
- `adapters/channel_art.py`: `load_kinds() -> dict[str, ArtKind]` only. Building reuses `adapters.thumbnail.build(src, out, box, size)` (PhotoCraft `image.crop` with `targetWidth/targetHeight`, ffmpeg fallback; ADR 0002, 0015). Output `.jpg` or `.png` only; an animated or GIF output is out of scope.
- CLI `channel-art-qa FILE --kind NAME`: probe, `check_art`, JSON report plus `"safe_box": [x, y, w, h]` (null if none), exit 1 on a failed finding, exit 2 for an unknown kind or a missing file.
- CLI `channel-art SRC --kind NAME --out OUT [--focus 0.5]`: probe, `crop_box`, `output_size`, `thumbnail.build`, probe the result, `check_art`, same JSON.
- Skill `skills/channel-art`: spec table with links and the official/[3P]/[guess] marks, layout rules (subject and text inside the safe box, background fills the rest, nothing on the far sides, readable at 320 px), commands, eye checks. Design of the picture is the `artcraft` skill's PhotoCraft work (`layer.new.artboard`, `slice.fromGuides` for panel sets); this skill owns what good is and the final fit and check.

## Rejected
- A pixel check that "nothing important is outside the safe box": "important" needs AI to find, and an edge-density threshold would be a guess. The tool reports the box; the skill makes the agent look at it. The `min_size`, `ratio`, bytes and format checks are exact.
- Checking the old 2048x1152 minimum: the official page now says 2560x1440, so a pass at 2048 could be a false pass.
- A new adapter build function: `thumbnail.build` already does crop plus scale on both backends.
- Panel sets or slicing in the CLI: panels are one image each; `--kind twitch-panel` per file.
- Constants in code: four kinds with six fields each are data, as emotes are.
- A `--quality` or `--max-mb` option: the finding names the fix.

## Consequences
Additive: one type, one data file, one core module, one tiny adapter module, two commands, one skill, glossary and foundation rows. `ImageInfo`, `probe`, `thumbnail.build`, `render` unchanged. Risk: every Twitch number is third-party or a guess; confirm on the Twitch upload screens and fix the JSON. YouTube safe box is [3P].

## Floors (phase 2, each test-first, `uv run python tools/verify.py` green, one commit)
1. `ArtKind`, `channel_art.json`, `adapters/channel_art.load_kinds`: tests on the loaded kinds.
2. `core/channel_art.py`: tests per finding, `crop_box` (wide, tall, panel), `output_size` (no upscale), `safe_box`; generated `ImageInfo` values only.
3. CLI `channel-art-qa`, `channel-art`: tests on generated ffmpeg images, ffmpeg path always, PhotoCraft path skipped when not installed.
4. Skill `skills/channel-art`, glossary, foundation rows and load-test line, CLAUDE.md feature map; skill tests pass.
