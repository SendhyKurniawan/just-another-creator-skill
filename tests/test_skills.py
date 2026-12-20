import re
from pathlib import Path

import pytest

from creator_skills.cli import _parser

SKILLS = sorted((Path(__file__).parent.parent / "skills").glob("*/SKILL.md"))
COMMANDS = set(_parser()._subparsers._group_actions[0].choices)


@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.parent.name)
def test_frontmatter_names_the_folder(path):
    head = path.read_text(encoding="utf-8").split("---")[1]
    assert re.search(rf"^name: {path.parent.name}$", head, re.MULTILINE)
    assert re.search(r"^description: .{40,}", head, re.MULTILINE)


@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.parent.name)
def test_skill_only_calls_real_commands(path):
    used = set(
        re.findall(
            r"(?:`|^|uvx )creator-skills ([a-z][a-z-]+)", path.read_text(encoding="utf-8"), re.MULTILINE
        )
    )
    assert used <= COMMANDS, f"unknown commands: {used - COMMANDS}"
