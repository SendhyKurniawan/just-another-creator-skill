from collections.abc import Sequence

from creator_skills.domain import Box, Captions, Cue, Finding, Report, Word

# why: [3P] reap.video "conservative" 9:16 margins, not an official figure (Google's diagram is an image, TikTok has none); ADR 0021
SAFE_LEFT, SAFE_RIGHT, SAFE_TOP, SAFE_BOTTOM = 0.10, 0.15, 0.15, 0.25
GAP_S = 0.2
STYLES = ("karaoke", "pop")
# shortcut: ASS font is Arial by name, libass falls back when missing; check Linux when a user needs it
FONT = "Arial"


def safe_box(size: tuple[int, int]) -> Box:
    w, h = size
    return Box(
        round(w * SAFE_LEFT),
        round(h * SAFE_TOP),
        w - round(w * SAFE_RIGHT) - 1,
        h - round(h * SAFE_BOTTOM) - 1,
    )


def words(cue: Cue) -> list[Word]:
    """Cue time shared between words by length (chars + 1 for the space): a guess, SRT has no word times."""
    toks = cue.text.split()
    weights = [len(t) + 1 for t in toks]
    total, t, out = sum(weights), cue.start_s, []
    for tok, wt in zip(toks, weights, strict=True):
        end = t + (cue.end_s - cue.start_s) * wt / total
        out.append(Word(tok, round(t, 3), round(end, 3)))
        t = end
    if out:
        out[-1] = Word(out[-1].text, out[-1].start_s, cue.end_s)
    return out


def mid_times(caps: Captions) -> list[float]:
    return [round((c.start_s + c.end_s) / 2, 3) for c in caps.cues]


def gap_times(caps: Captions) -> list[tuple[int, float]]:
    """(index of the cue before the gap, middle of the gap) for each gap over GAP_S."""
    pairs = zip(caps.cues, caps.cues[1:])
    return [
        (i, round((a.end_s + b.start_s) / 2, 3))
        for i, (a, b) in enumerate(pairs)
        if b.start_s - a.end_s > GAP_S
    ]


def _ts(t: float) -> str:
    cs = round(t * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def _clean(text: str) -> str:
    # shortcut: braces and backslashes would open ASS override tags; swapped for look-alikes, not escaped
    return text.replace("{", "(").replace("}", ")").replace("\\", "/")


def _line(ws: list[Word], start: float, style: str) -> str:
    parts = []
    for i, w in enumerate(ws):
        sep = " " if i < len(ws) - 1 else ""
        text = _clean(w.text)
        if style == "karaoke":
            parts.append(rf"{{\kf{round((w.end_s - w.start_s) * 100)}}}{text}{sep}")
        else:
            a = round((w.start_s - start) * 1000)
            tag = (
                rf"\alpha&HFF&\fscx70\fscy70\t({a},{a},\alpha&H00&)"
                rf"\t({a},{a + 150},\fscx115\fscy115)\t({a + 150},{a + 250},\fscx100\fscy100)"
            )
            parts.append(f"{{{tag}}}{text}{sep}")
    return "".join(parts)


def to_ass(caps: Captions, size: tuple[int, int], style: str) -> str:
    """ASS file text. karaoke: a colour sweep per word. pop: each word appears at its time with a small bounce."""
    if style not in STYLES:
        raise ValueError(f"style must be one of {', '.join(STYLES)}, got {style}")
    w, h = size
    s = safe_box(size)
    # why: the extra bottom margin keeps outline and descenders inside the safe box, not just the glyph baseline
    # why: karaoke SecondaryColour is the colour before the sweep, PrimaryColour after it
    head = (
        f"[Script Info]\nScriptType: v4.00+\nPlayResX: {w}\nPlayResY: {h}\nWrapStyle: 0\n\n"
        "[V4+ Styles]\n"
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,"
        "Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
        f"Style: Default,{FONT},{round(w * 0.078)},"
        + ("&H0000FFFF,&H00FFFFFF" if style == "karaoke" else "&H00FFFFFF,&H00FFFFFF")
        + f",&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,{round(w * 0.006)},0,2,"
        f"{s.x0},{w - s.x1 - 1},{h - s.y1 - 1 + round(w * 0.015)},1\n\n"
        "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    )
    rows = [
        f"Dialogue: 0,{_ts(c.start_s)},{_ts(c.end_s)},Default,,0,0,0,,{_line(words(c), c.start_s, style)}"
        for c in caps.cues
    ]
    return head + "\n".join(rows) + "\n"


def _inside(b: Box, s: Box) -> bool:
    return b.x0 >= s.x0 and b.y0 >= s.y0 and b.x1 <= s.x1 and b.y1 <= s.y1


def _fmt(b: Box | None) -> str:
    return "nothing visible" if b is None else f"x {b.x0}..{b.x1}, y {b.y0}..{b.y1}"


def check_animated(
    caps: Captions, size: tuple[int, int], mid: Sequence[Box | None], gap: Sequence[Box | None]
) -> Report:
    """mid[i]: box at the middle of cue i. gap[k]: box in the middle of the k-th gap listed by gap_times."""
    safe = safe_box(size)
    hidden = [i for i, b in enumerate(mid, 1) if b is None]
    outside = [(i, b) for i, b in enumerate(mid, 1) if b is not None and not _inside(b, safe)]
    gaps = gap_times(caps)
    stuck = [gaps[k][0] + 1 for k, b in enumerate(gap) if b is not None]
    over = [i for i, (a, b) in enumerate(zip(caps.cues, caps.cues[1:]), 1) if a.end_s > b.start_s]
    return Report(
        caps.path,
        "animated-captions",
        (
            Finding(
                "visible",
                not hidden,
                "text on screen at every cue's middle",
                "all cues ok" if not hidden else f"cue {hidden[0]} shows nothing",
                "check the cue time and the text",
            ),
            Finding(
                "safe",
                not outside,
                f"text inside {_fmt(safe)}",
                "all cues ok" if not outside else f"cue {outside[0][0]}: {_fmt(outside[0][1])}",
                "shorten the cue text or the line length",
            ),
            Finding(
                "lingers",
                not stuck,
                "nothing on screen in gaps over 0.2 s",
                "all gaps ok" if not stuck else f"text still shown after cue {stuck[0]}",
                "end the clip at the cue end",
            ),
            Finding(
                "overlap",
                not over,
                "each cue ends before the next starts",
                "ok" if not over else f"cue {over[0]} overlaps cue {over[0] + 1}",
                "end each cue before the next starts",
            ),
        ),
    )
