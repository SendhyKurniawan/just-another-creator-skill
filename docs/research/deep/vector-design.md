# VectorCraft and DesignCraft: what creators do and need (round 2, task-based)

Date of research: 2026-12-21. Built from the workflow of a creator (one video, one stream, one product launch), not from complaints.
Round 1 baseline (not repeated): docs/research/artcraft-creator-needs.md.

## How I checked the apps
- Ran `vectorcraft-cli help`, `commands` (1719 commands) and `designcraft-cli help`, `commands`, `describe` (570 commands). Every command id below came from those catalogues (saved JSON, searched by keyword). `describe` was run on data.merge, file.exportBatch, file.exportPdf, preflight.run.
- VectorCraft headless entry points that matter: `vectorcraft-cli run --in F --cmd ID --params JSON --export OUT [--width N --ppi N --background transparent]`, `convert IN OUT`, `info FILE` (JSON: artboards, fonts, object counts), `thumbnail`. Readable: .ai .svg .pdf .eps .psd .cdr .afdesign .dxf and more. Writable: .svg .pdf .png .jpg .webp .tif .eps .dxf .psd .ai.
- DesignCraft headless entry points: `run --in F --cmd ID=JSON --export OUT --all-pages DIR`, `script`, `validate-pdf FILE --standard x4|x1a` (built-in PDF/X check), `thumbnail`. Reads/writes IDML, reads .indd.
- Key facts found in the catalogues: VectorCraft has variables + datasets (`dataset.import` from CSV; header prefixes `@Name` image, `#Name` visibility, `%Name` graph), `file.exportForScreens` / `assets.export` (multi-size export by asset), `document.exportPresets.list` (built-in "Logo Package", "Print-Ready PDF"), `document.preflight`, `cut.export` with `cut.marks` (Silhouette and Roland cutter files), `file.package`, `imageTrace.*`, `recolor.*`, `css.export`, `conceptVector.generate` (AI vector, not used in CI). DesignCraft has `data.merge` (returns `{records, pages, missingImages, oversetStories, warnings}`), `data.placeholder.add` with role text|image|qr|hyperlink, `object.qrCode`, `file.exportBatch` (layouts x versions: pdf/png/jpeg, bleed, marks, PDF/X), `layout.createAlternate` (one design, many sizes), `preflight.run`, `object.altText`, books (`book.*`), `toc.generate`, `file.exportEpub`, `file.exportPptx`, `file.exportHtml`, forms (`form.set`), IDML.
- Not tested: I did not run the commands on real files (task was research, no files outside the report). Param shapes come from the catalogue text. [guess] where a command's behaviour is only inferred from its label.

## Source rules used
Official page = marked OFFICIAL. Third-party guide = marked 3P and treated as a hint. Pages fetched 2026-12-21; most carry no publish date.

## Specs found (feed the CI checks)
| Spec | Value | Source |
|---|---|---|
| YouTube banner | at least 2560x1440 px. Safe area and file size NOT on the official page. 3P says safe area 1546x423, 6 MB. | OFFICIAL https://support.google.com/youtube/answer/12950272?hl=en ; 3P https://havecamerawilltravel.com/workflow/youtube-banner-size/ |
| Twitch emotes and badges | 28, 56, 112 px versions of one image; loyalty badges also 3 sizes. Official sizes for badges not listed (3P Elgato says 18/36/72). Max file size conflicts across 3P (25 KB vs 1 MB). Twitch help URL gave 404. | OFFICIAL https://www.twitch.tv/creatorcamp/en/paths/establish-your-brand/personal-branding ; 3P https://docs.elgato.com/en/graphics/badges |
| Twitch panels | auto-scaled to 320 px wide; social link icons PNG transparent, 25 KB max; offline banner 1080x720, 10 MB, GIF/JPG/PNG | OFFICIAL Creator Camp https://www.twitch.tv/creatorcamp/en/paths/establish-your-brand/personal-branding |
| Printful print files | PNG or JPEG only (no PDF/SVG on the design guide), sRGB, under 200 MB, max 20,000x20,000. DTG 150 dpi min, 300 recommended, transparent PNG, lines 5 px+. Stickers and paper 300 dpi. Embroidery: text 0.25 in+, lines 0.05 in+, up to 6 of 15 thread colours. | OFFICIAL https://www.printful.com/printful-design-guide |
| Printful alt page | says SVG max 20 MB, PNG/JPEG 100 MB (conflict with the 200 MB page; real conflict, check per product) | OFFICIAL search snippet https://help.printful.com/hc/en-us/articles/28491464259740 |
| Printify DTG canvas | 4500x5400 px (15x18 in at 300 dpi) | 3P/vendor https://printify.com/knowledge-hub/png-file-setup-for-tshirts/ |
| Die-cut stickers | CutContour spot-colour stroke, closed, no fill, not a compound path; bleed 3-5 mm; die-cut at least 5 pt from art; 300 dpi, sRGB | vendor pages https://cia.screenstepslive.com/a/1001546-file-preparation-print-cut-contour-stickers , https://help.fourthwall.com/create-and-sell-products/best-practices/stickers-best-practices |
| Etsy listing photos | at least 2000 px wide, first photo at least 635 px, under 1 MB can fail above; formats jpg gif png svg heic; transparent png shows black; sRGB | OFFICIAL https://help.etsy.com/hc/en-us/articles/115015663347-How-to-Add-Photos-to-Your-Listing |
| KDP ebook cover | 2560 px tall x 1600 px wide recommended | OFFICIAL KDP https://kdp.amazon.com/help?topicId=G200645690 (search result) |
| KDP paperback cover | one PDF with back+spine+front, 0.125 in bleed; spine = pages x 0.002252 in (white) or 0.0025 (cream); spine text only from 79-80 pages | OFFICIAL KDP https://kdp.amazon.com/help?topicId=G201953020 (search result) |
| Instagram carousel | 1080x1350 (4:5) most guides; first slide sets ratio; up to 20 slides (Aug 2024 per 3P). Instagram's own page not found. | 3P https://buffer.com/resources/instagram-image-size/ , https://www.decktopus.com/blog/instagram-carousel-size-dimensions |
| Stream scenes | Starting soon / BRB / offline screens 1920x1080 16:9 | 3P https://www.kapwing.com/resources/how-to-make-a-twitch-screen-starting-soon-brb-offline-screens/ |
| Apple Podcasts art | Official page lists artwork types (Show Cover required, Episode Art, Chapter Art, Channel Icon, ...) but sizes are on sub-pages that I did not open | OFFICIAL https://podcasters.apple.com/support/896-artwork-requirements |
| Discord emoji, Redbubble | official pages returned 403; not verified | n/a |

Market signals (3P, treat as soft):
- Etsy digital best sellers 2026: Canva/social media templates, media kits, planners, branding packs, wedding stationery. No verified sales rank exists. https://www.outfy.com/blog/top-selling-digital-products-on-etsy/ , https://smythmyke.github.io/BulkListingPro/blog/2026-etsy-best-sellers-whats-ranking.html (vendor blogs, may be biased)
- Creative Market template categories: presentation, resume, flyer, brochure, Instagram brand identity, Notion. https://creativemarket.com/templates . AppSumo late-2026 template charts are led by Canva bundles and presentation templates (not Creative Market data). https://appsumo.com/charts/week/2026-11-23/media-design/design-branding/templates-fonts/
- Emote prices: one artist $50 per emote, $200 per 5; another animated $40 one, $110 for three. VTuber models $200-$500 basic to $2000-$5000+ pro. https://nerdbot.com/2026/11/10/how-much-does-a-vtuber-model-cost-in-2026-2d-3d-and-rigging-prices-compared/ (3P guide; vtubermodels.com figures not checked)
- Sticker cutline service sold as a gig on Fiverr, so people pay for it. https://fiverr.com/scorpionstudio/cut-contour-your-vector-in-few-minutes (seen 2026-12)
- Twitch Creator Camp "Establish your brand" path lists banner, offline image, panels, emotes, loyalty badges, about links. https://www.twitch.tv/creatorcamp/en/paths/establish-your-brand/personal-branding
- Stream schedule must be kept updated with a time zone (3P, dated 2026-01-24). https://besttwitchextensions-com.pages.dev/articles/twitch-channel-branding-complete-guide.html
- OBS forum visual QA checklist for scenes and overlays (contrast, naming). https://obsproject.com/forum/threads/a-visual-qa-checklist-for-obs-scene-collections-and-overlays.195916/

Shared CI idea: all checks run on generated fixtures (an SVG written by the test, rendered by the app CLI or by a free tool). No AI. A check is a measurement: pixel size, alpha channel present, bytes, colour count, page count, bounding box inside a rect, font list from `info`, text overflow, merge record count.

---

# VectorCraft: 30 tasks

Types: YT=YouTuber, ST=streamer, VT=VTuber, SF=short-form, PC=podcaster, PH=photographer, IL=illustrator, MU=musician, NL=newsletter/course/ebook, SB=small brand, CO=coach, WE=wedding/event.

| # | Task | Creator type | How often | Source | App commands | CI check (no AI) | Free fallback | Size |
|---|---|---|---|---|---|---|---|---|
| V1 | Make a logo mark and wordmark, export light and dark versions | all | once, redo at rebrand | Creator Camp personal branding (OFFICIAL, above) | `shape.*`, `type.createOutlines`, `recolor.apply`, `document.exportPresets.list` ("Logo Package"), `file.exportForScreens` | every export exists; PNG has alpha; each file min width; no live fonts left (`info` fonts empty) | Inkscape CLI + ImageMagick | M |
| V2 | Brand kit: palette swatches, 2-3 fonts, logo clear-space, kit file | SB, CO, YT | once, update yearly | Creative Market/Etsy "branding pack" demand (3P, above) | `swatch.new`, `swatch.load/save`, `library.create/add/export`, `colorTheme.save`, `css.export` | swatch hex list matches the spec; WCAG contrast of text pair over 4.5 (computed); font list from `info` | Inkscape, hand JSON | M |
| V3 | Channel avatar (round-safe) at 800 and small sizes | YT, ST | once | YouTube help: "square or round image" (OFFICIAL, above) | `artboard.new`, `file.export` with `--width`, `thumbnail --size` | square; centre content inside circle mask (pixel test); readable at 98 px (edge density) | ImageMagick | S |
| V4 | Channel banner with safe area | YT, ST | once, per season | YouTube banner 2560x1440 (OFFICIAL); safe area 1546x423 (3P) | `artboard.new`, `artboard.setProps`, `guide.*`, `file.export` | output size at least 2560x1440; all non-background pixels of text layers inside safe rect (bbox from `info`/object bounds); file under size cap | Inkscape + ImageMagick | S |
| V5 | Twitch emote set from one drawing: 28/56/112 | ST, VT, YT members | per new emote, 1-5 per month | Twitch Creator Camp emote sizes (OFFICIAL); Elgato (3P) | `assets.add`, `assets.export` (formats rows), `file.exportForScreens` `--width` | three files with exact sizes; PNG with alpha; corner pixels transparent; bytes under limit; at 28 px, difference from 112 downscale small | ImageMagick `-resize` + Inkscape | S |
| V6 | Sub/loyalty badge set (18/36/72, tiers 1, 3, 6, 12 months) | ST | once, tier add-ons | Twitch Creator Camp (OFFICIAL); Elgato badges (3P) | `symbol.new`, `variable.define` + `dataset.import` (tier number as text), `assets.export` | N tiers x 3 sizes exist; colour count low; distinct per tier (pixel diff nonzero) | Inkscape + shell loop | M |
| V7 | Animated emote frames (frame strip to GIF) | ST, VT | monthly | Elgato: GIF max 60 frames (3P) | `artboard.new` many, `artboard.rearrange`, `file.exportForScreens`; FilmCraft/EffectCraft for GIF [guess] | frame count at most 60; all frames same size; GIF bytes under cap | ImageMagick `convert -delay` | M |
| V8 | Emote/sticker sheet for Discord and Ko-fi | ST, IL | monthly | Ko-fi emote products (3P, search result https://ko-fi.com/s/01c4326676) | `artboard.rearrange`, `assets.export`, `file.exportForScreens` | each emote exported at spec size; no empty cell | Inkscape | S |
| V9 | Stream overlay pack: webcam frame, alerts, lower third, chat box | ST, VT | once + seasonal | Kapwing/Elgato scene specs (3P) | `shape.rectangle`, `object.clippingMask.make`, `variable.*`, `file.export` | PNG 1920x1080 with alpha; webcam hole bbox where expected and fully transparent; no pixels in overlay outside safe margin | Inkscape + ImageMagick | M |
| V10 | Starting-soon / BRB / ending / offline screens from one template with text variable | ST, VT | once, text per stream | Kapwing (3P): 1920x1080; OBS KB BRB tutorial https://obsproject.com/kb/stream-tutorial-3-brb (OFFICIAL OBS) | `variable.define`, `dataset.import` (CSV with `Title,Subtitle`), `dataset.select`, `file.export` | one PNG per CSV row; size exact; text bbox inside frame; no overflow flag | Inkscape + sed on SVG | M |
| V11 | Twitch panels (320 wide) and about-section icons | ST | once, edit often | Creator Camp: panels scale to 320 px, social icons PNG 25 KB (OFFICIAL) | `artboard.new`, `variable.*`, `assets.export` | width exactly 320; icon PNG bytes under 25 KB; alpha | ImageMagick | S |
| V12 | Offline banner / video-player banner | ST | seasonal | Creator Camp: 1080x720, 10 MB (OFFICIAL) | `file.export` | size ratio and bytes under 10 MB | ImageMagick | S |
| V13 | Stream schedule graphic (7 days, time zone) | ST, VT, YT | weekly or monthly | Stream schedule guide dated 2026-01-24 (3P) | `variable.*`, `dataset.import`, `text.*`, `file.export` | 7 rows present in text dump; time zone string present; fits 1080x1350 or 1920x1080 | Inkscape + template SVG | M |
| V14 | VTuber model reveal sheet / ref sheet layout (turnarounds, palette, notes) | VT, IL | per model | VTuber model price guide (3P, above) shows models cost $200-$5000+; artists give ref sheets [guess] | `artboard.new`, `swatch.*`, `object.align`, `file.exportPdf` | palette chips match the swatch list; artboard count; PDF page size | Inkscape | M |
| V15 | VTuber part separation: clean layer names and export each part as PNG | VT, IL | per model | VTuber rig price guide mentions "part-separation fee" (3P, https://nerdbot.com/2026/11/10/how-much-does-a-vtuber-model-cost-in-2026-2d-3d-and-rigging-prices-compared/) | `layer.*`, `select.*`, `assets.add`, `assets.export` | names match a naming list; every part has alpha and bounding box inside canvas; no empty part | Inkscape export-id | M |
| V16 | Image trace a pencil/photo sketch into vector | IL, SB | weekly | Fiverr "vectorise logo" gigs [guess, not opened] | `imageTrace.make`, `imageTrace.expand`, `imageTrace.presets`, `object.path.simplify` | path count under cap; trace re-rendered vs source pixel diff under threshold | potrace | S |
| V17 | Recolour a logo to a new palette (seasonal, merch) | SB, ST, YT | monthly | Etsy branding pack sellers sell colour variants [guess] | `recolor.colors`, `recolor.apply`, `recolor.reduce` | only palette hex values remain (`recolor.colors` output) | Inkscape extensions, sed on SVG | S |
| V18 | Convert a client .ai/.pdf/.eps/.cdr to SVG and PNG | SB, designers | weekly | format list from `vectorcraft-cli help` (the app) | `convert IN OUT`, `info` | warnings array empty; counts non-zero | Inkscape, Ghostscript | S |
| V19 | Merch t-shirt print file (transparent PNG at print size, 300 dpi) | YT, ST, MU | per drop | Printful design guide (OFFICIAL): PNG, sRGB, 300 dpi, lines 5 px+ | `artboard.setProps`, `file.export --width --background transparent`, `document.preflight` | pixel size equals print area; alpha present; stroke widths at least 5 px (measure from SVG); under 200 MB | Inkscape + ImageMagick | M |
| V20 | Printify/POD canvas 4500x5400 with safe zone | YT, ST, IL | per drop | Printify guide (vendor, above) | `file.new` preset, `artboard.new`, `file.export` | exact 4500x5400; art bbox inside margins | Inkscape | S |
| V21 | Die-cut sticker: add offset outline and CutContour line | IL, ST, MU | per sticker | Sticker vendor specs (above) + Fiverr gig (above) | `object.path.offsetPath`, `object.pathfinder.unite`, `swatch.new` (spot), `cut.preview`, `cut.export`, `cut.marks` | cut path closed; no fill; at least 5 pt clearance; bleed 3-5 mm; single path | Inkscape + potrace | M |
| V22 | Cutter file for a vinyl cutter (Silhouette/Roland) | IL, SB | per job | `cut.machines` in app | `cut.machines`, `cut.dryRun`, `cut.export` | job inside media width (the app refuses otherwise); cut length reported | Inkscape + inkcut [guess] | S |
| V23 | Embroidery-safe logo check (minimum line and text size, colour count) | MU, SB | per merch item | Printful embroidery limits (OFFICIAL, above) | `info`, `recolor.colors`, `object.path.outlineStroke`, `document.preflight` | text height at least 0.25 in; line at least 0.05 in; at most 6 colours | Python on SVG | M |
| V24 | Icon set (consistent stroke, grid, export 16-512) | NL, CO, SB | per course/site | Creative Market icon bundles [guess] | `shape.*`, `object.align`, `assets.export`, `document.exportForScreens` | all same stroke width; all inside 24 px grid bbox; each size exists | Inkscape | M |
| V25 | Pattern / seamless tile for backgrounds, wrapping, merch | IL, SB | monthly | Creative Market pattern bundles [guess] | `object.pattern.make`, `pattern.options`, `pattern.list`, `file.export` | tile edges match (left/right, top/bottom pixel diff near zero) | Inkscape tiles | M |
| V26 | Social post / story templates with text variables (quotes, tips) | SB, CO, NL | weekly | Etsy/Canva social templates top sellers (3P, above) | `variable.*`, `dataset.import`, `dataset.select`, `file.export` | N rows -> N images; text bbox inside safe zone | Inkscape + CSV | M |
| V27 | Podcast cover and episode cover set | PC | per show, per episode | Apple artwork page lists cover types (OFFICIAL, sizes not read) | `variable.*`, `dataset.import`, `file.export` | square; size in 1400-3000 range [guess, verify Apple spec]; RGB | ImageMagick | S |
| V28 | Etsy / shop listing graphic set for a sold pack | SB, IL | per product | Etsy photo rules (OFFICIAL, above): 2000 px wide, no transparent PNG | `artboard.new`, `file.exportForScreens`, `file.export --background white` | width at least 2000; no alpha channel; under 1 MB (each) | ImageMagick | S |
| V29 | Ebook cover (front only 1600x2560) and paperback wrap with spine | NL, CO | per book | KDP (OFFICIAL): sizes, 0.125 in bleed, spine formula | `file.new`, `artboard.setProps`, `file.exportPdf` | wrap width = bleed + back + spine + front + bleed, spine from page count; PDF page size; fonts embedded | Inkscape + qpdf | M |
| V30 | Package a project for a client/editor (links + fonts) | SB, designers | per job | `file.package` (app) | `file.package` | missingLinks empty; skippedFonts listed; zip lists files | zip | S |
| V31 | Accessible alt text and brand-colour contrast report | SB, NL | per kit | WCAG [guess: standard] | `info`, `recolor.colors` | contrast ratios computed | Python | S |

# DesignCraft: 30 tasks

| # | Task | Creator type | How often | Source | App commands | CI check (no AI) | Free fallback | Size |
|---|---|---|---|---|---|---|---|---|
| D1 | Instagram/LinkedIn carousel (10 slides at 1080x1350) | CO, SB, NL, YT | weekly | Instagram size guides (3P: Buffer, Decktopus) | `file.new` (width, height, pages), `layout.pages.insert`, `file.exportPdf` / `--all-pages DIR` PNG | N PNGs, each 1080x1350; all same ratio; text inside margins; at most 20 | ImageMagick + Inkscape | M |
| D2 | One carousel in several formats (4:5, 1:1, 9:16 story) | SB, CO | weekly | same | `layout.createAlternate`, `liquid.pageRule`, `file.exportBatch` | each layout exports with expected size; text not overset (`oversetStories` empty) | Scribus [guess] | M |
| D3 | Poster / event flyer (print, bleed, crop marks) | MU, WE, SB | per event | KDP/vendor bleed rules (above); `file.exportPdf` params | `file.new` (bleed, slug), `file.exportPdf` (`bleed`, `marks`), `validate-pdf` | PDF page size = trim + 2xbleed; PDF/X validation passes; fonts embedded | Scribus + Ghostscript | M |
| D4 | Stream schedule poster as one page with 7 rows | ST, VT | weekly | Stream schedule guide 2026-01-24 (3P) | `data.merge` (rows), `table.*`, `variables.*` | 7 rows present; time zone text present; no overset | Python + Inkscape | M |
| D5 | Data-merge: certificates (course, challenge, giveaway) | CO, NL, WE | per cohort | merge feature in app; certificates sell as templates (Etsy 3P) | `data.fields`, `data.placeholder.add`, `data.options`, `data.merge`, `file.exportPdf` | merge result `records` = CSV rows; `missingImages` and `oversetStories` empty; PDF pages = records | Scribus mail merge, LibreOffice | M |
| D6 | Data-merge: name cards, badges, event lanyards | WE, SB | per event | app `data.merge` (perPage, arrange) | `data.merge` (perPage, arrange, columnSpacing) | cards per page = N; crop marks; each name found in text dump | Scribus | M |
| D7 | Data-merge: personalised thank-you / sponsor offer cards with QR | SB, CO | per campaign | `data.placeholder.add` role qr | `data.placeholder.add` role qr, `object.qrCode`, `data.merge` | each QR decodes (zbar) to its row URL | python-qrcode + ImageMagick | M |
| D8 | Giveaway winner and raffle ticket sheets (numbered) | ST, YT, WE | per giveaway | [guess] | `data.merge`, `edit.stepAndRepeat`, `variables.*` | numbers unique, sequential; sheet count | Scribus | S |
| D9 | Media kit (2-4 pages: stats, rates, logos) | YT, ST, SB | quarterly | Etsy media kit templates top sellers (3P, above) | `file.new`, `place.*`, `text.*`, `file.exportPdf` | page count; fonts embedded; images at least 150 ppi (`preflight.run`); size under email limit | Scribus + LibreOffice | M |
| D10 | Sponsor proposal / rate card PDF with live links | YT, ST, PC | per deal | media kits (3P) | `hyperlink.create`, `file.exportPdf`, `toc.generate` | links present; no broken `links.list` entry | LibreOffice + qpdf | M |
| D11 | Ebook / lead magnet / workbook (multi-page, TOC, styles) | NL, CO | per launch | KDP print spec (OFFICIAL); app `book.*`, `toc.generate` | `style.paragraph.create`, `toc.generate`, `layout.section`, `file.exportPdf` | TOC page numbers match headings (`toc.entries`); fonts embedded; page count | Pandoc + LaTeX [guess] | L |
| D12 | EPUB/Kindle version of the same ebook | NL | per book | app `file.exportEpub` | `file.exportEpub`, `file.exportFixedEpub` | zip structure valid (epubcheck); metadata title/author present | Pandoc, Calibre | M |
| D13 | Paperback wrap with spine from page count | NL | per book | KDP (OFFICIAL) | `file.new` (width = formula), `file.exportPdf` | page width = formula within 0.01 in | Scribus | M |
| D14 | Course slide deck / webinar deck (16:9) | CO, NL | per course | Creative Market presentation templates (3P) | `file.new`, `file.exportPptx`, `file.exportPdf` | slide count, 1920x1080, notes optional | LibreOffice Impress | M |
| D15 | Fillable form: intake, booking, waiver | CO, WE, PH | once, edit | app `form.set` | `form.set`, `form.list`, `file.exportPdf` | fields listed with names; qpdf shows AcroForm | LibreOffice | S |
| D16 | Wedding invitation suite (invite, RSVP, details) with merge of guest names | WE | per wedding | Etsy "wedding stationery" top category (3P) | `data.merge`, `layout.*`, `file.exportPdf` | each page 5x7 + bleed [guess]; every guest name present | Scribus | M |
| D17 | Table place cards, menus, signage from CSV | WE | per event | [guess] | `data.merge`, `table.*` | cards per sheet; name count | Scribus | S |
| D18 | Weekly/monthly digital planner PDF with hyperlinks | SB, NL | seasonal | digital planners top Etsy category (3P) | `layout.pages.insert`, `button.set`, `hyperlink.create`, `states.*` | links go to correct pages; page count | LaTeX/ReportLab | L |
| D19 | Content calendar / run sheet (table) | YT, PC, SB | monthly | [guess] | `table.*`, `data.merge`, `file.exportText` | row count equals CSV | LibreOffice | S |
| D20 | Press kit / EPK (musician one-sheet) | MU | per release | [guess] | `file.new`, `place.*`, `file.exportPdf` | single page; fonts embedded; 300 ppi images | Scribus | M |
| D21 | Merch lookbook / product catalogue | SB, MU | per drop | [guess] | `place.contactSheet`, `place.grid`, `file.exportPdf` | N images placed; no missing links | Scribus | M |
| D22 | Photo contact sheet / proof gallery PDF for clients | PH | per shoot | app `place.contactSheet` | `place.load`, `place.contactSheet`, `file.exportPdf` | N photos = N cells; ppi at least 150 | ImageMagick montage | S |
| D23 | Photo album / zine / print-on-demand booklet (saddle stitch) | PH, IL | per project | app `file.printBooklet` | `file.printBooklet`, `layout.pages.*` | page count multiple of 4; PDF/X | Scribus + pdfbook2 | M |
| D24 | Invoice / contract / quote template with variables | PH, CO, WE | per client | [guess] | `variables.define`, `data.merge`, `file.exportPdf` | totals present; numbers format | LibreOffice | S |
| D25 | Brand guidelines book (multi-chapter, book-level styles) | SB, YT | once | app `book.*` | `book.new`, `book.add`, `book.syncStyles`, `book.paginate`, `book.exportPdf` | page numbers continuous across chapters | LaTeX | L |
| D26 | Newsletter template as HTML export | NL | weekly | app `file.exportHtml` | `file.exportHtml` | single file; images embedded; size | MJML [guess] | M |
| D27 | Accessible tagged PDF with alt text | NL, CO | per doc | app `object.altText`, `file.exportPdf tagged` | `object.altText`, `file.exportPdf` (`tagged:true`) | each figure has alt (qpdf structure check) | LibreOffice | S |
| D28 | Preflight before sending to print | all print | per print job | `preflight.run`, `validate-pdf` | `preflight.run`, `validate-pdf --standard x4` | no fail issues: fonts, links, ppi | Ghostscript, veraPDF-like | S |
| D29 | Export a print and web version in one go (batch, per layout x version) | SB | per job | `file.exportBatch` | `file.exportBatch` (job.versions pdf + png + jpeg) | file list matches job; `dryRun` list stable | shell + Ghostscript | S |
| D30 | Package project for printer or client (links, IDML, PDF) | SB | per job | `file.package` | `file.package`, `file.exportIdml` | links copied; IDML opens | zip | S |
| D31 | Spelling and brand-term check before publishing | NL, SB | per doc | `spelling.check`, `find.find` | `spelling.check`, `find.find` | zero misspellings after custom word list | Hunspell | S |

---

# Top 10 for this scope (demand x fits headless x checkable)

Ranked by how common the task is for creators, how well the app does it with no window, and how simply CI can measure it.

1. **Emote and badge size set** (V5, V6, V11): every streamer needs it, sizes are official, check is pixel size, alpha, bytes. S.
2. **Data-merge batch** (D5, D6, D7): `data.merge` returns records, pages, `missingImages`, `oversetStories`; the check is count equality and QR decode. M.
3. **Carousel/social template with text from CSV** (D1, V26): weekly task for coaches, brands, newsletters; check is image size, ratio, text inside margin. M.
4. **Print-on-demand file prep** (V19, V20): official Printful rules (300 dpi, PNG, alpha, 5 px lines); check is pixel size, alpha, line width. M.
5. **Sticker cut line and cutter file** (V21, V22): vendors need CutContour, closed path, 5 pt clearance; app has `cut.*`; check is path geometry. M.
6. **Channel banner, panels, offline banner** (V4, V11, V12): Creator Camp and YouTube specs; check size, bytes, safe-area bbox. S.
7. **Starting-soon / BRB / schedule screens from one template** (V10, V13): text variable and CSV; check count and overflow. M.
8. **Print PDF with bleed, preflight and PDF/X** (D3, D28): `validate-pdf` already built into DesignCraft; check is page size and validation result. M.
9. **Ebook / paperback wrap with spine formula** (V29, D13): exact KDP formula to measure; check is page width. M.
10. **Brand kit export (swatches, logo package, light/dark)** (V1, V2, V17): `document.exportPresets.list` "Logo Package" exists; check is file list, alpha, palette. M.

Next candidates: media kit PDF (D9), die-cut embroidery limit check (V23), seamless pattern tile check (V25).

# Cross-app workflows
- PhotoCraft/LightCraft -> DesignCraft: finished photos placed with `place.contactSheet` / `place.grid` for client proof sheets and albums (D22, D23). DesignCraft -> PdfCraft: `qpdf`-style merge/split and compress for email.
- FilmCraft frames or a thumbnail -> VectorCraft: trace and recolour (V16, V17). VectorCraft -> EffectCraft: logo SVG becomes an animated logo/lower third [guess: EffectCraft imports SVG, not tested here]. VectorCraft emote frames -> FilmCraft/EffectCraft -> animated GIF/WebM emote (V7) [guess].
- VectorCraft overlay PNGs and BRB screens -> OBS; export-qa from round 1 can check the PNG sizes.
- DesignCraft `data.merge` PDF -> PdfCraft for page split, one file per recipient [guess on exact PdfCraft command].
- Template products (Etsy/Creative Market) = VectorCraft/DesignCraft template -> `file.saveAsTemplate` / `file.exportBatch` -> listing images (V28) -> package zip (V30).

# Open items
- Twitch official emote file-size limit and badge sizes: official Help page gave 404; Creator Camp gave sizes only for emotes. Needs a human check.
- YouTube banner safe area and Apple Podcasts sizes not confirmed from official pages.
- Discord and Redbubble official pages returned 403.
- Sales volume of templates is not published by Etsy or Creative Market; all demand signals above are 3P and soft.
- No commands were run on real files; CI checks are designs, not yet proven.
