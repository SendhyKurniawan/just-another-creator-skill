from creator_skills.domain import CutList, Finding, MediaInfo, Report, Target

MIN_SEGMENT_S = 0.5


def _bad(numbers: list[int]) -> str:
    return "ranges " + ", ".join(map(str, numbers)) if numbers else "all ok"


def check_cutlist(cuts: CutList, info: MediaInfo, target: Target) -> Report:
    """Ranges present, in order without overlap, inside the source, long enough, total within target length."""
    segs = list(enumerate(cuts.segments, 1))
    order = [n for n, s in segs[1:] if s.start_s < cuts.segments[n - 2].end_s]
    outside = [n for n, s in segs if s.start_s < 0 or s.end_s > info.duration_s or s.end_s <= s.start_s]
    short = [n for n, s in segs if n not in outside and s.end_s - s.start_s < MIN_SEGMENT_S]
    total = sum(max(s.end_s - s.start_s, 0) for s in cuts.segments)
    limit = target.max_duration_s
    findings = [
        Finding(
            "segments", bool(segs), ">= 1 range", f"{len(segs)} ranges", "add at least one START END line"
        ),
        Finding(
            "order",
            not order,
            "each range starts after the one before ends",
            _bad(order),
            "fix the times or move the line so ranges run forward with no overlap",
        ),
        Finding(
            "inside",
            not outside,
            f"0 <= start < end <= {info.duration_s:.2f} s",
            _bad(outside),
            "check the times against the source length",
        ),
        Finding(
            "min_length",
            not short,
            f">= {MIN_SEGMENT_S} s each",
            _bad(short),
            "lengthen or drop very short ranges",
        ),
        Finding(
            "duration",
            limit is None or total <= limit,
            f"<= {limit:.0f} s total" if limit else "any length",
            f"{total:.2f} s total",
            f"cut about {total - (limit or 0):.1f} s from the ranges",
        ),
    ]
    return Report(
        cuts.source,
        target.name,
        tuple(f if not f.ok else Finding(f.check, True, f.expected, f.actual) for f in findings),
    )
