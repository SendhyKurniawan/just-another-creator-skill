from dataclasses import replace

from creator_skills.core.subtitles import fix, lint, split
from creator_skills.domain import Captions, Cue, Target

TARGET = Target("tiktok", 1080, 1920, (30,), 600, ("h264",), ("aac",), True)
GOOD = Captions("a.srt", (Cue(0.0, 2.0, "Hello there,\nfriend."), Cue(2.5, 5.0, "Short line.")))


def failed(caps):
    return {f.check for f in lint(caps, TARGET).findings if not f.ok}


def test_good_captions_pass():
    report = lint(GOOD, TARGET)
    assert report.passed and report.file == "a.srt" and report.target == "tiktok"


def test_each_flaw_is_named():
    long_line = Cue(0.0, 6.0, "x" * 43)
    assert failed(replace(GOOD, cues=(long_line,))) == {"line_length"}
    assert failed(replace(GOOD, cues=(Cue(0.0, 3.0, "a\nb\nc"),))) == {"lines"}
    assert failed(replace(GOOD, cues=(Cue(0.0, 1.0, "word " * 6),))) == {"reading_speed"}
    assert failed(replace(GOOD, cues=(Cue(0.0, 0.5, "Hi"),))) == {"duration"}
    assert failed(replace(GOOD, cues=(Cue(0.0, 8.0, "Hi"),))) == {"duration"}
    overlap = (Cue(0.0, 2.0, "One"), Cue(1.5, 3.0, "Two"))
    assert failed(replace(GOOD, cues=overlap)) == {"timing"}
    assert failed(replace(GOOD, cues=(Cue(2.0, 2.0, "Hi"),))) >= {"timing"}


def test_limits_are_inclusive():
    edge = Cue(
        0.0, 7.0, "\n".join(["y" * 42] * 2)
    )  # why: 85 chars over 7 s stays under 17 cps, so only the edges are tested
    assert failed(replace(GOOD, cues=(edge, Cue(7.0, 7.8, "Ok")))) == set()


def test_actual_names_the_worst_cue_and_fix_hint_only_on_fail():
    caps = replace(GOOD, cues=(Cue(0.0, 6.0, "x" * 50), Cue(6.0, 9.0, "x" * 45)))
    f = next(f for f in lint(caps, TARGET).findings if f.check == "line_length")
    assert "50" in f.actual and "cue 1" in f.actual and f.fix
    assert all(not f.fix for f in lint(GOOD, TARGET).findings)


def test_split_keeps_short_cue_whole():
    cue = Cue(1.0, 2.0, "Short")
    assert split(cue, 42) == [cue]


def test_split_breaks_on_words_and_shares_time_by_length():
    cue = Cue(10.0, 14.0, "aaaa bbbb cccc dddd")
    parts = split(cue, 9)
    assert [p.text for p in parts] == ["aaaa bbbb", "cccc dddd"]
    assert parts[0].start_s == 10.0 and parts[-1].end_s == 14.0
    assert parts[0].end_s == parts[1].start_s == 12.0


def test_fix_rewraps_and_splits_to_target_layout():
    text = " ".join(["word"] * 40)  # why: 199 chars wrap to 5 lines of 42, which fill 3 two-line cues
    caps = fix(replace(GOOD, cues=(Cue(0.0, 30.0, text),)), TARGET)
    assert caps.path == "a.srt" and len(caps.cues) == 3
    assert caps.cues[0].start_s == 0.0 and caps.cues[-1].end_s == 30.0
    assert all(len(c.text.split("\n")) <= 2 for c in caps.cues)
    assert all(len(line) <= 42 for c in caps.cues for line in c.text.split("\n"))
    assert {"line_length", "lines"}.isdisjoint(failed(caps))
