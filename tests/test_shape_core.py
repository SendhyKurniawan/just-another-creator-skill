from dataclasses import replace

from test_export_qa_core import GOOD
from test_reel_core import SHORTS, cuts

from creator_skills.core.reel import check_cutlist
from creator_skills.core.shape import sentences, shape, shape_all
from creator_skills.domain import Moment, Word

INFO = replace(GOOD, duration_s=60.0)


def say(text, t, gap=0.1):
    """Words of `text` from t, 0.3 s each; returns (words, end)."""
    out = []
    for w in text.split():
        out.append(Word(w, t, t + 0.3))
        t += 0.3 + gap
    return out, t - gap


def talk():
    a, e = say("So here is the setup.", 10.0)
    b, e = say("And then it happened!", e + 0.8)
    c, e = say("Wow what a day.", e + 0.8)
    return a + b + c


WORDS = talk()


def test_sentences_split_on_punctuation_and_pause():
    assert [len(s) for s in sentences(WORDS)] == [5, 4, 4]
    plain = [Word("a", 0, 0.3), Word("b", 0.4, 0.7), Word("c", 2.0, 2.3)]
    assert [len(s) for s in sentences(plain)] == [2, 1]


def test_shape_grows_to_sentence_edges_with_room():
    seg = shape(Moment(12.5, 14.0, 1, ()), WORDS, INFO)
    second = sentences(WORDS)[1]
    assert seg.start_s == round(second[0].start_s - 0.4, 3)
    assert seg.end_s == round(second[-1].end_s + 0.6, 3)


def test_shaped_list_passes_every_edge_check():
    for m in (Moment(0, 3, 1, ()), Moment(10.2, 10.5, 1, ()), Moment(14, 20, 1, ()), Moment(55, 60, 1, ())):
        seg = shape(m, WORDS, INFO)
        r = check_cutlist(cuts((seg.start_s, seg.end_s)), INFO, SHORTS, WORDS)
        assert {f.check for f in r.findings if not f.ok} <= {"min_length"}, (m, seg)


def test_lead_never_enters_the_word_before():
    near = [Word("x.", 9.9, 10.0), Word("go", 10.1, 10.4), Word("on.", 10.5, 10.8)]
    seg = shape(Moment(10.1, 10.4, 1, ()), near, INFO)
    assert seg.start_s == 10.0


def test_max_length_drops_setup_first_and_keeps_sentence_end():
    seg = shape(Moment(10, 22, 1, ()), WORDS, INFO, max_s=5.0)
    last = sentences(WORDS)[2][-1] if seg.end_s > 15 else sentences(WORDS)[1][-1]
    assert seg.end_s - seg.start_s <= 5.0 + 0.6 and seg.start_s > 9.0
    assert any(abs(seg.end_s - (w.end_s + t)) < 1e-6 for w in (last,) for t in (0.0, 0.6))


def test_clamps_to_the_file():
    short = replace(INFO, duration_s=WORDS[-1].end_s + 0.1)
    assert shape(Moment(55, 60, 1, ()), WORDS, short).end_s == round(short.duration_s, 3)
    assert shape(Moment(0, 1, 1, ()), [Word("hi.", 0.1, 0.4)], INFO).start_s == 0


def test_shape_all_merges_overlaps_in_order():
    ms = [Moment(15.5, 16, 1, ()), Moment(12, 13, 1, ()), Moment(13, 14, 1, ())]
    c = shape_all(ms, WORDS, INFO, lead_s=0.1, tail_s=0.1)
    assert len(c.segments) == 2
    assert c.segments[0].start_s < c.segments[1].start_s


def test_edge_findings_fail_on_bad_cuts():
    def bad(a, b):
        r = check_cutlist(cuts((a, b)), INFO, SHORTS, WORDS)
        return {f.check for f in r.findings if not f.ok}

    assert "no_setup" in bad(10.75, 14.8)
    assert "mid_word" in bad(10.9, 14.8)
    assert "no_aftermath" in bad(9.6, 14.0)
    assert "mid_word" in bad(9.6, 11.0)
    assert "no_aftermath" in bad(9.6, 12.05)  # mid sentence


def test_without_words_nothing_changes():
    assert len(check_cutlist(cuts((10, 20)), INFO, SHORTS).findings) == 5
    assert len(check_cutlist(cuts((10, 20)), INFO, SHORTS, WORDS).findings) == 8
