from creator_skills.domain import Chapter, Finding, MediaInfo, Report

MIN_CHAPTER_S = 10.0
MIN_CHAPTERS = 3


def _bad(numbers: list[int]) -> str:
    return "chapters " + ", ".join(map(str, numbers)) if numbers else "all ok"


def check_chapters(chapters: list[Chapter], info: MediaInfo) -> Report:
    """YouTube's chapter rules: first at 0:00, at least 3, rising, 10 s each, titled, inside the video."""
    numbered = list(enumerate(chapters, 1))
    rising = [n for n, c in numbered[1:] if c.start_s <= chapters[n - 2].start_s]
    past = [n for n, c in numbered if c.start_s < 0 or c.start_s >= info.duration_s]
    ends = [c.start_s for c in chapters[1:]] + [info.duration_s]
    short = [n for (n, c), end in zip(numbered, ends) if n not in past and end - c.start_s < MIN_CHAPTER_S]
    untitled = [n for n, c in numbered if not c.title.strip()]
    findings = [
        Finding(
            "first",
            bool(chapters) and chapters[0].start_s == 0,
            "first chapter at 0:00",
            f"first at {chapters[0].start_s:g} s" if chapters else "no chapters",
            "start the list with a chapter at 0:00",
        ),
        Finding(
            "count",
            len(chapters) >= MIN_CHAPTERS,
            f">= {MIN_CHAPTERS} chapters",
            f"{len(chapters)} chapters",
            f"add chapters until there are at least {MIN_CHAPTERS}",
        ),
        Finding(
            "order",
            not rising,
            "each chapter starts after the one before",
            _bad(rising),
            "fix the times or move the line so they rise with no repeats",
        ),
        Finding(
            "min_length",
            not short,
            f">= {MIN_CHAPTER_S:g} s each, the last to the end of the video",
            _bad(short),
            "merge short chapters into a neighbour or move their start earlier",
        ),
        Finding("titles", not untitled, "a title on every chapter", _bad(untitled), "write a title for each"),
        Finding(
            "inside",
            not past,
            f"0 <= start < {info.duration_s:.2f} s",
            _bad(past),
            "check the times against the video length",
        ),
    ]
    return Report(
        info.path,
        "youtube-chapters",
        tuple(f if not f.ok else Finding(f.check, True, f.expected, f.actual) for f in findings),
    )
