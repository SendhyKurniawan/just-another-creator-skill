# Thumbnail pack: thumbnail-qa and thumbnail, specs in core

Status: accepted (2026-12-21, COO)

## Specs (checked 2026-12-21)
Official page https://support.google.com/youtube/answer/72431 says: video thumbnails 3840x2160, minimum 640 px wide, 16:9; Shorts thumbnails 2160x3840, minimum 640 px high, 9:16; podcast playlist thumbnails 1:1; JPG or PNG; 50 MB at most (podcast 10 MB on mobile). The page names no safe zone and no timestamp zone. A/B "Test and compare" is at https://support.google.com/youtube/answer/16391400 (up to 3 thumbnails; nothing a file can be checked against). Older notes say 1280x720 and 2 MB: they are out of date. The timestamp overlap in the bottom-right corner is only [3P] and unmeasured, so it is not checked.

## Decision
- No domain type. Built on `ImageInfo` (ADR 0012), `Report`, `Finding`.
- `core/thumbnail.py` (pure): `KINDS = {"video": (16, 9), "shorts": (9, 16), "podcast": (1, 1)}`, `MIN_SHORT_SIDE = 640`, `MAX_BYTES = 50 * 1024 * 1024`, `FORMATS = ("jpeg", "png")`.
  - `check_thumbnail(info: ImageInfo, kind: str = "video") -> Report`: findings `format`, `ratio` (exact within 1 %), `min_size` (640 on the named side), `file_size` (<= 50 MB). Each has a fix hint. Target name in the report is `youtube-thumbnail-<kind>`.
  - `crop_box(width: int, height: int, kind: str = "video", focus: float = 0.5) -> tuple[int, int, int, int]`: the largest box `(x, y, w, h)` of the kind's ratio inside the source; `focus` (0..1) slides it along the free axis. Even sizes.
  - `output_size(kind: str, width: int | None = None) -> tuple[int, int]`: default 1920 wide for video (1080 wide for shorts and podcast); never above the box (no upscale beyond the crop is forced; the caller passes the box width as a cap).
- `adapters/thumbnail.py`: `render(src: Path, out: Path, box, size, backends=("photocraft", "ffmpeg")) -> Path`, reusing `render._first_working`. PhotoCraft: `run SRC --cmd image.crop --params {x,y,width,height,targetWidth,targetHeight} --out OUT` (extension picks JPG or PNG). ffmpeg: `-vf crop=...,scale=...`, `-q:v 2` for JPEG, one frame.
- CLI `thumbnail-qa FILE [--kind video|shorts|podcast]`: probe, check, JSON report, exit 1 on a failed finding (same as `export-qa`).
- CLI `thumbnail SRC --out OUT [--kind video] [--width N] [--focus 0.5]`: probe, `crop_box`, `output_size`, render, probe the result, `check_thumbnail`. OUT must end in `.jpg` or `.png`.
- A/B variants are not a feature: the skill tells the agent to run `thumbnail` again with another `--focus` or another source, and `thumbnail-qa` each file. The skill also lists what only the eye can judge: face, text size at 168 px wide, the corner where the timestamp sits, contrast.
- Skill `skills/thumbnail-pack`: spec table with the link, layout rules (big face, 3-4 word text, clear subject, keep the bottom-right corner empty), the commands, 2-3 variants per the A/B test page. Designing the picture itself (text, cut-out) is the `artcraft` skill's PhotoCraft work; this skill owns what good means and the final fit and check.
- Specs live in `core/thumbnail.py`, not in `platforms.json`: that table is the video `Target` (fps, codecs, duration), and an image has none of those. Three constants do not justify a new data file or type. Move them to data when a second image platform needs checks.

## Rejected
- Legibility and contrast checks: need pixel statistics and the text position; no Pillow (ADR 0004), and ffmpeg gives no text bounds. Not measurable without AI or a new dependency. Skill-only, eye check.
- Safe-zone check for the timestamp corner: no official figure.
- A `--variants N` option: more flags for something two calls already do.
- An `ImageTarget` type or `images.json`: see above; the emote builder may add its own for its table.
- Upscaling small sources: the check reports `min_size`; the fix is a bigger source.

## Consequences
Additive: one core module, one adapter module, two commands, one skill. `ImageInfo`, `probe`, `render.py` unchanged (`_first_working` is imported, not edited). Tests: generated ffmpeg lavfi images; PhotoCraft route test skipped when not installed.
