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


def _voice(out: Path, noise: float = 0.0, hum_hz: int = 0, gain_db: float = -12, dc: float = 0.0) -> Path:
    # why: a tone gated half of every second stands in for speech with pauses; noise, hum, clipping and DC are added on top
    srcs = [
        f"sine=frequency=440:sample_rate=48000,volume='if(lt(mod(t,1),0.5),1,0)':eval=frame,volume={gain_db}dB"
    ]
    if noise:
        srcs.append(f"anoisesrc=amplitude={noise}:color=white:sample_rate=48000")
    if hum_hz:
        srcs.append(f"sine=frequency={hum_hz}:sample_rate=48000,volume=-30dB")
    cmd = [FFMPEG, "-v", "error", "-y"]
    for src in srcs:
        cmd += ["-f", "lavfi", "-t", "5", "-i", src]
    ins = "".join(f"[{i}]" for i in range(len(srcs)))
    graph = f"{ins}amix=inputs={len(srcs)}:normalize=0,dcshift=shift={dc}[o]"
    subprocess.run(
        [*cmd, "-filter_complex", graph, "-map", "[o]", "-ar", "48000", "-ac", "1", str(out)], check=True
    )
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
        "big": _still(d / "big.png", "3000x2000", "rgb24"),
        "tall": _still(d / "tall.png", "640x1000", "rgb24"),
    }


@pytest.fixture(scope="session")
def voices(tmp_path_factory) -> dict[str, Path]:
    d = tmp_path_factory.mktemp("voices")
    return {
        "clean": _voice(d / "clean.wav"),
        "noisy": _voice(d / "noisy.wav", noise=0.01),
        "hum50": _voice(d / "hum50.wav", hum_hz=50),
        "hum60": _voice(d / "hum60.wav", hum_hz=60),
        "clipped": _voice(d / "clipped.wav", gain_db=40),
        "dc": _voice(d / "dc.wav", dc=0.05),
    }


def _stem(out: Path, freq: int, volume: str) -> Path:
    # why: a tone with a volume expression stands in for a voice or music stem
    tone = f"sine=frequency={freq}:sample_rate=48000,volume='{volume}':eval=frame"
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", tone, "-t", "6", str(out)], check=True)
    return out


@pytest.fixture(scope="session")
def stems(tmp_path_factory) -> dict[str, Path]:
    d = tmp_path_factory.mktemp("stems")
    return {
        "voice": _stem(d / "voice.wav", 440, "if(between(t,2,4),0,1)"),
        "ducked": _stem(d / "ducked.wav", 220, "if(between(t,2,4),0.5,0.1)"),
        "flat": _stem(d / "flat.wav", 220, "0.5"),
    }


def alpha_clip(
    out: Path, plate: tuple[int, int, int, int] | None, *, codec: str = "prores", claim_only=False
):
    """640x360 two second clip: clear, then a coloured plate (x, y, w, h) from 0.5 s. claim_only = alpha format but opaque."""
    base = "color=c=black:s=640x360:r=10:d=2" if claim_only else "color=c=black@0:s=640x360:r=10:d=2"
    fmt = {"prores": "yuva444p10le", "vp9": "yuva420p", "h264": "yuv420p"}[codec]
    x, y, w, h = plate or (0, 0, 2, 2)
    graph = f"[0][1]overlay={x}:{y}:enable='gte(t,0.5)':format=auto,format={fmt}"
    if plate is None:
        graph = f"[0]format={fmt}"
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", f"{base},format={fmt}"]
    cmd += ["-f", "lavfi", "-i", f"color=c=0x428bff:s={w}x{h}:r=10:d=2,format={fmt}"]
    enc = {
        "prores": ["-c:v", "prores_ks", "-profile:v", "4444"],
        "vp9": ["-c:v", "libvpx-vp9"],
        "h264": ["-c:v", "libx264"],
    }
    subprocess.run([*cmd, "-filter_complex", graph, *enc[codec], "-pix_fmt", fmt, str(out)], check=True)
    return out


@pytest.fixture(scope="session")
def alpha_clips(tmp_path_factory) -> dict[str, Path]:
    d = tmp_path_factory.mktemp("alpha")
    made = {
        "good": alpha_clip(d / "good.mov", (47, 262, 253, 50)),
        "wide": alpha_clip(d / "wide.mov", (0, 262, 425, 50)),
        "opaque": alpha_clip(d / "opaque.mov", (47, 262, 253, 50), claim_only=True),
        "h264": alpha_clip(d / "plain.mp4", None, codec="h264"),
    }
    try:
        made["webm"] = alpha_clip(d / "good.webm", (47, 262, 253, 50), codec="vp9")
    except subprocess.CalledProcessError:
        pass
    return made


def _wipe(out: Path, secs: float, start: float) -> Path:
    # why: alpha ramps 0 to 255 from `start` over 1 s, so the screen is fully covered 1 s after `start`
    a = f"clip(255*(T-{start}),0,255)"
    src = f"color=c=red:s=160x90:r=30:d={secs},format=rgba,geq=r=255:g=0:b=0:a='{a}'"
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", src, "-c:v", "prores_ks", "-profile:v", "4444"]
    subprocess.run([*cmd, "-pix_fmt", "yuva444p10le", str(out)], check=True)
    return out


@pytest.fixture(scope="session")
def stingers(tmp_path_factory) -> dict[str, Path]:
    d = tmp_path_factory.mktemp("stingers")
    return {"wipe": _wipe(d / "wipe.mov", 1.5, 0.0), "late": _wipe(d / "late.mov", 1.5, 0.25)}


def _loop(out: Path, src: str, secs: int) -> Path:
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", src, "-t", str(secs), "-pix_fmt", "yuv420p"]
    subprocess.run([*cmd, str(out)], check=True)
    return out


@pytest.fixture(scope="session")
def loops(tmp_path_factory) -> dict[str, Path]:
    d = tmp_path_factory.mktemp("loops")
    # why: a 2 s scroll period shown for exactly 10 s loops; for 9.3 s it jumps at the seam
    return {
        "seamless": _loop(
            d / "seamless.mp4",
            "color=c=black:s=320x180:r=10,geq=lum='128+100*sin(2*PI*T/2+X/20)':cb=128:cr=128",
            10,
        ),
        "jump": _loop(
            d / "jump.mp4",
            "color=c=black:s=320x180:r=10,geq=lum='128+100*sin(2*PI*T/2+X/20)':cb=128:cr=128",
            9,
        ),
    }


def _still_clip(out: Path) -> Path:
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x202020:size=640x360:rate=10:d=4"]
    subprocess.run([*cmd, "-pix_fmt", "yuv420p", str(out)], check=True)
    return out


@pytest.fixture(scope="session")
def blocks(tmp_path_factory):
    d = tmp_path_factory.mktemp("blocks")
    bg = "color=c=0x202020:size=640x360:rate=10:d=6"
    still = _still_clip(d / "still.mp4")
    out = d / "moving.mp4"
    cmd = [
        FFMPEG,
        "-v",
        "error",
        "-y",
        "-f",
        "lavfi",
        "-i",
        bg,
        "-f",
        "lavfi",
        "-i",
        "color=c=red:size=80x80:rate=10:d=6",
    ]
    cmd += ["-filter_complex", "[0][1]overlay=x='t*90':y=140", "-pix_fmt", "yuv420p", str(out)]
    subprocess.run(cmd, check=True)
    return {"moving": out, "still": still}


@pytest.fixture(scope="module")
def shot_blocks(tmp_path_factory):
    # why: flat blocks of very different brightness; hues of equal brightness score too low for the scene filter
    out = tmp_path_factory.mktemp("scenes") / "blocks.mp4"
    srcs = [("black", 2), ("white", 3), ("gray", 3)]
    args = [FFMPEG, "-v", "error", "-y"]
    for colour, secs in srcs:
        args += ["-f", "lavfi", "-i", f"color={colour}:s=320x180:r=25:d={secs}"]
    args += ["-filter_complex", "[0][1][2]concat=n=3:v=1:a=0", "-pix_fmt", "yuv420p", str(out)]
    subprocess.run(args, check=True)
    return out
