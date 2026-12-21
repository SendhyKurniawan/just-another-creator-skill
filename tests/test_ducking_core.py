import pytest

from creator_skills.core.ducking import check_ducking
from creator_skills.domain import Levels


def lv(*parts):
    """(db, windows) pairs -> Levels at 0.1 s."""
    return Levels("x.wav", 0.1, tuple(db for db, n in parts for _ in range(n)))


VOICE = lv((-20, 20), (-70, 20), (-20, 10))


def check(music, **kw):
    r = check_ducking(VOICE, music, **kw)
    return {f.check: f for f in r.findings}


def test_good_duck_passes():
    f = check(lv((-35, 20), (-18, 20), (-35, 10)))
    assert all(x.ok for x in f.values())


def test_music_too_loud_under_voice_fails_depth():
    f = check(lv((-25, 20), (-10, 20), (-25, 10)))
    assert not f["duck-depth"].ok and f["duck-depth"].fix and f["duck-recover"].ok


def test_music_that_stays_down_fails_recover():
    f = check(lv((-35, 20), (-35, 20), (-35, 10)))
    assert f["duck-depth"].ok and not f["duck-recover"].ok


def test_short_gap_is_not_judged():
    voice = lv((-20, 20), (-70, 5), (-20, 25))
    r = check_ducking(voice, lv((-35, 50)))
    assert r.findings[1].ok and r.findings[1].actual == "no gap"


def test_no_speech_is_an_error():
    with pytest.raises(ValueError, match="no speech"):
        check_ducking(lv((-70, 10)), lv((-30, 10)))


def test_length_mismatch_is_an_error():
    with pytest.raises(ValueError, match="length"):
        check_ducking(VOICE, lv((-30, 10)))
