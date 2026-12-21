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
