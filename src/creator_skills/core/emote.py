from creator_skills.domain import EmoteKind, Finding, ImageInfo, Report


def check_set(infos: dict[int, ImageInfo], kind: EmoteKind) -> Report:
    """infos maps each size found to its file."""
    missing = sorted(set(kind.sizes) - set(infos))
    extra = sorted(set(infos) - set(kind.sizes))
    wrong = [s for s, i in infos.items() if s in kind.sizes and (i.width, i.height) != (s, s)]
    non_png = [s for s, i in infos.items() if i.format != "png"]
    no_alpha = [s for s, i in infos.items() if not i.has_alpha]
    big = [s for s, i in infos.items() if i.size_bytes > kind.max_bytes]
    sizes = ", ".join(map(str, kind.sizes))
    fs = (
        Finding(
            "sizes",
            not missing and not extra,
            sizes,
            f"missing {missing}, extra {extra}",
            f"provide exactly {sizes}",
        ),
        Finding(
            "square", not wrong, "each file is its size squared", f"wrong: {wrong}", "rebuild with emote-pack"
        ),
        Finding("png", not non_png, "png", f"not png: {non_png}", "export as PNG"),
        Finding(
            "alpha", not no_alpha, "transparent background", f"no alpha: {no_alpha}", "re-export as RGBA PNG"
        ),
        Finding(
            "bytes", not big, f"<= {kind.max_bytes}", f"too big: {big}", "reduce colours or simplify the art"
        ),
    )
    return Report(", ".join(str(i.path) for i in infos.values()), kind.name, fs)


def check_source(info: ImageInfo, kind: EmoteKind) -> Report:
    top = max(kind.sizes)
    fs = (
        Finding(
            "square",
            info.width == info.height,
            "width == height",
            f"{info.width}x{info.height}",
            "crop to a square",
        ),
        Finding(
            "min-size",
            info.width >= top and info.height >= top,
            f">= {top}",
            f"{info.width}x{info.height}",
            f"use art at least {top} px",
        ),
        Finding(
            "alpha",
            info.has_alpha,
            "transparent background",
            "none",
            "cut out the background first (RGBA PNG)",
        ),
    )
    return Report(info.path, kind.name, fs)
