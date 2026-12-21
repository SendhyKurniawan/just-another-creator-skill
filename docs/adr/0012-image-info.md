# Image info: ImageInfo and adapters.image.probe

Status: accepted (2026-12-21, COO; shared base for thumbnail-pack and emote-pack)

## Decision
- `ImageInfo(path, width, height, format, has_alpha, size_bytes)` in `domain`. `format` is one of png, jpeg, webp, gif, bmp.
- `adapters.image.probe(path) -> ImageInfo`: ffprobe `-show_streams`. Raises `FileNotFoundError`, `ToolMissing` (no ffprobe), `ToolFailed` (not an image: unknown codec or 0x0).
- `has_alpha` comes from the pixel format (rgba, ya, yuva, ...). Palette PNGs read as no alpha (shortcut, noted in code).

## Rejected
- PhotoCraft `info` first (ADR 0002 order): it gives width and height but no file format and no clear alpha flag, and it starts the image engine for a plain read. Image skills still render with PhotoCraft/VectorCraft.
- Reusing `MediaInfo`: fps and duration mean nothing for a still, and alpha is missing.

## Consequences
Additive: one type, one adapter module. No caller changes. Thumbnail and emote skills build their checks on it.
