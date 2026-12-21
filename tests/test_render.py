import subprocess

import pytest
from conftest import FFMPEG

from creator_skills.adapters import artcraft, probe, render, specs
from creator_skills.core.vertical import crop_plan
from creator_skills.domain import CropKey, CropPlan, CutList, Segment

BACKENDS = [
    "ffmpeg",
    pytest.param(
        "filmcraft",
        marks=pytest.mark.skipif(artcraft.cli("filmcraft") is None, reason="FilmCraft not installed"),
    ),
]


def _brightest(video, at_s: float) -> int:
    """Brightest pixel (0-255) of the frame at at_s."""
    raw = subprocess.run(
        [FFMPEG, "-v", "error", "-ss", str(at_s), "-i", str(video), "-frames:v", "1"]
        + ["-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
        check=True,
        capture_output=True,
    ).stdout
    return max(raw)


@pytest.fixture(scope="module")
def black_clip(tmp_path_factory):
    d = tmp_path_factory.mktemp("burn")
    clip = d / "black.mp4"
    subprocess.run(
        [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:size=1080x1920:rate=30"]
        + ["-f", "lavfi", "-i", "sine=frequency=440", "-t", "3", "-shortest"]
        + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(clip)],
        check=True,
    )
    srt = d / "it's here.srt"
    srt.write_text("1\n00:00:00,500 --> 00:00:01,500\nBURNED IN\n", encoding="utf-8")
    return clip, srt


@pytest.mark.parametrize("backend", BACKENDS)
def test_burn_in_draws_text_only_while_cue_is_on(black_clip, tmp_path, backend):
    clip, srt = black_clip
    out = render.burn_in(clip, srt, tmp_path / "out.mp4", backends=(backend,))
    assert out.is_file()
    assert _brightest(out, 1.0) > 200
    assert _brightest(out, 2.5) < 40


def test_missing_input_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        render.burn_in(tmp_path / "nope.mp4", tmp_path / "nope.srt", tmp_path / "out.mp4")


@pytest.fixture(scope="module")
def red_blue(tmp_path_factory):
    """1920x1080: left half red, right half blue."""
    clip = tmp_path_factory.mktemp("reframe") / "red blue.mp4"
    subprocess.run(
        [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "color=red:size=960x1080:rate=30"]
        + ["-f", "lavfi", "-i", "color=blue:size=960x1080:rate=30", "-f", "lavfi", "-i", "sine=frequency=440"]
        + ["-filter_complex", "[0][1]hstack", "-t", "2", "-shortest"]
        + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(clip)],
        check=True,
    )
    return clip


def _colour(video, x: int, y: int) -> str:
    """'red' or 'blue' at pixel (x, y) of the frame at 1 s."""
    raw = subprocess.run(
        [FFMPEG, "-v", "error", "-ss", "1", "-i", str(video), "-frames:v", "1"]
        + ["-vf", f"crop=2:2:{x}:{y}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        check=True,
        capture_output=True,
    ).stdout
    return "red" if raw[0] > raw[2] else "blue"


@pytest.mark.parametrize("backend", BACKENDS)
@pytest.mark.parametrize(
    ("focus", "left", "right"), [(0.0, "red", "red"), (1.0, "blue", "blue"), (0.5, "red", "blue")]
)
def test_reframe_crops_where_the_plan_says(red_blue, tmp_path, backend, focus, left, right):
    plan = crop_plan(probe.probe(red_blue), specs.target("youtube-shorts"), [(0.0, focus)])
    out = render.reframe(plan, tmp_path / "v.mp4", backends=(backend,))
    info = probe.probe(out)
    assert (info.width, info.height) == (1080, 1920)
    assert info.audio_codec is not None
    assert (_colour(out, 480, 960), _colour(out, 600, 960)) == (left, right)


def _colours_at(video, at_s: float) -> str:
    """'red' or 'blue' at the centre of the frame at at_s."""
    raw = subprocess.run(
        [FFMPEG, "-v", "error", "-ss", str(at_s), "-i", str(video), "-frames:v", "1"]
        + ["-vf", "crop=2:2:540:960", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        check=True,
        capture_output=True,
    ).stdout
    return "red" if raw[0] > raw[2] else "blue"


@pytest.mark.parametrize("backend", BACKENDS)
def test_reframe_moves_crop_between_keys(red_blue, tmp_path, backend):
    # why: the crop is 608 wide on a 960/960 split; at focus 0.2 it is all red, at 0.8 all blue
    plan = crop_plan(probe.probe(red_blue), specs.target("youtube-shorts"), [(0.0, 0.2), (1.9, 0.8)])
    out = render.reframe(plan, tmp_path / "v.mp4", backends=(backend,))
    assert (_colours_at(out, 0.1), _colours_at(out, 1.8)) == ("red", "blue")
    assert _colours_at(out, 0.1) != _colours_at(out, 1.8)


def test_reframe_missing_source_raises(tmp_path):
    plan = CropPlan(str(tmp_path / "nope.mp4"), 608, 1080, 1080, 1920, (CropKey(0.0, 0, 0),))
    with pytest.raises(FileNotFoundError):
        render.reframe(plan, tmp_path / "out.mp4")


@pytest.fixture(scope="module")
def black_white_black(tmp_path_factory):
    """6 s at 640x360: black 0-2 s, white 2-4 s, black 4-6 s, with sound."""
    clip = tmp_path_factory.mktemp("cut") / "bwb clip.mp4"
    subprocess.run(
        [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:size=640x360:rate=30:duration=6"]
        + ["-f", "lavfi", "-i", "sine=frequency=440:duration=6"]
        + ["-vf", "drawbox=c=white:t=fill:enable='between(t,2,4)'"]
        + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(clip)],
        check=True,
    )
    return clip


@pytest.mark.parametrize("backend", BACKENDS)
def test_cut_joins_ranges_in_order(black_white_black, tmp_path, backend):
    cuts = CutList(str(black_white_black), (Segment(0.5, 1.5), Segment(2.5, 3.5), Segment(4.5, 5.0)))
    out = render.cut(cuts, tmp_path / "reel.mp4", backends=(backend,))
    info = probe.probe(out)
    assert abs(info.duration_s - 2.5) < 0.15
    assert (info.width, info.height) == (640, 360) and info.audio_codec is not None
    assert [_brightest(out, t) > 128 for t in (0.5, 1.5, 2.25)] == [False, True, False]


def test_cut_missing_source_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        render.cut(CutList(str(tmp_path / "nope.mp4"), (Segment(0, 1),)), tmp_path / "out.mp4")


def test_outro_appends_quiet_matte_with_sound(clips, tmp_path):
    out = render.outro(clips["good"], tmp_path / "o.mp4", 3)
    a, b = probe.probe(clips["good"]), probe.probe(out)
    assert abs(b.duration_s - (a.duration_s + 3)) < 0.2
    assert (b.width, b.height, b.audio_codec) == (a.width, a.height, "aac")
    assert _brightest(out, a.duration_s + 1.5) < 40


def test_outro_without_audio_stays_silent(clips, tmp_path):
    out = render.outro(clips["noaudio"], tmp_path / "o.mp4", 2)
    assert probe.probe(out).audio_codec is None


def test_outro_missing_source(tmp_path):
    with pytest.raises(FileNotFoundError):
        render.outro(tmp_path / "no.mp4", tmp_path / "o.mp4", 5)
