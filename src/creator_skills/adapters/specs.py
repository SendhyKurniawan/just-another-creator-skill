import json
from functools import cache
from importlib.resources import files

from creator_skills.domain import Target


@cache
def _data() -> dict:
    raw = json.loads(files("creator_skills").joinpath("data/platforms.json").read_text(encoding="utf-8"))
    return {k: v for k, v in raw.items() if not k.startswith("_")}


def names() -> list[str]:
    return sorted(_data())


def target(name: str) -> Target:
    if name not in _data():
        raise KeyError(f"unknown target {name!r}; known: {', '.join(names())}")
    d = _data()[name]
    return Target(
        name=name,
        width=d["width"],
        height=d["height"],
        fps=tuple(d["fps"]),
        max_duration_s=d["max_duration_s"],
        video_codecs=tuple(d["video_codecs"]),
        audio_codecs=tuple(d["audio_codecs"]),
        audio_required=d["audio_required"],
    )
