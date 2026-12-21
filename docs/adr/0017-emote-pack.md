# Emote pack: one square image to a spec-correct emote or badge set

Status: accepted (2026-12-21, COO, emote cap changed to 1 MB)

## Spec facts (checked 2026-12-21)
- Official pages could not confirm a single number. https://www.twitch.tv/creatorcamp/en/paths/establish-your-brand/personal-branding only mentions emotes in passing (it does NOT state sizes or 25 KB, so the earlier research note was wrong on that). https://help.twitch.tv/s/article/emote-guidelines and https://help.twitch.tv/s/article/subscriber-badge-guide render only a loading shell to a fetcher (not readable here).
- Third-party agreement [3P]: emotes are three square PNGs, 112, 56, 28 px, transparent. Sources: https://streamemote.com/blog/twitch-emote-size-guide/ , https://www.imageresizers.net/twitch-emote-sizes , https://emoteresizer.net/blog/twitch-emote-size .
- Third-party conflict [3P]: static file limit is 1 MB in most sources, 25 KB in one. Animated: GIF, 60 frames, 1 MB (one source only).
- Badges 72/36/18 px [3P]: https://docs.elgato.com/en/graphics/badges . File limit unknown.
- YouTube membership emoji and Discord emoji: no official page read, no numbers. NOT included.

## Decision
- Data, not code, holds the numbers: `src/creator_skills/data/emotes.json`, kinds `twitch-emote` (sizes 112, 56, 28) and `twitch-badge` (72, 36, 18), `twitch-emote` with `max_bytes: 1048576` (1 MB, the figure most sources agree on; 25 KB was rejected as too strict, it fails art Twitch accepts) and `twitch-badge` with `max_bytes: 25600` (25 KB, commonly cited for sub badges). Both are flagged unconfirmed in the file and the skill; fix with an official link.
- Domain, appended at the end of `domain.py`: `EmoteKind(name: str, sizes: tuple[int, ...], max_bytes: int)`.
- `core/emote.py` (pure): `kinds() -> dict[str, EmoteKind]` is NOT here (data loading is adapter work); core has
  - `check_set(infos: dict[int, ImageInfo], kind: EmoteKind) -> Report`: one finding per check: `sizes` (exactly the kind's sizes present), `square` (each width == height == its size), `png` (format png), `alpha` (has_alpha on each), `bytes` (each size_bytes <= max_bytes, fix hint "reduce colours or simplify the art"). `Report.target` is the kind name.
  - `check_source(info: ImageInfo, kind: EmoteKind) -> Report`: `square`, `min-size` (width >= largest size), `alpha` (has_alpha).
- `adapters/emotes.py`: `load_kinds() -> dict[str, EmoteKind]` (reads emotes.json); `build(source: Path, kind: EmoteKind, out_dir: Path, backends=BACKENDS) -> list[Path]` writes `<stem>-<size>.png` per size, PhotoCraft first (`image.imageSize`, headless CLI found through the registry in `adapters/artcraft.py`), ffmpeg fallback (`scale=S:S:flags=lanczos,format=rgba`, `-frames:v 1`). A backend failing falls through, same pattern as `render._first_working`. Output stays PNG.
- Palette-PNG alpha shortcut of ADR 0012: not changed. The builder always writes RGBA, so probe reads alpha correctly on our own output. A user's palette PNG with transparency would read as no alpha and fail `alpha` with a clear fix hint (re-export as RGBA); acceptable.
- CLI `emote-pack SOURCE --kind twitch-emote|twitch-badge --out DIR`: probe source, `check_source` (fail = exit 1, nothing built), build, probe each output, `check_set`, print the Report as JSON, exit 0 only when passed. Exit 2 for a missing file or unknown kind.
- CLI `emote-qa DIR --kind NAME`: finds `*-<size>.png` files in DIR by the size in the file name stem suffix, probes them, `check_set`. Lets the user check hand-made sets.
- `doctor` gains no flag (PhotoCraft is already listed).
- Skill `skills/emote-pack`: when to use, source rules (square, at least 112, art that reads at 28 px: bold shapes, thick outlines, few colours, no thin text), the commands, how to read findings, optional live PhotoCraft/VectorCraft steps for cleanup (`layer.removeBackground`, `image.trim`) via the `artcraft` skill, a visual check of the 28 px output with a plain image read. Brand-new art is out of scope; this packages and checks.

## Rejected
- Animated GIF emotes: spec rules are only in one third-party source; not trivial in a CI-safe way. Later ADR.
- YouTube and Discord kinds: no official numbers read. Adding a kind is a data-only change later.
- A `--max-kb` option: the limit lives in data; one place to fix.
- Readability-at-28px metric (edge energy): research lists it, but a threshold would be a guess and not testable without real art. The skill does a visual read instead.
- Quantising with pngquant to meet the byte limit: new dependency; the finding tells the user what to do.
- Changing `probe` to read palette alpha: not needed (see Decision).

## Consequences
Additive: one type, one data file, one core module, one adapter module, two commands, one skill. No existing interface changes. Risk: both caps are third-party figures; confirm from the creator dashboard upload screen.
