# Contributing

Thanks for helping. Issues and pull requests are welcome.

## Set up

```sh
git clone https://github.com/SendhyKurniawan/just-another-creator-skill
cd just-another-creator-skill
uv sync
uv run python tools/verify.py
```

`verify.py` runs lint, the layer check, every test on generated clips and a smoke run. It must pass before you open a PR. CI runs the same script on Ubuntu and Windows.

## Rules the checks enforce

| Rule | Checked by |
|---|---|
| Layers import only downward: `domain` → `core` → `adapters` → `cli` | `tests/test_layers.py` |
| Skills only call real `creator-skills` commands; frontmatter `name` = folder name | `tests/test_skills.py` |
| New comments start with `why:` or `shortcut:` | `tools/agent_checks.py` |
| `site/` matches a fresh build | `tests/test_site.py` |
| Tests use clips made at test time, never real footage, and no AI | review |

## Add a skill

1. Read [`docs/foundation.md`](docs/foundation.md). If you need a new type or change a module's interface, write an ADR in [`docs/adr/`](docs/adr/) first.
2. Put pure rules in `src/creator_skills/core/`, file and app I/O in `adapters/`, the command in `cli.py`.
3. Add tests that build their own fixture clips (see `tests/conftest.py`).
4. Write `skills/<name>/SKILL.md`: what good work is, and which `creator-skills` command proves it.
5. Add the skill to `SKILLS` in `tools/build_site.py`, run `uv run python tools/build_site.py`, and add a row to the README.

## Report a bug

Open an issue with the command you ran, its JSON output and `creator-skills doctor` output. Do not attach private footage: a short clip made with FFmpeg that shows the bug is best.
