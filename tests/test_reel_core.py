from dataclasses import replace

from test_export_qa_core import GOOD, SHORTS

from creator_skills.core.reel import check_cutlist
from creator_skills.domain import CutList, Segment

LONG = replace(GOOD, duration_s=600.0)


def cuts(*pairs):
    return CutList("a.mp4", tuple(Segment(s, e) for s, e in pairs))


def failed(c, info=LONG, target=SHORTS):
    return {f.check for f in check_cutlist(c, info, target).findings if not f.ok}


def test_good_list_passes():
    r = check_cutlist(cuts((10, 20), (20, 35.5), (300, 312)), LONG, SHORTS)
    assert r.passed and r.file == "a.mp4" and r.target == "youtube-shorts"


def test_empty_list_fails():
    assert failed(cuts()) == {"segments"}


def test_overlap_and_out_of_order_fail():
    assert failed(cuts((10, 20), (15, 25))) == {"order"}
    assert failed(cuts((50, 60), (10, 20))) == {"order"}


def test_outside_source_fails():
    assert "inside" in failed(cuts((590, 610)))
    assert "inside" in failed(cuts((20, 10)))


def test_too_short_fails():
    assert failed(cuts((10, 10.3))) == {"min_length"}


def test_total_over_target_max_fails():
    assert failed(cuts((0, 100), (200, 300))) == {"duration"}
    assert not failed(cuts((0, 100), (200, 300)), target=replace(SHORTS, max_duration_s=None))


def test_fix_hint_names_the_bad_range():
    f = next(f for f in check_cutlist(cuts((10, 20), (15, 25)), LONG, SHORTS).findings if not f.ok)
    assert "2" in f.actual and f.fix
