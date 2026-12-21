import json
from pathlib import Path

from creator_skills.domain import Moment


def write(path: Path, source: str, moments: list[Moment]) -> Path:
    rows = [
        {"start_s": m.start_s, "end_s": m.end_s, "score": m.score, "reasons": list(m.reasons)}
        for m in moments
    ]
    path.write_text(json.dumps({"source": source, "moments": rows}, indent=1), encoding="utf-8")
    return path


def read(path: Path) -> list[Moment]:
    """Moments file written by `moments`, best first; ValueError names the file."""
    if not path.is_file():
        raise FileNotFoundError(path)
    try:
        rows = json.loads(path.read_text(encoding="utf-8-sig"))["moments"]
        return [
            Moment(float(r["start_s"]), float(r["end_s"]), float(r["score"]), tuple(r["reasons"]))
            for r in rows
        ]
    except (ValueError, KeyError, TypeError) as e:
        raise ValueError(f"{path.name}: want a moments file from `creator-skills moments` ({e!r})") from None
