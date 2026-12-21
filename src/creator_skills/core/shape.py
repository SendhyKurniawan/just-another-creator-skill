from creator_skills.domain import CutList, MediaInfo, Moment, Segment, Word

GAP_S = 0.5  # why: whisper often drops punctuation, so a long pause also ends a sentence


def sentences(words: list[Word]) -> list[list[Word]]:
    """Words grouped into sentences: a word ending in . ! ? or a pause over GAP_S ends one."""
    out: list[list[Word]] = []
    for i, w in enumerate(words):
        if not out:
            out.append([])
        out[-1].append(w)
        ends = w.text.rstrip().endswith((".", "!", "?")) or (
            i + 1 < len(words) and words[i + 1].start_s - w.end_s > GAP_S
        )
        if ends and i + 1 < len(words):
            out.append([])
    return out


def shape(
    moment: Moment,
    words: list[Word],
    info: MediaInfo,
    max_s: float = 60.0,
    lead_s: float = 0.4,
    tail_s: float = 0.6,
) -> Segment:
    """Grow a moment to whole sentences (setup, payoff) plus a little room before and after; never inside a word."""
    if not words:
        return Segment(max(moment.start_s, 0.0), min(moment.end_s, info.duration_s))
    sents = sentences(words)
    i = next((k for k, s in enumerate(sents) if s[-1].end_s > moment.start_s), len(sents) - 1)
    j = max((k for k, s in enumerate(sents) if s[0].start_s < moment.end_s), default=0)
    j = max(i, j)

    def build(i: int, j: int, tail: float) -> Segment:
        first, last = sents[i][0], sents[j][-1]
        before = max((w.end_s for w in words if w.end_s <= first.start_s), default=0.0)
        after = min((w.start_s for w in words if w.start_s >= last.end_s), default=info.duration_s)
        return Segment(
            round(max(first.start_s - lead_s, before, 0.0), 3),
            round(min(last.end_s + tail, after, info.duration_s), 3),
        )

    seg = build(i, j, tail_s)
    while seg.end_s - seg.start_s > max_s and i < j:
        i += 1  # why: the setup goes first, the payoff and its sentence end stay
        seg = build(i, j, tail_s)
    if seg.end_s - seg.start_s > max_s:
        seg = build(i, j, 0.0)
    return seg


def shape_all(moments: list[Moment], words: list[Word], info: MediaInfo, **kw: float) -> CutList:
    """Each moment shaped, overlapping ranges merged, in source order."""
    merged: list[Segment] = []
    for s in sorted((shape(m, words, info, **kw) for m in moments), key=lambda s: s.start_s):
        if merged and s.start_s <= merged[-1].end_s:
            merged[-1] = Segment(merged[-1].start_s, max(merged[-1].end_s, s.end_s))
        else:
            merged.append(s)
    return CutList(info.path, tuple(merged))
