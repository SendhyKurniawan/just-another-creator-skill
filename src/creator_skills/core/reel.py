from creator_skills.core.shape import sentences
from creator_skills.domain import CutList, Finding, MediaInfo, Report, Target, Word

MIN_SEGMENT_S = 0.5
AFTERMATH_S = 0.3
_EPS = 0.005


def _bad(numbers: list[int]) -> str:
    return "ranges " + ", ".join(map(str, numbers)) if numbers else "all ok"


def _speech_edges(cuts: CutList, info: MediaInfo, words: list[Word]) -> list[Finding]:
    ends = {id(s[-1]) for s in sentences(words)}
    firsts = {id(s[0]) for s in sentences(words)}
    mid, setup, after = [], [], []
    for n, seg in enumerate(cuts.segments, 1):
        if any(w.start_s + _EPS < t < w.end_s - _EPS for w in words for t in (seg.start_s, seg.end_s)):
            mid.append(n)
        first = next((w for w in words if w.end_s > seg.start_s + _EPS), None)
        if (
            first
            and first.start_s < seg.end_s
            and id(first) not in firsts
            and first.start_s >= seg.start_s - _EPS
        ):
            setup.append(n)
        inside = [w for w in words if w.start_s < seg.end_s - _EPS]
        last = inside[-1] if inside else None
        if last and last.end_s > seg.start_s:
            nxt = min((w.start_s for w in words if w.start_s >= last.end_s), default=info.duration_s)
            if id(last) not in ends or seg.end_s - last.end_s < min(AFTERMATH_S, nxt - last.end_s) - _EPS:
                after.append(n)
    return [
        Finding("no_setup", not setup, "each range starts at a sentence start", _bad(setup),
                "move the start back to the start of the sentence"),
        Finding("no_aftermath", not after, f"each range ends on a sentence end with {AFTERMATH_S} s of room",
                _bad(after), "move the end to the end of the sentence and leave a beat after it"),
        Finding("mid_word", not mid, "no start or end inside a word", _bad(mid),
                "move the cut into the pause between words"),
    ]  # fmt: skip


def check_cutlist(cuts: CutList, info: MediaInfo, target: Target, words: list[Word] | None = None) -> Report:
    """Ranges present, in order without overlap, inside the source, long enough, total within target length.

    With `words` (a transcript) it also checks the edges: starts a sentence, ends one with a beat after, no cut inside a word."""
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
    if words:
        findings += _speech_edges(cuts, info, words)
    return Report(
        cuts.source,
        target.name,
        tuple(f if not f.ok else Finding(f.check, True, f.expected, f.actual) for f in findings),
    )
