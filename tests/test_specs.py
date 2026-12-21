import json
from dataclasses import fields
from importlib.resources import files

from creator_skills.adapters import specs
from creator_skills.domain import Target


def test_vertical_targets_override_caption_width():
    assert specs.target("tiktok").caption_line_chars == 32
    assert specs.target("youtube-1080p").caption_line_chars == 42


def test_every_platform_key_is_a_target_field():
    raw = json.loads(files("creator_skills").joinpath("data/platforms.json").read_text(encoding="utf-8"))
    known = {f.name for f in fields(Target)}
    for name, d in raw.items():
        if not name.startswith("_"):
            assert set(d) <= known, f"{name}: unknown keys {set(d) - known}"
