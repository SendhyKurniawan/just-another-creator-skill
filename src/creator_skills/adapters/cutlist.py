import re
from pathlib import Path

from creator_skills.domain import CutList, Segment

_NUM = re.compile(r"\d+(\.\d+)?")


def _secs(word: str) -> float:
    """80, 80.5, 1:20, 1:20.5 or 1:02:03 to seconds; ValueError for anything else."""
    parts = word.split(":")
    if len(parts) > 3 or not all(_NUM.fullmatch(p) for p in parts) or any("." in p for p in parts[:-1]):
        raise ValueError(word)
    nums = [float(p) for p in parts]
    if any(v >= 60 for v in nums[1:]):
        raise ValueError(word)
    return sum(v * 60**i for i, v in enumerate(reversed(nums)))


def read(path: Path, source: str) -> CutList:
    """One `START END` range a line, seconds or [h:]mm:ss[.ms]; `#` starts a comment. ValueError names the line."""
    if not path.is_file():
        raise FileNotFoundError(path)
    segments = []
    for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        words = line.split("#", 1)[0].split()
        if not words:
            continue
        try:
            start, end = map(_secs, words)
        except ValueError:
            raise ValueError(
                f"{path.name} line {n}: want 'START END' like '80 95.5' or '1:20 1:35', got {line.strip()!r}"
            ) from None
        segments.append(Segment(round(start, 3), round(end, 3)))
    return CutList(source, tuple(segments))


def read_focus(path: Path) -> list[tuple[float, float]]:
    """One `TIME FOCUS` key a line (time like a cut list, focus 0 to 1); `#` starts a comment. ValueError names the line."""
    if not path.is_file():
        raise FileNotFoundError(path)
    keys = []
    for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        words = line.split("#", 1)[0].split()
        if not words:
            continue
        try:
            if len(words) != 2:
                raise ValueError(line)
            keys.append((round(_secs(words[0]), 3), float(words[1])))
        except ValueError:
            raise ValueError(
                f"{path.name} line {n}: want 'TIME FOCUS' like '0 0.3' or '1:20 0.75', got {line.strip()!r}"
            ) from None
    return keys


def write(cuts: CutList, path: Path) -> None:
    """One `START END` line a segment, in seconds; `read` reads it back."""
    path.write_text(
        "".join(f"{round(s.start_s, 3)} {round(s.end_s, 3)}\n" for s in cuts.segments), encoding="utf-8"
    )


def write_focus(keys: list[tuple[float, float]], path: Path) -> Path:
    """One `TIME FOCUS` line a key, the format read_focus reads."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f"{t:g} {f:g}\n" for t, f in keys), encoding="utf-8")
    return path
