import json
import shutil
import tempfile
from pathlib import Path

from creator_skills.adapters import artcraft, probe, tools
from creator_skills.domain import CropPlan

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


def _first_working(jobs: dict, out: Path, backends: tuple[str, ...]) -> Path:
    """Run jobs[backend](work_dir) in order until one writes out. ToolMissing only when none is installed."""
    errors: list[Exception] = []
    for backend in backends:
        try:
            with tempfile.TemporaryDirectory() as work:
                jobs[backend](Path(work))
            if out.is_file():
                return out
            errors.append(tools.ToolFailed(f"{backend} wrote no file"))
        except (tools.ToolMissing, tools.ToolFailed) as e:
            errors.append(e)
    if all(isinstance(e, tools.ToolMissing) for e in errors):
        raise tools.ToolMissing("; ".join(map(str, errors)))
    raise tools.ToolFailed("; ".join(map(str, errors)))


def burn_in(video: Path, srt: Path, out: Path, backends: tuple[str, ...] = BACKENDS) -> Path:
    """Draw the SRT into the video pixels. First backend that works wins; ToolMissing only when none is installed."""
    for p in (video, srt):
        if not p.is_file():
            raise FileNotFoundError(p)
    video, srt, out = video.resolve(), srt.resolve(), out.resolve()
    jobs = {
        "filmcraft": lambda work: _filmcraft(video, srt, out, work),
        "ffmpeg": lambda work: _ffmpeg(video, srt, out, work),
    }
    return _first_working(jobs, out, backends)


def _reframe_filmcraft(plan: CropPlan, video: Path, out: Path, work: Path) -> None:
    src = probe.probe(video)
    sw, sh = src.width or plan.w, src.height or plan.h
    s = plan.out_w / plan.w
    # why: Motion places the source centre at `position`; shift it so the crop box centre lands on the frame centre
    pos = [
        plan.out_w / 2 - (plan.x + plan.w / 2 - sw / 2) * s,
        plan.out_h / 2 - (plan.y + plan.h / 2 - sh / 2) * s,
    ]
    # why: a fresh headless project gives the imported clip id 1 and its video track item id 6
    steps = [
        ("file.import", {"paths": [str(video)]}),
        ("file.newSequenceFromClip", {"items": [1]}),
        ("sequence.settings", {"width": plan.out_w, "height": plan.out_h}),
        ("effects.setParam", {"clip": 6, "effect": "motion", "param": "scale", "value": s * 100}),
        ("effects.setParam", {"clip": 6, "effect": "motion", "param": "position", "value": pos}),
        ("file.exportMedia", {"path": str(out), "format": "h264"}),
    ]
    script = work / "reframe.jsonl"
    script.write_text("\n".join(json.dumps({"id": i, "params": p}) for i, p in steps), encoding="utf-8")
    artcraft.run("filmcraft", "run", str(script))


def _reframe_ffmpeg(plan: CropPlan, video: Path, out: Path) -> None:
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    vf = f"crop={plan.w}:{plan.h}:{plan.x}:{plan.y},scale={plan.out_w}:{plan.out_h},setsar=1"
    tools.run(
        exe,
        *("-v", "error", "-y", "-i", str(video), "-vf", vf),
        *("-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", str(out)),
    )


def reframe(plan: CropPlan, out: Path, backends: tuple[str, ...] = BACKENDS) -> Path:
    """Crop plan.source to the plan box and scale it to out_w x out_h. First backend that works wins."""
    video = Path(plan.source)
    if not video.is_file():
        raise FileNotFoundError(video)
    video, out = video.resolve(), out.resolve()
    jobs = {
        "filmcraft": lambda work: _reframe_filmcraft(plan, video, out, work),
        "ffmpeg": lambda work: _reframe_ffmpeg(plan, video, out),
    }
    return _first_working(jobs, out, backends)
