from dataclasses import replace

import pytest
from test_export_qa_core import GOOD, SHORTS

from creator_skills.core.vertical import crop_plan
from creator_skills.domain import CropPlan

WIDE = replace(GOOD, width=1920, height=1080)


def test_landscape_to_vertical_takes_full_height_centred():
    assert crop_plan(WIDE, SHORTS) == CropPlan("a.mp4", x=656, y=0, w=608, h=1080, out_w=1080, out_h=1920)


@pytest.mark.parametrize(("focus", "x"), [(0.0, 0), (1.0, 1312), (-3, 0), (9, 1312), (0.25, 176)])
def test_focus_moves_box_and_stays_inside_frame(focus, x):
    p = crop_plan(WIDE, SHORTS, focus_x=focus)
    assert (p.x, p.w) == (x, 608)
    assert 0 <= p.x and p.x + p.w <= 1920


def test_same_aspect_keeps_whole_frame():
    p = crop_plan(GOOD, SHORTS)
    assert (p.x, p.y, p.w, p.h) == (0, 0, 1080, 1920)


def test_narrower_source_cuts_height_centred():
    p = crop_plan(replace(GOOD, width=1080, height=2400), SHORTS)
    assert (p.x, p.y, p.w, p.h) == (0, 240, 1080, 1920)


def test_odd_source_gives_even_box():
    p = crop_plan(replace(GOOD, width=1281, height=721), SHORTS)
    assert p.w % 2 == 0 and p.h % 2 == 0
    assert p.x + p.w <= 1281 and p.y + p.h <= 721


def test_no_video_raises():
    with pytest.raises(ValueError):
        crop_plan(replace(GOOD, width=None, height=None), SHORTS)
