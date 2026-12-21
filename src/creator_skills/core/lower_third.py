import csv
import io
from collections.abc import Sequence

from creator_skills.domain import AlphaInfo, Box, Finding, MediaInfo, Report

# why: [guess] from the research table (docs/research/deep/film-effect.md, E1); no platform sets a rule
MIN_S = 4.0
MAX_S = 8.0
# why: [guess] graphics safe area ~90% of the frame (EBU R 95 names the area; YouTube names none)
SAFE = 0.90
FIT_PX = 2


def _ok(f: Finding) -> Finding:
    return f if not f.ok else Finding(f.check, True, f.expected, f.actual)


def _fmt(b: Box | None) -> str:
    return "nothing visible" if b is None else f"x {b.x0}..{b.x1}, y {b.y0}..{b.y1}"


def check_lower_third(
    info: MediaInfo, alpha: AlphaInfo, first: Box | None, shown: Box | None, plate: Box | None
) -> Report:
    """Alpha is real (claimed and clear at frame 0), 4 to 8 s, inside the safe area, text inside the plate."""
    w, h = info.width or 0, info.height or 0
    m = (1 - SAFE) / 2
    safe = shown is not None and (
        shown.x0 >= w * m
        and shown.y0 >= h * m
        and shown.x1 + 1 <= w * (1 - m)
        and shown.y1 + 1 <= h * (1 - m)
    )
    fits = (
        shown is not None
        and plate is not None
        and shown.x0 >= plate.x0 - FIT_PX
        and shown.y0 >= plate.y0 - FIT_PX
        and shown.x1 <= plate.x1 + FIT_PX
        and shown.y1 <= plate.y1 + FIT_PX
    )
    findings = (
        Finding(
            "alpha",
            alpha.has_alpha and first is None,
            "alpha channel, clear at frame 0",
            f"{alpha.pix_fmt}, " + ("opaque pixels at frame 0" if first else "clear at frame 0")
            if alpha.has_alpha
            else f"{alpha.pix_fmt}, no alpha",
            "render with alpha (ProRes 4444 or VP9 alpha) and delete any background layer",
        ),
        Finding(
            "duration",
            MIN_S <= info.duration_s <= MAX_S,
            f"{MIN_S:g} to {MAX_S:g} s",
            f"{info.duration_s:.1f} s",
            "keep a lower third on screen 4 to 8 s",
        ),
        Finding(
            "safe",
            safe,
            f"inside the centre {SAFE:.0%} of the frame",
            "not measured" if shown is None else _fmt(shown),
            "move the graphic away from the frame edges",
        ),
        Finding(
            "fit",
            fits,
            "text inside the plate",
            "not measured" if plate is None else _fmt(shown) + f" vs plate {_fmt(plate)}",
            "shorten the name or title, or make the plate wider",
        ),
    )
    return Report(info.path, "lower-third", tuple(map(_ok, findings)))


def check_batch(rows: Sequence[tuple[str, str]], infos: Sequence[MediaInfo]) -> Report:
    """One clip per row, unique text, equal duration."""
    names = [n for n, _ in rows]
    spans = [i.duration_s for i in infos]
    same = bool(spans) and max(spans) - min(spans) <= 0.05
    findings = (
        Finding(
            "count", len(rows) == len(infos), f"{len(rows)} clips", f"{len(infos)} clips", "render every row"
        ),
        Finding(
            "unique",
            len(set(rows)) == len(rows),
            "each row different",
            f"{len(rows) - len(set(rows))} repeated",
            "remove repeated rows" + (" or tell the guests apart" if len(set(names)) != len(names) else ""),
        ),
        Finding(
            "same-duration",
            same,
            "all clips the same length",
            "no clips" if not spans else f"{min(spans):.2f} to {max(spans):.2f} s",
            "render every clip from the same template",
        ),
    )
    return Report("batch", "lower-third", tuple(map(_ok, findings)))


def parse_rows(text: str) -> list[tuple[str, str]]:
    """CSV with a header `name,title` (any case). A blank name is an error."""
    reader = csv.DictReader(io.StringIO(text))
    heads = {(k or "").strip().lower(): k for k in reader.fieldnames or []}
    if "name" not in heads:
        raise ValueError("CSV needs a header line with a `name` column (and `title`)")
    rows = []
    for n, r in enumerate(reader, start=2):
        name = (r[heads["name"]] or "").strip()
        if not name:
            raise ValueError(f"CSV line {n}: name is blank")
        rows.append((name, (r[heads["title"]] or "").strip() if "title" in heads else ""))
    return rows
