import pytest

from creator_skills.adapters import chapters
from creator_skills.domain import Chapter

TEXT = "\ufeffMy video, watch it!\n\n0:00 Intro\n1:05 Setup and tools\n2024 was a year\n1:02:03 Q&A\n3:xx Bad\n0:30\n"


def test_read_skips_text_and_keeps_titles(tmp_path):
    p = tmp_path / "c.txt"
    p.write_text(TEXT, encoding="utf-8")
    assert chapters.read(p) == [
        Chapter(0, "Intro"),
        Chapter(65, "Setup and tools"),
        Chapter(3723, "Q&A"),
        Chapter(30, ""),
    ]


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        chapters.read(tmp_path / "nope.txt")


def test_write_short_video_uses_m_ss(tmp_path):
    out = chapters.write([Chapter(0, "A"), Chapter(65.9, "B"), Chapter(700, "C")], tmp_path / "o.txt")
    assert out.read_text(encoding="utf-8") == "0:00 A\n1:05 B\n11:40 C\n"


def test_write_long_video_uses_h_mm_ss_and_round_trips(tmp_path):
    items = [Chapter(0, "A"), Chapter(65, "B"), Chapter(3723, "C")]
    out = chapters.write(items, tmp_path / "o.txt")
    assert out.read_text(encoding="utf-8") == "0:00:00 A\n0:01:05 B\n1:02:03 C\n"
    assert chapters.read(out) == items
