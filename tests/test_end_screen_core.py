from creator_skills.core.end_screen import DEFAULT_SLOTS, check_end_screen
from creator_skills.domain import MediaInfo, SlotStats


def info(d):
    return MediaInfo("v.mp4", 1920, 1080, 30, d, "h264", "aac", 1)


def calm():
    return [SlotStats(s, 0.0, 0.0) for s in DEFAULT_SLOTS]


def bad(r):
    return {f.check for f in r.findings if not f.ok}


def test_good_video_passes():
    assert check_end_screen(info(60), 50, calm()).passed


def test_short_video_fails_length():
    assert bad(check_end_screen(info(20), 10, calm())) == {"length"}


def test_outro_too_short_or_long_or_negative():
    for start in (58, 30, -1):
        assert bad(check_end_screen(info(60), start, calm())) == {"outro"}


def test_busy_slot_is_named():
    s = calm()
    s[1] = SlotStats(DEFAULT_SLOTS[1], 9.0, 0.0)
    r = check_end_screen(info(60), 50, s)
    assert bad(r) == {"quiet"} and "2" in r.findings[2].actual


def test_not_measured_fails_quiet():
    assert bad(check_end_screen(info(60), 50, [])) == {"quiet"}
