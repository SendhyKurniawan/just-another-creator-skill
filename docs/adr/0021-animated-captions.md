# Animated captions: Word, core.animated_captions, adapters.animate, EffectCraft cue clips

Status: accepted (2026-12-21, COO)

## Facts checked
Run on this machine, 2026-12-21, `effectcraft-cli` 0.26.0 at `C:/Program Files/EffectCraft/`, ffmpeg 9.0.2 (full build, has libass). Builds on ADR 0006 (Cue, Captions, SRT read/write, `burn_in`) and ADR 0018 (AlphaInfo, Box, `adapters.alpha.probe/box`, `adapters.effects.build_template/render_template`), used as given. ffmpeg is not on PATH in every shell here; `CREATOR_SKILLS_FFMPEG` fixed it.
- `commands --filter text` lists: `layer.newText {text, box:[x,y,w,h], size, justify, ...}`, `layer.applyTextPreset {preset}`, `layer.addTextAnimator {properties:[...]}`, `layer.addTextSelector {kind: range|wiggly|expression}`, `text.presets`, `keys.set`, `prop.set`, `time.set`. `exec text.presets` returns 8 presets: `typewriter fadeUpCharacters bounceInWords trackingIn scramble blurIn jitter dropInLines`. `bounceInWords` = "words scale up from nothing with an overshoot, one after another".
- Headless text clip works in ONE `run --commands` file: `comp.new {width:1080,height:1920,frameRate:30,duration}`, `layer.newText`, `layer.applyTextPreset {preset:"bounceInWords"}`, `essential.setPrimary {comp}`, `essential.addProperty {comp,layer:1,path:"Text.Source Text",name:"Text"}`, `essential.exportTemplate {path}` gave a 82 KB `.ectemplate` with 1 control. `render --template T --values {"Text":"..."} --format prores --prores 4444 --channels rgba`: 60 frames in 1.6 s, `yuva444p12le`, 1080x1920.
- Trap: `essential.exportTemplate` fails ("add properties to Essential Graphics first") if no property was added; `edit`/`props` commands do not see a comp from an earlier process.
- The preset timing is fixed, not word-timed. 15-char text, comp 2 s: alpha bbox width 223 px at 0.15 s, 767 at 0.4 s, full at 1.0 s. Comp 4 s: full at 1.0 s again. So words pop over about the first second from the clip start, whatever the clip length. There is no parameter for per-word times on the preset. Per-word timing would need `layer.addTextAnimator` plus `addTextSelector range` plus keys; not tried.
- Layout: `layer.newText` with `position` leaves the text on one line (15 chars at size 120 filled x 0..1079: overflow). With `box:[60,1150,960,300]` and `justify:"center"` it wrapped to 3 lines, bbox x 120..963, y 1148..1382. Use `box`.
- ffmpeg `ass` filter (libass): text drawn on an opaque gray base, bbox x 252..773 (works for burn-in). On a transparent RGBA base (`color=c=black@0` + `format=rgba`, also `yuva444p10le`) the alpha stays 0 everywhere: libass draws no alpha there. A two-pass black/white matte (`ass` on a black and on a white base, alpha = 255 - (white - black), `alphamerge`) gave a bbox in one try but wrong frames in another; unresolved, so ASS to alpha clip is NOT proven.
- Safe zone numbers: Google Ads states a 1080x1920 "Safe Zone" for vertical ads, but only as a diagram image (https://support.google.com/google-ads/answer/9128498, read 2026-12-21); the numbers are not in the page text. Google's universal safe-zone PDF (https://services.google.com/fh/files/misc/universalsafezones-youtube.pdf) not opened. TikTok: no official pixel numbers found. Third party (reap.video, https://reap.video/blog/short-form-video-safe-zones, says "not official"): top ~15%, bottom 25 to 35%, left and right 10 to 15%. Other third-party pages give conflicting boxes (900x1400, 984x1500).

## Rules and numbers
- Safe zone, as fractions of the frame (so any size works): left 10%, right 15%, top 15%, bottom 25%. [3P] from reap.video, not an official figure; the right 15% covers the like/share column. Replace with Google's diagram numbers when someone reads the image. One constant block, `SAFE`, in core.
- Word times: SRT has only cue times. Each cue's time is split between its words in proportion to word length in characters plus 1 (the space). Even by chars, not speech. A cue with one word gets all of it. This is a guess at speech; it drifts on long pauses inside a cue (the user fixes it by splitting the cue).
- Visible: alpha bbox (clip) or pixel difference against the base video (burned) at cue mid-time is not empty and lies inside `SAFE`.
- Gap: if the gap before the next cue is over 0.2 s, the middle of the gap must be empty (the cue did not linger). Overlap of cue windows is the existing `timing` check from `subtitles-qa`, reused.
- Line length for 9:16 comes from `Target.caption_line_chars` (32 on 9:16 targets).

## Decision
- Domain: `Word(text: str, start_s: float, end_s: float)`, frozen, appended. Nothing else changes.
- `core.animated_captions` (pure):
  - `SAFE`, `GAP_S = 0.2`.
  - `words(cue: Cue) -> list[Word]`: the char-weighted split above.
  - `to_ass(caps: Captions, size: tuple[int, int], style: str) -> str`: the ASS text. `style` is `karaoke` (`\kf` colour sweep per word on the word times) or `pop` (each word hidden until its start, then `\t` scale 70 to 115 to 100 percent in 0.15 s). Margins come from `SAFE` (bottom margin has 1.5% of the width added so the outline stays inside). Font name is a field in the style block (Arial; shortcut).
  - `check_animated(caps: Captions, size: tuple[int, int], mid: Sequence[Box | None], gap: Sequence[Box | None]) -> Report`. Findings `visible` (every `mid` not None), `safe` (every `mid` inside `SAFE` of `size`), `lingers` (every `gap` is None), `overlap` (cue windows). Also `safe_box(size)`, `mid_times(caps)` and `gap_times(caps) -> list[tuple[int, float]]` (cue index and middle time of each gap over `GAP_S`; `gap` is aligned with it). Each names the worst cue and has a fix hint. `mid[i]` is the box at the middle of cue i; `gap[i]` the box in the middle of the gap after cue i (None entries for gaps of 0.2 s or less are skipped by the caller).
- `adapters.alpha` gains one function (ADR 0018 stays as given): `diff_box(video: Path, base: Path, at_s: float) -> Box | None`, the bbox of pixels that differ between a burned video and its source at one time (`blend=difference`, `bbox`). For an alpha clip the CLI keeps using `box`.
- `adapters.animate` (new, all I/O):
  - `burn(video: Path, ass_text: str, out: Path) -> Path` (adapters cannot import core, so the CLI passes `to_ass(...)` text in): writes the ASS to a temp dir (plain name, as `burn_in` does), runs the ffmpeg `ass` filter, `libx264`. Proven filter path.
  - `overlay(caps: Captions, out: Path, size: tuple[int, int], safe: Box, style: str = "pop") -> Path` (the CLI passes `safe_box(size)`): alpha clip. EffectCraft route: build the cue template once (`effects.build_template` cannot make it, because the layer is made, not taken from a built-in: this adapter writes its own `run --commands` file and runs it with `artcraft.run`, then uses `effects.render_template` per cue with `{"Text": cue text}`), render one ProRes 4444 clip per cue, then one ffmpeg call places every clip at its cue start over a clear base (`itsoffset`, `overlay`, `prores_ks 4444`). There is no ffmpeg alpha route (COO ruling): without EffectCraft `overlay` raises `ToolMissing` with a hint to use `burn`. Past about 20 cues it may be slow (`shortcut:` comment in code, no chunking).
  - Style limit of the EffectCraft route: only `pop` (preset `bounceInWords`, about 1 s of pop from the cue start, not on word times). `karaoke` and exact word times are ASS only, so only on `burn`. `overlay` with `karaoke` raises `ValueError` with that message.
- CLI, appended to `cli.py`:
  - `captions-animate SRT --target NAME --out OUT [--video V] [--style pop|karaoke]`: lint the SRT first (`core.subtitles.lint`, fail exit 1), then with `--video` `burn`, without `overlay` at 1080x1920. Then QA as below. Exit 1 on any failed finding.
  - `captions-animate-qa FILE SRT [--base VIDEO]`: `probe`; for each cue `alpha.box` (clip) or `alpha.diff_box` with `--base` (burned) at mid-time and gap-middle; `check_animated`. Exit 0 pass, 1 fail, 2 bad input. Size comes from `probe`.
  - `doctor` gains `can_animated_captions` (ffmpeg for `burn`) and `can_animated_overlay` (EffectCraft too).
- Skill `skills/animated-captions`: what works for 9:16 (3 to 5 words on screen, one line or two, big, strong outline, above the bottom quarter), the two commands, which route for which output (burned: Shorts upload; alpha clip: drop on top in any editor), the word-timing guess and how to fix it (split the cue), the safe-zone caveat. Reuses `subtitle-cutting` for cutting and `artcraft` for the app.
- CI: ffmpeg only. Generated 1080x1920 gray base clip and a hand-made SRT; `burn` then `diff_box`: every cue visible, inside `SAFE`; a cue too far down fails `safe`; a clip with a cue left out fails `visible`; a cue that lingers into a gap fails `lingers`. `to_ass` and `words` are string and number tests. EffectCraft route: stub CLI (env override) that records its arguments, as in ADR 0018; the real engine is a manual `verify-creator-skills` step. No AI.

## Exception to ADR 0002 (COO, 2026-12-21)
Like ADR 0016, this skill has no ArtCraft-first/ffmpeg-fallback pair. `burn` is ffmpeg ASS only (karaoke and pop, word times exact to the split); the alpha `overlay` is EffectCraft only (pop only). Neither backend can do the other's job, so a fallback would change the output. Reasons are in the facts above.

## Rejected
- ASS or any ffmpeg route for the alpha clip: libass wrote no alpha on a transparent base (checked above); the black/white matte trick was unreliable. Dropped (COO ruling), not a floor.
- EffectCraft for karaoke or exact word times: the only text presets are fixed-time; a keyframed range selector might do it but is untried and large. Not in v1.
- Word times from audio (speech alignment): needs a model; no AI in CI, and a new dependency. An SRT with one word per cue gives exact times already.
- Adding word times to `Cue` or `Captions`: changes two accepted types for one skill; `Word` is derived on demand.
- A new `Target` field for the safe zone: a rule not published by any platform; one constant now, move to `platforms.json` when official numbers exist.
- One EffectCraft clip for the whole SRT: text is set by a template control per clip; many cues in one comp would need layer timing commands that depend on a current-time cursor (`time.set` then `layer.stretchInToTime`); untried.

## Consequences
Additive: one type, one core module, one new adapter module, one new function in `adapters.alpha`, two commands, one doctor flag. Depends on ADR 0018 landing first. Open doubts:
- The safe numbers are [3P]; Google's diagram was not readable. TikTok has none.
- Order against ADR 0002 ("ArtCraft first"): `burn` is ffmpeg only, because EffectCraft has no word-timed route; `overlay` is EffectCraft only. So no real backend pair yet.
- The pop is only about 1 s from the cue start, so on a cue under about 1.2 s the pop is cut short by the next clip; `visible` still passes.
- Mid-time sampling does not see a bounce overshoot past the safe box; the `safe` check uses the mid-time frame only.
- N cues means N renders and N overlay inputs; a 60-cue short is about 100 s of render at 1.6 s a clip plus one heavy ffmpeg call. Chunk by 20 if ffmpeg chokes.
- Font: `Arial` by name; Linux needs a font check.

## Floors for phase 2
Start after ADR 0018 merges.
1. Domain `Word`; `core.animated_captions` (`words`, `to_ass`, `check_animated`), tests first.
2. `adapters.alpha.diff_box` with generated base and burned fixtures.
3. `adapters.animate.burn` on real ffmpeg (fixture check: visible, safe).
4. `adapters.animate.overlay`: EffectCraft cue template and render against the stub CLI, then the ffmpeg placement step on real ffmpeg.
5. CLI commands, `doctor` flag, CLI tests; one manual run on real EffectCraft.
6. `skills/animated-captions`, glossary (Word, Karaoke, Safe zone), foundation rows, feature map in CLAUDE.md.
