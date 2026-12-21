"""Channel art rules. Numbers live in data/channel_art.json (only the YouTube banner minimum is official)."""

from creator_skills.domain import ArtKind, Finding, ImageInfo, Report

RATIO_TOLERANCE = 0.01


def check_art(info: ImageInfo, kind: ArtKind) -> Report:
    findings = [
        Finding(
            "format",
            info.format in kind.formats,
            " | ".join(kind.formats),
            info.format,
            "export as " + " or ".join(kind.formats),
        )
    ]
    if kind.height:
        ok = abs(info.width / info.height / (kind.width / kind.height) - 1) <= RATIO_TOLERANCE
        findings.append(
            Finding(
                "ratio",
                ok,
                f"{kind.width}:{kind.height}",
                f"{info.width}x{info.height}",
                "crop to the ratio (run `creator-skills channel-art`)",
            )
        )
    if kind.exact_width:
        findings.append(
            Finding(
                "exact_width",
                info.width == kind.width,
                f"{kind.width} px wide",
                f"{info.width} px",
                f"scale to {kind.width} px wide (run `creator-skills channel-art`)",
            )
        )
    else:
        ok = info.width >= kind.min_width and info.height >= kind.min_height
        findings.append(
            Finding(
                "min_size",
                ok,
                f">= {kind.min_width}x{kind.min_height}",
                f"{info.width}x{info.height}",
                "start from a bigger source image",
            )
        )
    findings.append(
        Finding(
            "file_size",
            info.size_bytes <= kind.max_bytes,
            f"<= {kind.max_bytes / 1048576:.1f} MB",
            f"{info.size_bytes / 1048576:.1f} MB",
            "export as JPG at lower quality or a smaller size",
        )
    )
    return Report(info.path, kind.name, tuple(findings))


def crop_box(width: int, height: int, kind: ArtKind, focus: float = 0.5) -> tuple[int, int, int, int]:
    """Largest (x, y, w, h) of the kind's ratio inside the source; the whole image when the kind has no height."""
    if not 0 <= focus <= 1:
        raise ValueError(f"focus {focus} must be between 0 and 1")
    if kind.height is None:
        return 0, 0, width, height
    rw, rh = kind.width, kind.height
    # why: same maths as core.thumbnail.crop_box; core modules may not import each other
    if width * rh >= height * rw:
        h = height // 2 * 2
        w = h * rw // rh // 2 * 2
    else:
        w = width // 2 * 2
        h = w * rh // rw // 2 * 2
    return round((width - w) * focus), round((height - h) * focus), w, h


def output_size(box: tuple[int, int, int, int], kind: ArtKind) -> tuple[int, int]:
    """Kind width, never above the crop width (no upscale); height follows the kind or the crop."""
    w = min(kind.width, box[2])
    return w, round(w * (kind.height / kind.width if kind.height else box[3] / box[2]))


def safe_box(width: int, height: int, kind: ArtKind) -> tuple[int, int, int, int] | None:
    if kind.safe is None:
        return None
    w, h = round(width * kind.safe[0]), round(height * kind.safe[1])
    return (width - w) // 2, (height - h) // 2, w, h
