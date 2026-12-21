# Rename to just-another-creator-skill; skills call the installed command

Status: accepted (2026-12-21). Changes the install part of ADR 0001.

## Decision
- The repo and the Python package are named `just-another-creator-skill`.
- The command stays `creator-skills` and the module stays `creator_skills`: short to type, and every skill and test already uses it.
- Users install once with `uv tool install git+https://github.com/SendhyKurniawan/just-another-creator-skill`. Skills call `creator-skills ...`, not `uvx creator-skills ...`.

## Why
`uvx creator-skills` asks PyPI for a package named `creator-skills`. We do not publish one, so it fails, or runs someone else's package if that name is ever taken.

## Rejected
Renaming the command too: a long name to type, and a change to all skills and tests for no user gain.
