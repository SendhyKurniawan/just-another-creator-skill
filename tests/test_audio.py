import subprocess

import pytest
from conftest import FFMPEG

from creator_skills.adapters import audio, specs, tools
from creator_skills.core.ducking import check_ducking
from creator_skills.core.loudness_qa import check_loudness


@pytest.fixture(scope="module")
def hot(tmp_path_factory):
    out = tmp_path_factory.mktemp("audio") / "hot.wav"
    src = "sine=frequency=1000:sample_rate=48000,volume=20dB"
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", src, "-t", "3", str(out)], check=True)
    return out


def test_measure_reads_the_sine(clips):
    info = audio.measure(clips["good"])
    assert -24 < info.integrated_lufs < -18 and info.true_peak_db < -10


def test_quiet_clip_fixed_to_pass(clips, tmp_path):
    t = specs.target("tiktok")
    assert not check_loudness(audio.measure(clips["good"]), t).passed
    fixed = audio.normalize(clips["good"], t, tmp_path / "fixed.mp4")
    assert check_loudness(audio.measure(fixed), t).passed


def test_hot_wav_fails_peak_then_fixes(hot, tmp_path):
    t = specs.target("youtube-shorts")
    failed = {f.check for f in check_loudness(audio.measure(hot), t).findings if not f.ok}
    assert "true_peak" in failed
    assert check_loudness(audio.measure(audio.normalize(hot, t, tmp_path / "hot.m4a")), t).passed


def test_no_audio_is_a_clear_failure(clips):
    with pytest.raises(tools.ToolFailed):
        audio.measure(clips["noaudio"])


def test_silence_is_floored_not_inf():
    log = '{\n"input_i" : "-inf",\n"input_tp" : "-inf",\n"input_lra" : "0.00",\n"input_thresh" : "-70.00"\n}'
    assert audio.parse_loudnorm(log)["input_i"] == audio.FLOOR_DB


def test_silences_finds_the_gap(speech):
    (gap,) = audio.silences(speech["gap"])
    assert (round(gap.start_s, 1), round(gap.end_s, 1)) == (1.0, 2.5)


def test_open_silence_ends_at_duration(speech):
    (tail,) = audio.silences(speech["tail"])
    assert round(tail.start_s, 1) == 1.0 and round(tail.end_s, 1) == 3.0


def test_min_s_ignores_short_gaps(speech):
    assert audio.silences(speech["gap"], min_s=2.0) == []


def test_silences_no_audio_is_a_clear_failure(clips):
    with pytest.raises(tools.ToolFailed):
        audio.silences(clips["noaudio"])


def test_levels_follow_the_volume(stems):
    lv = audio.levels(stems["voice"])
    assert abs(len(lv.rms_db) - 60) <= 1
    assert lv.rms_db[10] > -30 and lv.rms_db[30] == audio.FLOOR_DB


def test_levels_no_audio_is_a_clear_failure(clips):
    with pytest.raises(tools.ToolFailed, match="no audio"):
        audio.levels(clips["noaudio"])


def test_duck_puts_flat_music_under_the_voice(stems, tmp_path):
    out = audio.duck(stems["voice"], stems["flat"], tmp_path / "d.wav")
    r = check_ducking(audio.levels(stems["voice"]), audio.levels(out))
    assert r.passed
    assert not check_ducking(audio.levels(stems["voice"]), audio.levels(stems["flat"])).passed
