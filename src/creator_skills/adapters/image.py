import json
from pathlib import Path

from creator_skills.adapters import tools
from creator_skills.domain import ImageInfo

ALPHA_PIX = ("rgba", "bgra", "argb", "abgr", "ya", "yuva", "gbrap")
FORMATS = {"png": "png", "mjpeg": "jpeg", "webp": "webp", "gif": "gif", "bmp": "bmp"}


def from_ffprobe(path: Path, data: dict) -> ImageInfo:
    s = next(s for s in data.get("streams") or [] if s.get("codec_type") == "video")
    pix = s.get("pix_fmt") or ""
    if not s.get("width") or not s.get("height"):
        raise KeyError("width")
    return ImageInfo(
        path=str(path),
        width=s["width"],
        height=s["height"],
        format=FORMATS[s.get("codec_name")],
        # shortcut: a palette (pal8) PNG reads as no alpha even with a tRNS chunk; read tRNS if emotes need it.
        has_alpha=pix.startswith(ALPHA_PIX),
        size_bytes=path.stat().st_size,
    )


def probe(path: Path) -> ImageInfo:
    if not path.is_file():
        raise FileNotFoundError(path)
    exe = tools.find("ffprobe")
    if exe is None:
        raise tools.ToolMissing("ffprobe not found; install FFmpeg or set CREATOR_SKILLS_FFPROBE")
    out = tools.run(exe, "-v", "error", "-print_format", "json", "-show_streams", str(path))
    try:
        return from_ffprobe(path, json.loads(out))
    except (StopIteration, KeyError, json.JSONDecodeError) as e:
        raise tools.ToolFailed(f"not an image: {path}") from e
