from pathlib import Path

from creator_skills.adapters.cutlist import _secs
from creator_skills.domain import Chapter


def read(path: Path) -> list[Chapter]:
    """YouTube description format, `TIME TITLE` a line. Lines that do not open with a clock time (has a colon) are skipped."""
    if not path.is_file():
        raise FileNotFoundError(path)
    found = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        time, _, title = line.strip().partition(" ")
        if ":" not in time:
            continue
        try:
            found.append(Chapter(round(_secs(time), 3), title.strip()))
        except ValueError:
            continue
    return found


def write(chapters: list[Chapter], out: Path) -> Path:
    """One `m:ss TITLE` a line; `h:mm:ss` for every line when any chapter starts at an hour or later."""
    hours = any(c.start_s >= 3600 for c in chapters)

    def clock(s: float) -> str:
        h, rest = divmod(int(s), 3600)
        m, sec = divmod(rest, 60)
        return f"{h}:{m:02d}:{sec:02d}" if hours else f"{h * 60 + m}:{sec:02d}"

    out.write_text("".join(f"{clock(c.start_s)} {c.title}\n" for c in chapters), encoding="utf-8")
    return out.resolve()
