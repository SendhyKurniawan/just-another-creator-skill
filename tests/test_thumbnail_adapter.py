import pytest

from creator_skills.adapters import artcraft, image, thumbnail, tools


@pytest.mark.parametrize(
    "backend",
    [
        "ffmpeg",
        pytest.param(
            "photocraft",
            marks=pytest.mark.skipif(artcraft.cli("photocraft") is None, reason="PhotoCraft not installed"),
        ),
    ],
)
@pytest.mark.parametrize("name", ["jpg", "png"])
def test_build_crops_and_scales(stills, tmp_path, backend, name):
    out = thumbnail.build(
        stills["wide"], tmp_path / f"o.{name}", (289, 0, 1422, 800), (1280, 720), (backend,)
    )
    info = image.probe(out)
    assert (info.width, info.height) == (1280, 720)
    assert info.format == ("jpeg" if name == "jpg" else "png")


def test_missing_source_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        thumbnail.build(tmp_path / "no.png", tmp_path / "o.jpg", (0, 0, 2, 2), (2, 2))


def test_bad_extension_raises(stills, tmp_path):
    with pytest.raises(ValueError):
        thumbnail.build(stills["wide"], tmp_path / "o.gif", (0, 0, 2, 2), (2, 2))


def test_no_backend_raises(stills, tmp_path):
    with pytest.raises(tools.ToolMissing):
        thumbnail.build(stills["wide"], tmp_path / "o.jpg", (0, 0, 2, 2), (2, 2), ())
