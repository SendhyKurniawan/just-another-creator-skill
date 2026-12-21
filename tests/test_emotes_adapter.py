import subprocess

import pytest
from conftest import FFMPEG

from creator_skills.adapters import artcraft, emotes, image, tools


@pytest.fixture(scope="module")
def src(tmp_path_factory):
    out = tmp_path_factory.mktemp("src") / "star.png"
    # why: half-transparent red proves alpha survives scaling
    vf = "color=red@0.5:size=256x256,format=rgba"
    subprocess.run(
        [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", vf, "-frames:v", "1", str(out)], check=True
    )
    return out


def test_kinds_load():
    k = emotes.load_kinds()
    assert k["twitch-emote"].sizes == (112, 56, 28) and k["twitch-badge"].sizes == (72, 36, 18)


def test_ffmpeg_build_sizes_alpha(src, tmp_path):
    made = emotes.build(src, emotes.load_kinds()["twitch-emote"], tmp_path / "o", backends=("ffmpeg",))
    infos = [image.probe(p) for p in made]
    assert [(i.width, i.height, i.format, i.has_alpha) for i in infos] == [
        (s, s, "png", True) for s in (112, 56, 28)
    ]
    assert [p.name for p in made] == ["star-112.png", "star-56.png", "star-28.png"]


def test_find_set_by_suffix(src, tmp_path):
    emotes.build(src, emotes.load_kinds()["twitch-badge"], tmp_path, backends=("ffmpeg",))
    (tmp_path / "other.png").write_bytes(b"x")
    assert sorted(emotes.find_set(tmp_path, emotes.load_kinds()["twitch-badge"])) == [18, 36, 72]


def test_missing_source(tmp_path):
    with pytest.raises(FileNotFoundError):
        emotes.build(tmp_path / "no.png", emotes.load_kinds()["twitch-emote"], tmp_path)


@pytest.mark.skipif(artcraft.cli("photocraft") is None, reason="PhotoCraft not installed")
def test_photocraft_build_sizes_alpha(src, tmp_path):
    made = emotes.build(src, emotes.load_kinds()["twitch-emote"], tmp_path / "o", backends=("photocraft",))
    infos = [image.probe(p) for p in made]
    assert [(i.width, i.height, i.format, i.has_alpha) for i in infos] == [
        (s, s, "png", True) for s in (112, 56, 28)
    ]


def test_no_backend_raises_toolmissing(src, tmp_path, monkeypatch):
    monkeypatch.setenv("CREATOR_SKILLS_FFMPEG", str(tmp_path / "none"))
    with pytest.raises(tools.ToolMissing):
        emotes.build(src, emotes.load_kinds()["twitch-emote"], tmp_path / "o", backends=("ffmpeg",))
