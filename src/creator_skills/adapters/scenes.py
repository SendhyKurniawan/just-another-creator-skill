import json
import re
import tempfile
from pathlib import Path

from creator_skills.adapters import artcraft, render, tools

BACKENDS = render.BACKENDS
TICKS_PER_S = render.TICKS_PER_S


def _filmcraft(video: Path, threshold: float, out: Path, work: Path) -> None:
    # why: a fresh headless project gives the imported clip id 1 and its sequence clip id 5; the command needs one of applyCuts/createSubclips/generateMarkers true
    # shortcut: sensitivity = 100 * (1 - threshold) assumes higher sensitivity finds more cuts; proven only on hard cuts
    steps = [
        ("file.import", {"paths": [str(video)]}),
        ("file.newSequenceFromClip", {"items": [1]}),
        (
            "clip.sceneEditDetection",
            {
                "clips": [5],
                "sensitivity": round(100 * (1 - threshold)),
                "generateMarkers": True,
                "wait": True,
            },
        ),
    ]
    script = work / "scenes.jsonl"
    script.write_text("\n".join(json.dumps({"id": i, "params": p}) for i, p in steps), encoding="utf-8")
    for line in artcraft.run("filmcraft", "run", str(script)).splitlines():
        reply = json.loads(line)
        if reply.get("id") == "clip.sceneEditDetection":
            ticks = reply["result"]["clips"][0]["mediaCuts"]
            out.write_text("\n".join(str(t / TICKS_PER_S) for t in ticks) + "\n", encoding="utf-8")
            return
    raise tools.ToolFailed("filmcraft gave no scene detection result")


def _ffmpeg(video: Path, threshold: float, out: Path) -> None:
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    log = tools.run(
        exe,
        *("-hide_banner", "-nostats", "-i", str(video), "-an"),
        *("-vf", f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"),
        stderr=True,
    )
    out.write_text("\n".join(re.findall(r"pts_time:(-?[\d.]+)", log)) + "\n", encoding="utf-8")


def cut_times(path: Path, threshold: float = 0.3, backends: tuple[str, ...] = BACKENDS) -> list[float]:
    """Shot boundaries in seconds, ascending. FilmCraft first, ffmpeg scene filter as fallback."""
    if not path.is_file():
        raise FileNotFoundError(path)
    video = path.resolve()
    with tempfile.TemporaryDirectory() as keep:
        # why: _first_working deletes its own work dir, so the jobs write to a path that outlives it
        out = Path(keep) / "cuts.txt"
        jobs = {
            "filmcraft": lambda work: _filmcraft(video, threshold, out, work),
            "ffmpeg": lambda work: _ffmpeg(video, threshold, out),
        }
        render._first_working(jobs, out, backends)
        return sorted(float(x) for x in out.read_text(encoding="utf-8").split())
