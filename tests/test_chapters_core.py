from dataclasses import replace

from test_export_qa_core import GOOD

from creator_skills.core.chapters import check_chapters
from creator_skills.domain import Chapter

LONG = replace(GOOD, duration_s=600.0)


def chs(*pairs):
    return [Chapter(t, title) for t, title in pairs]


def failed(c, info=LONG):
    return {f.check for f in check_chapters(c, info).findings if not f.ok}


def test_good_list_passes():
    r = check_chapters(chs((0, "Intro"), (30, "Setup"), (590, "End")), LONG)
    assert r.passed and r.target == "youtube-chapters" and r.file == LONG.path


def test_empty_list_fails():
    assert failed([]) == {"first", "count"}


def test_first_must_be_zero():
    assert failed(chs((5, "A"), (30, "B"), (60, "C"))) == {"first"}


def test_needs_three():
    assert failed(chs((0, "A"), (30, "B"))) == {"count"}


def test_must_rise():
    assert failed(chs((0, "A"), (60, "B"), (60, "C"), (90, "D"))) == {"order", "min_length"}
    assert (
        "3"
        in next(
            f for f in check_chapters(chs((0, "A"), (60, "B"), (50, "C")), LONG).findings if not f.ok
        ).actual
    )


def test_each_at_least_ten_seconds_including_last():
    assert failed(chs((0, "A"), (5, "B"), (60, "C"))) == {"min_length"}
    assert failed(chs((0, "A"), (30, "B"), (595, "C"))) == {"min_length"}


def test_titles_not_blank():
    assert failed(chs((0, "A"), (30, " "), (60, "C"))) == {"titles"}


def test_past_the_end_fails():
    assert failed(chs((0, "A"), (30, "B"), (700, "C"))) == {"inside"}
