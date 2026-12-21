import json
import subprocess
from pathlib import Path

import pytest
from conftest import FFMPEG

from creator_skills.adapters import alpha, animate, artcraft, tools
from creator_skills.core.animated_captions import check_animated, gap_times, mid_times, safe_box, to_ass
from creator_skills.domain import Captions, Cue

SIZE = (1080, 1920)
CAPS = Captions("x.srt", (Cue(0.2, 1.4, "hello brave world"), Cue(1.8, 2.8, "second cue")))


# why: the generated clips are 2 s long
SHORT = Captions("x.srt", (Cue(0.1, 0.9, "hello brave world"), Cue(1.2, 1.9, "second cue")))


def _boxes(clip, base, caps):
    mid = [alpha.diff_box(clip, base, t) for t in mid_times(caps)]
    gap = [alpha.diff_box(clip, base, t) for _, t in gap_times(caps)]
    return mid, gap


@pytest.mark.parametrize("style", ["karaoke", "pop"])
def test_burn_every_cue_visible_inside_safe_zone(tmp_path, clips, style):
    out = animate.burn(clips["good"], to_ass(SHORT, SIZE, style), tmp_path / "o.mp4")
    mid, gap = _boxes(out, clips["good"], SHORT)
    report = check_animated(SHORT, SIZE, mid, gap)
    assert report.passed, report.findings


def test_burn_drops_a_cue_the_check_sees(tmp_path, clips):
    out = animate.burn(
        clips["good"], to_ass(Captions("x", SHORT.cues[:1]), SIZE, "karaoke"), tmp_path / "o.mp4"
    )
    mid, gap = _boxes(out, clips["good"], SHORT)
    failed = [f.check for f in check_animated(SHORT, SIZE, mid, gap).findings if not f.ok]
    assert failed == ["visible"]


def test_burn_missing_video(tmp_path):
    with pytest.raises(FileNotFoundError):
        animate.burn(tmp_path / "no.mp4", "", tmp_path / "o.mp4")


class Stub:
    """Stands in for effectcraft-cli: records the run script, renders a real alpha clip (a plate) per cue."""

    def __init__(self):
        self.scripts, self.values = [], []

    def __call__(self, app, *args, **kw):
        assert app == "effectcraft"
        if args[0] == "run":
            steps = [json.loads(line) for line in Path(args[2]).read_text().splitlines()]
            self.scripts.append(steps)
            Path(steps[-1]["params"]["path"]).write_bytes(b"tpl")
        else:
            self.values.append(json.loads(Path(args[args.index("--values") + 1]).read_text()))
            out = args[args.index("--out") + 1]
            graph = "[0][1]overlay=300:1200:format=auto,format=yuva444p10le"
            subprocess.run(
                [
                    FFMPEG,
                    "-v",
                    "error",
                    "-y",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=c=black@0:s=1080x1920:r=30:d=1.2,format=yuva444p10le",
                ]
                + ["-f", "lavfi", "-i", "color=c=0x428bff:s=400x80:r=30:d=1.2,format=yuva444p10le"]
                + ["-filter_complex", graph, "-c:v", "prores_ks", "-profile:v", "4444", out],
                check=True,
            )
        return ""


def test_overlay_places_each_cue_in_its_window(tmp_path, monkeypatch):
    stub = Stub()
    monkeypatch.setattr(artcraft, "run", stub)
    monkeypatch.setattr(artcraft, "cli", lambda app: Path("effectcraft-cli"))
    out = animate.overlay(CAPS, tmp_path / "o.mov", SIZE, safe_box(SIZE))
    assert [s["command"] for s in stub.scripts[0]][:3] == [
        "comp.new",
        "layer.newText",
        "layer.applyTextPreset",
    ]
    assert stub.values == [{"Text": "hello brave world"}, {"Text": "second cue"}]
    assert alpha.probe(out).has_alpha
    assert alpha.box(out, 0.1) is None  # before the first cue
    assert alpha.box(out, 0.8) is not None
    assert alpha.box(out, 1.6) is None  # the gap: first cue did not linger
    assert alpha.box(out, 2.3) is not None


def test_overlay_without_effectcraft_says_use_burn(tmp_path, monkeypatch):
    monkeypatch.setattr(artcraft, "cli", lambda app: None)
    with pytest.raises(tools.ToolMissing, match="burn"):
        animate.overlay(CAPS, tmp_path / "o.mov", SIZE, safe_box(SIZE))


def test_overlay_karaoke_refused(tmp_path):
    with pytest.raises(ValueError, match="burn"):
        animate.overlay(CAPS, tmp_path / "o.mov", SIZE, safe_box(SIZE), "karaoke")
