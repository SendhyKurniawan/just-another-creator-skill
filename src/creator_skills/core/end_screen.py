from collections.abc import Sequence

from creator_skills.domain import Finding, MediaInfo, Report, Slot, SlotStats

# why: YouTube's own numbers, https://support.google.com/youtube/answer/6388789
MIN_VIDEO_S = 25.0
OUTRO_MIN_S = 5.0
OUTRO_MAX_S = 20.0
# why: house heuristics, not YouTube rules; a flat still matte reads 0, a busy picture reads 10+
MAX_MOTION = 2.0
MAX_EDGE = 4.0
# why: the layout is common practice (two videos and a subscribe button), not a YouTube rule
DEFAULT_SLOTS = (
    Slot(0.06, 0.22, 0.40, 0.45),
    Slot(0.54, 0.22, 0.40, 0.45),
    Slot(0.44, 0.72, 0.12, 0.21),
)


def check_end_screen(info: MediaInfo, outro_start_s: float, stats: Sequence[SlotStats]) -> Report:
    """YouTube's end screen rules (video >= 25 s, outro 5 to 20 s) plus quiet element slots."""
    outro_s = info.duration_s - outro_start_s
    loud = [
        str(DEFAULT_SLOTS.index(s.slot) + 1 if s.slot in DEFAULT_SLOTS else s.slot)
        for s in stats
        if s.motion > MAX_MOTION or s.edge > MAX_EDGE
    ]
    findings = (
        Finding(
            "length",
            info.duration_s >= MIN_VIDEO_S,
            f">= {MIN_VIDEO_S:g} s video",
            f"{info.duration_s:.1f} s",
            "lengthen the video or the outro; end screens need 25 s",
        ),
        Finding(
            "outro",
            outro_start_s >= 0 and OUTRO_MIN_S <= outro_s <= OUTRO_MAX_S,
            f"outro {OUTRO_MIN_S:g} to {OUTRO_MAX_S:g} s long",
            f"{outro_s:.1f} s from {outro_start_s:g} s",
            "end screen elements only show in the last 5 to 20 s; fit the outro in that window",
        ),
        Finding(
            "quiet",
            bool(stats) and not loud,
            "slots flat and still (house rule)",
            "not measured" if not stats else ("busy slots " + ", ".join(loud) if loud else "all quiet"),
            "keep the picture flat and still where the element slots sit",
        ),
    )
    return Report(
        info.path,
        "youtube-end-screen",
        tuple(f if not f.ok else Finding(f.check, True, f.expected, f.actual) for f in findings),
    )
