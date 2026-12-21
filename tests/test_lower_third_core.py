import pytest

from creator_skills.core.lower_third import check_batch, check_lower_third, parse_rows
from creator_skills.domain import AlphaInfo, Box, MediaInfo


def info(d=6.0):
    return MediaInfo("a.mov", 1920, 1080, 30.0, d, "prores", None, 1)


ALPHA = AlphaInfo("a.mov", "prores", "yuva444p12le", True)
PLATE = Box(140, 785, 899, 934)


def run(alpha=ALPHA, first=None, shown=PLATE, plate=PLATE, d=6.0):
    r = check_lower_third(info(d), alpha, first, shown, plate)
    return {f.check: f.ok for f in r.findings}, r


def test_good_clip_passes():
    ok, r = run()
    assert r.passed and all(ok.values())


def test_no_alpha_fails():
    assert not run(alpha=AlphaInfo("a", "h264", "yuv420p", False))[0]["alpha"]


def test_opaque_start_fails_even_when_flagged():
    assert not run(first=Box(0, 0, 1919, 1079))[0]["alpha"]


@pytest.mark.parametrize("d", [3.9, 8.1])
def test_duration_window(d):
    assert not run(d=d)[0]["duration"]


def test_overflow_fails_fit_and_safe():
    ok, _ = run(shown=Box(0, 785, 1276, 934))
    assert not ok["fit"] and not ok["safe"]


def test_two_px_tolerance():
    assert run(shown=Box(138, 785, 901, 934))[0]["fit"]


def test_unmeasured_fails():
    ok, _ = run(shown=None, plate=None)
    assert not ok["safe"] and not ok["fit"]


def test_batch():
    rows = [("Ada", "A"), ("Bo", "B")]
    assert check_batch(rows, [info(), info()]).passed
    assert not check_batch(rows, [info()]).passed
    assert not check_batch(rows, [info(6), info(5)]).passed
    assert not check_batch([("Ada", "A")] * 2, [info(), info()]).passed


def test_parse_rows():
    assert parse_rows('Name, Title\nAda,Analyst\n"Lee, Jr",\n') == [("Ada", "Analyst"), ("Lee, Jr", "")]
    with pytest.raises(ValueError):
        parse_rows("name,title\n,x\n")
    with pytest.raises(ValueError):
        parse_rows("who\nx\n")
