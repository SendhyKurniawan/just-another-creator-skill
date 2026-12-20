import os
import subprocess
from pathlib import Path

import pytest
import static_ffmpeg.run

FFMPEG, FFPROBE = static_ffmpeg.run.get_or_fetch_platform_executables_else_raise()
os.environ.setdefault("CREATOR_SKILLS_FFPROBE", FFPROBE)
os.environ.setdefault("CREATOR_SKILLS_FFMPEG", FFMPEG)

CLIPS = {
    "good": "testsrc=size=1080x1920:rate=30",
    "fps15": "testsrc=size=1080x1920:rate=15",
    "landscape": "testsrc=size=1920x1080:rate=30",
}


def _make(out: Path, video: str, audio: bool) -> Path:
    args = [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", video]
    args += ["-f", "lavfi", "-i", "sine=frequency=440", "-c:a", "aac", "-shortest"] if audio else []
    subprocess.run([*args, "-t", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(out)], check=True)
    return out


@pytest.fixture(scope="session")
def clips(tmp_path_factory) -> dict[str, Path]:
    d = tmp_path_factory.mktemp("clips")
    made = {name: _make(d / f"{name}.mp4", src, audio=True) for name, src in CLIPS.items()}
    made["noaudio"] = _make(d / "noaudio.mp4", CLIPS["good"], audio=False)
    return made
