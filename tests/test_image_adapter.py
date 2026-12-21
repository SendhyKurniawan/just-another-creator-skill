import subprocess

import pytest
from conftest import FFMPEG

from creator_skills.adapters import image, tools


def _img(out, fmt):
    subprocess.run(
        [
            FFMPEG,
            "-v",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=red:size=64x48,format={fmt}",
            "-frames:v",
            "1",
            str(out),
        ],
        check=True,
    )
    return out


@pytest.mark.parametrize(
    "name,pix,fmt,alpha",
    [
        ("a.png", "rgba", "png", True),
        ("b.png", "rgb24", "png", False),
        ("c.jpg", "yuvj420p", "jpeg", False),
    ],
)
def test_probe_reads_size_format_alpha(tmp_path, name, pix, fmt, alpha):
    info = image.probe(_img(tmp_path / name, pix))
    assert (info.width, info.height, info.format, info.has_alpha) == (64, 48, fmt, alpha)
    assert info.size_bytes > 0


def test_probe_rejects_non_image(tmp_path):
    bad = tmp_path / "x.png"
    bad.write_text("nope")
    with pytest.raises(tools.ToolFailed):
        image.probe(bad)
