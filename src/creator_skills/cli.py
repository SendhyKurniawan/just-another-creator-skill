"""creator-skills <command>: prints one JSON line. Exit 0 pass, 1 fail, 2 tool missing or bad input."""

import argparse
import json
import re
import sys
import tempfile
from dataclasses import asdict
from pathlib import Path

from creator_skills.adapters import (
    alpha,
    animate,
    artcraft,
    audio,
    captions,
    channel_art,
    chapters,
    cutlist,
    effects,
    emotes,
    frames,
    image,
    moments,
    probe,
    render,
    specs,
    thumbnail,
    tools,
    transcript,
)
from creator_skills.adapters import scenes as scene_cuts
from creator_skills.core import animated_captions as anim
from creator_skills.core import channel_art as art
from creator_skills.core import moments as rules
from creator_skills.core import stream_scenes as scenes
from creator_skills.core.chapters import check_chapters
from creator_skills.core.cleanup import check_fix, check_health, plan_fix
from creator_skills.core.ducking import check_ducking
from creator_skills.core.emote import check_set, check_source
from creator_skills.core.end_screen import DEFAULT_SLOTS, OUTRO_MAX_S, OUTRO_MIN_S, check_end_screen
from creator_skills.core.export_qa import check_export
from creator_skills.core.loudness_qa import check_loudness
from creator_skills.core.lower_third import check_batch, check_lower_third, parse_rows
from creator_skills.core.reel import check_cutlist
from creator_skills.core.scenes import shots
from creator_skills.core.shape import shape_all
from creator_skills.core.silence import check_pauses, keep_segments
from creator_skills.core.subtitles import fix, lint
from creator_skills.core.thumbnail import check_thumbnail, crop_box, output_size
from creator_skills.core.track import check_track, smooth
from creator_skills.core.vertical import crop_plan


def _export_qa(a: argparse.Namespace) -> tuple[dict, int]:
    report = check_export(probe.probe(Path(a.file)), specs.target(a.target))
    return {**asdict(report), "passed": report.passed}, 0 if report.passed else 1


def _loudness_qa(a: argparse.Namespace) -> tuple[dict, int]:
    t = specs.target(a.target)
    path = audio.normalize(Path(a.file), t, Path(a.fix)) if a.fix else Path(a.file)
    report = check_loudness(audio.measure(path), t)
    return {**asdict(report), "passed": report.passed}, 0 if report.passed else 1


def _subtitles_qa(a: argparse.Namespace) -> tuple[dict, int]:
    t = specs.target(a.target)
    caps = captions.read(Path(a.file))
    if a.fix:
        caps = captions.read(captions.write(fix(caps, t), Path(a.fix)))
    report = lint(caps, t)
    return {**asdict(report), "passed": report.passed}, 0 if report.passed else 1


def _burn_in(a: argparse.Namespace) -> tuple[dict, int]:
    return {"file": str(render.burn_in(Path(a.video), Path(a.srt), Path(a.out)))}, 0


def _vertical(a: argparse.Namespace) -> tuple[dict, int]:
    if a.track:
        focus = cutlist.read_focus(Path(a.track))
    else:
        if not 0 <= a.focus <= 1:
            raise ValueError(f"--focus must be 0 to 1, got {a.focus}")
        focus = [(0.0, a.focus)]
    t = specs.target(a.target)
    plan = crop_plan(probe.probe(Path(a.video)), t, focus)
    report = check_export(probe.probe(render.reframe(plan, Path(a.out))), t)
    keys = [{"t": k.t_s, "x": k.x, "y": k.y} for k in plan.keys]
    crop = {"w": plan.w, "h": plan.h, "keys": keys}
    return {**asdict(report), "passed": report.passed, "crop": crop}, 0 if report.passed else 1


def _track_report(keys: list[tuple[float, float]], max_speed: float, path: Path) -> tuple[dict, int]:
    report = check_track(keys, max_speed)
    out = {**asdict(report), "passed": report.passed, "file": str(path), "keys": [list(k) for k in keys]}
    return out, 0 if report.passed else 1


def _track(a: argparse.Namespace) -> tuple[dict, int]:
    if a.every <= 0 or a.max_speed <= 0:
        raise ValueError(f"--every and --max-speed must be above 0, got {a.every} and {a.max_speed}")
    keys = smooth(frames.motion_x(Path(a.video), a.every), a.max_speed)
    return _track_report(keys, a.max_speed, cutlist.write_focus(keys, Path(a.out)))


def _track_qa(a: argparse.Namespace) -> tuple[dict, int]:
    if a.max_speed <= 0:
        raise ValueError(f"--max-speed must be above 0, got {a.max_speed}")
    return _track_report(cutlist.read_focus(Path(a.file)), a.max_speed, Path(a.file))


def _reel(a: argparse.Namespace) -> tuple[dict, int]:
    t = specs.target(a.target)
    cuts = cutlist.read(Path(a.cuts), a.video)
    words = transcript.read(Path(a.transcript)) if a.transcript else None
    report = check_cutlist(cuts, probe.probe(Path(a.video)), t, words)
    if report.passed:
        report = check_export(probe.probe(render.cut(cuts, Path(a.out))), t)
    return {**asdict(report), "passed": report.passed}, 0 if report.passed else 1


def _transcribe(a: argparse.Namespace) -> tuple[dict, int]:
    video = Path(a.video)
    words = transcript.generate(video, a.model, a.language)
    transcript.write(Path(a.out), video.name, words)
    return {"file": str(Path(a.out).resolve()), "words": len(words)}, 0


def _moments(a: argparse.Namespace) -> tuple[dict, int]:
    video = Path(a.video)
    keywords = tuple(k for k in a.keywords.split(",") if k.strip())
    found = rules.rank(
        transcript.read(Path(a.transcript)), audio.levels(video), keywords, a.window, top=a.top
    )
    moments.write(Path(a.out), video.name, found)
    return {"file": str(Path(a.out).resolve()), "moments": [asdict(m) for m in found]}, 0


def _shape(a: argparse.Namespace) -> tuple[dict, int]:
    picked = moments.read(Path(a.moments))
    if a.pick:
        wanted = [int(n) for n in a.pick.split(",")]
        if not all(1 <= n <= len(picked) for n in wanted):
            raise ValueError(f"--pick wants numbers 1 to {len(picked)}, got {a.pick}")
        picked = [picked[n - 1] for n in wanted]
    words = transcript.read(Path(a.transcript))
    info = probe.probe(Path(a.video))
    cuts = shape_all(picked, words, info, max_s=a.max)
    cutlist.write(cuts, Path(a.out))
    report = check_cutlist(cuts, info, specs.target(a.target), words)
    return {
        **asdict(report),
        "passed": report.passed,
        "cuts": str(Path(a.out).resolve()),
    }, 0 if report.passed else 1


def _chapters_qa(a: argparse.Namespace) -> tuple[dict, int]:
    items = chapters.read(Path(a.file))
    if a.fix:
        items = chapters.read(chapters.write(items, Path(a.fix)))
    report = check_chapters(items, probe.probe(Path(a.video)))
    return {**asdict(report), "passed": report.passed}, 0 if report.passed else 1


def _silence_cut(a: argparse.Namespace) -> tuple[dict, int]:
    if 2 * a.keep >= a.min_pause:
        raise ValueError(f"--keep {a.keep} is too big: 2 * keep must be below --min-pause {a.min_pause}")
    video = Path(a.video)
    found = audio.silences(video, a.noise, a.min_pause)
    cuts = keep_segments(found, probe.probe(video), a.keep)
    done = render.cut(cuts, Path(a.out))
    # why: pads of keep seconds are left on both sides of a removed pause, so allow a little over min_pause
    report = check_pauses(audio.silences(done, a.noise, a.min_pause), probe.probe(done), a.min_pause + 0.1)
    return {**asdict(report), "passed": report.passed}, 0 if report.passed else 1


def _silence_qa(a: argparse.Namespace) -> tuple[dict, int]:
    path = Path(a.file)
    report = check_pauses(audio.silences(path, a.noise), probe.probe(path), a.max_pause)
    return {**asdict(report), "passed": report.passed}, 0 if report.passed else 1


def _scenes(a: argparse.Namespace) -> tuple[dict, int]:
    if not 0 <= a.threshold <= 1:
        raise ValueError(f"--threshold must be 0 to 1, got {a.threshold}")
    if a.min_shot < 0:
        raise ValueError(f"--min-shot must be 0 or more, got {a.min_shot}")
    video = Path(a.video)
    cuts = shots(scene_cuts.cut_times(video, a.threshold), probe.probe(video), a.min_shot)
    cutlist.write(cuts, Path(a.out))
    spans = [[s.start_s, s.end_s] for s in cuts.segments]
    return {
        "count": len(spans),
        "shots": spans,
        "threshold": a.threshold,
        "min_shot_s": a.min_shot,
        "out": a.out,
    }, 0


def _end_screen_check(path: Path, outro_start: float) -> tuple[dict, int]:
    info = probe.probe(path)
    stats = frames.slot_stats(path, DEFAULT_SLOTS, outro_start) if 0 <= outro_start < info.duration_s else []
    report = check_end_screen(info, outro_start, stats)
    return {**asdict(report), "passed": report.passed}, 0 if report.passed else 1


def _end_screen_qa(a: argparse.Namespace) -> tuple[dict, int]:
    return _end_screen_check(Path(a.file), a.outro_start)


def _end_screen_build(a: argparse.Namespace) -> tuple[dict, int]:
    if not OUTRO_MIN_S <= a.seconds <= OUTRO_MAX_S:
        raise ValueError(f"--seconds must be {OUTRO_MIN_S:g} to {OUTRO_MAX_S:g}, got {a.seconds}")
    start = probe.probe(Path(a.video)).duration_s
    return _end_screen_check(render.outro(Path(a.video), Path(a.out), a.seconds), start)


def _report(report) -> tuple[dict, int]:
    return {**asdict(report), "passed": report.passed}, 0 if report.passed else 1


def _lower_third_check(clip: Path, plate_clip: Path):
    info = probe.probe(clip)
    half = info.duration_s / 2
    return check_lower_third(
        info, alpha.probe(clip), alpha.box(clip, 0), alpha.box(clip, half), alpha.box(plate_clip, half)
    )


def _lower_third_qa(a: argparse.Namespace) -> tuple[dict, int]:
    return _report(_lower_third_check(Path(a.file), Path(a.empty)))


def _lower_third(a: argparse.Namespace) -> tuple[dict, int]:
    out = Path(a.out)
    empty = out.with_name(f"{out.stem}.empty{out.suffix}")
    try:
        effects.lower_third("", "", empty, a.format)
        clip = effects.lower_third(a.name, a.title, out, a.format)
        return _report(_lower_third_check(clip, empty))
    finally:
        empty.unlink(missing_ok=True)


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40] or "clip"


def _lower_thirds(a: argparse.Namespace) -> tuple[dict, int]:
    rows = parse_rows(Path(a.csv).read_text(encoding="utf-8-sig"))
    if not rows:
        raise ValueError("CSV has no rows")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ext = ".mov" if a.format == "prores" else ".webm"
    with tempfile.TemporaryDirectory() as work:
        # why: one template build serves every row; without EffectCraft each row takes the ffmpeg route
        try:
            tpl = effects.build_template("lower-third", [effects.PREVIEW_BG], Path(work) / "lt.ectemplate")
        except (tools.ToolMissing, tools.ToolFailed):
            tpl = None

        def render_one(name: str, title: str, path: Path) -> Path:
            if tpl is None:
                return effects.lower_third(name, title, path, a.format, backends=("ffmpeg",))
            return effects.render_template(tpl, {"Name": name, "Title": title}, path, a.format)

        empty = render_one("", "", Path(work) / f"empty{ext}")
        clips = [render_one(n, t, out / f"{i:02d}-{_slug(n)}{ext}") for i, (n, t) in enumerate(rows, 1)]
        reports = [_lower_third_check(c, empty) for c in clips]
    batch = check_batch(rows, [probe.probe(c) for c in clips])
    passed = batch.passed and all(r.passed for r in reports)
    return {
        "batch": asdict(batch),
        "clips": [asdict(r) for r in reports],
        "passed": passed,
    }, 0 if passed else 1


def _animated_check(clip: Path, caps, base: Path | None):
    info = probe.probe(clip)
    size = (info.width or 0, info.height or 0)

    def at(t: float):
        return alpha.diff_box(clip, base, t) if base else alpha.box(clip, t)

    return anim.check_animated(
        caps, size, [at(t) for t in anim.mid_times(caps)], [at(t) for _, t in anim.gap_times(caps)]
    )


def _captions_animate_qa(a: argparse.Namespace) -> tuple[dict, int]:
    return _report(
        _animated_check(Path(a.file), captions.read(Path(a.srt)), Path(a.base) if a.base else None)
    )


def _captions_animate(a: argparse.Namespace) -> tuple[dict, int]:
    t = specs.target(a.target)
    caps = captions.read(Path(a.srt))
    linted = lint(caps, t)
    if not linted.passed:
        return _report(linted)
    out = Path(a.out)
    if a.video:
        video = Path(a.video)
        info = probe.probe(video)
        size = (info.width or t.width, info.height or t.height)
        clip = animate.burn(video, anim.to_ass(caps, size, a.style), out)
        return _report(_animated_check(clip, caps, video))
    size = (t.width, t.height)
    clip = animate.overlay(caps, out, size, anim.safe_box(size), a.style)
    return _report(_animated_check(clip, caps, None))


def _stinger_check(path: Path, point: float | None):
    info, cov = probe.probe(path), alpha.coverage(path)
    at = scenes.cover_frame(cov)
    # why: with no --point the file is judged against itself, and the printed point is what to type into OBS
    declared = point if point is not None else (at or 0) / (info.fps or 30.0)
    return scenes.check_stinger(info, alpha.probe(path), cov, declared)


def _stinger_qa(a: argparse.Namespace) -> tuple[dict, int]:
    return _report(_stinger_check(Path(a.file), a.point))


def _stinger(a: argparse.Namespace) -> tuple[dict, int]:
    clip = effects.stinger(a.preset, a.color, a.seconds, Path(a.out), a.format)
    return _report(_stinger_check(clip, a.point))


def _canvas(text: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d+)x(\d+)", text)
    if not m:
        raise ValueError(f"canvas must look like 1920x1080, got {text}")
    return int(m[1]), int(m[2])


def _scene_check(path: Path, canvas: tuple[int, int]):
    return scenes.check_loop(probe.probe(path), *frames.seam(path), canvas)


def _scene_qa(a: argparse.Namespace) -> tuple[dict, int]:
    return _report(_scene_check(Path(a.file), _canvas(a.canvas)))


def _scene(a: argparse.Namespace) -> tuple[dict, int]:
    canvas = _canvas(a.canvas)
    clip = effects.scene(a.kind, a.text, a.seconds, canvas, Path(a.out))
    return _report(_scene_check(clip, canvas))


def _alert_check(clip: Path, plate_clip: Path):
    info = probe.probe(clip)
    half = info.duration_s / 2
    return scenes.check_alert(
        info, alpha.probe(clip), alpha.box(clip, 0), alpha.box(clip, half), alpha.box(plate_clip, half)
    )


def _alert_qa(a: argparse.Namespace) -> tuple[dict, int]:
    return _report(_alert_check(Path(a.file), Path(a.empty)))


def _alert(a: argparse.Namespace) -> tuple[dict, int]:
    out = Path(a.out)
    # why: the fit is judged on a 25-character name, so a short name never hides an overflow
    worst = a.name + "n" * max(scenes.ALERT_NAME_CHARS - len(a.name), 0)
    with tempfile.TemporaryDirectory() as work:
        empty = effects.alert("", Path(work) / f"empty{out.suffix}", a.format)
        probe_clip = effects.alert(worst, Path(work) / f"worst{out.suffix}", a.format)
        effects.alert(a.name, out, a.format)
        return _report(_alert_check(probe_clip, empty))


def _probe(a: argparse.Namespace) -> tuple[dict, int]:
    return asdict(probe.probe(Path(a.file))), 0


def _targets(a: argparse.Namespace) -> tuple[dict, int]:
    return {"targets": {n: asdict(specs.target(n)) for n in specs.names()}}, 0


def _doctor(a: argparse.Namespace) -> tuple[dict, int]:
    found = {f"{app}-cli": artcraft.cli(app) for app in artcraft.APPS}
    found |= {name: tools.find(name) for name in ("ffmpeg", "ffprobe")}
    paths = {k: str(v) if v else None for k, v in found.items()}
    can_probe = bool(found["filmcraft-cli"] or found["ffprobe"])
    return {
        "tools": paths,
        "can_probe": can_probe,
        "can_loudness": bool(found["ffmpeg"]),
        "can_burn_in": bool(found["filmcraft-cli"] or found["ffmpeg"]),
        "can_reframe": bool(found["filmcraft-cli"] or found["ffmpeg"]),
        "can_cut": bool(found["filmcraft-cli"] or found["ffmpeg"]),
        "can_silence_cut": bool(found["ffmpeg"]),
        "can_thumbnail": bool(found["ffmpeg"] or found["photocraft-cli"]) and bool(found["ffprobe"]),
        "can_end_screen": bool(found["ffmpeg"]),
        "can_cleanup_qa": bool(found["ffmpeg"]),
        "can_duck": bool(found["ffmpeg"] and found["ffprobe"]),
        "can_animated_captions": bool(found["ffmpeg"] and found["ffprobe"]),
        "can_animated_overlay": bool(found["effectcraft-cli"] and found["ffmpeg"] and found["ffprobe"]),
        "can_stream_scenes": bool(found["effectcraft-cli"] or found["ffmpeg"]) and bool(found["ffprobe"]),
        "can_scenes": bool(found["filmcraft-cli"] or found["ffmpeg"]) and bool(found["ffprobe"]),
        "can_lower_third": bool(found["effectcraft-cli"] or found["ffmpeg"]) and bool(found["ffprobe"]),
    }, 0 if can_probe else 2


def _kind(name: str):
    kinds = emotes.load_kinds()
    if name not in kinds:
        raise KeyError(f"unknown kind {name!r}; known: {', '.join(sorted(kinds))}")
    return kinds[name]


def _emote_report(paths: dict, kind) -> tuple[dict, int]:
    report = check_set({s: image.probe(p) for s, p in paths.items()}, kind)
    return {**asdict(report), "passed": report.passed}, 0 if report.passed else 1


def _emote_pack(a: argparse.Namespace) -> tuple[dict, int]:
    kind = _kind(a.kind)
    source = Path(a.source)
    report = check_source(image.probe(source), kind)
    if not report.passed:
        return {**asdict(report), "passed": False}, 1
    built = emotes.build(source, kind, Path(a.out))
    return _emote_report(dict(zip(kind.sizes, built, strict=True)), kind)


def _emote_qa(a: argparse.Namespace) -> tuple[dict, int]:
    kind = _kind(a.kind)
    return _emote_report(emotes.find_set(Path(a.folder), kind), kind)


def _thumbnail_qa(a: argparse.Namespace) -> tuple[dict, int]:
    report = check_thumbnail(image.probe(Path(a.file)), a.kind)
    return {**asdict(report), "passed": report.passed}, 0 if report.passed else 1


def _thumbnail(a: argparse.Namespace) -> tuple[dict, int]:
    src, out = Path(a.src), Path(a.out)
    info = image.probe(src)
    box = crop_box(info.width, info.height, a.kind, a.focus)
    # why: never scale up past the crop unless --width asks for it
    size = output_size(a.kind, a.width or min(output_size(a.kind)[0], box[2]))
    thumbnail.build(src, out, box, size)
    report = check_thumbnail(image.probe(out), a.kind)
    return {**asdict(report), "passed": report.passed}, 0 if report.passed else 1


def _art_kind(name: str):
    kinds = channel_art.load_kinds()
    if name not in kinds:
        raise KeyError(f"unknown kind {name!r}; known: {', '.join(sorted(kinds))}")
    return kinds[name]


def _art_report(path: Path, kind) -> tuple[dict, int]:
    info = image.probe(path)
    report = art.check_art(info, kind)
    box = art.safe_box(info.width, info.height, kind)
    return {**asdict(report), "passed": report.passed, "safe_box": box}, 0 if report.passed else 1


def _channel_art_qa(a: argparse.Namespace) -> tuple[dict, int]:
    return _art_report(Path(a.file), _art_kind(a.kind))


def _channel_art(a: argparse.Namespace) -> tuple[dict, int]:
    kind, src, out = _art_kind(a.kind), Path(a.src), Path(a.out)
    info = image.probe(src)
    box = art.crop_box(info.width, info.height, kind, a.focus)
    thumbnail.build(src, out, box, art.output_size(box, kind))
    return _art_report(out, kind)


def _cleanup_qa(a: argparse.Namespace) -> tuple[dict, int]:
    before = audio.health(Path(a.file))
    report = check_health(before, a.max_floor, a.max_hum)
    plan = plan_fix(before, a.max_floor, a.max_hum)
    if not a.fix or not (plan.denoise or plan.hum_hz or plan.remove_dc):
        return {
            **asdict(report),
            "passed": report.passed,
            "before": asdict(before),
        }, 0 if report.passed else 1
    out = render.clean_audio(Path(a.file), plan, Path(a.fix))
    after = audio.health(out)
    fixed = check_fix(before, after, plan, max_hum_db=a.max_hum)
    body = {**asdict(fixed), "passed": fixed.passed, "before": asdict(before), "after": asdict(after)}
    return body, 0 if fixed.passed else 1


def _report(report, **extra) -> tuple[dict, int]:
    return {**asdict(report), "passed": report.passed, **extra}, 0 if report.passed else 1


def _ducking_qa(a: argparse.Namespace) -> tuple[dict, int]:
    voice, music = audio.levels(Path(a.voice)), audio.levels(Path(a.music))
    return _report(check_ducking(voice, music, a.min_gap_db, a.min_recover_db, a.gate))


def _duck(a: argparse.Namespace) -> tuple[dict, int]:
    out = audio.duck(Path(a.voice), Path(a.music), Path(a.out), a.ratio)
    return _report(check_ducking(audio.levels(Path(a.voice)), audio.levels(out)), file=str(out))


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="creator-skills", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    qa = sub.add_parser("export-qa", help="check an exported video against a platform target")
    qa.add_argument("file")
    qa.add_argument("--target", required=True, help="see: creator-skills targets")
    qa.set_defaults(run=_export_qa)
    lq = sub.add_parser("loudness-qa", help="check loudness (LUFS, true peak, LRA) against a platform target")
    lq.add_argument("file")
    lq.add_argument("--target", required=True, help="see: creator-skills targets")
    lq.add_argument("--fix", metavar="OUT", help="write a normalized copy to OUT, then check that copy")
    lq.set_defaults(run=_loudness_qa)
    sq = sub.add_parser("subtitles-qa", help="check an SRT file (line length, lines, reading speed, timing)")
    sq.add_argument("file")
    sq.add_argument("--target", required=True, help="see: creator-skills targets")
    sq.add_argument("--fix", metavar="OUT", help="write a rewrapped, split copy to OUT, then check that copy")
    sq.set_defaults(run=_subtitles_qa)
    bi = sub.add_parser("burn-in", help="draw an SRT into the video (FilmCraft first, ffmpeg fallback)")
    bi.add_argument("video")
    bi.add_argument("srt")
    bi.add_argument("--out", required=True)
    bi.set_defaults(run=_burn_in)
    ve = sub.add_parser("vertical", help="crop a video to the target's shape and size, then check it")
    ve.add_argument("video")
    ve.add_argument("--target", required=True, help="see: creator-skills targets")
    ve.add_argument("--out", required=True)
    where = ve.add_mutually_exclusive_group()
    where.add_argument(
        "--focus", type=float, default=0.5, help="where the crop sits: 0 left edge, 1 right edge"
    )
    where.add_argument("--track", help="text file, one 'TIME FOCUS' line a key; the crop moves between keys")
    ve.set_defaults(run=_vertical)
    tr = sub.add_parser("track", help="follow the moving subject of a still-camera clip, write a track file")
    tr.add_argument("video")
    tr.add_argument("--out", required=True, help="track file for: vertical --track")
    tr.add_argument("--every", type=float, default=0.5, help="seconds between samples")
    tr.add_argument(
        "--max-speed", type=float, default=0.5, help="fastest the focus may move, in frame widths a second"
    )
    tr.set_defaults(run=_track)
    tq = sub.add_parser("track-qa", help="check that a track file never moves faster than a limit")
    tq.add_argument("file")
    tq.add_argument("--max-speed", type=float, default=0.5, help="frame widths a second")
    tq.set_defaults(run=_track_qa)
    re_ = sub.add_parser("reel", help="join time ranges of a video into one clip, then check it")
    re_.add_argument("video")
    re_.add_argument(
        "--cuts", required=True, help="text file, one 'START END' range a line (80 95.5 or 1:20 1:35)"
    )
    re_.add_argument("--target", required=True, help="see: creator-skills targets")
    re_.add_argument("--out", required=True)
    re_.add_argument("--transcript", help="transcript file: also check that cuts start and end on sentences")
    re_.set_defaults(run=_reel)
    tr = sub.add_parser("transcribe", help="speech to words with times, with FilmCraft (local whisper)")
    tr.add_argument("video")
    tr.add_argument("--out", required=True, help="transcript .json")
    tr.add_argument("--model", default="whisper-base")
    tr.add_argument("--language", default="auto", help="en or auto")
    tr.set_defaults(run=_transcribe)
    mo = sub.add_parser("moments", help="rank windows of a video by loudness, keywords and speech rate")
    mo.add_argument("video")
    mo.add_argument("--transcript", required=True)
    mo.add_argument("--keywords", default="", help="comma list, e.g. wow,no way")
    mo.add_argument("--window", type=float, default=8.0)
    mo.add_argument("--top", type=int, default=10)
    mo.add_argument("--out", required=True, help="moments .json, best first")
    mo.set_defaults(run=_moments)
    sh = sub.add_parser("shape", help="grow picked moments to whole sentences; write a cut list for reel")
    sh.add_argument("video")
    sh.add_argument("--transcript", required=True)
    sh.add_argument("--moments", required=True)
    sh.add_argument("--pick", help="moment numbers from the moments file, e.g. 1,3 (default: all)")
    sh.add_argument("--max", type=float, default=60.0, help="longest range in seconds")
    sh.add_argument("--target", default="youtube-shorts", help="see: creator-skills targets")
    sh.add_argument("--out", required=True, help="cut list .txt for reel --cuts")
    sh.set_defaults(run=_shape)
    cq = sub.add_parser("chapters-qa", help="check a YouTube chapter list against the video")
    cq.add_argument("file", help="text file, one 'TIME TITLE' a line (0:00 Intro)")
    cq.add_argument("--video", required=True)
    cq.add_argument(
        "--fix", metavar="OUT", help="write the list in clean m:ss form to OUT, then check that copy"
    )
    cq.set_defaults(run=_chapters_qa)
    sc = sub.add_parser("silence-cut", help="cut the pauses out of a video, then check the result")
    sc.add_argument("video")
    sc.add_argument("--out", required=True)
    sc.add_argument("--min-pause", type=float, default=0.5, help="shortest silence to cut, in seconds")
    sc.add_argument("--keep", type=float, default=0.15, help="silence kept on each side of a cut, in seconds")
    sc.add_argument("--noise", type=float, default=-35.0, help="loudness in dB below which sound is silence")
    sc.set_defaults(run=_silence_cut)
    sa = sub.add_parser("silence-qa", help="check that no pause in a video is longer than a limit")
    sa.add_argument("file")
    sa.add_argument("--max-pause", type=float, required=True, help="longest allowed pause, in seconds")
    sa.add_argument("--noise", type=float, default=-35.0, help="loudness in dB below which sound is silence")
    sa.set_defaults(run=_silence_qa)
    sh = sub.add_parser("scenes", help="find shot boundaries and write them as a cut list for reel --cuts")
    sh.add_argument("video")
    sh.add_argument("--out", required=True)
    sh.add_argument("--threshold", type=float, default=0.3, help="0 to 1; lower finds softer cuts")
    sh.add_argument("--min-shot", type=float, default=1.0, help="shortest shot to keep, in seconds")
    sh.set_defaults(run=_scenes)
    ep = sub.add_parser(
        "emote-pack", help="turn one square image into a spec-correct emote or badge set, then check it"
    )
    ep.add_argument("source")
    ep.add_argument("--kind", required=True, help="twitch-emote or twitch-badge")
    ep.add_argument("--out", required=True, help="folder for the PNG files")
    ep.set_defaults(run=_emote_pack)
    eq = sub.add_parser("emote-qa", help="check a folder of <name>-<size>.png emote or badge files")
    eq.add_argument("folder")
    eq.add_argument("--kind", required=True, help="twitch-emote or twitch-badge")
    eq.set_defaults(run=_emote_qa)
    tq = sub.add_parser(
        "thumbnail-qa", help="check a YouTube thumbnail: format, ratio, minimum size, file size"
    )
    tq.add_argument("file")
    tq.add_argument("--kind", default="video", help="video (16:9), shorts (9:16) or podcast (1:1)")
    tq.set_defaults(run=_thumbnail_qa)
    th = sub.add_parser(
        "thumbnail", help="crop and scale an image into a spec-correct thumbnail, then check it"
    )
    th.add_argument("src")
    th.add_argument("--out", required=True, help="ends in .jpg or .png")
    th.add_argument("--kind", default="video", help="video (16:9), shorts (9:16) or podcast (1:1)")
    th.add_argument("--width", type=int, help="output width in px (default 1920 for video, 1080 otherwise)")
    th.add_argument("--focus", type=float, default=0.5, help="0..1: where the crop sits on the free axis")
    th.set_defaults(run=_thumbnail)
    cq = sub.add_parser(
        "channel-art-qa", help="check channel art: format, ratio, size, file size; prints the safe box"
    )
    cq.add_argument("file")
    cq.add_argument(
        "--kind", required=True, help="youtube-banner, twitch-banner, twitch-offline or twitch-panel"
    )
    cq.set_defaults(run=_channel_art_qa)
    ca = sub.add_parser("channel-art", help="crop and scale an image into channel art, then check it")
    ca.add_argument("src")
    ca.add_argument(
        "--kind", required=True, help="youtube-banner, twitch-banner, twitch-offline or twitch-panel"
    )
    ca.add_argument("--out", required=True, help="ends in .jpg or .png")
    ca.add_argument("--focus", type=float, default=0.5, help="0..1: where the crop sits on the free axis")
    ca.set_defaults(run=_channel_art)
    eq = sub.add_parser("end-screen-qa", help="check a video is ready for YouTube end screens")
    eq.add_argument("file")
    eq.add_argument("--outro-start", type=float, required=True, help="second where the outro begins")
    eq.set_defaults(run=_end_screen_qa)
    eb = sub.add_parser("end-screen-build", help="append an outro with empty end screen slots, then check it")
    eb.add_argument("video")
    eb.add_argument("--out", required=True)
    eb.add_argument("--seconds", type=float, default=10.0, help="outro length, 5 to 20")
    eb.set_defaults(run=_end_screen_build)
    cu = sub.add_parser(
        "cleanup-qa", help="check audio for noise, hum, clipping and DC offset; optionally fix it"
    )
    cu.add_argument("file")
    cu.add_argument("--max-floor", type=float, default=-50.0, help="loudest allowed noise floor, in dB")
    cu.add_argument(
        "--max-hum", type=float, default=10.0, help="most a mains tone may stand above its neighbours, in dB"
    )
    cu.add_argument(
        "--fix",
        metavar="OUT",
        help="write a cleaned copy to OUT (FilmCraft first, ffmpeg fallback), then check it",
    )
    cu.set_defaults(run=_cleanup_qa)
    dq = sub.add_parser(
        "ducking-qa", help="check the music stem sits under the voice stem and returns in gaps"
    )
    dq.add_argument("voice")
    dq.add_argument("music")
    dq.add_argument(
        "--min-gap-db", type=float, default=10.0, help="music this far under the voice while it speaks"
    )
    dq.add_argument(
        "--min-recover-db", type=float, default=6.0, help="music this much louder in gaps than under speech"
    )
    dq.add_argument(
        "--gate", type=float, default=-45.0, help="voice level in dB above which someone is speaking"
    )
    dq.set_defaults(run=_ducking_qa)
    dk = sub.add_parser(
        "duck", help="duck the music stem under the voice stem (ffmpeg), then check the result"
    )
    dk.add_argument("voice")
    dk.add_argument("music")
    dk.add_argument("--out", required=True, help="the ducked music stem")
    dk.add_argument("--ratio", type=float, default=8.0, help="compression ratio: higher ducks deeper")
    dk.set_defaults(run=_duck)
    lq = sub.add_parser("lower-third-qa", help="check an alpha lower third: alpha, length, safe area, fit")
    lq.add_argument("file")
    lq.add_argument(
        "--empty", required=True, help="the same template rendered with empty text (gives the plate)"
    )
    lq.set_defaults(run=_lower_third_qa)
    lt = sub.add_parser("lower-third", help="render a name and title lower third with alpha, then check it")
    lt.add_argument("--name", required=True)
    lt.add_argument("--title", default="")
    lt.add_argument("--out", required=True, help=".mov for prores, .webm for webm")
    lt.add_argument("--format", choices=effects.FORMATS, default="prores")
    lt.set_defaults(run=_lower_third)
    ls = sub.add_parser("lower-thirds", help="one lower third per CSV row (header name,title), each checked")
    ls.add_argument("csv")
    ls.add_argument("--out", required=True, help="folder for the clips")
    ls.add_argument("--format", choices=effects.FORMATS, default="prores")
    ls.set_defaults(run=_lower_thirds)
    ca = sub.add_parser(
        "captions-animate",
        help="animated captions from an SRT: burned into --video (ffmpeg), or an alpha clip (EffectCraft), then checked",
    )
    ca.add_argument("srt")
    ca.add_argument("--target", required=True)
    ca.add_argument("--out", required=True, help=".mp4 with --video, .mov alpha clip without")
    ca.add_argument("--video", help="burn into this video; without it, make an alpha clip")
    ca.add_argument("--style", choices=anim.STYLES, default="pop", help="karaoke needs --video")
    ca.set_defaults(run=_captions_animate)
    cq = sub.add_parser(
        "captions-animate-qa", help="check animated captions: visible, inside the safe zone, not lingering"
    )
    cq.add_argument("file")
    cq.add_argument("srt")
    cq.add_argument("--base", help="the video without captions (for a burned file); omit for an alpha clip")
    cq.set_defaults(run=_captions_animate_qa)
    sq = sub.add_parser("stinger-qa", help="check an OBS stinger: alpha, length, size, cover frame vs point")
    sq.add_argument("file")
    sq.add_argument(
        "--point", type=float, help="declared transition point in seconds (default: the measured one)"
    )
    sq.set_defaults(run=_stinger_qa)
    st = sub.add_parser("stinger", help="build a full-screen wipe stinger with alpha, then check it")
    st.add_argument(
        "preset",
        help="EffectCraft transition preset, e.g. wipeInFromLeft (ffmpeg fallback always wipes left to right)",
    )
    st.add_argument("--out", required=True, help=".webm for webm, .mov for prores")
    st.add_argument("--color", default="#7a2cff")
    st.add_argument("--seconds", type=float, default=1.5)
    st.add_argument(
        "--point", type=float, help="declared transition point in seconds (default: the measured one)"
    )
    st.add_argument("--format", choices=effects.FORMATS, default="webm")
    st.set_defaults(run=_stinger)
    nq = sub.add_parser("scene-qa", help="check a looping scene: canvas, length, seam")
    nq.add_argument("file")
    nq.add_argument("--canvas", default="1920x1080")
    nq.set_defaults(run=_scene_qa)
    sn = sub.add_parser("scene", help="build a looping starting/brb/ending screen, then check it")
    sn.add_argument("kind", choices=tuple(effects.KINDS))
    sn.add_argument("--text", required=True)
    sn.add_argument("--out", required=True)
    sn.add_argument("--seconds", type=float, default=12.0)
    sn.add_argument("--canvas", default="1920x1080")
    sn.set_defaults(run=_scene)
    aq = sub.add_parser("alert-qa", help="check an alert clip: alpha, length, name fits the plate")
    aq.add_argument("file")
    aq.add_argument(
        "--empty", required=True, help="the same alert rendered with an empty name (gives the plate)"
    )
    aq.set_defaults(run=_alert_qa)
    al = sub.add_parser("alert", help="build an alert with a name, checked with a 25-character name")
    al.add_argument("name")
    al.add_argument("--out", required=True)
    al.add_argument("--format", choices=effects.FORMATS, default="webm")
    al.set_defaults(run=_alert)
    pr = sub.add_parser("probe", help="media facts as JSON (FilmCraft first, ffprobe fallback)")
    pr.add_argument("file")
    pr.set_defaults(run=_probe)
    sub.add_parser("targets", help="list platform targets").set_defaults(run=_targets)
    sub.add_parser("doctor", help="which backends are installed").set_defaults(run=_doctor)
    return p


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        out, code = args.run(args)
    except (tools.ToolMissing, tools.ToolFailed, FileNotFoundError, KeyError, ValueError) as e:
        out, code = {"error": type(e).__name__, "message": str(e).strip("'\"")}, 2
    print(json.dumps(out))
    return code


if __name__ == "__main__":
    sys.exit(main())
