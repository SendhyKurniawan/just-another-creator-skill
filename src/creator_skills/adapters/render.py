import json
import shutil
import tempfile
from pathlib import Path

from creator_skills.adapters import artcraft, tools

BACKENDS = ("filmcraft", "ffmpeg")


def _filmcraft(video: Path, srt: Path, out: Path, work: Path) -> None:
    # why: a fresh headless project gives the first imported clip id 1; run scripts cannot pass ids between lines
    steps = [
        ("file.import", {"paths": [str(video)]}),
        ("file.newSequenceFromClip", {"items": [1]}),
        ("captions.import", {"path": str(srt)}),
        ("file.exportMedia", {"path": str(out), "format": "h264", "burnCaptions": True}),
    ]
    script = work / "burn.jsonl"
    script.write_text("\n".join(json.dumps({"id": i, "params": p}) for i, p in steps), encoding="utf-8")
    artcraft.run("filmcraft", "run", str(script))


def _ffmpeg(video: Path, srt: Path, out: Path, work: Path) -> None:
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    # why: the subtitles filter parses its argument; a copy with a plain name leaves only the drive colon to escape
    plain = shutil.copyfile(srt, work / "captions.srt").as_posix().replace(":", r"\:")
    tools.run(
        exe,
        *("-v", "error", "-y", "-i", str(video), "-vf", f"subtitles='{plain}'"),
        *("-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", str(out)),
    )


def burn_in(video: Path, srt: Path, out: Path, backends: tuple[str, ...] = BACKENDS) -> Path:
    """Draw the SRT into the video pixels. First backend that works wins; ToolMissing only when none is installed."""
    for p in (video, srt):
        if not p.is_file():
            raise FileNotFoundError(p)
    video, srt, out = video.resolve(), srt.resolve(), out.resolve()
    errors: list[Exception] = []
    for backend in backends:
        try:
            with tempfile.TemporaryDirectory() as work:
                (_filmcraft if backend == "filmcraft" else _ffmpeg)(video, srt, out, Path(work))
            if out.is_file():
                return out
            errors.append(tools.ToolFailed(f"{backend} wrote no file"))
        except (tools.ToolMissing, tools.ToolFailed) as e:
            errors.append(e)
    if all(isinstance(e, tools.ToolMissing) for e in errors):
        raise tools.ToolMissing("; ".join(map(str, errors)))
    raise tools.ToolFailed("; ".join(map(str, errors)))
