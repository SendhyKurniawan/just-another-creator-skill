from dataclasses import replace

from test_export_qa_core import GOOD

from creator_skills.core.silence import check_pauses, keep_segments
from creator_skills.domain import Segment

INFO = replace(GOOD, duration_s=10.0)


def segs(*pairs):
    return [Segment(s, e) for s, e in pairs]


def spans(cuts):
    return [(round(s.start_s, 2), round(s.end_s, 2)) for s in cuts.segments]


def test_silence_in_the_middle_is_shrunk_on_both_sides():
    assert spans(keep_segments(segs((3, 5)), INFO, 0.25)) == [(0, 3.25), (4.75, 10)]


def test_short_silence_is_left_in():
    assert spans(keep_segments(segs((3, 3.3)), INFO, 0.15)) == [(0, 10)]


def test_no_silence_keeps_everything():
    assert spans(keep_segments([], INFO)) == [(0, 10)]


def test_silence_at_both_ends():
    assert spans(keep_segments(segs((0, 2), (8, 10)), INFO, 0.25)) == [(0, 0.25), (1.75, 8.25), (9.75, 10)]


def test_all_silent_leaves_only_padding():
    assert spans(keep_segments(segs((0, 10)), INFO, 0.25)) == [(0, 0.25), (9.75, 10)]


def test_cutlist_names_the_source():
    assert keep_segments([], INFO).source == INFO.path


def test_longest_pause_decides():
    r = check_pauses(segs((1, 1.6), (4, 6)), INFO, 1.0)
    assert not r.passed and r.findings[0].actual == "2.00 s" and r.findings[0].fix


def test_pause_within_limit_passes_and_no_silence_passes():
    assert check_pauses(segs((1, 1.6)), INFO, 0.6).passed
    assert check_pauses([], INFO, 0.6).passed
