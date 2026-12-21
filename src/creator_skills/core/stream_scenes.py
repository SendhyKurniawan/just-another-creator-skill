from collections.abc import Sequence

from creator_skills.domain import AlphaInfo, Box, Finding, MediaInfo, Report

# why: all numbers below are [guess] from the research table (E11, E13, E15); OBS sets none of them
STINGER_MIN_S = 0.5
STINGER_MAX_S = 2.0
STINGER_MAX_BYTES = 50_000_000
POINT_FRAMES = 2
COVER = 0.98
# why: a stinger must hide the screen; below this mean alpha it only decorates it
COVER_MIN = 0.9
CLEAR_START = 0.05
LOOP_MIN_S = 10.0
LOOP_MAX_S = 60.0
SEAM_X = 2.0
ALERT_MIN_S = 3.0
ALERT_MAX_S = 8.0
ALERT_NAME_CHARS = 25
FIT_PX = 2


def _ok(f: Finding) -> Finding:
    return f if not f.ok else Finding(f.check, True, f.expected, f.actual)


def cover_frame(coverage: Sequence[float]) -> int | None:
    """Index of the first frame whose mean alpha reaches COVER of the clip's largest, or None if it never hides the screen."""
    top = max(coverage, default=0.0)
    if top < COVER_MIN:
        return None
    return next(i for i, c in enumerate(coverage) if c >= COVER * top)


def _fmt(b: Box | None) -> str:
    return "nothing visible" if b is None else f"x {b.x0}..{b.x1}, y {b.y0}..{b.y1}"


def check_stinger(info: MediaInfo, alpha: AlphaInfo, coverage: Sequence[float], point_s: float) -> Report:
    """Alpha is real (clear at frame 0), 0.5 to 2 s, under 50 MB, a full-cover frame exists and sits at the declared point."""
    fps = info.fps or 30.0
    at = cover_frame(coverage)
    start = coverage[0] if coverage else 1.0
    t = None if at is None else at / fps
    findings = (
        Finding(
            "alpha",
            alpha.has_alpha and start <= CLEAR_START,
            "alpha channel, clear at frame 0",
            f"{alpha.pix_fmt}, " + ("clear at frame 0" if start <= CLEAR_START else "covered at frame 0")
            if alpha.has_alpha
            else f"{alpha.pix_fmt}, no alpha",
            "render with alpha (WebM VP9 alpha or ProRes 4444) and no background layer",
        ),
        Finding(
            "duration",
            STINGER_MIN_S <= info.duration_s <= STINGER_MAX_S,
            f"{STINGER_MIN_S:g} to {STINGER_MAX_S:g} s",
            f"{info.duration_s:.2f} s",
            "keep a stinger between 0.5 and 2 s",
        ),
        Finding(
            "size",
            info.size_bytes <= STINGER_MAX_BYTES,
            f"at most {STINGER_MAX_BYTES // 1_000_000} MB",
            f"{info.size_bytes / 1_000_000:.1f} MB",
            "use WebM (VP9 alpha), which is far smaller than ProRes 4444",
        ),
        Finding(
            "cover",
            at is not None,
            f"a frame where the screen is covered (alpha >= {COVER_MIN:.0%})",
            "none" if at is None else f"frame {at} ({t:.2f} s)",
            "make the graphic fill the whole screen at its peak",
        ),
        Finding(
            "point",
            t is not None and abs(t - point_s) <= POINT_FRAMES / fps,
            f"cover frame within {POINT_FRAMES} frames of {point_s:g} s",
            "no cover frame" if t is None else f"{t:.2f} s",
            "" if t is None else f"set the OBS Transition Point to {round(t * 1000)} ms",
        ),
    )
    return Report(info.path, "stinger", tuple(map(_ok, findings)))


def check_loop(info: MediaInfo, seam: float, steady: float, canvas: tuple[int, int]) -> Report:
    """Canvas = stream size, 10 to 60 s, and the last to first frame step is no bigger than 2x a normal step."""
    limit = SEAM_X * max(steady, 1.0)
    findings = (
        Finding(
            "size",
            (info.width, info.height) == canvas,
            f"{canvas[0]}x{canvas[1]}",
            f"{info.width}x{info.height}",
            "render at the stream canvas size",
        ),
        Finding(
            "duration",
            LOOP_MIN_S <= info.duration_s <= LOOP_MAX_S,
            f"{LOOP_MIN_S:g} to {LOOP_MAX_S:g} s",
            f"{info.duration_s:.1f} s",
            "make the loop 10 to 60 s long",
        ),
        Finding(
            "seam",
            seam <= limit,
            f"last-to-first step at most {limit:.1f} (2x a normal step)",
            f"{seam:.1f}",
            "end the motion where it began, or fade the last second into the first",
        ),
    )
    return Report(info.path, "loop-scene", tuple(map(_ok, findings)))


def check_alert(
    info: MediaInfo, alpha: AlphaInfo, first: Box | None, shown: Box | None, plate: Box | None
) -> Report:
    """Alpha is real, 3 to 8 s, and the longest name stays inside the plate."""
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
            "render with alpha and delete any background layer",
        ),
        Finding(
            "duration",
            ALERT_MIN_S <= info.duration_s <= ALERT_MAX_S,
            f"{ALERT_MIN_S:g} to {ALERT_MAX_S:g} s",
            f"{info.duration_s:.1f} s",
            "keep an alert on screen 3 to 8 s",
        ),
        Finding(
            "fit",
            fits,
            f"a {ALERT_NAME_CHARS}-character name inside the plate",
            "not measured" if plate is None else _fmt(shown) + f" vs plate {_fmt(plate)}",
            "make the plate wider or the text smaller",
        ),
    )
    return Report(info.path, "alert", tuple(map(_ok, findings)))


def check_set(infos: Sequence[MediaInfo]) -> Report:
    """A set of stingers shares one size and frame rate."""
    sizes = {(i.width, i.height, i.fps) for i in infos}
    findings = (
        Finding(
            "same-format",
            len(sizes) == 1,
            "one size and fps across the set",
            f"{len(sizes)} different",
            "render every stinger at the same size and fps",
        ),
    )
    return Report("set", "stinger", tuple(map(_ok, findings)))
