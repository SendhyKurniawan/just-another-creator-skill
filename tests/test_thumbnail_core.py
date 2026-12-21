import pytest

from creator_skills.core.thumbnail import MAX_BYTES, check_thumbnail, crop_box, output_size
from creator_skills.domain import ImageInfo


def info(w=1920, h=1080, fmt="jpeg", size=1000):
    return ImageInfo("t.jpg", w, h, fmt, False, size)


def failed(r):
    return [f.check for f in r.findings if not f.ok]


def test_good_video_thumbnail_passes():
    assert check_thumbnail(info()).passed


@pytest.mark.parametrize(
    "kw,kind,bad",
    [
        ({"fmt": "gif"}, "video", ["format"]),
        ({"w": 1000, "h": 1000}, "video", ["ratio"]),
        ({"w": 320, "h": 180}, "video", ["min_size"]),
        ({"size": MAX_BYTES + 1}, "video", ["file_size"]),
        ({"w": 1080, "h": 1920}, "video", ["ratio"]),
        ({"w": 1080, "h": 1920}, "shorts", []),
        ({"w": 270, "h": 480}, "shorts", ["min_size"]),
        ({"w": 1000, "h": 1000}, "podcast", []),
    ],
)
def test_findings(kw, kind, bad):
    assert failed(check_thumbnail(info(**kw), kind)) == bad


def test_unknown_kind():
    with pytest.raises(KeyError):
        check_thumbnail(info(), "banner")


@pytest.mark.parametrize(
    "src,kind,focus,box",
    [
        ((2000, 800), "video", 0.5, (289, 0, 1422, 800)),
        ((1000, 1000), "video", 0.0, (0, 0, 1000, 562)),
        ((1000, 1000), "video", 1.0, (0, 438, 1000, 562)),
        ((1920, 1080), "video", 0.5, (0, 0, 1920, 1080)),
        ((1920, 1080), "shorts", 0.5, (657, 0, 606, 1080)),
        ((1920, 1080), "podcast", 0.5, (420, 0, 1080, 1080)),
    ],
)
def test_crop_box(src, kind, focus, box):
    assert crop_box(*src, kind, focus) == box


def test_crop_box_rejects_bad_focus():
    with pytest.raises(ValueError):
        crop_box(100, 100, "video", 2)


def test_output_size():
    assert output_size("video") == (1920, 1080)
    assert output_size("shorts") == (1080, 1920)
    assert output_size("video", 1281) == (1280, 720)
