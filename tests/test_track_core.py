import itertools

import pytest

from creator_skills.core.track import check_track, smooth


def test_none_holds_last_and_starts_centred():
    keys = smooth([(0.0, None), (0.5, 0.6), (1.0, None)], max_speed=10)
    assert [f for _, f in keys] == [0.5, 0.6, 0.6]
    assert [t for t, _ in keys] == [0.0, 0.5, 1.0]


def test_single_frame_jump_is_removed():
    keys = smooth([(i * 0.5, 0.9 if i == 3 else 0.2) for i in range(7)], max_speed=10)
    assert all(f == 0.2 for _, f in keys)


def test_speed_is_capped():
    keys = smooth([(0.0, 0.1), (0.5, 0.1), (1.0, 0.9), (1.5, 0.9), (2.0, 0.9)], max_speed=0.4)
    steps = [abs(b[1] - a[1]) / (b[0] - a[0]) for a, b in itertools.pairwise(keys)]
    assert max(steps) <= 0.4 + 1e-9


def test_check_flags_fast_step_and_passes_slow():
    assert check_track([(0.0, 0.2), (1.0, 0.4)], 0.5).passed
    r = check_track([(0.0, 0.1), (0.5, 0.9)], 0.5)
    assert not r.passed and r.findings[0].fix


def test_bad_max_speed():
    with pytest.raises(ValueError):
        smooth([(0.0, 0.5)], max_speed=0)
