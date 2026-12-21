# Round 2 summary: what creators do, mapped to all 7 ArtCraft apps (2026-12-21)

Built from creators' everyday tasks, not complaints. 224 tasks in 4 reports:
- film-effect.md: FilmCraft 30, EffectCraft 30
- photo-light.md: PhotoCraft 32, LightCraft 34
- vector-design.md: VectorCraft 31, DesignCraft 31
- pdf-business.md: PdfCraft 36

## Merged ranking (how common x app does it headless x checkable in CI)

### Every video or post
| # | Skill | App | Size |
|---|---|---|---|
| 1 | silence-and-filler-cut | FilmCraft (check: ffmpeg silencedetect) | M |
| 2 | thumbnail-pack (build, A/B variants, safe zone, QA) | PhotoCraft | M |
| 3 | social-export (one photo to carousel 4:5, story, Pinterest, web) | LightCraft, PhotoCraft | S-M |
| 4 | chapters-qa | FilmCraft | S |
| 5 | music-ducking-qa | FilmCraft | M |
| 6 | audio-cleanup-qa | FilmCraft | M |
| 7 | end-screen-and-outro-kit | FilmCraft, EffectCraft | S |
| 8 | lower-third-pack (from CSV) | EffectCraft | M |
| 9 | carousel-from-csv | DesignCraft, VectorCraft | M |
| 10 | animated-captions | EffectCraft | L |

### Every shoot or week
| # | Skill | App | Size |
|---|---|---|---|
| 11 | cull-pass | LightCraft | M |
| 12 | watermark-proofs | LightCraft | S |
| 13 | batch-edit (same look across a folder) | LightCraft | M |
| 14 | pdf-delivery-qa (email size, Etsy limits, hidden data) | PdfCraft | S |
| 15 | metadata-privacy (GPS strip, copyright) | LightCraft, PdfCraft | S |

### Once or per season (channel setup)
| # | Skill | App | Size |
|---|---|---|---|
| 16 | emote-pack (emotes + badges) | VectorCraft, PhotoCraft | S |
| 17 | channel-art (banner, panels, offline screen, podcast cover) | VectorCraft, PhotoCraft | S |
| 18 | stream-scenes-kit + stinger-export | EffectCraft | M |
| 19 | brand-kit | VectorCraft | M |

### Selling and business
| # | Skill | App | Size |
|---|---|---|---|
| 20 | pod-and-sticker-files (Printful rules, cut lines) | VectorCraft | M |
| 21 | print-ready-qa (bleed, PDF/X, KDP spine) | DesignCraft, PdfCraft | M-L |
| 22 | data-merge-batch (certificates, cards, per-brand copies) | DesignCraft | M |
| 23 | preset-pack-qa | LightCraft | M |
| 24 | media-kit | DesignCraft, PdfCraft | M |
| 25 | product-photo (white background, Etsy/Amazon) | PhotoCraft | M |
| 26 | pdf-accessible-qa | PdfCraft | M |
| 27 | course-lesson-export-qa | FilmCraft | S |

## What it means for the foundation
- adapters/artcraft.py knows 4 apps; DesignCraft, LightCraft, PdfCraft must be added.
- Only video types exist (MediaInfo). Image skills (2, 3, 16, 17) need an image info type + reader; PDF skills (14, 21, 24, 26) need a PDF info type + reader. Each = ADR + owner OK.
- FilmCraft-only skills (1, 4, 5, 6, 27) need no new adapter.

## Specs still to confirm on official pages
Twitch emote file size and badges (help page 404), Instagram/TikTok/Pinterest sizes (only third-party found), YouTube banner safe area, KDP interior numbers, IngramSpark (403), YouTube -14 LUFS (community-measured).
