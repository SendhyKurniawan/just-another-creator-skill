# creator-skills

Tested agent skills for creator work (ArtCraft first, FFmpeg fallback). Verify everything: `uv run python tools/verify.py`.

## Layout
- `skills/<name>/SKILL.md`: the agent workflow. `artcraft` owns HOW to drive the apps; craft skills own WHAT good work is and never repeat control steps.
- `src/creator_skills/domain.py`: types. `core/`: pure rules. `adapters/`: all I/O (ArtCraft CLIs, ffprobe, platform data). `cli.py`: entry.
- `tests/`: generated fixture clips (`conftest.py`), never real footage.
- `docs/foundation.md`, `docs/adr/`, `GLOSSARY.md`: the design.

## Rules
| Rule | Enforced by |
|---|---|
| Layers import only downward: domain → core → adapters → cli | `tests/test_layers.py` |
| New comments only as `why:` or `shortcut:` | `tools/agent_checks.py` (hook + verify) |
| Skills only call real `creator-skills` commands; frontmatter name = folder | `tests/test_skills.py` |
| No owner-private words, paths or tools in the repo | `tests/test_no_private.py` (local `.private_terms`) |
| Every skill has a check that runs on generated fixtures, no AI in CI | prose (ADR 0003) |
| ArtCraft command names live only in `adapters/` and `skills/artcraft` | prose (ADR 0002, 0005) |
| Read docs/foundation.md before building a feature; run the foundation skill if the feature touches a module's interface | prose |
| A module's interface changes only with a new ADR and the COO's OK (owner not asked) | prose |
| No Claude credit in git: no Co-Authored-By or "Generated with" lines | prose |

## Feature map
| Feature | How a user reaches it | What proves it works |
|---|---|---|
| export-qa | `creator-skills export-qa FILE --target NAME`, `skills/export-qa` | `tests/test_cli.py`, `tests/test_export_qa_core.py` |
| loudness-qa | `creator-skills loudness-qa FILE --target NAME [--fix OUT]`, `skills/loudness-qa` | `tests/test_cli.py`, `tests/test_audio.py`, `tests/test_loudness_qa_core.py` |
| subtitle-cutting | `creator-skills subtitles-qa FILE.srt --target NAME [--fix OUT]`, `creator-skills burn-in VIDEO SRT --out OUT`, `skills/subtitle-cutting` | `tests/test_cli.py`, `tests/test_subtitles_core.py`, `tests/test_captions_adapter.py`, `tests/test_render.py`, `tests/test_specs.py` |
| shorts-vertical | `creator-skills vertical VIDEO --target NAME --out OUT [--focus F | --track FILE]`, `creator-skills track VIDEO --out FILE [--every S --max-speed V]`, `creator-skills track-qa FILE --max-speed V`, `skills/shorts-vertical` | `tests/test_cli.py`, `tests/test_vertical_core.py`, `tests/test_track_core.py`, `tests/test_cutlist_adapter.py`, `tests/test_frames_adapter.py`, `tests/test_render.py` |
| highlight-reel | `creator-skills reel VIDEO --cuts FILE --target NAME --out OUT`, `skills/highlight-reel` | `tests/test_cli.py`, `tests/test_reel_core.py`, `tests/test_cutlist_adapter.py`, `tests/test_render.py` |
| scenes | `creator-skills scenes VIDEO --out FILE [--threshold T --min-shot S]`, `skills/scenes` | `tests/test_cli.py`, `tests/test_scenes_core.py`, `tests/test_scenes_adapter.py` |
| chapters-qa | `creator-skills chapters-qa FILE --video VIDEO [--fix OUT]`, `skills/chapters-qa` | `tests/test_cli.py`, `tests/test_chapters_core.py`, `tests/test_chapters_adapter.py` |
| silence-cut | `creator-skills silence-cut VIDEO --out OUT [--min-pause S --keep S --noise DB]`, `creator-skills silence-qa FILE --max-pause S`, `skills/silence-cut` | `tests/test_cli.py`, `tests/test_silence_core.py`, `tests/test_audio.py`, `tests/test_render.py` |
| music-ducking-qa | `creator-skills ducking-qa VOICE MUSIC [--min-gap-db --min-recover-db --gate]`, `creator-skills duck VOICE MUSIC --out OUT [--ratio]`, `skills/music-ducking-qa` | `tests/test_cli.py`, `tests/test_ducking_core.py`, `tests/test_audio.py` |
| audio-cleanup-qa | `creator-skills cleanup-qa FILE [--max-floor DB --max-hum DB --fix OUT]`, `skills/audio-cleanup-qa` | `tests/test_cli.py`, `tests/test_cleanup_core.py`, `tests/test_cleanup_adapter.py`, `tests/test_cleanup_render.py` |
| thumbnail-pack | `creator-skills thumbnail-qa FILE [--kind K]`, `creator-skills thumbnail SRC --out OUT [--kind K --width N --focus F]`, `skills/thumbnail-pack` | `tests/test_cli.py`, `tests/test_thumbnail_core.py`, `tests/test_thumbnail_adapter.py`, `tests/test_image_adapter.py` |
| end-screen-and-outro-kit | `creator-skills end-screen-qa FILE --outro-start S`, `creator-skills end-screen-build VIDEO --out OUT [--seconds N]`, `skills/end-screen-and-outro-kit` | `tests/test_cli.py`, `tests/test_end_screen_core.py`, `tests/test_frames_adapter.py`, `tests/test_render.py` |
| emote-pack | `creator-skills emote-pack SOURCE --kind K --out DIR`, `creator-skills emote-qa DIR --kind K`, `skills/emote-pack` | `tests/test_cli.py`, `tests/test_emote_core.py`, `tests/test_emotes_adapter.py` |
| channel-art | `creator-skills channel-art-qa FILE --kind K`, `creator-skills channel-art SRC --kind K --out OUT [--focus F]`, `skills/channel-art` | `tests/test_cli.py`, `tests/test_channel_art_core.py`, `tests/test_channel_art_adapter.py` |
| lower-third-pack | `creator-skills lower-third --name N --title T --out OUT [--format F]`, `creator-skills lower-thirds CSV --out DIR [--format F]`, `creator-skills lower-third-qa FILE --empty FILE`, `skills/lower-third-pack` | `tests/test_cli.py`, `tests/test_lower_third_core.py`, `tests/test_alpha_adapter.py`, `tests/test_effects_adapter.py` |
| animated-captions | `creator-skills captions-animate SRT --target NAME --out OUT [--video V] [--style pop\|karaoke]`, `creator-skills captions-animate-qa FILE SRT [--base VIDEO]`, `skills/animated-captions` | `tests/test_cli.py`, `tests/test_animated_captions_core.py`, `tests/test_animate_adapter.py`, `tests/test_alpha_adapter.py` |
| stream-scenes-kit | `creator-skills stinger PRESET --out OUT [--color --seconds --point --format]`, `creator-skills stinger-qa FILE [--point S]`, `creator-skills scene KIND --text T --out OUT [--seconds --canvas]`, `creator-skills scene-qa FILE [--canvas WxH]`, `creator-skills alert NAME --out OUT [--format]`, `creator-skills alert-qa FILE --empty FILE`, `skills/stream-scenes-kit` | `tests/test_cli.py`, `tests/test_stream_scenes_core.py`, `tests/test_alpha_adapter.py`, `tests/test_frames_adapter.py`, `tests/test_stream_effects.py` |
| transcribe-moments | `creator-skills transcribe VIDEO --out F.json`, `creator-skills moments VIDEO --transcript F.json [--keywords A,B --window S --top N] --out M.json`, `creator-skills shape VIDEO --transcript F.json --moments M.json [--pick 1,3 --max S --target NAME] --out CUTS.txt`, `creator-skills reel ... --transcript F.json`, `skills/transcribe-moments` | `tests/test_cli.py`, `tests/test_moments_core.py`, `tests/test_shape_core.py`, `tests/test_transcript_adapter.py` |
| artcraft | `skills/artcraft`, `creator-skills doctor` | `tests/test_probe.py` (FilmCraft backend when installed) |
| website (GitHub Pages) | `site/`, built by `uv run python tools/build_site.py` from its `SKILLS` list; new or renamed skill = add it there and rebuild | `tests/test_site.py` |

## Agent skills

### Issue tracker

GitHub Issues on SendhyKurniawan/just-another-creator-skill, via `gh`. See `docs/agents/issue-tracker.md`.

### Triage labels

Default five labels (needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the root. See `docs/agents/domain.md`.
