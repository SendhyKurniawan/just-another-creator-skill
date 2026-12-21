import json
from functools import cache
from importlib.resources import files
from pathlib import Path

from creator_skills.adapters import artcraft, render, tools
from creator_skills.domain import EmoteKind

BACKENDS = ("photocraft", "ffmpeg")


@cache
def load_kinds() -> dict[str, EmoteKind]:
    raw = json.loads(files("creator_skills").joinpath("data/emotes.json").read_text(encoding="utf-8"))
    return {
        k: EmoteKind(k, tuple(v["sizes"]), v["max_bytes"]) for k, v in raw.items() if not k.startswith("_")
    }


def _photocraft(source: Path, size: int, out: Path, work: Path) -> None:
    params = json.dumps({"width": size, "height": size, "resample": "bicubicSharper"})
    artcraft.run(
        "photocraft", "run", str(source), "--cmd", "image.imageSize", "--params", params, "--out", str(out)
    )


def _ffmpeg(source: Path, size: int, out: Path, work: Path) -> None:
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    # why: format=rgba keeps the alpha channel so the PNG is never palette or opaque
    vf = f"scale={size}:{size}:flags=lanczos,format=rgba"
    tools.run(exe, "-v", "error", "-y", "-i", str(source), "-vf", vf, "-frames:v", "1", str(out))


def build(source: Path, kind: EmoteKind, out_dir: Path, backends: tuple[str, ...] = BACKENDS) -> list[Path]:
    """One PNG per kind size, named <stem>-<size>.png. First backend that works wins, per size."""
    if not source.is_file():
        raise FileNotFoundError(source)
    out_dir.mkdir(parents=True, exist_ok=True)
    jobs = {"photocraft": _photocraft, "ffmpeg": _ffmpeg}
    made = []
    for size in kind.sizes:
        out = out_dir / f"{source.stem}-{size}.png"
        out.unlink(missing_ok=True)
        todo = {b: (lambda w, b=b, s=size, o=out: jobs[b](source, s, o, w)) for b in backends}
        made.append(render._first_working(todo, out, backends))
    return made


def find_set(folder: Path, kind: EmoteKind) -> dict[int, Path]:
    """PNG files in folder whose stem ends with -<size>; a size not in the kind is kept so it can be reported."""
    if not folder.is_dir():
        raise FileNotFoundError(folder)
    found = {}
    for p in sorted(folder.glob("*.png")):
        tail = p.stem.rsplit("-", 1)[-1]
        if tail.isdigit():
            found[int(tail)] = p
    return found
