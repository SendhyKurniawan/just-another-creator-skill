import pytest

from creator_skills.adapters import artcraft, probe, tools

BACKENDS = [
    "ffprobe",
    pytest.param(
        "filmcraft",
        marks=pytest.mark.skipif(artcraft.cli("filmcraft") is None, reason="FilmCraft not installed"),
    ),
]


@pytest.mark.parametrize("backend", BACKENDS)
def test_backend_reads_good_clip(clips, backend):
    info = probe.probe(clips["good"], backends=(backend,))
    assert (info.width, info.height, round(info.fps), info.video_codec, info.audio_codec) == (
        1080,
        1920,
        30,
        "h264",
        "aac",
    )
    assert info.duration_s == pytest.approx(2.0, abs=0.1)


@pytest.mark.parametrize("backend", BACKENDS)
def test_backend_sees_missing_audio(clips, backend):
    assert probe.probe(clips["noaudio"], backends=(backend,)).audio_codec is None


@pytest.mark.parametrize(
    "name,expected",
    [
        ("H.264 (High)", "h264"),
        ("HEVC", "hevc"),
        ("H.265", "hevc"),
        ("AAC", "aac"),
        ("aac", "aac"),
        (None, None),
    ],
)
def test_codec_names_normalized(name, expected):
    assert probe.codec_id(name) == expected


def test_no_backend_installed_raises_tool_missing(clips, monkeypatch):
    monkeypatch.setenv("CREATOR_SKILLS_FFPROBE", "nope")
    monkeypatch.setenv("CREATOR_SKILLS_FILMCRAFT_CLI", "nope")
    with pytest.raises(tools.ToolMissing):
        probe.probe(clips["good"])
