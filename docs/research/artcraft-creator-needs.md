# ArtCraft creator needs and skill map

Date: 2026-12-21. Scope: what creators repeat and hate, mapped to what the four ArtCraft apps can do headless, and what a CI check (no AI, ADR 0003) can measure.

Method notes:
- App facts come from running `help` and `commands` on each installed CLI today (FilmCraft 0.21.x, PhotoCraft, VectorCraft, EffectCraft). Counts: FilmCraft 748 commands, PhotoCraft 1040, VectorCraft 1719, EffectCraft 766.
- Reddit blocks the research crawler, so Reddit/HN threads are NOT cited. Demand evidence is from forum/feature-request pages, tool reviews, Fiverr/Etsy listings and platform pages. Evidence is thinner than a Reddit sweep would give. Mark: [guess] = my inference, no source.
- Specs: official pages used where I could fetch them. Where only third-party pages exist, it is said. Platform specs drift: every spec in `platforms.json` should carry a `source_url` and `checked` date, and the skill should say "re-check at upload" (Reap, 2026, says safe zones change).
- Already built (not repeated): export-qa, loudness-qa, subtitle-cutting, shorts-vertical, highlight-reel.

---

## 1. Capability summary per app

### FilmCraft (video) - `filmcraft-cli.exe`
Headless: `exec <id> [k=v]`, `run script.jsonl` (ordered, waits on exports), `import`, `export --preset/--format/--range/--scale/--quality`, `render --seconds S --out f.png` (one frame to PNG), `probe`, `inspect`, `mcp`. `--bridge` drives the live app.
Key command groups (count): graphics 83, timeline 58, clip 57, sequence 51, edit 39, multicam 35, markers 33, captions 23, mixer 20, export 19, effects 16, transcript 14, masks 12, essentialSound 9, lumetri 8, lut 4, tts 7.
Commands that matter for skills:
- Cuts: `transcript.generate` (whisper-base model), `transcript.removePauses {minSeconds,keepSeconds}`, `transcript.removeFillers {fillers}`, `transcript.createCaptions {maxChars,lines,...}`, `clip.sceneEditDetection {sensitivity,minShot}`, `timeline.razor`, `clip.speedDuration`.
- Audio: `essentialSound.autoMatch {target lufs}`, `essentialSound.generateDucking` (music ducking), `essentialSound.setType`, `mixer.*`, `mixer.addInsert`.
- Captions: `captions.import/export/list/setStyle/split/merge/setTimes`, `file.exportMedia burnCaptions`.
- Markers: `markers.addChapter`, `markers.exportCsv`, `markers.addRange`.
- Graphics (titles, lower thirds inside the editor): `graphics.newText/newShape/newFromFile/set/align/setResponsiveTime`, `graphics.template.list/apply/controls/set/export/install` (motion graphics templates, `.fcgt`).
- Colour: `lumetri.applyPreset/setInputLut/setLook/applyMatch/exportCube`, `lut.import/list`.
- Exports: 45 built-in presets, incl. YouTube 1080p/4K, YouTube Shorts / TikTok / Reels 1080x1920, ProRes 4444 with Alpha, PNG/GIF/MP3/FLAC; `export.presets.save`.
GUI-only / limits: no silence-detect command found outside the transcript route (needs the whisper model; model download is a separate step: `transcript.downloadModel`) [guess: check whether the model is present on CI, so any CI check must not need it]. Live playback, trim monitor, multicam recording are interactive. No B-roll suggestion (that is AI).

### PhotoCraft (photo, thumbnails) - `photocraft-cli.exe`
Headless: `convert IN OUT`, `info FILE` (JSON: size, mode, depth, layer tree), `run FILE --cmd ID --params JSON --out F`, `batch --actions F --in DIR --out DIR --naming {name}{serial}`, `droplet`, `serve` (JSON lines), `mcp`.
Command groups: layer 237, filter 124, type 100, edit 81, image 67, file 64, select 36, paint 32, actions 31.
Commands that matter:
- Sizing: `image.imageSize`, `image.canvasSize`, `image.crop`, `image.trim`, `image.perspectiveCrop`.
- Cut-outs: `select.subject`, `layer.removeBackground {refine}` (adds a layer mask; model-based, so a CI check can only check the output has an alpha channel, not that the cut is good).
- Text: `type.*` (100 commands: fonts, warp, character style, `type.fonts` list, `type.replaceAllMissingFonts`).
- Batch/export: `file.export.layerCompsToFiles` (variants: layer comps = A/B variants), `file.export.artboardsToFiles`, `file.generate.imageAssets` (layer named "200% foo@2x.png", "48x48 icons/a.png8" exports sizes automatically), `file.export.quickExport`, `file.export.presets.*`, `file.saveACopy`, `file.export.saveForWebLegacy`.
- Polish: `filter.sharpen.*`, `filter.noise.reduceNoise`, `filter.blur.*`, `layer` styles (stroke/outline: `style.*`, 7 cmds).
GUI-only / limits: font availability is machine-dependent; PSD fidelity; AI selection quality cannot be judged headless.

### VectorCraft (vector assets) - `vectorcraft-cli.exe`
Headless: `run [--in F] --cmd ID --params JSON ... --export F --width/--height/--scale/--ppi/--background`, `convert IN OUT` (SVG, PDF, AI, PNG, JPG, GIF, WEBP, TIF, EPS, DXF, EMF, PSD ... 23 write formats), `commands`, `mcp` (with `--automation-write-root` to confine files).
Command groups: object 170, text 50, document 47, path 38, symbol 28, artboard 19, swatch 24, align 18, graphicStyle 18, library 18, variable 17 and dataset 12 (data-driven templates), imageTrace 13, recolor 5.
Commands that matter:
- Exports: `document.exportForScreens {folder, zip}` (multi-size, multi-format batch), `--width/--height` per raster, `--background transparent`.
- Brand: `swatch.*`, `recolor.apply/reduce/colors` (palette swaps), `graphicStyle.*`, `charStyle.*`, `paraStyle.*`.
- Templates: `variable.define/bind`, `dataset.new/set/import (CSV)/select` then export per dataset: one logo or panel template, many text variants (batch panels, lower-third plates, name cards).
- Shape ops: `object.pathfinder.*`, `object.path.offsetPath/outlineStroke/simplify`, `imageTrace.make/makeAndExpand` (bitmap to vector).
GUI-only / limits: image trace quality and artistic judgement; plug-in grants need a person.

### EffectCraft (motion graphics) - `effectcraft-cli.exe`
Headless: `info`, `exec <id> --params`, `run --commands FILE`, `props/get/set <comp> <layer> <path>`, `render --comp C --out F --format h264|hevc|av1|prores|webm|png|gif ... --channels rgba`, `render-frame --out f.png --transparent`, `render --template T.ectemplate --values V.json` (template instance with values), `script FILE.jsx` (After-Effects-style JS), `replay`, `bench`, `mcp`.
Command groups: layer 124, comp 33, keys 37, effect 25, essential 22, renderQueue 20, mask 18, camera 20, text 14, roto 14, anim 9.
Commands that matter:
- Text animation: `text.presets` (typewriter, fadeUpCharacters, bounceInWords, trackingIn, scramble ...), `layer.applyTextPreset`, `layer.addTextAnimator`.
- Layer animation: `anim.builtinPresets` / `anim.applyBuiltinPreset` (Transitions category: fadeIn/Out, wipes, sweeps ...), `anim.savePreset/applyPreset (.ecpreset)`, `keys.setEase`, `keys.wiggle`, `prop.setExpression`.
- Output: `render ... --format webm --webm-codec vp9 --channels rgba`, `--format prores --prores 4444`, `gif`, `png` sequence; `renderQueue.saveTemplate`; `file.checkOutput {path}`.
- Templates: `essential.*` (22 commands: Essential Graphics-like controls), `.ectemplate` + `--values V.json` (fill a name into a lower third without opening the app).
GUI-only / limits: no AI roto; GPU path optional; check `render` of alpha formats before promising stingers (VP9 alpha in OBS is reported flaky, see 4.3).

---

## 2. Tables per app

Evidence key: [P] official platform page, [F] forum or feature request, [R] tool review/market listing, [G] guess. Build size S = a few days, M = about a week, L = more than a week.

### 2.1 PhotoCraft (thumbnails, photo, channel art)

| Need | Evidence (URL, date) | Commands | CI check (measured) | Fallback | Size |
|---|---|---|---|---|---|
| Thumbnail QA per platform: 16:9, >=640 px wide (3840x2160 rec.), JPG/PNG, <=50 MB (Shorts 9:16, podcast 1:1) | [P] https://support.google.com/youtube/answer/72431 (fetched 2026-12) | `info`, `image.imageSize`, `file.saveACopy` | width, height, aspect, format, file size, colour mode | Pillow / ImageMagick `identify` | S |
| Thumbnail legibility at feed size: downscale to ~168x94 and measure text/background contrast; flag low contrast | WCAG thresholds 4.5:1 normal / 3:1 large https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html ; no thumbnail-specific demand source found; demand [G] | `run --cmd image.imageSize` then `render`, or measure in script | contrast ratio of text-colour vs. sampled background, min text height in px at 1280x720 | Pillow + numpy | M |
| Text safe zone on thumbnails (duration stamp covers bottom-right) | duration-stamp rule is common knowledge, official page not found [G] | `info` (layer bounds), `type.*` layer bounds | text layer bbox vs. forbidden corner rectangle | Pillow draw check on PNG | S |
| Banner / channel art: safe area, size, 6 MB limit | [P] https://support.google.com/youtube/answer/10456525 (via search 2026-12): upload min 2048x1152 (some locales say 2560x1440), 16:9, <=6 MB, keep text/logo in centre 1235x338. NOTE third-party guides say 1546x423, conflict: use official | `image.canvasSize`, `image.crop`, `info` | size, ratio, file size, text bbox inside safe box | Pillow | S |
| Multi-size export from one source (YT thumb, Twitch offline, X header, podcast 3000 sq) with one command | Product Hunt thread: "converting my final edits into various dimensions ... such a time suck" (undated, "2yr ago") https://www.producthunt.com/p/general/what-do-you-hate-the-most-when-it-comes-to-editing-your-videos-for-youtube-tiktok | `batch --actions`, `file.export.artboardsToFiles`, `file.generate.imageAssets` | every output has the exact pixels and size limit from `platforms.json` | ImageMagick `magick -resize -extent` | M |
| A/B thumbnail variants (up to 3 per video in Studio) from one PSD: layer comps to files, then name-check | [P] https://support.google.com/youtube/answer/16391400 (A/B test up to 3 titles/thumbnails, not Shorts, desktop Studio) | `file.export.layerCompsToFiles`, `layerComp.*` (14) | variants differ (pixel diff above a threshold) and each passes thumbnail QA | Pillow diff | M |
| Face cut-out with outline (the standard YouTuber look) | tool pages abound; direct complaint not found [G]. Mechanism exists: `layer.removeBackground` | `select.subject`, `layer.removeBackground`, `style.*` (stroke) | output has alpha, non-empty mask, edge not touching canvas, subject area share | rembg (AI) - not CI-able; CI only checks the result file | M |
| Podcast cover art: 1400-3000 sq, JPG/PNG, RGB; Spotify <=30 MB | [P] https://podcasters.apple.com/support/artwork-requirements ; Spotify https://support.spotify.com/ie/podcasters/article/creating-your-podcast-cover-art ; 500 KB / 72 dpi are host rules, not Apple's | `info`, `image.imageSize`, `convert` | square, 1400-3000 px, RGB mode, size | Pillow | S |
| Safe zone overlay check for vertical frames (captions hidden under UI) | Descript feature request, 17 votes, open since Aug 2022, comments Apr 2026, Nov 2025 https://feedback.descript.com/feature-requests/p/safe-area-when-creating-social-content ; numbers conflict between guides (bottom 300-460 px) https://reap.video/blog/short-form-video-safe-zones | `render --seconds` frame, `info` | text bbox vs. configured safe box per platform; [guess] numbers need a "source" field and warn "approximate" | Pillow on a rendered frame; ffmpeg `-vf crop` | M |
| Brand kit: palette and font check on a PSD (only brand colours, only brand fonts) | brand-kit features are standard in Canva/Venngage; demand evidence thin [G] | `type.fonts`, `info`, `swatches.*` | colours in image within delta E of kit; fonts used list | Pillow quantise | M |

### 2.2 VectorCraft (logos, icons, emotes, panels)

| Need | Evidence | Commands | CI check | Fallback | Size |
|---|---|---|---|---|---|
| Emote / badge export pack from one vector: Twitch 112/56/28, badges 72/36/18, Discord emoji, sticker 320x320 | Twitch: three emote sizes 28/56/112 PNG (third-party guides, official page not fetched; 404): https://developer.elgato.com/en/graphics/emotes (redirects to docs.elgato.com), https://streamer.guide/products/emote-resizer ; Badges 18/36/72 PNG, 25 KB each (third party; Elgato says 40 KB for all three) https://developer.elgato.com/en/graphics/badges ; Discord emoji 256 KiB https://docs.discord.com/developers/resources/emoji ; Discord sticker 320x320, 512 KB https://support.discord.com/hc/articles/360036479811 (via search) ; Open-source resizer exists = demand: https://github.com/Dartsgame974/Emotify | `run --export f.png --width 112` (transparent bg), `document.exportForScreens` | exact pixels, PNG with alpha, file size under limit, 60-frame cap (animated) | Inkscape `--export-width`, ImageMagick | S |
| Emote readability at 28 px (render small, check subject not mush: contrast and edge pixel count) | [G] no source, standard streamer advice | `run --export --width 28` | min opaque-pixel share, luminance contrast of outline vs. fill, not blank | Pillow | M |
| Price evidence for emote/badge/overlay work (market is paid) | Fiverr: emotes "from $5", premium full pack "from $275" https://fiverr.com/kong_vector/create-cool-animated-tiwtch-overlay-panel-facecam ; Etsy overlay packs $4-$31 https://www.etsy.com/listing/4381429809 ; asking prices only | n/a | n/a | n/a | n/a |
| Stream panels from a template (About, Rules, Schedule) with text variables | `variable.*` + `dataset.*` exist; demand: Fiverr "overlays and panels" gigs (above); direct complaint [G] | `variable.define/bind`, `dataset.import` CSV, `dataset.select`, `--export` | all panels same size, text fits (bbox inside plate), unique text | Inkscape + CSV script | M |
| Brand kit pack: logo in 3 colourways, light/dark, square/horizontal, icon-only; consistent filenames | [G]; Venngage/Orshot sell brand kits https://orshot.com/use-cases/t/auto-generate-youtube-thumbnails | `recolor.apply`, `swatch.*`, `document.exportForScreens` | colours in palette, no stray colours (`recolor.colors`), min logo size, margins | svgo + Inkscape | M |
| Recolour logo to the brand palette (palette lock) | `recolor.reduce/apply` | `recolor.colors`, `recolor.apply` | colours list = allowed set | Python SVG parse | S |
| Bitmap-to-vector (hand-drawn logo, sticker) | imageTrace commands exist; quality is a judgement | `imageTrace.makeAndExpand` | path count, node count cap, no tiny specks | potrace / Inkscape trace | S |
| SVG hygiene for web/overlays (outlined text, no embedded fonts, viewBox, size) | [G] | `convert --outline-text`, `object.path.simplify` | text elements = 0, file size, viewBox present | svgo | S |
| Social profile and sticker sets (avatar circle crop, safe margin) | [G] | `run`, `object.path.offsetPath` | subject inside the circle crop with margin | Pillow | S |

### 2.3 EffectCraft (motion graphics)

| Need | Evidence | Commands | CI check | Fallback | Size |
|---|---|---|---|---|---|
| Animated lower third from a template with name/title from CSV (batch) | EffectCraft supports `--template T.ectemplate --values V.json`; demand [G]; paid market: overlays packs on Fiverr/Etsy (above) | `render --template ... --values`, `essential.*` | frame at t=mid shows the text inside title-safe; duration; alpha present (`--channels rgba`) | ffmpeg drawtext + overlay | M |
| Stinger transition export with alpha for OBS | OBS forum: stinger needs alpha; WebM alpha unreliable, MOV qtrle works; MOV can be 300 MB+; transition point must match https://obsproject.com/forum/threads/stinger-transition-not-working.82917 ; https://obsproject.com/forum/threads/stinger-cutting-transition-short.78881 ; https://docs.elgato.com/obs/transitions/stinger-transitions | `render --format prores --prores 4444` or `webm --channels rgba` | has alpha, first/last frame fully opaque at the transition point (measure frame coverage), duration, file size cap | ffmpeg `-c:v qtrle` / `prores_ks -pix_fmt yuva444p10le` | M |
| Animated captions (word pop, karaoke) rendered as overlay | Premiere captions bug threads 2025: https://community.adobe.com/questions-729/latest-premiere-pro-update-has-ruined-captions-1621883 ; cue-QA is already built; this is styling | `text.presets`, `layer.applyTextPreset`, `render --channels rgba` | text inside safe zone at every cue, readable contrast, no overlap with next cue | ASS karaoke tags via ffmpeg | L |
| Subscribe / like button animation (alpha loop) | [G] very common, no source | `anim.applyBuiltinPreset`, `render --format webm --channels rgba` | loop length, alpha present, last frame equals first (loop seam diff) | ffmpeg / Lottie | S |
| Logo reveal / intro with brand logo from SVG | [G]; Fiverr "animated logo intro" gigs https://fiverr.com/in_creativity/design-this-awesome-stylish-animated-logo-video-intro | `file.import` (SVG), `anim.applyBuiltinPreset`, `render` | duration under limit (2-5 s [G]), logo bbox centred, final frame matches static logo (pixel diff) | ffmpeg zoompan | M |
| Alerts (follow/sub) as short alpha clips with text variable | Twitch alerts in Creator Camp course list https://www.twitch.tv/creatorcamp/en/paths/establish-your-brand/personal-branding ; [G] | `render --template --values` | duration, alpha, file size, text fits | ffmpeg | M |
| YouTube end-screen background (needs 25 s+ video; elements in last 5-20 s, up to 4) | [P] https://support.google.com/youtube/answer/6388789 | `render` | length >= 5 s, four element slots empty (frame areas free of busy content) [G] | ffmpeg | S |
| Animated emote / GIF export under size cap (Twitch 60 frames; Discord 256 KiB) | caps: sources above (Twitch third-party) | `render --format gif`, `render-frame` | frame count, GIF size, loop flag, 112 px | gifski / ffmpeg palettegen | S |
| Loop / seamless background for streams (BRB, starting soon) | [G] | `render --format h264/webm` | first-last frame diff, bitrate, size | ffmpeg | S |

### 2.4 FilmCraft (video gaps not yet built)

| Need | Evidence | Commands | CI check | Fallback | Size |
|---|---|---|---|---|---|
| Silence and filler-word cut (talking-head, podcast video) | Descript user: "editing is so time-consuming ... Descript making it faster to cut filler words" (Product Hunt, undated) https://www.producthunt.com/p/general/what-do-you-hate-the-most-when-it-comes-to-editing-your-videos-for-youtube-tiktok | `transcript.generate`, `transcript.removePauses`, `transcript.removeFillers` | silence-detect on fixture (generated tone + gaps): output has no silence above N s; duration shrink; no clipped word starts (boundary pad) | ffmpeg `silencedetect` + `atrim`/concat | M |
| Music ducking and loudness mix (voice over music) | Product Hunt: "optimize the sound", finding music (same URL); loudness-qa exists | `essentialSound.setType`, `essentialSound.generateDucking`, `essentialSound.autoMatch` | music RMS under speech by >= X dB while speech present (measure both stems from fixture) | ffmpeg `sidechaincompress` | M |
| YouTube chapters from markers | [P] https://support.google.com/youtube/answer/9884579: first stamp 00:00, >= 3 stamps, ascending, each >= 10 s | `markers.addChapter`, `markers.exportCsv` | stamps rule above, format `mm:ss`, within duration | plain Python | S |
| Platform aspect variants (16:9 -> 9:16, 1:1, 4:5) with the ONE shared edit | Product Hunt: reformatting per platform "a time suck"; Wade Clark: 1920x1080 to 1080x1920 + captions | `export --preset`, `sequence.settings` (shorts-vertical already does 9:16) | extend `vertical` with 1:1 / 4:5 targets; target exact pixels | ffmpeg crop/scale | S |
| End card + end screen safe layout (for the 5-20 s end screen) | [P] https://support.google.com/youtube/answer/6388789 | `graphics.newText/newShape`, `graphics.template.apply` | frame at end time has empty slots | ffmpeg | M |
| Colour consistency across clips (match camera A/B, apply LUT) | [G]; Product Hunt: "adjusting the light" | `lumetri.applyMatch`, `lut.import`, `lumetri.setInputLut` | mean luma and per-channel mean of the two clips within delta | ffmpeg `lut3d` / `colorbalance` | M |
| Scene-cut detection to flag jump cuts / shot length | `clip.sceneEditDetection` exists | `clip.sceneEditDetection` | shot count and min shot length on a generated clip with known cuts | ffmpeg `select='gt(scene,0.4)'` | S |
| Transitions: default cross-dissolve at cuts, audio crossfade | [G] | `trim.applyDefaultTransition` | duration unchanged, audio at cut has no click (sample jump below N) | ffmpeg `xfade` + `acrossfade` | M |
| B-roll insertion at cut list marks | Product Hunt: clip choice and B-roll decisions slow editors [G]. Mechanical part only: place cutaways | `clip.*`, `timeline.*`, `source.overwrite` | video length unchanged, audio continuous, cutaway within bounds | ffmpeg overlay | M |
| Captions beyond QA: burned-in style for vertical (margin above UI zone) | notes.md open item (no margin control); Descript request above | `captions.setStyle` | caption box y above bottom safe line | ffmpeg ASS `MarginV` | M |
| Intro / outro bumpers appended to every upload | [G] | `sequence`, `file.exportMedia` | first N s match bumper (frame diff), loudness equal | ffmpeg concat | S |
| Thumbnail frame picker (best frame with a face, sharp, not blurred) | [G] | `render --seconds S --out f.png` | sharpness (Laplacian variance), not black, not duplicate | ffmpeg `thumbnail` filter + Pillow | S |

---

## 3. Ranked top 15 skills to build next

Ranking = demand evidence x fits an app headless x checkable in CI. S/M/L as above.

| # | Skill | App(s) | One line why |
|---|---|---|---|
| 1 | `thumbnail-qa` (size, ratio, <= 50 MB, small-size text contrast, corner and safe zone) | PhotoCraft | Official spec page, every YouTuber needs it, all checks are pixel maths on a fixture image. S-M |
| 2 | `silence-cut` (pauses and filler cut with padding, QA on result) | FilmCraft | Strongest repeated edit pain (filler/silence), FilmCraft has both commands, ffmpeg `silencedetect` gives a CI check without the model. M |
| 3 | `emote-pack` (one vector to Twitch 112/56/28, badges 72/36/18, Discord emoji/sticker, size caps) | VectorCraft | Paid market (Fiverr $5-$275, Etsy), open-source resizers prove demand, check = exact pixels, alpha, file size. S |
| 4 | `chapters-qa` (markers to YouTube chapter list, rule check) | FilmCraft | Official rules are crisp (00:00, >=3, >=10 s), pure text check, very small. S |
| 5 | `banner-art` (channel banner + safe area, 6 MB, multi-platform headers) | PhotoCraft / VectorCraft | Official numbers (1235x338 vs. the 1546x423 third-party myth) make a checkable rule. S |
| 6 | `safe-zone-qa` (text and faces vs. platform UI, per platform, with source and date) | PhotoCraft + FilmCraft frame | Descript request: 17 votes, open since 2022, still active in 2026; numbers disagree between guides, a tested rule set with "approximate" labelling is the gap. M |
| 7 | `music-ducking` (voice vs. music level mix with `generateDucking`, check dB gap) | FilmCraft | FilmCraft has the command; loudness-qa is the sister skill; check = measure RMS gap per stem. M |
| 8 | `stinger-export` (alpha stinger for OBS: MOV qtrle/ProRes 4444, transition point, size cap) | EffectCraft | OBS forum is full of "not working" threads (alpha, WebM, size, transition point); check = alpha and frame coverage. M |
| 9 | `lower-third-batch` (name/title CSV to alpha clips or PNG plates) | EffectCraft + VectorCraft | `--template --values` and `dataset.import` exist; fits streams, podcasts and brand videos; check = text bbox in plate, alpha. M |
| 10 | `variant-pack` (A/B thumbnails from layer comps, differ + each passes QA) | PhotoCraft | YouTube A/B testing is official and limited to 3 variants; `layerComp` commands exist; check = pixel diff plus thumbnail-qa. M |
| 11 | `aspect-variants` (16:9 source to 9:16, 1:1, 4:5 exact pixels) | FilmCraft | Product Hunt "reformatting per platform = time suck"; extends shorts-vertical and `platforms.json`. S |
| 12 | `brand-kit` (logo colourways, palette lock, light/dark, exports) | VectorCraft | `recolor.*`, `swatch.*` give a palette check; sold as a paid design service on Fiverr. M |
| 13 | `panel-pack` (stream panels and social cards from a CSV template) | VectorCraft | `variable`/`dataset` commands exist; overlay/panel gigs are a paid market; check = size and text fit. M |
| 14 | `podcast-art` (cover 1400-3000 sq, RGB, size, episode art, and YouTube podcast 1:1) | PhotoCraft | Official Apple/Spotify specs; tiny, checks are file facts; good add-on for podcasters. S |
| 15 | `loop-and-emote-gif` (animated emote/BRB loops: frame count, size cap, seam diff) | EffectCraft | Twitch 60 frames, Discord 256 KiB; `render --format gif`; check = frame count and last-first diff. S |

Next after 15: subscribe-button animation, logo-reveal, animated captions (L), colour match, transitions, end-screen layout.

Build order suggestion [guess]: 4, 5, 14 (all tiny, spec-only; they also pressure-test the new image/vector adapter) then 1, 3, 2.

---

## 4. Risks, gaps and cautions

1. Spec drift and conflicts: YouTube banner official safe area is 1235x338, third-party guides say 1546x423; Twitch emote file limits conflict across third-party pages (25 KB / 100 KB / 512 KB / 1 MB); TikTok/Reels/Shorts overlay zones differ by source and are ad-oriented (Reap, 2026). Rule: `platforms.json` entries carry `source_url`, `checked`, and a confidence flag (official / third-party); skills print "re-check in the app".
2. Official Twitch emote and badge pages were not fetched (help.twitch.tv returned 404 and Creator Camp had no specs): verify these two before hard-coding.
3. Demand evidence for thumbnails, emotes and motion is mostly commercial (Fiverr/Etsy asks, tool pages, official feature requests), not complaint threads. Reddit was not reachable: before building 3, 8, 9, run a manual Reddit/Discord check (r/NewTubers, r/Twitch, r/Twitchstreamers, r/vtubertech, r/OBS) [guess: they will confirm].
4. AI parts (background removal, whisper transcript, face tracking) cannot be graded in CI; skills should check the output file only and keep model-dependent steps as "optional, not in CI".
5. Never ship check data from real thumbnails or faces; fixtures are generated (rectangles, text, tones).
6. Command names for all four apps stay in `adapters/` and `skills/artcraft` (ADR 0002/0005). PhotoCraft, VectorCraft and EffectCraft adapters do not exist yet (only FilmCraft is wired): an adapter ADR per app is the first step (new module interface = ADR + owner OK).

## 5. Source list (all URLs used)
- https://support.google.com/youtube/answer/72431 (thumbnails)
- https://support.google.com/youtube/answer/10456525 (channel branding, banner; via search snippet)
- https://support.google.com/youtube/answer/16391400 (A/B test titles and thumbnails)
- https://support.google.com/youtube/answer/9884579 (chapters)
- https://support.google.com/youtube/answer/6388789 (end screens, via search)
- https://podcasters.apple.com/support/artwork-requirements ; https://support.spotify.com/ie/podcasters/article/creating-your-podcast-cover-art
- https://docs.discord.com/developers/resources/emoji ; https://support.discord.com/hc/articles/360036479811
- https://developer.elgato.com/en/graphics/emotes ; https://developer.elgato.com/en/graphics/badges ; https://streamer.guide/products/emote-resizer ; https://github.com/Dartsgame974/Emotify
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://feedback.descript.com/feature-requests/p/safe-area-when-creating-social-content
- https://reap.video/blog/short-form-video-safe-zones ; https://adaptlypost.com/blog/social-media-safe-zones-2026-complete-guide ; https://nerdzap.com/tools/video-safe-zones/
- https://www.producthunt.com/p/general/what-do-you-hate-the-most-when-it-comes-to-editing-your-videos-for-youtube-tiktok
- https://obsproject.com/forum/threads/stinger-transition-not-working.82917 ; https://obsproject.com/forum/threads/stinger-cutting-transition-short.78881 ; https://docs.elgato.com/obs/transitions/stinger-transitions
- https://community.adobe.com/questions-729/latest-premiere-pro-update-has-ruined-captions-1621883 (Nov 2025)
- Fiverr/Etsy: https://fiverr.com/kong_vector/create-cool-animated-tiwtch-overlay-panel-facecam ; https://www.etsy.com/listing/4381429809
- Local app output: `filmcraft-cli commands`, `photocraft-cli commands`, `vectorcraft-cli commands`, `effectcraft-cli commands` (run 2026-12-21)
