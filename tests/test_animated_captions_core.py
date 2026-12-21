import itertools

import pytest

from creator_skills.core.animated_captions import (
    check_animated,
    gap_times,
    mid_times,
    safe_box,
    to_ass,
    words,
)
from creator_skills.domain import Box, Captions, Cue

SIZE = (1080, 1920)


def caps(*cues):
    return Captions("x.srt", tuple(Cue(*c) for c in cues))


def test_words_split_by_chars_and_cover_the_cue():
    ws = words(Cue(1.0, 3.0, "a bbb\ncc"))
    assert [w.text for w in ws] == ["a", "bbb", "cc"]
    assert ws[0].start_s == 1.0 and ws[-1].end_s == 3.0
    assert ws[1].end_s - ws[1].start_s > ws[0].end_s - ws[0].start_s
    assert all(a.end_s == b.start_s for a, b in itertools.pairwise(ws))


def test_words_one_word_gets_the_cue_and_empty_cue_none():
    assert words(Cue(0, 2, "hey")) == [words(Cue(0, 2, "hey"))[0]]
    assert words(Cue(0, 2, "hey"))[0].end_s == 2
    assert words(Cue(0, 2, "  ")) == []


def test_safe_box_fractions():
    b = safe_box(SIZE)
    assert (b.x0, b.y0, b.x1, b.y1) == (108, 288, 917, 1439)


def test_ass_karaoke_has_sweep_per_word():
    ass = to_ass(caps((1, 3, "hi there")), SIZE, "karaoke")
    assert "PlayResX: 1080" in ass and "PlayResY: 1920" in ass
    assert "Dialogue: 0,0:00:01.00,0:00:03.00" in ass
    assert ass.count(r"\kf") == 2
    assert "MarginV" in ass and ",496," in ass  # bottom 25% (480) + 16 for the outline


def test_ass_pop_hides_word_until_its_time_and_escapes():
    ass = to_ass(caps((0, 2, r"a {b} \c")), SIZE, "pop")
    assert ass.count(r"\alpha&HFF&") == 3
    assert r"\t(" in ass
    assert "{b}" not in ass.split("[Events]")[1].split(",,")[-1].replace(r"{\alpha", "")


def test_ass_unknown_style():
    with pytest.raises(ValueError, match="style"):
        to_ass(caps((0, 1, "x")), SIZE, "spin")


def test_times():
    c = caps((0, 2, "a"), (3, 5, "b"), (5.1, 6, "c"))
    assert mid_times(c) == [1.0, 4.0, 5.55]
    assert gap_times(c) == [(0, 2.5)]  # only the 1 s gap is over 0.2 s


GOOD = Box(200, 1200, 800, 1300)


def failed(report):
    return [f.check for f in report.findings if not f.ok]


def test_check_passes():
    c = caps((0, 2, "a"), (3, 5, "b"))
    assert check_animated(c, SIZE, [GOOD, GOOD], [None]).passed


def test_check_visible_safe_lingers_overlap():
    c = caps((0, 2, "a"), (3, 5, "b"))
    assert failed(check_animated(c, SIZE, [GOOD, None], [None])) == ["visible"]
    low = Box(200, 1700, 800, 1800)
    assert failed(check_animated(c, SIZE, [GOOD, low], [None])) == ["safe"]
    assert failed(check_animated(c, SIZE, [GOOD, GOOD], [GOOD])) == ["lingers"]
    o = caps((0, 3, "a"), (2, 5, "b"))
    assert failed(check_animated(o, SIZE, [GOOD, GOOD], [])) == ["overlap"]
