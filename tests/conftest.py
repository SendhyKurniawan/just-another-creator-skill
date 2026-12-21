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


def _speech(out: Path, gaps: str, seconds: int) -> Path:
    # why: a tone with gaps stands in for speech with pauses; volume expression mutes the gap ranges
    tone = f"sine=frequency=440:sample_rate=48000,volume='if({gaps},0,1)':eval=frame"
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=10"]
    cmd += ["-f", "lavfi", "-i", tone, "-t", str(seconds), "-c:v", "libx264", "-pix_fmt", "yuv420p"]
    subprocess.run([*cmd, "-c:a", "aac", str(out)], check=True)
    return out


@pytest.fixture(scope="session")
def speech(tmp_path_factory) -> dict[str, Path]:
    d = tmp_path_factory.mktemp("speech")
    return {
        "gap": _speech(d / "gap.mp4", "between(t,1,2.5)", 4),
        "tail": _speech(d / "tail.mp4", "gte(t,1)", 3),
    }


def _still(out: Path, size: str, fmt: str) -> Path:
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc=size={size}:rate=1,format={fmt}"]
    subprocess.run([*cmd, "-frames:v", "1", str(out)], check=True)
    return out


@pytest.fixture(scope="session")
def stills(tmp_path_factory) -> dict[str, Path]:
    d = tmp_path_factory.mktemp("stills")
    return {
        "good": _still(d / "good.jpg", "1920x1080", "yuvj420p"),
        "png": _still(d / "png.png", "1280x720", "rgb24"),
        "square": _still(d / "square.png", "1000x1000", "rgb24"),
        "tiny": _still(d / "tiny.png", "320x180", "rgb24"),
        "wide": _still(d / "wide.png", "2000x800", "rgb24"),
        "gif": _still(d / "bad.gif", "1920x1080", "pal8"),
    }
