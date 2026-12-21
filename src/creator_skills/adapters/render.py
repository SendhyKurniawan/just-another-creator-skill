import itertools
import json
import shutil
import tempfile
from pathlib import Path

from creator_skills.adapters import artcraft, audio, probe, tools
from creator_skills.domain import CropPlan, CutList, FixPlan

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


TICKS_PER_S = 254016000000


def _reframe_filmcraft(plan: CropPlan, video: Path, out: Path, work: Path) -> None:
    src = probe.probe(video)
    sw, sh = src.width or plan.w, src.height or plan.h
    s = plan.out_w / plan.w
    # why: Motion places the source centre at `position`; shift it so the crop box centre lands on the frame centre
    pos = [
        [
            plan.out_w / 2 - (k.x + plan.w / 2 - sw / 2) * s,
            plan.out_h / 2 - (k.y + plan.h / 2 - sh / 2) * s,
        ]
        for k in plan.keys
    ]
    # why: a fresh headless project gives the imported clip id 1 and its video track item id 6
    steps = [
        ("file.import", {"paths": [str(video)]}),
        ("file.newSequenceFromClip", {"items": [1]}),
        ("sequence.settings", {"width": plan.out_w, "height": plan.out_h}),
        ("effects.setParam", {"clip": 6, "effect": "motion", "param": "scale", "value": s * 100}),
    ]
    if len(pos) == 1:
        steps.append(
            ("effects.setParam", {"clip": 6, "effect": "motion", "param": "position", "value": pos[0]})
        )
    else:
        ticks = [round(k.t_s * TICKS_PER_S) for k in plan.keys]
        for t, v in zip(ticks, pos, strict=True):
            p = {"clip": 6, "effect": "motion", "param": "position", "value": v, "time": t, "keyframe": True}
            steps.append(("effects.setParam", p))
        # why: keyframes may default to bezier easing; the ADR wants a straight line between keys
        for t in ticks:
            p = {
                "clip": 6,
                "effect": "motion",
                "param": "position",
                "mediaTime": t,
                "interpolation": "linear",
            }
            steps.append(("effects.setInterpolation", p))
    steps.append(("file.exportMedia", {"path": str(out), "format": "h264"}))
    script = work / "reframe.jsonl"
    script.write_text("\n".join(json.dumps({"id": i, "params": p}) for i, p in steps), encoding="utf-8")
    artcraft.run("filmcraft", "run", str(script))


def _track_expr(keys: list[tuple[float, int]]) -> str:
    """ffmpeg expression of t: straight lines between (time, value) keys, held before the first and after the last."""
    parts = [str(keys[0][1])]
    for (t0, v0), (t1, v1) in itertools.pairwise(keys):
        parts.append(f"{v1 - v0}*clip((t-{t0})/{t1 - t0},0,1)")
    return "+".join(parts).replace("+-", "-")


def _reframe_ffmpeg(plan: CropPlan, video: Path, out: Path) -> None:
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    x = _track_expr([(k.t_s, k.x) for k in plan.keys])
    y = _track_expr([(k.t_s, k.y) for k in plan.keys])
    vf = f"crop={plan.w}:{plan.h}:'{x}':'{y}',scale={plan.out_w}:{plan.out_h},setsar=1"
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


MATTE = "0x101018"


def outro(video: Path, out: Path, seconds: float) -> Path:
    """Append `seconds` of flat dark matte (silent if the source has sound) to the video, same size and rate."""
    if not video.is_file():
        raise FileNotFoundError(video)
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    info = probe.probe(video)
    sound = info.audio_codec is not None
    matte = f"color=c={MATTE}:s={info.width}x{info.height}:r={info.fps}:d={seconds}"
    graph = "[0:v]setsar=1[v0];[1:v]format=yuv420p,setsar=1[v1];"
    if sound:
        graph += "[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];"
    graph += "[v0]" + ("[a0]" if sound else "") + "[v1]" + ("[2:a]" if sound else "")
    graph += f"concat=n=2:v=1:a={int(sound)}[v]" + ("[a]" if sound else "")
    silent = ("-t", str(seconds), "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo") if sound else ()
    maps = ("-map", "[v]", "-map", "[a]", "-c:a", "aac") if sound else ("-map", "[v]")
    tools.run(
        exe,
        *("-v", "error", "-y", "-i", str(video.resolve()), "-f", "lavfi", "-i", matte, *silent),
        *("-filter_complex", graph, *maps, "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p"),
        str(out.resolve()),
    )
    return out


def _clean_filmcraft(video: Path, plan: FixPlan, out: Path, work: Path) -> None:
    # why: essentialSound repair keys are the app's own clean-up; a fresh headless project gives the first imported clip id 1
    repair: dict = {}
    if plan.denoise:
        repair |= {"repair.noise.on": True, "repair.noise.amount": 50}
    if plan.hum_hz:
        repair |= {"repair.dehum.on": True, "repair.humHz": plan.hum_hz}
    if plan.remove_dc:
        raise tools.ToolFailed("filmcraft has no DC offset repair")
    steps = [
        ("file.import", {"paths": [str(video)]}),
        ("file.newSequenceFromClip", {"items": [1]}),
        ("edit.selectAll", {}),
        ("essentialSound.setType", {"type": "dialogue"}),
        ("essentialSound.set", {"values": repair}),
        ("file.exportMedia", {"path": str(out), "format": "wav" if out.suffix.lower() == ".wav" else "h264"}),
    ]
    script = work / "clean.jsonl"
    script.write_text("\n".join(json.dumps({"id": i, "params": p}) for i, p in steps), encoding="utf-8")
    artcraft.run("filmcraft", "run", str(script))


def clean_audio(video: Path, plan: FixPlan, out: Path, backends: tuple[str, ...] = BACKENDS) -> Path:
    """Repair the audio per the plan. First backend that works wins; ToolMissing only when none is installed."""
    if not video.is_file():
        raise FileNotFoundError(video)
    video, out = video.resolve(), out.resolve()
    jobs = {
        "filmcraft": lambda work: _clean_filmcraft(video, plan, out, work),
        "ffmpeg": lambda work: audio.clean(video, plan, out),
    }
    return _first_working(jobs, out, backends)
