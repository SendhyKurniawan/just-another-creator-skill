import json
import re
import subprocess
from pathlib import Path

from creator_skills.adapters import tools
from creator_skills.domain import AlphaInfo, Box

_ALPHA_FMTS = {"rgba", "bgra", "argb", "abgr", "ya8"}
_BBOX = re.compile(r"x1:(\d+) x2:(\d+) y1:(\d+) y2:(\d+)")
# why: ffmpeg's own VP9 decoder drops the alpha side channel; only libvpx shows it
_LIBVPX = {"vp8": "libvpx", "vp9": "libvpx-vp9"}


def _need(name: str) -> Path:
    exe = tools.find(name)
    if exe is None:
        raise tools.ToolMissing(f"{name} not found; install FFmpeg or set CREATOR_SKILLS_{name.upper()}")
    return exe


def _pix_alpha(pix_fmt: str | None) -> bool:
    p = pix_fmt or ""
    return p in _ALPHA_FMTS or p.startswith(("yuva", "gbrap", "ya16"))


def probe(path: Path) -> AlphaInfo:
    """What the file claims: pixel format, or the WebM alpha_mode tag for VP8/VP9."""
    if not path.is_file():
        raise FileNotFoundError(path)
    out = tools.run(_need("ffprobe"), "-v", "error", "-print_format", "json", "-show_streams", str(path))
    video = next((s for s in json.loads(out).get("streams", []) if s.get("codec_type") == "video"), None)
    if video is None:
        raise tools.ToolFailed(f"no video stream in {path.name}")
    pix_fmt, codec = video.get("pix_fmt"), video.get("codec_name")
    tagged = codec in _LIBVPX and str(video.get("tags", {}).get("alpha_mode")) == "1"
    return AlphaInfo(str(path), codec, pix_fmt, _pix_alpha(pix_fmt) or tagged)


def box(path: Path, at_s: float) -> Box | None:
    """Bounding box of the visible (non-clear) pixels in one frame, or None when the frame is clear."""
    info = probe(path)
    decoder = ("-c:v", _LIBVPX[info.codec]) if info.codec in _LIBVPX else ()
    log = tools.run(
        _need("ffmpeg"),
        *("-v", "info", *decoder, "-ss", f"{at_s:g}", "-i", str(path)),
        *("-frames:v", "1", "-vf", "alphaextract,bbox", "-f", "null", "-"),
        stderr=True,
    )
    m = _BBOX.search(log)
    return Box(int(m[1]), int(m[3]), int(m[2]), int(m[4])) if m else None


def diff_box(video: Path, base: Path, at_s: float) -> Box | None:
    """Bounding box of pixels that differ clearly between a burned video and its source in one frame."""
    for p in (video, base):
        if not p.is_file():
            raise FileNotFoundError(p)
    at = f"{at_s:g}"
    # why: min_val skips the faint re-encode noise so only drawn text counts; shortcut: 64 of 255, tune if a pale caption is missed
    graph = "[0][1]blend=all_mode=difference,format=gray,bbox=min_val=64"
    log = tools.run(
        _need("ffmpeg"),
        *("-v", "info", "-ss", at, "-i", str(video), "-ss", at, "-i", str(base)),
        *("-frames:v", "1", "-filter_complex", graph, "-f", "null", "-"),
        stderr=True,
    )
    m = _BBOX.search(log)
    return Box(int(m[1]), int(m[3]), int(m[2]), int(m[4])) if m else None


def coverage(path: Path) -> list[float]:
    """Mean alpha of every frame, 0 (clear) to 1 (opaque), from a 16x9 downscale."""
    info = probe(path)
    decoder = ("-c:v", _LIBVPX[info.codec]) if info.codec in _LIBVPX else ()
    cmd = [str(_need("ffmpeg")), "-v", "error", *decoder, "-i", str(path)]
    cmd += ["-vf", "alphaextract,scale=16:9,format=gray", "-f", "rawvideo", "-"]
    r = subprocess.run(cmd, check=False, capture_output=True)
    if r.returncode or not r.stdout:
        raise tools.ToolFailed(r.stderr.decode("utf-8", "replace").strip() or "ffmpeg could not read alpha")
    n = 16 * 9
    raw = r.stdout
    return [sum(raw[i : i + n]) / (n * 255) for i in range(0, len(raw) - n + 1, n)]
