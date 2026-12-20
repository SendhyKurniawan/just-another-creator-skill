import subprocess

import pytest
from conftest import FFMPEG

from creator_skills.adapters import artcraft, render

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
