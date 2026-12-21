import json
from pathlib import Path

import pytest

from creator_skills.adapters import alpha, artcraft, effects, frames, probe, tools
from creator_skills.core import stream_scenes as ss


class Stub:
    """Stands in for effectcraft-cli: records the steps of the `run` script, writes the output file."""

    def __init__(self):
        self.steps: list[list[dict]] = []

    def __call__(self, app, *args, **kw):
        assert app == "effectcraft" and args[0] == "run"
        steps = [json.loads(x) for x in Path(args[2]).read_text().splitlines()]
        self.steps.append(steps)
        out = next(s["params"]["output"] for s in steps if s["command"] == "renderQueue.add")
        Path(out).write_bytes(b"clip")
        return ""


@pytest.fixture
def stub(monkeypatch):
    s = Stub()
    monkeypatch.setattr(artcraft, "run", s)
    return s


def cmds(stub):
    return [s["command"] for s in stub.steps[0]]


def test_stinger_steps(stub, tmp_path):
    effects.stinger("wipeInFromLeft", "#7a2cff", 1.5, tmp_path / "s.webm", backends=("effectcraft",))
    assert cmds(stub) == [
        "comp.new",
        "layer.newSolid",
        "anim.applyBuiltinPreset",
        "renderQueue.add",
        "renderQueue.render",
    ]
    add = stub.steps[0][3]["params"]
    assert add["format"] == "webm" and add["webmCodec"] == "vp9" and add["channels"] == "rgba"
    assert stub.steps[0][0]["params"]["duration"] == 1.5


def test_scene_steps_use_the_looping_preset_and_no_alpha(stub, tmp_path):
    effects.scene("brb", "BE RIGHT BACK", 12, (1280, 720), tmp_path / "s.mp4", backends=("effectcraft",))
    steps = stub.steps[0]
    assert (
        next(s for s in steps if s["command"] == "anim.applyBuiltinPreset")["params"]["preset"]
        == "pulseRings"
    )
    add = next(s for s in steps if s["command"] == "renderQueue.add")["params"]
    assert add["format"] == "h264" and "channels" not in add


def test_alert_empty_name_has_no_text_layer(stub, tmp_path):
    effects.alert("", tmp_path / "e.webm", backends=("effectcraft",))
    assert "layer.newText" not in cmds(stub)
    effects.alert("Ada", tmp_path / "a.webm", backends=("effectcraft",))
    assert "layer.newText" in [s["command"] for s in stub.steps[1]]


def test_bad_arguments(tmp_path):
    with pytest.raises(ValueError):
        effects.stinger("x", "purple", 1, tmp_path / "s.webm")
    with pytest.raises(ValueError):
        effects.scene("party", "x", 10, (1280, 720), tmp_path / "s.mp4")
    with pytest.raises(ValueError):
        effects.alert("x", tmp_path / "a.mp4", fmt="mp4")


def test_effectcraft_failure_falls_back_to_ffmpeg(monkeypatch, tmp_path):
    def boom(*a, **k):
        raise tools.ToolFailed("engine failed")

    monkeypatch.setattr(artcraft, "run", boom)
    out = effects.stinger("wipeInFromLeft", "#7a2cff", 1.0, tmp_path / "s.webm")
    assert out.is_file()


@pytest.fixture(scope="module")
def ffmpeg_made(tmp_path_factory):
    d = tmp_path_factory.mktemp("made")
    return {
        "stinger": effects.stinger("x", "#7a2cff", 1.5, d / "s.mov", fmt="prores", backends=("ffmpeg",)),
        "scene": effects.scene(
            "starting", "STARTING SOON", 10, (320, 180), d / "sc.mp4", backends=("ffmpeg",)
        ),
        "alert": effects.alert("Ada_Lovelace_1234567890ab", d / "a.mov", fmt="prores", backends=("ffmpeg",)),
        "plate": effects.alert("", d / "p.mov", fmt="prores", backends=("ffmpeg",)),
        "wide": effects.alert("W" * 25 + "W" * 20, d / "w.mov", fmt="prores", backends=("ffmpeg",)),
    }


def test_ffmpeg_stinger_passes_its_own_check(ffmpeg_made):
    p = ffmpeg_made["stinger"]
    cov = alpha.coverage(p)
    at = ss.cover_frame(cov)
    assert at is not None and abs(at - 30) <= 1
    assert ss.check_stinger(probe.probe(p), alpha.probe(p), cov, at / 30).passed


def test_ffmpeg_scene_loops(ffmpeg_made):
    p = ffmpeg_made["scene"]
    assert ss.check_loop(probe.probe(p), *frames.seam(p), (320, 180)).passed


def alert_report(made, key):
    p = made[key]
    half = probe.probe(p).duration_s / 2
    return ss.check_alert(
        probe.probe(p), alpha.probe(p), alpha.box(p, 0), alpha.box(p, half), alpha.box(made["plate"], half)
    )


def test_ffmpeg_alert_fits_25_chars_and_wide_name_fails(ffmpeg_made):
    assert alert_report(ffmpeg_made, "alert").passed
    r = alert_report(ffmpeg_made, "wide")
    assert not r.passed and not next(f for f in r.findings if f.check == "fit").ok
