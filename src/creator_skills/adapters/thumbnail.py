import json
from pathlib import Path

from creator_skills.adapters import artcraft, render, tools

BACKENDS = ("photocraft", "ffmpeg")


def _photocraft(src: Path, out: Path, box: tuple[int, int, int, int], size: tuple[int, int]) -> None:
    x, y, w, h = box
    params = {"x": x, "y": y, "width": w, "height": h, "targetWidth": size[0], "targetHeight": size[1]}
    artcraft.run(
        "photocraft",
        "run",
        str(src),
        "--cmd",
        "image.crop",
        "--params",
        json.dumps(params),
        "--out",
        str(out),
    )


def _ffmpeg(src: Path, out: Path, box: tuple[int, int, int, int], size: tuple[int, int]) -> None:
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    x, y, w, h = box
    vf = f"crop={w}:{h}:{x}:{y},scale={size[0]}:{size[1]}:flags=lanczos,setsar=1"
    tools.run(exe, *("-v", "error", "-y", "-i", str(src), "-vf", vf, "-frames:v", "1", "-q:v", "2", str(out)))


def build(
    src: Path,
    out: Path,
    box: tuple[int, int, int, int],
    size: tuple[int, int],
    backends: tuple[str, ...] = BACKENDS,
) -> Path:
    """Crop src to box and scale to size; the extension of out picks JPG or PNG. First backend that works wins."""
    if not src.is_file():
        raise FileNotFoundError(src)
    if out.suffix.lower() not in (".jpg", ".jpeg", ".png"):
        raise ValueError(f"output must end in .jpg or .png, got {out.name}")
    src, out = src.resolve(), out.resolve()
    jobs = {
        "photocraft": lambda _work: _photocraft(src, out, box, size),
        "ffmpeg": lambda _work: _ffmpeg(src, out, box, size),
    }
    return render._first_working(jobs, out, backends)
