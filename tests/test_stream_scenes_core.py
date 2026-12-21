import pytest

from creator_skills.core.stream_scenes import (
    check_alert,
    check_loop,
    check_set,
    check_stinger,
    cover_frame,
)
from creator_skills.domain import AlphaInfo, Box, MediaInfo


def info(d=1.5, size=1_000_000, w=1920, h=1080, fps=30.0):
    return MediaInfo("a.webm", w, h, fps, d, "vp9", None, size)


ALPHA = AlphaInfo("a.webm", "vp9", "yuv420p", True)
WIPE = [i / 30 for i in range(31)] + [1.0] * 14  # reaches full cover at frame 30 (1.0 s)


def test_cover_frame():
    assert cover_frame(WIPE) == 30
    assert cover_frame([0.0, 0.3, 0.5]) is None  # never hides the screen
    assert cover_frame([]) is None


def stinger(cov=WIPE, point=1.0, alpha=ALPHA, **kw):
    r = check_stinger(info(**kw), alpha, cov, point)
    return {f.check: f.ok for f in r.findings}, r


def test_good_stinger_passes():
    assert stinger()[1].passed


def test_point_must_match_cover_frame():
    ok, r = stinger(point=0.5)
    assert not ok["point"] and "1000 ms" in r.findings[-1].fix
    assert stinger(point=1.0 + 2 / 30)[0]["point"]  # two frames off is fine


def test_no_alpha_and_covered_start_fail():
    assert not stinger(alpha=AlphaInfo("a", "h264", "yuv420p", False))[0]["alpha"]
    assert not stinger(cov=[1.0] * 45)[0]["alpha"]


@pytest.mark.parametrize("d", [0.4, 2.1])
def test_stinger_duration(d):
    assert not stinger(d=d)[0]["duration"]


def test_big_file_fails_size():
    assert not stinger(size=60_000_000)[0]["size"]


def test_never_covers():
    ok, _ = stinger(cov=[0.0, 0.2, 0.3])
    assert not ok["cover"] and not ok["point"]


def loop(seam=1.0, steady=1.0, d=10.0, w=1280, h=720):
    r = check_loop(info(d=d, w=w, h=h), seam, steady, (1280, 720))
    return {f.check: f.ok for f in r.findings}


def test_loop():
    assert all(loop().values())
    assert not loop(seam=10.0, steady=0.16)["seam"]
    assert loop(seam=1.06, steady=1.13)["seam"]
    assert not loop(d=9)["duration"] and not loop(d=61)["duration"]
    assert not loop(w=1920, h=1080)["size"]


PLATE = Box(100, 100, 899, 259)


def alert(shown=PLATE, plate=PLATE, first=None, d=5.0):
    r = check_alert(info(d=d), ALPHA, first, shown, plate)
    return {f.check: f.ok for f in r.findings}


def test_alert():
    assert all(alert().values())
    assert not alert(shown=Box(100, 100, 1300, 259))["fit"]
    assert alert(shown=Box(98, 100, 901, 259))["fit"]
    assert not alert(shown=None)["fit"]
    assert not alert(first=Box(0, 0, 5, 5))["alpha"]
    assert not alert(d=2)["duration"]


def test_set():
    assert check_set([info(), info()]).passed
    assert not check_set([info(), info(fps=60.0)]).passed
