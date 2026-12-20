# Control know-how in one artcraft skill, remade

Status: accepted (2026-12-20)

## Decision
One `skills/artcraft` skill (setup, MCP connect, live vs headless, ground rules, troubleshooting) and one `adapters/artcraft` module (install dirs, CLI names, ports) for FilmCraft, PhotoCraft, VectorCraft, EffectCraft. Remade in our own words from Vinciux99/artcraft-claude-skills (MIT); its copyright notice goes in THIRD_PARTY_NOTICES.md. Craft skills only say "drive the app with the artcraft skill".

## Rejected
Depend on the other plugin: users must install two packs and it can change under us. Repeat control steps in every craft skill: copies drift and hide the craft.

## Consequences
We keep the control layer small and pinned to a tested ArtCraft release; our effort goes into craft and checks.
