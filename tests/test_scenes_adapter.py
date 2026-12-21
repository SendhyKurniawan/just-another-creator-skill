import subprocess

import pytest
from conftest import FFMPEG

from creator_skills.adapters import artcraft, scenes

CUTS = [2.0, 5.0]


@pytest.fixture(scope="module")
def blocks(tmp_path_factory):
    # why: flat blocks of very different brightness; hues of equal brightness score too low for the scene filter
    out = tmp_path_factory.mktemp("scenes") / "blocks.mp4"
    srcs = [("black", 2), ("white", 3), ("gray", 3)]
    args = [FFMPEG, "-v", "error", "-y"]
    for colour, secs in srcs:
        args += ["-f", "lavfi", "-i", f"color={colour}:s=320x180:r=25:d={secs}"]
    args += ["-filter_complex", "[0][1][2]concat=n=3:v=1:a=0", "-pix_fmt", "yuv420p", str(out)]
    subprocess.run(args, check=True)
    return out


@pytest.mark.parametrize(
    "backend",
    [
        "ffmpeg",
        pytest.param(
            "filmcraft",
            marks=pytest.mark.skipif(artcraft.cli("filmcraft") is None, reason="FilmCraft not installed"),
        ),
    ],
)
def test_finds_the_known_cuts(blocks, backend):
    found = scenes.cut_times(blocks, backends=(backend,))
    assert len(found) == len(CUTS)
    assert all(abs(f - c) <= 0.1 for f, c in zip(found, CUTS))


def test_no_cuts_in_a_flat_clip(clips):
    assert scenes.cut_times(clips["good"], threshold=0.99, backends=("ffmpeg",)) == []


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        scenes.cut_times(tmp_path / "nope.mp4")
