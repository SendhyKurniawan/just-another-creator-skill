import json
import re
from pathlib import Path

from creator_skills.adapters import tools
from creator_skills.domain import LoudnessInfo, Target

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
