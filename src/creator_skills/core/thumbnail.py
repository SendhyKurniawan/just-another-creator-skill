"""YouTube thumbnail rules. Source: https://support.google.com/youtube/answer/72431 (checked 2026-12-21)."""

from creator_skills.domain import Finding, ImageInfo, Report

KINDS = {"video": (16, 9), "shorts": (9, 16), "podcast": (1, 1)}
MIN_SHORT_SIDE = 640
MAX_BYTES = 50 * 1024 * 1024
FORMATS = ("jpeg", "png")
RATIO_TOLERANCE = 0.01
# why: the official size is 3840 wide; 1920 keeps files small and is plenty for the 640 px minimum
DEFAULT_WIDTH = {"video": 1920, "shorts": 1080, "podcast": 1080}


def _ratio(kind: str) -> tuple[int, int]:
    if kind not in KINDS:
        raise KeyError(f"unknown kind {kind!r}; known: {', '.join(KINDS)}")
    return KINDS[kind]


def check_thumbnail(info: ImageInfo, kind: str = "video") -> Report:
    rw, rh = _ratio(kind)
    ratio = info.width / info.height
    # why: the page names the minimum on the long-edge side for video, the tall side for shorts
    side_name, side = ("height", info.height) if kind == "shorts" else ("width", info.width)
    return Report(
        info.path,
        f"youtube-thumbnail-{kind}",
        (
            Finding("format", info.format in FORMATS, "jpeg | png", info.format, "export as JPG or PNG"),
            Finding(
                "ratio",
                abs(ratio / (rw / rh) - 1) <= RATIO_TOLERANCE,
                f"{rw}:{rh}",
                f"{info.width}x{info.height}",
                f"crop to {rw}:{rh} (run `creator-skills thumbnail`)",
            ),
            Finding(
                "min_size",
                side >= MIN_SHORT_SIDE,
                f"{side_name} >= {MIN_SHORT_SIDE} px",
                f"{side_name} {side} px",
                "start from a bigger source image",
            ),
            Finding(
                "file_size",
                info.size_bytes <= MAX_BYTES,
                "<= 50 MB",
                f"{info.size_bytes / 1048576:.1f} MB",
                "export as JPG at lower quality or a smaller width",
            ),
        ),
    )


def crop_box(width: int, height: int, kind: str = "video", focus: float = 0.5) -> tuple[int, int, int, int]:
    """Largest (x, y, w, h) of the kind's ratio inside the source; focus 0..1 slides it along the free axis."""
    rw, rh = _ratio(kind)
    if not 0 <= focus <= 1:
        raise ValueError(f"focus {focus} must be between 0 and 1")
    if width * rh >= height * rw:  # source wider than the ratio: crop the sides
        h = height // 2 * 2
        w = h * rw // rh // 2 * 2
    else:
        w = width // 2 * 2
        h = w * rh // rw // 2 * 2
    return round((width - w) * focus), round((height - h) * focus), w, h


def output_size(kind: str, width: int | None = None) -> tuple[int, int]:
    rw, rh = _ratio(kind)
    w = (width or DEFAULT_WIDTH[kind]) // 2 * 2
    return w, w * rh // rw // 2 * 2
