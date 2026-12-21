import subprocess

import pytest
from conftest import FFMPEG
from test_render import BACKENDS

from creator_skills.adapters import audio, render
from creator_skills.core.cleanup import check_fix, plan_fix


@pytest.fixture(scope="module")
def noisy_video(voices, tmp_path_factory):
    out = tmp_path_factory.mktemp("cleanvid") / "noisy.mp4"
    cmd = [
        FFMPEG,
        "-v",
        "error",
        "-y",
        "-f",
        "lavfi",
        "-i",
        "testsrc=size=320x240:rate=10",
        "-i",
        str(voices["noisy"]),
    ]
    subprocess.run(
        [*cmd, "-t", "5", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(out)], check=True
    )
    return out


@pytest.mark.parametrize("backend", BACKENDS)
def test_clean_audio_drops_noise_and_keeps_speech(noisy_video, tmp_path, backend):
    before = audio.health(noisy_video)
    plan = plan_fix(before)
    assert plan.denoise
    out = render.clean_audio(noisy_video, plan, tmp_path / "out.mp4", backends=(backend,))
    report = check_fix(before, audio.health(out), plan)
    assert report.passed, report


def test_missing_input_raises(tmp_path):
    from creator_skills.domain import FixPlan

    with pytest.raises(FileNotFoundError):
        render.clean_audio(tmp_path / "nope.mp4", FixPlan(False, -90.0, None, False, 0.0), tmp_path / "o.mp4")
