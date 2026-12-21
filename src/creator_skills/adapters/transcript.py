import json
import tempfile
from pathlib import Path

from creator_skills.adapters import artcraft, tools
from creator_skills.domain import Word

TICKS_PER_S = 254016000000
NO_MODEL = "speech model missing or FilmCraft built without speech-to-text: run `filmcraft-cli exec transcript.downloadModel`"


def read(path: Path) -> list[Word]:
    """`{"source": ..., "words": [{"text", "start", "end"}]}` with seconds; ValueError names the file and the problem."""
    if not path.is_file():
        raise FileNotFoundError(path)
    try:
        items = json.loads(path.read_text(encoding="utf-8-sig"))["words"]
        words = [Word(str(i["text"]), float(i["start"]), float(i["end"])) for i in items]
    except (ValueError, KeyError, TypeError) as e:
        raise ValueError(
            f"{path.name}: want a transcript file with words of text, start, end ({e!r})"
        ) from None
    for n, w in enumerate(words):
        if w.end_s < w.start_s or (n and w.start_s < words[n - 1].start_s):
            raise ValueError(
                f"{path.name}: word {n + 1} ({w.text!r}) is out of order or ends before it starts"
            )
    return words


def write(path: Path, source: str, words: list[Word]) -> Path:
    rows = [{"text": w.text, "start": w.start_s, "end": w.end_s} for w in words]
    path.write_text(json.dumps({"source": source, "words": rows}, indent=1), encoding="utf-8")
    return path


def parse_inspect(log: str) -> list[Word]:
    """Words from a `filmcraft-cli run` log (one JSON line per command); a failed line raises ToolFailed."""
    words: list[Word] = []
    for line in log.splitlines():
        if not line.strip().startswith("{"):
            continue
        row = json.loads(line)
        if row.get("ok") is False:
            raise tools.ToolFailed(f"FilmCraft {row.get('id')}: {row.get('error')}; {NO_MODEL}")
        if row.get("id") == "transcript.inspect":
            words = [
                Word(w["text"], round(w["start"] / TICKS_PER_S, 3), round(w["end"] / TICKS_PER_S, 3))
                for w in row["result"]["words"]
            ]
    return words


def generate(video: Path, model: str = "whisper-base", language: str = "auto") -> list[Word]:
    """FilmCraft `transcript.generate` (whisper, local), then `transcript.inspect` for word times. Live only."""
    if not video.is_file():
        raise FileNotFoundError(video)
    # why: a fresh headless project gives the first imported clip id 1; run scripts cannot pass ids between lines
    steps = [
        ("file.import", {"paths": [str(video)]}),
        ("file.newSequenceFromClip", {"items": [1]}),
        ("transcript.generate", {"items": [1], "model": model, "language": language}),
        ("transcript.inspect", {}),
    ]
    with tempfile.TemporaryDirectory() as work:
        script = Path(work) / "transcribe.jsonl"
        script.write_text("\n".join(json.dumps({"id": i, "params": p}) for i, p in steps), encoding="utf-8")
        words = parse_inspect(artcraft.run("filmcraft", "run", str(script)))
    if not words:
        raise tools.ToolFailed("FilmCraft found no speech in the file")
    return words
