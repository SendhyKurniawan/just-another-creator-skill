import subprocess

import pytest
from conftest import FFMPEG

from creator_skills.adapters import frames, tools
from creator_skills.core.end_screen import DEFAULT_SLOTS, MAX_EDGE, MAX_MOTION


def _clip(d, name, src):
    out = d / name
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", src, "-t", "4", "-pix_fmt", "yuv420p", str(out)]
    subprocess.run(cmd, check=True)
    return out


@pytest.fixture(scope="module")
def looks(tmp_path_factory):
    d = tmp_path_factory.mktemp("looks")
    return {
        "flat": _clip(d, "flat.mp4", "color=c=0x101018:size=640x360:rate=10"),
        "busy": _clip(d, "busy.mp4", "testsrc=size=640x360:rate=10"),
        "noise": _clip(d, "noise.mp4", "color=c=gray:size=640x360:rate=10,noise=alls=60:allf=t"),
    }


def test_flat_matte_is_quiet(looks):
    for s in frames.slot_stats(looks["flat"], DEFAULT_SLOTS, 0):
        assert s.motion <= MAX_MOTION and s.edge <= MAX_EDGE


def test_busy_picture_is_not_quiet(looks):
    for s in frames.slot_stats(looks["busy"], DEFAULT_SLOTS, 0):
        assert s.edge > MAX_EDGE


def test_noise_moves(looks):
    assert all(s.motion > MAX_MOTION for s in frames.slot_stats(looks["noise"], DEFAULT_SLOTS, 0))


def test_start_past_end_fails(looks):
    with pytest.raises(tools.ToolFailed):
        frames.slot_stats(looks["flat"], DEFAULT_SLOTS, 10)


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        frames.slot_stats(tmp_path / "no.mp4", DEFAULT_SLOTS, 0)


def test_seam_seamless_vs_jump(loops):
    seam, steady = frames.seam(loops["seamless"])
    assert seam <= 2 * max(steady, 1.0)
    seam, steady = frames.seam(loops["jump"])
    assert seam > 2 * max(steady, 1.0)


@pytest.fixture(scope="module")
def blocks(tmp_path_factory):
    d = tmp_path_factory.mktemp("blocks")
    bg = "color=c=0x202020:size=640x360:rate=10:d=6"
    still = _clip(d, "still.mp4", "color=c=0x202020:size=640x360:rate=10")
    out = d / "moving.mp4"
    cmd = [
        FFMPEG,
        "-v",
        "error",
        "-y",
        "-f",
        "lavfi",
        "-i",
        bg,
        "-f",
        "lavfi",
        "-i",
        "color=c=red:size=80x80:rate=10:d=6",
    ]
    cmd += ["-filter_complex", "[0][1]overlay=x='t*90':y=140", "-pix_fmt", "yuv420p", str(out)]
    subprocess.run(cmd, check=True)
    return {"moving": out, "still": still}


def test_motion_x_follows_a_moving_block(blocks):
    samples = frames.motion_x(blocks["moving"], every_s=0.5)
    assert [t for t, _ in samples][:3] == [0.0, 0.5, 1.0]
    for t, x in samples:
        if t < 5.5:
            assert x is not None and abs(x - (t * 90 + 40) / 640) < 0.06


def test_motion_x_is_none_when_nothing_moves(blocks):
    assert all(x is None for _, x in frames.motion_x(blocks["still"], every_s=0.5))


def test_motion_x_rejects_bad_input(blocks, tmp_path):
    with pytest.raises(FileNotFoundError):
        frames.motion_x(tmp_path / "nope.mp4")
    with pytest.raises(ValueError):
        frames.motion_x(blocks["still"], every_s=0)
