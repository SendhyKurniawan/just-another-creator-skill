# One Python package run as uvx creator-skills

Status: accepted (2026-12-20)

## Decision
Skills call `uvx creator-skills <skill> ...` (repo dev: `uv run creator-skills`). One copy of the code, tested once.

## Rejected
Standalone scripts inside each skill folder: works after `npx skills add` without uv, but probe/report code would be copied into 5+ folders and drift.

## Consequences
Users need uv (common for agent users). Until PyPI: `uvx --from git+https://github.com/<owner>/creator-skills`.
