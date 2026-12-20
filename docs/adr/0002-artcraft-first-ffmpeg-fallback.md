# ArtCraft first, FFmpeg fallback

Status: accepted (2026-12-20)

## Decision
Adapters try the ArtCraft CLI (e.g. `filmcraft-cli probe`), then FFmpeg. Command names live only in adapters and are pinned to a tested ArtCraft release.

## Rejected
ArtCraft only: alpha app, would break users without it. FFmpeg only: loses the free-Adobe-alternative pitch.

## Consequences
Two code paths per adapter; CI tests the FFmpeg path, ArtCraft path tested locally and in a non-blocking smoke job.
