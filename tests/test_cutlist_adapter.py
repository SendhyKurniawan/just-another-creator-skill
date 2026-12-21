import pytest

from creator_skills.adapters import cutlist
from creator_skills.domain import CutList, Segment


def test_reads_seconds_and_clock_times_with_comments(tmp_path):
    f = tmp_path / "cuts.txt"
    f.write_text(
        "\ufeff# best bits\n80 95.5\n\n1:40  1:52.25  # the save\r\n1:02:03 1:02:10\n", encoding="utf-8"
    )
    assert cutlist.read(f, "v.mp4") == CutList(
        "v.mp4", (Segment(80, 95.5), Segment(100, 112.25), Segment(3723, 3730))
    )


@pytest.mark.parametrize("line", ["80", "80 90 100", "1:2x 90", "1:75 90", "-5 10"])
def test_bad_line_names_its_number(tmp_path, line):
    f = tmp_path / "cuts.txt"
    f.write_text(f"10 20\n{line}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 2"):
        cutlist.read(f, "v.mp4")


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        cutlist.read(tmp_path / "nope.txt", "v.mp4")


def test_read_focus_parses_keys_and_comments(tmp_path):
    f = tmp_path / "track.txt"
    f.write_text("# pan\n0 0.2\n1:02.5 0.8  # end\n\n", encoding="utf-8")
    assert cutlist.read_focus(f) == [(0.0, 0.2), (62.5, 0.8)]


@pytest.mark.parametrize("line", ["0", "0 0.5 1", "abc 0.5", "0 left"])
def test_read_focus_bad_line_names_its_number(tmp_path, line):
    f = tmp_path / "track.txt"
    f.write_text(f"0 0.5\n{line}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="track.txt line 2"):
        cutlist.read_focus(f)


def test_read_focus_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        cutlist.read_focus(tmp_path / "nope.txt")


def test_write_round_trips_through_read(tmp_path):
    cuts = CutList("v.mp4", (Segment(0.0, 2.5), Segment(3725.125, 3730.0)))
    cutlist.write(cuts, tmp_path / "c.txt")
    assert cutlist.read(tmp_path / "c.txt", "v.mp4") == cuts


def test_write_focus_round_trips(tmp_path):
    f = tmp_path / "out" / "track.txt"
    keys = [(0.0, 0.2), (0.5, 0.35), (62.5, 0.8)]
    assert cutlist.write_focus(keys, f) == f
    assert cutlist.read_focus(f) == keys
