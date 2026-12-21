from dataclasses import replace

from test_export_qa_core import GOOD

from creator_skills.core.scenes import shots

INFO = replace(GOOD, duration_s=10.0)


def spans(cuts):
    return [(s.start_s, s.end_s) for s in cuts.segments]


def test_cuts_split_the_file_into_shots():
    assert spans(shots([2, 5], INFO)) == [(0, 2), (2, 5), (5, 10)]


def test_no_cuts_is_one_shot():
    assert spans(shots([], INFO)) == [(0, 10)]


def test_cut_making_a_short_shot_is_dropped():
    assert spans(shots([2, 2.4, 9.5], INFO, 1.0)) == [(0, 2), (2, 10)]


def test_cut_at_the_very_start_or_end_is_ignored():
    assert spans(shots([0, 10], INFO)) == [(0, 10)]


def test_unsorted_times_are_sorted():
    assert spans(shots([5, 2], INFO)) == [(0, 2), (2, 5), (5, 10)]
