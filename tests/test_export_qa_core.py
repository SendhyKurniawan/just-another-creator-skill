from dataclasses import replace

from creator_skills.core.export_qa import check_export
from creator_skills.domain import MediaInfo, Target

SHORTS = Target(
    name="youtube-shorts",
    width=1080,
    height=1920,
    fps=(24, 25, 29.97, 30, 50, 59.94, 60),
    max_duration_s=180,
    video_codecs=("h264", "hevc", "vp9", "av1"),
    audio_codecs=("aac", "opus"),
    audio_required=True,
)
GOOD = MediaInfo(
    path="a.mp4",
    width=1080,
    height=1920,
    fps=30.0,
    duration_s=12.0,
    video_codec="h264",
    audio_codec="aac",
    size_bytes=1000,
)


def failed(info):
    return {f.check for f in check_export(info, SHORTS).findings if not f.ok}


def test_good_file_passes():
    report = check_export(GOOD, SHORTS)
    assert report.passed
    assert report.target == "youtube-shorts"


def test_each_flaw_is_named():
    assert failed(replace(GOOD, width=1920, height=1080)) == {"resolution"}
    assert failed(replace(GOOD, fps=15.0)) == {"fps"}
    assert failed(replace(GOOD, duration_s=200.0)) == {"duration"}
    assert failed(replace(GOOD, video_codec="mpeg4")) == {"video_codec"}
    assert failed(replace(GOOD, audio_codec=None)) == {"audio"}
    assert failed(replace(GOOD, audio_codec="mp3")) == {"audio"}


def test_ntsc_rate_matches_its_listed_value():
    assert failed(replace(GOOD, fps=29.97003)) == set()


def test_no_video_stream_fails_video_checks():
    assert {"resolution", "fps", "video_codec"} <= failed(
        replace(GOOD, width=None, height=None, fps=None, video_codec=None)
    )


def test_audio_optional_target_accepts_silent_file():
    assert check_export(replace(GOOD, audio_codec=None), replace(SHORTS, audio_required=False)).passed


def test_failed_finding_has_fix_hint():
    (f,) = [f for f in check_export(replace(GOOD, fps=15.0), SHORTS).findings if not f.ok]
    assert f.fix and f.expected and f.actual == "15"
