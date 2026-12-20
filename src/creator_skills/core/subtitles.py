import textwrap

from creator_skills.domain import Captions, Cue, Finding, Report, Target


def _lines(cue: Cue) -> list[str]:
    return cue.text.split("\n")


def _cps(cue: Cue) -> float:
    dur = cue.end_s - cue.start_s
    return len(cue.text) / dur if dur > 0 else float("inf")


def _worst(caps: Captions, score, bad) -> tuple[int, float] | None:
    """(1-based cue number, score) of the worst cue that is bad, or None if none is."""
    hits = [(i, score(c)) for i, c in enumerate(caps.cues, 1) if bad(c)]
    return max(hits, key=lambda h: h[1]) if hits else None


def _finding(check: str, expected: str, hit, unit: str, fix: str) -> Finding:
    if hit is None:
        return Finding(check, True, expected, "all cues ok")
    n, score = hit
    return Finding(check, False, expected, f"{score:g}{unit} (cue {n})", fix)


def _timing_errors(caps: Captions) -> list[str]:
    errs = [f"cue {i} ends before it starts" for i, c in enumerate(caps.cues, 1) if c.end_s <= c.start_s]
    pairs = zip(caps.cues, caps.cues[1:])
    errs += [f"cue {i} overlaps cue {i + 1}" for i, (a, b) in enumerate(pairs, 1) if a.end_s > b.start_s]
    return errs


def lint(caps: Captions, target: Target) -> Report:
    t = target

    def longest(c: Cue) -> int:
        return max(len(line) for line in _lines(c))

    def dur(c: Cue) -> float:
        return round(c.end_s - c.start_s, 3)

    def bad_dur(c: Cue) -> bool:
        return not t.caption_min_s <= dur(c) <= t.caption_max_s

    rewrap = "rewrap or split the cue (creator-skills subtitles-qa --fix)"
    timing = _timing_errors(caps)
    findings = (
        _finding(
            "line_length",
            f"<= {t.caption_line_chars} chars a line",
            _worst(caps, longest, lambda c: longest(c) > t.caption_line_chars),
            " chars",
            rewrap,
        ),
        _finding(
            "lines",
            f"<= {t.caption_lines} lines a cue",
            _worst(caps, lambda c: len(_lines(c)), lambda c: len(_lines(c)) > t.caption_lines),
            " lines",
            rewrap,
        ),
        _finding(
            "reading_speed",
            f"<= {t.caption_cps:g} chars a second",
            _worst(caps, lambda c: round(_cps(c), 1), lambda c: _cps(c) > t.caption_cps),
            " cps",
            "cut words or give the cue more time",
        ),
        _finding(
            "duration",
            f"{t.caption_min_s:g} to {t.caption_max_s:g} s a cue",
            _worst(caps, dur, bad_dur),
            " s",
            "merge very short cues; split long ones",
        ),
        Finding("timing", True, "cues in order, no overlap", "ok")
        if not timing
        else Finding(
            "timing",
            False,
            "cues in order, no overlap",
            "; ".join(timing[:3]),
            "end each cue before the next starts",
        ),
    )
    return Report(caps.path, t.name, findings)


def split(cue: Cue, max_chars: int) -> list[Cue]:
    """Break on words into pieces of at most max_chars; time is shared by piece length."""
    flat = " ".join(cue.text.split())
    pieces = textwrap.wrap(flat, max_chars, break_long_words=False) or [flat]
    if len(pieces) == 1:
        return [cue]
    total, dur = sum(map(len, pieces)), cue.end_s - cue.start_s
    out, start = [], cue.start_s
    for i, text in enumerate(pieces):
        end = cue.end_s if i == len(pieces) - 1 else round(start + dur * len(text) / total, 3)
        out.append(Cue(start, end, text))
        start = end
    return out


def fix(caps: Captions, target: Target) -> Captions:
    """Rewrap every cue to the target's line width and split it so no cue has too many lines."""
    n = target.caption_lines
    out: list[Cue] = []
    for cue in caps.cues:
        lines = split(cue, target.caption_line_chars)
        if len(lines) == 1:
            lines = [Cue(cue.start_s, cue.end_s, " ".join(cue.text.split()))]
        for g in range(0, len(lines), n):
            group = lines[g : g + n]
            out.append(Cue(group[0].start_s, group[-1].end_s, "\n".join(c.text for c in group)))
    return Captions(caps.path, tuple(out))
