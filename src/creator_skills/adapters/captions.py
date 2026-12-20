import re
from pathlib import Path

from creator_skills.domain import Captions, Cue

_TIME = r"(\d+):(\d{2}):(\d{2})[,.](\d{3})"
_LINE = re.compile(rf"^\s*{_TIME}\s*-->\s*{_TIME}")


def _secs(h: str, m: str, s: str, ms: str) -> float:
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def _stamp(t: float) -> str:
    ms = round(t * 1000)
    return f"{ms // 3_600_000:02d}:{ms // 60_000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def read(path: Path) -> Captions:
    """Parse an SRT file. Raises FileNotFoundError, or ValueError naming the broken cue."""
    if not path.is_file():
        raise FileNotFoundError(path)
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    if not text.strip():
        raise ValueError(f"{path.name}: no cues found")
    cues = []
    for n, block in enumerate(re.split(r"\n\s*\n", text.strip()), 1):
        lines = block.split("\n")
        i = 1 if lines[0].strip().isdigit() else 0
        m = _LINE.match(lines[i]) if i < len(lines) else None
        if not m:
            raise ValueError(f"{path.name}: cue {n} has no 'HH:MM:SS,mmm --> HH:MM:SS,mmm' line")
        g = m.groups()
        cues.append(Cue(round(_secs(*g[:4]), 3), round(_secs(*g[4:]), 3), "\n".join(lines[i + 1 :]).strip()))
    return Captions(str(path), tuple(cues))


def write(caps: Captions, out: Path) -> Path:
    blocks = [
        f"{i}\n{_stamp(c.start_s)} --> {_stamp(c.end_s)}\n{c.text}\n" for i, c in enumerate(caps.cues, 1)
    ]
    out.write_text("\n".join(blocks), encoding="utf-8", newline="\n")
    return out
