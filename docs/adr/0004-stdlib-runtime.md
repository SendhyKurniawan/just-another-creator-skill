# Runtime is stdlib only

Status: accepted (2026-12-20)

## Decision
The package has zero runtime dependencies; it shells out to ffprobe/ffmpeg/ArtCraft CLIs. Dev: pytest, ruff, static-ffmpeg (gives tests an ffmpeg binary).

## Rejected
ffmpeg-python / pydub: extra installs for users, little gain.

## Consequences
Parsing tool JSON by hand in adapters.
