import json
from functools import cache
from importlib.resources import files

from creator_skills.domain import ArtKind


@cache
def load_kinds() -> dict[str, ArtKind]:
    raw = json.loads(files("creator_skills").joinpath("data/channel_art.json").read_text(encoding="utf-8"))
    return {
        k: ArtKind(
            k,
            v["width"],
            v["height"],
            v["min_width"],
            v["min_height"],
            v["max_bytes"],
            tuple(v["formats"]),
            tuple(v["safe"]) if v["safe"] else None,
            v["exact_width"],
        )
        for k, v in raw.items()
        if not k.startswith("_")
    }
