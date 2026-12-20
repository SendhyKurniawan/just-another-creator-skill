"""creator-skills <command>: prints one JSON line. Exit 0 pass, 1 fail, 2 tool missing or bad input."""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from creator_skills.adapters import artcraft, audio, captions, probe, render, specs, tools
from creator_skills.core.export_qa import check_export
from creator_skills.core.loudness_qa import check_loudness
from creator_skills.core.subtitles import fix, lint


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
    }, 0 if can_probe else 2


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
