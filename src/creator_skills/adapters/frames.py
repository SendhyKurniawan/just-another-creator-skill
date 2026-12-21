import itertools
import subprocess
from collections.abc import Sequence
from pathlib import Path

from creator_skills.adapters import tools
from creator_skills.domain import Slot, SlotStats

W, H = 32, 18


def _grab(exe: Path, path: Path, slot: Slot, start_s: float, rate: float) -> list[bytes]:
    vf = f"crop=iw*{slot.w}:ih*{slot.h}:iw*{slot.x}:ih*{slot.y},scale={W}:{H},fps={rate},format=gray"
    cmd = [str(exe), "-v", "error", "-ss", str(start_s), "-i", str(path), "-vf", vf, "-f", "rawvideo", "-"]
    r = subprocess.run(cmd, check=False, capture_output=True)
    if r.returncode:
        raise tools.ToolFailed(r.stderr.decode("utf-8", "replace").strip() or "ffmpeg failed")
    raw = r.stdout
    return [raw[i : i + W * H] for i in range(0, len(raw) - W * H + 1, W * H)]


def _mean_diff(a: Sequence[int], b: Sequence[int]) -> float:
    return sum(abs(x - y) for x, y in zip(a, b, strict=True)) / len(a)


def _edge(f: bytes) -> float:
    right = _mean_diff(
        [f[i] for i in range(W * H) if i % W < W - 1], [f[i + 1] for i in range(W * H) if i % W < W - 1]
    )
    down = _mean_diff(f[: W * (H - 1)], f[W:])
    return (right + down) / 2


def slot_stats(path: Path, slots: Sequence[Slot], start_s: float, rate: float = 2.0) -> list[SlotStats]:
    """Motion and edge level of each slot from start_s to the end, sampled `rate` times a second."""
    if not path.is_file():
        raise FileNotFoundError(path)
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    out = []
    for slot in slots:
        frames = _grab(exe, path, slot, start_s, rate)
        if not frames:
            raise tools.ToolFailed(f"no frames after {start_s:g} s in {path.name}")
        motion = sum(_mean_diff(a, b) for a, b in itertools.pairwise(frames)) / max(len(frames) - 1, 1)
        out.append(SlotStats(slot, motion, sum(_edge(f) for f in frames) / len(frames)))
    return out


def seam(path: Path) -> tuple[float, float]:
    """(mean pixel step from the last frame to the first, median step between neighbours in the middle third), both 0 to 255."""
    if not path.is_file():
        raise FileNotFoundError(path)
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    cmd = [str(exe), "-v", "error", "-i", str(path), "-vf", f"scale={W * 2}:{H * 2},format=gray"]
    r = subprocess.run([*cmd, "-f", "rawvideo", "-"], check=False, capture_output=True)
    if r.returncode:
        raise tools.ToolFailed(r.stderr.decode("utf-8", "replace").strip() or "ffmpeg failed")
    n = W * H * 4
    fr = [r.stdout[i : i + n] for i in range(0, len(r.stdout) - n + 1, n)]
    if len(fr) < 3:
        raise tools.ToolFailed(f"too few frames in {path.name}")
    mid = sorted(_mean_diff(a, b) for a, b in itertools.pairwise(fr[len(fr) // 3 : 2 * len(fr) // 3 + 1]))
    return _mean_diff(fr[-1], fr[0]), mid[len(mid) // 2]
