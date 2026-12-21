from dataclasses import replace

import pytest
from test_export_qa_core import GOOD, SHORTS

from creator_skills.core.vertical import crop_plan
from creator_skills.domain import CropKey, CropPlan

WIDE = replace(GOOD, width=1920, height=1080)


def test_landscape_to_vertical_takes_full_height_centred():
    assert crop_plan(WIDE, SHORTS) == CropPlan("a.mp4", 608, 1080, 1080, 1920, (CropKey(0.0, 656, 0),))


@pytest.mark.parametrize(("focus", "x"), [(0.0, 0), (1.0, 1312), (0.25, 176)])
def test_focus_moves_box_and_stays_inside_frame(focus, x):
    p = crop_plan(WIDE, SHORTS, [(0.0, focus)])
    assert (p.keys[0].x, p.w) == (x, 608)


def test_same_aspect_keeps_whole_frame():
    p = crop_plan(GOOD, SHORTS)
    assert (p.keys[0].x, p.keys[0].y, p.w, p.h) == (0, 0, 1080, 1920)


def test_narrower_source_cuts_height_centred():
    p = crop_plan(replace(GOOD, width=1080, height=2400), SHORTS)
    assert (p.keys[0].x, p.keys[0].y, p.w, p.h) == (0, 240, 1080, 1920)


def test_odd_source_gives_even_box():
    p = crop_plan(replace(GOOD, width=1281, height=721), SHORTS)
    assert p.w % 2 == 0 and p.h % 2 == 0
    assert p.keys[0].x + p.w <= 1281 and p.keys[0].y + p.h <= 721


def test_no_video_raises():
    with pytest.raises(ValueError):
        crop_plan(replace(GOOD, width=None, height=None), SHORTS)


def test_several_keys_give_one_crop_key_each():
    p = crop_plan(WIDE, SHORTS, [(0.0, 0.0), (2.5, 1.0), (12.0, 0.5)])
    assert [(k.t_s, k.x) for k in p.keys] == [(0.0, 0), (2.5, 1312), (12.0, 656)]


@pytest.mark.parametrize(
    "focus",
    [
        [],
        [(1.0, 0.5), (1.0, 0.6)],
        [(2.0, 0.5), (1.0, 0.6)],
        [(0.0, 1.5)],
        [(0.0, -0.1)],
        [(13.0, 0.5)],
        [(-1.0, 0.5)],
    ],
)
def test_bad_focus_keys_raise(focus):
    with pytest.raises(ValueError):
        crop_plan(WIDE, SHORTS, focus)
