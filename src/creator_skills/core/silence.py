from creator_skills.domain import CutList, Finding, MediaInfo, Report, Segment


def keep_segments(silences: list[Segment], info: MediaInfo, keep_s: float = 0.15) -> CutList:
    """The speech between silences. Each silence is shrunk by keep_s per side; one no longer than 2 * keep_s stays."""
    kept, pos = [], 0.0
    for s in sorted(silences, key=lambda s: s.start_s):
        if s.end_s - s.start_s <= 2 * keep_s:
            continue
        if s.start_s + keep_s > pos:
            kept.append(Segment(pos, s.start_s + keep_s))
        pos = s.end_s - keep_s
    if pos < info.duration_s:
        kept.append(Segment(pos, info.duration_s))
    return CutList(info.path, tuple(kept))


def check_pauses(silences: list[Segment], info: MediaInfo, max_pause_s: float) -> Report:
    """The longest pause, start and end of file included, is no longer than max_pause_s."""
    longest = max((s.end_s - s.start_s for s in silences), default=0.0)
    ok = round(longest, 3) <= max_pause_s  # why: float subtraction, 1.6 - 1.0 is 0.6000000000000001
    finding = Finding(
        "pause",
        ok,
        f"<= {max_pause_s:.2f} s",
        f"{longest:.2f} s",
        "" if ok else "cut the long pauses: run silence-cut, or trim the pause by hand",
    )
    return Report(info.path, "silence", (finding,))
