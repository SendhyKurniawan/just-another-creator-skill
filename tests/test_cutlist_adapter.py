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
