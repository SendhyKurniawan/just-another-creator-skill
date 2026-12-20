import json
import re
from pathlib import Path

from creator_skills.adapters import artcraft, tools
from creator_skills.domain import MediaInfo

FILMCRAFT_TICKS_PER_S = 254_016_000_000
BACKENDS = ("filmcraft", "ffprobe")


def codec_id(name: str | None) -> str | None:
    """'H.264 (High)' -> 'h264', 'HEVC' -> 'hevc', 'AAC' -> 'aac'."""
    if not name:
        return None
    base = re.sub(r"\(.*?\)", "", name).strip().lower()
    return {"h.265": "hevc", "h265": "hevc"}.get(base, re.sub(r"[^a-z0-9]", "", base))


def _ratio(text: str | None) -> float | None:
    num, _, den = (text or "").partition("/")
    return float(num) / float(den) if num and den and float(den) else None


def from_filmcraft(path: Path, data: dict) -> MediaInfo:
    v = data.get("video") or {}
    rate = v.get("frame_rate") or {}
    audio = data.get("audio_streams") or []
    return MediaInfo(
        path=str(path),
        width=v.get("width"),
        height=v.get("height"),
        fps=rate["num"] / rate["den"] if rate.get("den") else None,
        duration_s=(data.get("duration") or 0) / FILMCRAFT_TICKS_PER_S,
        video_codec=codec_id(v.get("codec")),
        audio_codec=codec_id(audio[0].get("codec")) if audio else None,
        size_bytes=data.get("file_size") or path.stat().st_size,
    )


def from_ffprobe(path: Path, data: dict) -> MediaInfo:
    streams = data.get("streams") or []
    v = next((s for s in streams if s.get("codec_type") == "video"), {})
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fmt = data.get("format") or {}
    return MediaInfo(
        path=str(path),
        width=v.get("width"),
        height=v.get("height"),
        fps=_ratio(v.get("avg_frame_rate")) or _ratio(v.get("r_frame_rate")),
        duration_s=float(fmt.get("duration") or v.get("duration") or 0),
        video_codec=codec_id(v.get("codec_name")),
        audio_codec=codec_id(a.get("codec_name")) if a else None,
        size_bytes=int(fmt.get("size") or path.stat().st_size),
    )


def _probe_with(backend: str, path: Path) -> MediaInfo:
    if backend == "filmcraft":
        return from_filmcraft(path, json.loads(artcraft.run("filmcraft", "probe", str(path))))
    exe = tools.find("ffprobe")
    if exe is None:
        raise tools.ToolMissing("ffprobe not found; install FFmpeg or set CREATOR_SKILLS_FFPROBE")
    out = tools.run(exe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path))
    return from_ffprobe(path, json.loads(out))


def probe(path: Path, backends: tuple[str, ...] = BACKENDS) -> MediaInfo:
    """First backend that works wins. ToolMissing only when no backend is installed."""
    if not path.is_file():
        raise FileNotFoundError(path)
    errors: list[Exception] = []
    for backend in backends:
        try:
            return _probe_with(backend, path)
        except (tools.ToolMissing, tools.ToolFailed, json.JSONDecodeError, KeyError) as e:
            errors.append(e)
    if all(isinstance(e, tools.ToolMissing) for e in errors):
        raise tools.ToolMissing("; ".join(map(str, errors)))
    raise tools.ToolFailed("; ".join(map(str, errors)))
