import pytest

from creator_skills.adapters.channel_art import load_kinds
from creator_skills.core.channel_art import check_art, crop_box, output_size, safe_box
from creator_skills.domain import ImageInfo

K = load_kinds()
YT, PANEL, TB = K["youtube-banner"], K["twitch-panel"], K["twitch-banner"]


def img(w, h, fmt="jpeg", nbytes=1000):
    return ImageInfo("a.jpg", w, h, fmt, False, nbytes)


def failed(r):
    return [f.check for f in r.findings if not f.ok]


def test_good_banner_passes():
    r = check_art(img(2560, 1440), YT)
    assert r.passed and r.target == "youtube-banner"


@pytest.mark.parametrize(
    ("info", "check"),
    [
        (img(2560, 1440, "gif"), "format"),
        (img(2560, 1000), "ratio"),
        (img(2048, 1152), "min_size"),
        (img(2560, 1440, nbytes=7 * 1048576), "file_size"),
    ],
)
def test_banner_findings(info, check):
    assert check in failed(check_art(info, YT))


def test_panel_exact_width_any_height():
    assert check_art(img(320, 900), PANEL).passed
    assert failed(check_art(img(300, 900), PANEL)) == ["exact_width"]


def test_crop_box_wide_and_tall():
    assert crop_box(3000, 2000, YT, 0.5) == (0, 157, 3000, 1686)
    assert crop_box(1000, 2000, YT, 0) == (0, 0, 1000, 562)
    assert crop_box(2000, 800, TB, 1.0) == (0, 0, 2000, 800)


def test_crop_box_panel_is_whole_image():
    assert crop_box(640, 1000, PANEL) == (0, 0, 640, 1000)


def test_crop_box_bad_focus():
    with pytest.raises(ValueError):
        crop_box(10, 10, YT, 2)


def test_output_size_no_upscale_and_panel_height():
    assert output_size((0, 0, 3000, 1688), YT) == (2560, 1440)
    assert output_size((0, 0, 1600, 900), YT) == (1600, 900)
    assert output_size((0, 0, 640, 1000), PANEL) == (320, 500)


def test_safe_box_centred():
    x, y, w, h = safe_box(2560, 1440, YT)
    assert (w, h) == (1546, 423) and x == (2560 - w) // 2 and y == (1440 - h) // 2
    assert safe_box(1200, 480, TB) is None
