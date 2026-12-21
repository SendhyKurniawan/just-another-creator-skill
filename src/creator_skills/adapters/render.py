import json
import shutil
import tempfile
from pathlib import Path

from creator_skills.adapters import artcraft, probe, tools
from creator_skills.domain import CropPlan, CutList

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
    k = plan.keys[0]
    # why: Motion places the source centre at `position`; shift it so the crop box centre lands on the frame centre
    pos = [
        plan.out_w / 2 - (k.x + plan.w / 2 - sw / 2) * s,
        plan.out_h / 2 - (k.y + plan.h / 2 - sh / 2) * s,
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
    vf = f"crop={plan.w}:{plan.h}:{plan.keys[0].x}:{plan.keys[0].y},scale={plan.out_w}:{plan.out_h},setsar=1"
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


def _cut_filmcraft(cuts: CutList, video: Path, out: Path, work: Path) -> None:
    # why: a fresh headless project gives the imported clip id 1; matchSequence makes the empty sequence take its size and rate
    steps = [("file.import", {"paths": [str(video)]}), ("file.newSequence", {"name": "reel"})]
    at = 0.0
    for i, s in enumerate(cuts.segments):
        length = s.end_s - s.start_s
        steps.append(
            (
                "timeline.place",
                {
                    "item": 1,
                    "track": "V1",
                    "seconds": at,
                    "insert": False,
                    "matchSequence": i == 0,
                    "sourceIn": {"seconds": s.start_s},
                    "duration": {"seconds": length},
                },
            )
        )
        at += length
    steps.append(("file.exportMedia", {"path": str(out), "format": "h264"}))
    script = work / "cut.jsonl"
    script.write_text("\n".join(json.dumps({"id": i, "params": p}) for i, p in steps), encoding="utf-8")
    artcraft.run("filmcraft", "run", str(script))


def _cut_ffmpeg(cuts: CutList, video: Path, out: Path) -> None:
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    sound = probe.probe(video).audio_codec is not None
    parts, joins = [], ""
    for i, s in enumerate(cuts.segments):
        parts.append(f"[0:v]trim={s.start_s}:{s.end_s},setpts=PTS-STARTPTS[v{i}]")
        joins += f"[v{i}]"
        if sound:
            parts.append(f"[0:a]atrim={s.start_s}:{s.end_s},asetpts=PTS-STARTPTS[a{i}]")
            joins += f"[a{i}]"
    n = len(cuts.segments)
    graph = ";".join([*parts, f"{joins}concat=n={n}:v=1:a={int(sound)}[v]" + ("[a]" if sound else "")])
    maps = ("-map", "[v]", "-map", "[a]", "-c:a", "aac") if sound else ("-map", "[v]")
    tools.run(
        exe,
        *("-v", "error", "-y", "-i", str(video), "-filter_complex", graph, *maps),
        *("-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(out)),
    )


def cut(cuts: CutList, out: Path, backends: tuple[str, ...] = BACKENDS) -> Path:
    """Join cuts.segments of cuts.source into one video, in list order. First backend that works wins."""
    video = Path(cuts.source)
    if not video.is_file():
        raise FileNotFoundError(video)
    if not cuts.segments:
        raise ValueError("cut list has no ranges")
    video, out = video.resolve(), out.resolve()
    jobs = {
        "filmcraft": lambda work: _cut_filmcraft(cuts, video, out, work),
        "ffmpeg": lambda work: _cut_ffmpeg(cuts, video, out),
    }
    return _first_working(jobs, out, backends)
