import itertools

import pytest

from creator_skills.adapters import alpha, tools
from creator_skills.domain import Box


def test_probe_alpha_formats(alpha_clips):
    assert alpha.probe(alpha_clips["good"]).has_alpha
    assert alpha.probe(alpha_clips["opaque"]).has_alpha  # claims alpha: only box() tells the truth
    assert not alpha.probe(alpha_clips["h264"]).has_alpha


def test_probe_vp9_alpha_tag(alpha_clips):
    if "webm" not in alpha_clips:
        pytest.skip("no libvpx encoder")
    info = alpha.probe(alpha_clips["webm"])
    assert info.pix_fmt == "yuv420p" and info.has_alpha


def test_box_finds_plate_and_clear_start(alpha_clips):
    assert alpha.box(alpha_clips["good"], 0) is None
    assert alpha.box(alpha_clips["good"], 1) == Box(47, 262, 299, 311)


def test_box_opaque_fills_frame(alpha_clips):
    assert alpha.box(alpha_clips["opaque"], 0) == Box(0, 0, 639, 359)


def test_box_vp9_uses_libvpx(alpha_clips):
    if "webm" not in alpha_clips:
        pytest.skip("no libvpx encoder")
    b = alpha.box(alpha_clips["webm"], 1)
    assert b is not None and abs(b.x0 - 47) <= 2 and abs(b.y1 - 311) <= 2


def test_errors(tmp_path):
    with pytest.raises(FileNotFoundError):
        alpha.probe(tmp_path / "no.mov")
    bad = tmp_path / "x.mov"
    bad.write_text("nope")
    with pytest.raises(tools.ToolFailed):
        alpha.probe(bad)


def test_diff_box_finds_drawn_box_and_none_when_same(tmp_path, clips):
    import subprocess

    from conftest import FFMPEG

    burned = tmp_path / "b.mp4"
    cmd = [FFMPEG, "-v", "error", "-y", "-i", str(clips["good"]), "-vf"]
    cmd += [
        "drawbox=x=200:y=1200:w=300:h=100:color=white:t=fill",
        "-c:v",
        "libx264",
        "-crf",
        "18",
        str(burned),
    ]
    subprocess.run(cmd, check=True)
    b = alpha.diff_box(burned, clips["good"], 1.0)
    assert b is not None and abs(b.x0 - 200) <= 2 and abs(b.y1 - 1299) <= 2
    assert alpha.diff_box(clips["good"], clips["good"], 1.0) is None


def test_coverage_ramp(stingers):
    c = alpha.coverage(stingers["wipe"])
    assert len(c) == 45 and c[0] < 0.02 and c[-1] > 0.98
    assert all(a <= b + 0.01 for a, b in itertools.pairwise(c))
    assert 28 <= next(i for i, v in enumerate(c) if v >= 0.98 * max(c)) <= 31


def test_coverage_late_start_shifts_cover(stingers):
    c = alpha.coverage(stingers["late"])
    assert 36 <= next(i for i, v in enumerate(c) if v >= 0.98 * max(c)) <= 39


def test_coverage_vp9(alpha_clips):
    if "webm" not in alpha_clips:
        pytest.skip("no libvpx encoder")
    assert 0 < max(alpha.coverage(alpha_clips["webm"])) < 0.5  # a small plate, not the screen
