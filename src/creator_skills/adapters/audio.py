import json
import re
from pathlib import Path

from creator_skills.adapters import probe, tools
from creator_skills.domain import Levels, LoudnessInfo, Segment, Target

# why: EBU R128 absolute gate; ffmpeg says -inf for silence, which is not valid JSON on output
FLOOR_DB = -70.0
ENCODERS = {"opus": "libopus"}


def _ffmpeg() -> Path:
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    return exe


def parse_loudnorm(log: str) -> dict[str, float]:
    """Last JSON block of an ffmpeg loudnorm log -> {'input_i': -21.05, ...}."""
    blocks = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", log)
    if not blocks:
        raise tools.ToolFailed("ffmpeg gave no loudness stats; does the file have an audio track?")
    raw = json.loads(blocks[-1])
    return {k: max(float(v), FLOOR_DB) for k, v in raw.items() if k.startswith("input_")}


def _stats(path: Path) -> dict[str, float]:
    if not path.is_file():
        raise FileNotFoundError(path)
    try:
        log = tools.run(
            _ffmpeg(),
            "-hide_banner",
            "-nostats",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-af",
            "loudnorm=print_format=json",
            "-f",
            "null",
            "-",
            stderr=True,
        )
    except tools.ToolFailed as e:
        if "matches no streams" in str(e):
            raise tools.ToolFailed(f"{path.name} has no audio track") from e
        raise
    return parse_loudnorm(log)


def measure(path: Path) -> LoudnessInfo:
    s = _stats(path)
    return LoudnessInfo(str(path), s["input_i"], s["input_tp"], s["input_lra"])


def normalize(path: Path, target: Target, out: Path) -> Path:
    """Two-pass linear loudnorm to the middle of the target window. Video is copied untouched."""
    s = _stats(path)
    low, high = target.loudness_lufs
    # why: aac encoding adds a little peak, so aim 0.5 dB under the limit
    tp = target.true_peak_max_db - 0.5
    # why: an LRA target below the input's LRA makes loudnorm drop linear mode and pump the mix
    lra = max(target.lra_max, s["input_lra"])
    af = (
        f"loudnorm=I={(low + high) / 2}:TP={tp}:LRA={lra}:linear=true:"
        f"measured_I={s['input_i']}:measured_TP={s['input_tp']}:"
        f"measured_LRA={s['input_lra']}:measured_thresh={s['input_thresh']}"
    )
    codec = target.audio_codecs[0]
    tools.run(
        _ffmpeg(),
        "-v",
        "error",
        "-y",
        "-i",
        str(path),
        "-map",
        "0:v?",
        "-map",
        "0:a:0",
        "-c:v",
        "copy",
        "-af",
        af,
        "-c:a",
        ENCODERS.get(codec, codec),
        "-b:a",
        "192k",
        "-ar",
        "48000",
        str(out),
    )
    return out


def silences(path: Path, noise_db: float = -35.0, min_s: float = 0.5) -> list[Segment]:
    """Silent ranges of the first audio track (ffmpeg silencedetect). One open at the end runs to the file's duration."""
    if not path.is_file():
        raise FileNotFoundError(path)
    try:
        log = tools.run(
            _ffmpeg(),
            "-hide_banner",
            "-nostats",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-af",
            f"silencedetect=noise={noise_db}dB:d={min_s}",
            "-f",
            "null",
            "-",
            stderr=True,
        )
    except tools.ToolFailed as e:
        if "matches no streams" in str(e):
            raise tools.ToolFailed(f"{path.name} has no audio track") from e
        raise
    starts = [max(float(m), 0.0) for m in re.findall(r"silence_start: (-?[\d.]+)", log)]
    ends = [float(m) for m in re.findall(r"silence_end: ([\d.]+)", log)]
    if len(starts) > len(ends):
        h, m, sec = re.search(r"Duration: (\d+):(\d+):([\d.]+)", log).groups()
        ends.append(int(h) * 3600 + int(m) * 60 + float(sec))
    return [Segment(a, b) for a, b in zip(starts, ends)]


def levels(path: Path, step_s: float = 0.1) -> Levels:
    """RMS (dBFS) of each step_s window of the first audio track. Silence is floored at FLOOR_DB."""
    if not path.is_file():
        raise FileNotFoundError(path)
    rate = 16000  # why: coarse is enough for 0.1 s windows and keeps ffmpeg fast on long stems
    af = (
        f"aresample={rate},asetnsamples=n={round(step_s * rate)}:p=0,"
        "astats=metadata=1:reset=1,ametadata=mode=print:key=lavfi.astats.Overall.RMS_level"
    )
    try:
        log = tools.run(
            _ffmpeg(), "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0", "-af", af, "-f", "null", "-",
            stderr=True,
        )  # fmt: skip
    except tools.ToolFailed as e:
        if "matches no streams" in str(e):
            raise tools.ToolFailed(f"{path.name} has no audio track") from e
        raise
    values = re.findall(r"lavfi\.astats\.Overall\.RMS_level=(\S+)", log)
    return Levels(str(path), step_s, tuple(max(float(v), FLOOR_DB) for v in values))


def duck(voice: Path, music: Path, out: Path, ratio: float = 8.0) -> Path:
    """The music stem, compressed whenever the voice stem is loud (ffmpeg sidechaincompress)."""
    for p in (voice, music):
        if not p.is_file():
            raise FileNotFoundError(p)
    # why: sidechaincompress can drop the tail of a stem; pad both inputs and cut to the music's length
    graph = f"[1:a:0]apad[m];[0:a:0]apad[v];[m][v]sidechaincompress=threshold=0.03:ratio={ratio}:attack=20:release=400[o]"
    tools.run(
        _ffmpeg(), "-v", "error", "-y", "-i", str(voice), "-i", str(music),
        "-filter_complex", graph, "-map", "[o]", "-t", str(probe.probe(music).duration_s), str(out),
    )  # fmt: skip
    return out
