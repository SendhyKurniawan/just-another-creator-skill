import pytest

from creator_skills.adapters import artcraft, scenes

CUTS = [2.0, 5.0]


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
def test_finds_the_known_cuts(shot_blocks, backend):
    found = scenes.cut_times(shot_blocks, backends=(backend,))
    assert len(found) == len(CUTS)
    assert all(abs(f - c) <= 0.1 for f, c in zip(found, CUTS))


def test_no_cuts_in_a_flat_clip(clips):
    assert scenes.cut_times(clips["good"], threshold=0.99, backends=("ffmpeg",)) == []


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        scenes.cut_times(tmp_path / "nope.mp4")
