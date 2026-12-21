# Chapters: Chapter, core.chapters, adapters.chapters

Status: accepted (2026-12-21)

## Decision
- Domain adds `Chapter(start_s, title)`.
- `adapters.chapters.read(path) -> list[Chapter]`: one `TIME TITLE` a line, the YouTube description format (`0:00 Intro`, `1:02:03 Q&A`), same time parser as cut lists; blank lines and lines without a leading time are skipped (descriptions hold other text). `write(chapters, out) -> Path`: `m:ss`, or `h:mm:ss` when the video is an hour or longer.
- `core.chapters.check_chapters(chapters, info: MediaInfo) -> Report`: first at 0:00, at least 3, times strictly rising, each chapter at least 10 s (the last one to the end of the video), every title non-empty, no time past the end. Rule numbers re-checked against https://support.google.com/youtube/answer/9884579 at build time.
- CLI `chapters-qa FILE --video VIDEO [--fix OUT]`: read, probe, check; `--fix` writes the normalised list (no reordering or retiming) and checks that file.

## Rejected
- Reading markers from a FilmCraft project: the skill tells the agent to export markers instead; an adapter can come later.
- Writing chapters into the video's metadata: YouTube reads the description, not the file.
- A `--target`: the rules are YouTube's only.

## Consequences
Additive only, owner OK 2026-12-21. No existing caller changes.
