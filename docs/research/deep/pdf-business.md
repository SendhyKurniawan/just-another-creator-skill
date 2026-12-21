# PdfCraft + creator business PDFs (round 2, task-based)

Scope: PdfCraft, plus the business side of creators (media kits, rate cards, ebooks, printables, handouts, invoices, press kits, print-on-demand interiors), which usually ends as a PDF made in DesignCraft.
Built from what creators DO (owner update), not from complaints. All web pages read 2026-12-21; most vendor blogs carry no date, so each is marked "undated". Guesses are marked [guess]. Reddit was not used.

Note: command ids below are for the research table only. Per project rules they may live only in `adapters/` and `skills/artcraft`; craft skills must say "export", not name the command.

## 1. What the apps really have (checked with the installed CLIs, 2026-12-21)

PdfCraft CLI (`pdfcraft-cli.exe`, run `help` and `tools`): direct commands `info render text edit combine extract split check audit batch tools run mcp ui`. `tools` lists 217 automation tools (JSON schemas). Relevant ones:

| Group | Real tool ids |
|---|---|
| Inspect | `doc_info` (declared PDF/A, PDF/UA, metadata, page sizes, forms, links, layers), `doc_inspect`, `doc_audit_space` (bytes per content kind), `page_images`, `text_fonts`, `object_list`, `content_list` |
| Print checks | `print_readiness` (image ppi where drawn, page boxes, bleed past trim, output intents, unembedded fonts, PDF/A-2b structure. Verification only), `pdfa_verify`, `pdfa_convert`, `doc_fix_hairlines`, `doc_convert_colours` (gray/rgb/cmyk by device formulas, "not a prepress separation", no ICC), `page_set_box`, `doc_printer_marks`, `doc_flatten` |
| Size | `doc_reduce` (Acrobat Reduce File Size), `doc_optimize` (standard/mobile presets, per-image ppi and quality), `doc_batch` |
| Accessibility | `accessibility_check` (32 rules, 7 categories), `accessibility_report` (HTML), `accessibility_fix` (language, title, tab order), `accessibility_set_alt`, `accessibility_figures`, `accessibility_autotag_apply`, `accessibility_find_untagged` |
| Privacy/clean | `doc_hidden_info`, `doc_remove_hidden` (sanitize), `redact_mark`, `redact_apply`, `doc_audit_redactions`, `audit` (CLI) |
| Assemble | `doc_combine`, `page_extract`, `doc_split`, `page_move`, `page_delete`, `page_insert_file`, `page_number`, `doc_header_footer`, `doc_watermark`, `doc_background`, `bookmark_*`, `bookmark_from_text_styles`, `links_from_urls`, `link_list` |
| Edit | `text_find`, `text_replace`, `text_edit`, `content_update`, `page_add_text`, `page_add_image`, `doc_set_info`, `doc_create` (blank, images, or text only) |
| Forms | `form_fields`, `form_fill`, `form_add_field`, `form_merge_data` (data merge into fillable fields), `doc_export_data`, `fill_sign_add` |
| Sign/legal | `sign_document` (.p12), `doc_protect`, `doc_bates_multi`, `attachment_add` |
| Convert | `doc_export_office` (docx/pptx/html/rtf/md), `doc_export_images`, `doc_export_text`, `ocr_recognize`, `ocr_recognize_files`, `page_enhance_scan`, `doc_compare` |

DesignCraft CLI (`designcraft-cli.exe`, run `help`, `commands`): `file.exportPdf` (bleed, marks, standard none/x4/x1a/a2b, tagged, flatten, compressImages, pages, title/author), `file.exportBatch` (many layouts x versions, pdf/png/jpeg, `{document} - {layout}` names, `dryRun`), `file.printBooklet`, `file.exportEpub`, `file.exportFixedEpub`, `file.exportHtml`, `file.exportPptx`, `file.package`, `links.list`, `links.relink`, `links.embed`, `ink.separations`, `color.convert`, `data.source.select`/`data.source.update` (data merge), `object.exportOptions` (alt text, artifact), and a direct `validate-pdf FILE [--standard x4|x1a]` (built-in PDF/X checks, including visible unembedded fonts).

### Can and cannot do (headless)

| Question | PdfCraft | DesignCraft |
|---|---|---|
| Make a good-looking media kit/ebook from scratch | No. `doc_create` is blank/images/plain text only | Yes, this is the job |
| Check bleed, ppi, fonts in a finished PDF | Yes: `print_readiness` (read-only) | Partly: `validate-pdf` |
| PDF/X-1a or X-4 check | No (the tool says so) | Yes: `validate-pdf`; can export `x1a`/`x4` |
| PDF/A check and fix | Yes: `pdfa_verify`, `pdfa_convert` | `a2b` export |
| Embed missing fonts | No | Embeds on export; flags missing |
| Real CMYK separation with ICC | No ("device formulas, no ICC") | `color.convert`, `ink.separations` (not tested) |
| Accessibility check and fix of an existing PDF | Yes, strong (32 rules, autotag) | Make tagged on export (`tagged`), alt text via `object.exportOptions` |
| Shrink for email | Yes: `doc_reduce`, `doc_optimize` | `compressImages` only |
| Per-person copies (name on certificate) | `form_merge_data` only for form fields | Data merge via `data.source.*` |
| Sign, protect, Bates, redact | Yes | No |
| Kill hidden data / metadata before sending | Yes: `doc_remove_hidden` | No |

Rule of thumb [guess]: DesignCraft makes the file. PdfCraft inspects, shrinks, fixes access, stamps, signs and cleans it. CI proves the result with PdfCraft numbers.

## 2. Platform limits (official pages, 2026-12-21)

- Etsy digital listing: up to 5 files, each at most 20 MB, PDF/ZIP/PNG etc. accepted. Etsy's help article says it is old (about 1,762 days) so recheck. https://help.etsy.com/hc/en-us/articles/115015628347-How-to-Manage-Your-Digital-Listings
- Amazon KDP paperback (help-topic text via search snippet; two of the three KDP pages I fetched did NOT contain the numbers, so verify on the live "Paperback Submission Guidelines" page): images at least 300 DPI, fonts embedded, min font 7 pt, bleed optional (page = trim + 0.125" wide, +0.25" high), inside margin 0.375" (24-150 pages) or 0.5" (151-300), single-page PDF (not spreads), no crop marks, no bookmarks/comments/annotations, not encrypted, flatten transparency. https://kdp.amazon.com/en_US/help/topic/G201834190 and https://kdp.amazon.com/help/topic/G201857950 (trim size). Page counts and custom trim limits (4-8.5" wide, 6-11.69" high) confirmed on https://kdp.amazon.com/en_US/help/topic/G201834180.
- IngramSpark: help page returned 403 to my fetch. Search snippets say all fonts embedded, PDF/X-1a:2001 recommended, bleed 0.125" top/bottom/outside. Unverified from the official page. https://help.ingramspark.com/hc/en-us/articles/35306907207821-Interior-File-Creation
- Lulu: fonts embedded or outlined, 300 ppi, 6x9 book gets 6.25x9.25 page; third-party guide says ink limit 270% (Lulu) vs 240% (Ingram), unverified. https://help.lulu.com/en/support/solutions/articles/64000255462
- Email: no single rule. Buttondown suggests under 2 MB total; Suped suggests under 10 MB; Gmail 25 MB, Exchange default 10 MB (secondary sources). https://buttondown.com/blog/attachments-deliverability , https://www.suped.com/knowledge/email-deliverability/technical/what-are-the-risks-and-best-practices-for-directly-linking-large-pdf-files-in-emails (undated). MailerLite does not allow PDF attachments in campaigns (use a link): https://www.mailerlite.com/help/why-pdf-files-cannot-be-added-as-attachments-in-mailerlite
- European Accessibility Act: enforcement from 28 June 2025; ebooks in scope; vendors advise PDF/UA for PDFs; whether tiny sellers are exempt was not settled in my sources, check EUR-Lex 2019/882 [open question]. https://selfpublishingadvice.org/european-accessibility-act/ , https://blog.lulu.com/the-european-accessibility-act-and-your-ebooks/ , https://www.dwt.com/insights/2025/07/european-accessibility-act-digital-products

## 3. Task list (what creators do), 36 tasks

Frequency: V = per video/post, W = weekly/monthly, P = per product/deal, O = once or yearly. Source column uses the short ids in section 5. CI check = a number measured with no AI.

### A. Sponsor and brand work (media kit side)

| # | Task | Creator type | Freq | Source | App commands | CI check | Free fallback | Size |
|---|---|---|---|---|---|---|---|---|
| 1 | Build a 1-3 page media kit (bio, audience stats, past brands, rates) | YouTuber, streamer, IG creator | O + refresh each quarter [guess] | S1 S2 | DesignCraft: `file.exportPdf`; PdfCraft: `doc_info` | page count 1-3, file name pattern, title set, fonts embedded, size under cap | LibreOffice, Typst | M |
| 2 | Separate rate card (bundles like "1 Reel + 2 Stories") | all sponsor-taking creators | O + refresh | S1 | `file.exportPdf` | text contains currency amounts and "usage" term; 1 page | same | S |
| 3 | Shrink media kit for email attachment | all | P (each pitch) | S1 S3 | `doc_reduce`, `doc_optimize` (mobile preset) | bytes under budget (default 2 MB, flag over 10 MB); max image ppi | Ghostscript `-dPDFSETTINGS=/ebook`, qpdf | S |
| 4 | Check links in kit work (socials, booking, rate page) | all | O | S1 | `link_list`, `links_from_urls`, `doc_info` | every link has a valid URL scheme, no `localhost`; (live HTTP check optional, not in CI) | qpdf, pikepdf | S |
| 5 | Refresh stats every month, same layout (name/subs/rates per brand) | all | W | S1 | DesignCraft `data.source.select`, `file.exportBatch`; PdfCraft `text_replace` | text-diff vs last version lists only the stat lines changed (`doc_compare`) | pdftotext + diff | M |
| 6 | One kit per pitched brand (brand name on cover) | agencies, mid creators | P | S1 [guess] | `file.exportBatch`, `form_merge_data` | N files, N distinct brand names, same page count | mail-merge scripts | M |
| 7 | Sponsor report after a campaign (views, clicks, screenshots) | all sponsor-taking | P | S1 S6 | `file.exportPdf`, `doc_combine` | all expected sections present (text search), images >= 150 ppi | LibreOffice | M |
| 8 | Sponsor deck / one-pager (pitch a brand idea) | YouTuber, podcaster | P | S1 | `file.exportPptx` or `file.exportPdf` | slide/page aspect ratio 16:9, fonts embedded | LibreOffice Impress | M |
| 9 | Brand deal contract: read, mark, send for signature | all | P | S5 | PdfCraft `text_find`, `comment_add`, `sign_document`, `fill_sign_add`, `doc_compare` | signature field present; `doc_compare` shows no text change vs the agreed version | pyHanko, qpdf | M |
| 10 | Check the contract has the checklist items (deliverables, usage period, payment terms, exclusivity) | all | P | S5 | PdfCraft `text_extract`, `text_find` | each keyword group found or reported missing (keywords, no AI) | pdftotext + grep | S |
| 11 | Invoice with number, due date, payment terms | freelancers, all | P | S5 | DesignCraft data merge + `file.exportPdf`; PdfCraft `form_fill` | invoice number unique and sequential; due date after issue date; total equals line sum | LibreOffice, wkhtmltopdf | M |
| 12 | Redact private info before sharing a contract or analytics screenshot | all | P | tool docs | `redact_mark`, `redact_apply`, `doc_audit_redactions`, `audit` | `audit` exits non-zero if the hidden text is still in the file | qpdf, mutool | S |
| 13 | Strip metadata and hidden data before sending | all | P | tool docs | `doc_hidden_info`, `doc_remove_hidden`, `doc_set_info` | `doc_hidden_info` counts = 0 for chosen categories; author/title set as wanted | exiftool, qpdf | S |
| 14 | Press kit / EPK PDF (bio, photos, links, press) | musician, podcaster, author | O + release | S4 | `file.exportPdf`, `doc_combine` | 1-pg one-sheet or 3-pg kit; photo ppi >= 150; size cap | LibreOffice | M |

### B. Digital products (sell on Gumroad, Payhip, Etsy, own site)

| # | Task | Creator type | Freq | Source | App commands | CI check | Free fallback | Size |
|---|---|---|---|---|---|---|---|---|
| 15 | Export ebook / lead-magnet PDF with cover, TOC, bookmarks | newsletter, coach, course | P | S6 S3 | DesignCraft `file.exportPdf`; PdfCraft `bookmark_from_text_styles`, `bookmark_from_structure` | bookmarks count >= heading count; title/author set; size cap | Pandoc + LaTeX | M |
| 16 | Make a lead magnet small enough to deliver (opt-in form, email) | newsletter, coach | P | S3 | `doc_optimize`, `doc_reduce`, `doc_audit_space` | bytes under limit; report what takes the space (images/fonts) | Ghostscript | S |
| 17 | Fillable workbook (write-in boxes, checkboxes) | coach, course, therapist-type | P | S6 | `form_add_field`, `form_fields`, `form_set_props`, `form_tab_order` | field count, tab order set, every field has a name | LibreOffice forms | M |
| 18 | Printable planner in Letter + A4 (+ A5) from one design | Etsy seller | P | S7 S6 | DesignCraft `file.exportBatch` (layouts x versions); PdfCraft `info` | each version page size within 0.5 pt of Letter 612x792 / A4 595x842 / A5 420x595; same page count | Inkscape + qpdf | M |
| 19 | Zip multiple sizes into one Etsy slot (5 files max, 20 MB each) | Etsy seller | P | S7 | PdfCraft `info` per file | file count <= 5, each <= 20 MB, ZIP counted as one | zip | S |
| 20 | Add a "what's included" instruction PDF + link to file | Etsy, Payhip seller | P | S7 | `doc_create`, `page_add_text`, `links_from_urls`, `doc_combine` | page 1 text lists each filename in the folder | LibreOffice | S |
| 21 | Page numbers, headers, footers, watermark "personal use" or buyer name | seller, course creator | P | tool docs | `page_number`, `doc_header_footer`, `doc_watermark` | numbering sequence 1..N, no gaps, same position on all pages | qpdf + overlay | S |
| 22 | Course handout / cheat sheet per lesson, same template | course creator, teacher | W | S6 | DesignCraft data merge + `file.exportBatch`; PdfCraft `doc_combine` | N lessons -> N files; file names follow a pattern; each under cap | LaTeX | M |
| 23 | Merge chapters or exported pages into one file, reorder, delete drafts | author, newsletter | P | tool docs | `doc_combine`, `page_move`, `page_delete`, `doc_split` | page count = sum of inputs; order of first-line text matches the list | qpdf, pdfunite | S |
| 24 | Sample/preview of an ebook (first 10 pages) | all sellers | P | S6 [guess] | `page_extract` | preview page count = N, text of page 1 equals original page 1 | qpdf | S |
| 25 | Per-buyer copy (name, license, order id in footer) | course creator, ebook seller | P | S6 [guess] | `doc_header_footer`, `doc_watermark`, `doc_bates_multi` | each copy has its own id string; originals untouched | qpdf + overlay | M |
| 26 | Certificate / badge per student (name merge) | course creator, coach | W | [guess] | DesignCraft `data.source.select` + `file.exportBatch`; PdfCraft `form_merge_data` | one file per CSV row; name text present; page size equal | LaTeX + CSV | M |
| 27 | Convert an ebook PDF for other readers (EPUB, docx, md) | author | P | S8 | DesignCraft `file.exportEpub`; PdfCraft `doc_export_office` | EPUB has title/language; images have alt text (counts) | Pandoc, Calibre | M |
| 28 | Make PDF accessible (language, title, tags, alt text, reading order) | ebook seller in EU, schools, brands | P | S8 | `accessibility_check`, `accessibility_fix`, `accessibility_set_alt`, `accessibility_autotag_apply`; DesignCraft `file.exportPdf tagged:true`, `object.exportOptions` | failed rule count from the 32-rule check = 0 (or listed); `doc_info` shows PDF/UA declared | veraPDF (checker), PAC (Windows) | M |
| 29 | Scan or photo of a worksheet / signed form turned into searchable PDF | coach, teacher, event | P | tool docs | `ocr_recognize`, `page_enhance_scan`, `page_enhance_camera`, `doc_batch` | text layer chars > threshold; page skew within limits | OCRmyPDF | M |

### C. Print: books, merch, zines

| # | Task | Creator type | Freq | Source | App commands | CI check | Free fallback | Size |
|---|---|---|---|---|---|---|---|---|
| 30 | KDP / print-on-demand interior preflight (trim+bleed size, fonts embedded, 300 ppi, margins by page count, no bookmarks/comments/encryption, single pages) | author, comic/zine, journal seller | P | S9 S10 | `print_readiness`, `doc_info`, `text_fonts`, `page_images`, `doc_remove_hidden`; DesignCraft `validate-pdf` | page size = trim + bleed within 0.1 pt; min ppi >= 300 (warn > 600); unembedded fonts = 0; min font size >= 7 pt; page count in the allowed range for the trim; no encryption | Ghostscript `-dPDFSETTINGS`, pdffonts, pdfimages | L |
| 31 | IngramSpark/Lulu check (PDF/X, ink %, CMYK/grey) | author, comics | P | S11 | DesignCraft `validate-pdf --standard x1a`, `file.exportPdf standard:x1a` | `validate-pdf` pass; ink limit needs own scan [guess: tool may not report] | Ghostscript, veraPDF-like X checkers rare | L |
| 32 | Fix hairlines and low-res art before print | comic, zine, print seller | P | tool docs | `doc_fix_hairlines`, `print_readiness` | strokes under 0.25 pt = 0 after fix | Ghostscript, mutool | S |
| 33 | Booklet / zine imposition | zine, event | P | [guess] | DesignCraft `file.printBooklet` | page count multiple of 4; sheets = pages/4 | pdfbook2, impose scripts | M |
| 34 | Flyer, poster, business card, sticker sheet with crop marks | small brand, event, wedding | P | [guess] | `file.exportPdf` (bleed, marks); PdfCraft `doc_printer_marks`, `page_set_box` | TrimBox/BleedBox present; bleed >= 3 mm (0.125") | Scribus | M |
| 35 | Convert colours to grey or CMYK for a cheap print run | zine, planner seller | P | tool docs | `doc_convert_colours` (device formulas only) | no RGB operators left (counts); caveat: not a true profile conversion | Ghostscript `-sColorConversionStrategy=CMYK` | M |
| 36 | Package project (fonts, links) to hand to a printer/client | designer, wedding | P | tool docs | DesignCraft `file.package`, `links.list` | no missing links; fonts folder not empty | Scribus collect | S |

## 4. Open items, each marked
- Real demand numbers for Etsy printables: none reliable. Etsy had 86.5M active buyers and 5.6M sellers on 31 Dec 2025 per a Printify guide (https://printify.com/blog/how-to-sell-digital-downloads-on-etsy/, undated). Etsy does not publish counts by product type. Gumroad search shows about 7,646 "workbook" and 10,791 "journal" listings per a vendor page read 29 Nov 2026 (https://www.inkfluenceai.com/best-selling-digital-products-2026, vendor, not audited).
- Price signals: Fiverr media-kit gigs run about $10 to $200 (https://fiverr.com/kimdsza/create-a-media-kit-or-newsletter and block.fiverr.com/gigs/media-kit, accessed 2026-12-21). Digital workbook $8-$20, planner $7-$15, ebook $5-$20 are example prices from https://payhip.com/blog/digital-products. Gumroad journal median $15 (inkfluence page above).
- Media-kit length 1-3 pages, bundles in rate card, name the file `Name_MediaKit_2026.pdf`: https://influenceflow.io/resources/media-kit-design-best-practices-the-complete-2026-guide-for-creators-and-brands , https://onestream.live/blog/how-to-create-a-streamer-media-kit/ , https://www.vidiq.com/blog/post/influencer-media-kit-brand-deals (vendor blogs, undated).
- I did not run PdfCraft or DesignCraft against sample files in this round. Command mapping is from `help`, `tools` and `commands` text only. A first build step should confirm `print_readiness` output fields on a fixture [open].
- IngramSpark official page blocked (403). Lulu page and ink limits unverified.

## 5. Sources
S1 media kit guides: https://www.vidiq.com/blog/post/influencer-media-kit-brand-deals , https://influenceflow.io/resources/media-kit-design-best-practices-the-complete-2026-guide-for-creators-and-brands , https://www.uscreen.tv/blog/content-creator-media-kit/ (undated, read 2026-12-21)
S2 Fiverr gig pages above (2026-12-21)
S3 email size: Buttondown, Suped, MailerLite pages in section 2
S4 EPK contents: https://splice.com/blog/what-is-an-epk/ , https://diymusician.cdbaby.com/music-promotion/3-ways-e-p-k-stand/ , https://kit.com/resources/blog/epk-music (undated)
S5 contract/invoice checklists: SAG-AFTRA PDF https://sagaftra.org/sites/default/files/2025-04/Top%2010%20Things%20to%20Include%20in%20Your%20Influencer%20Agreement_0.pdf (2025-04), https://impact.com/influencer/brand-contracts-decoded-7-essentials-every-content-creator-should-know/ , https://sprintlaw.co.uk/articles/brand-collaboration-contract/ . Net-15/30, usage period 6-12 months, usage rights priced separately, scope-creep by revisions.
S6 digital product types and prices: https://payhip.com/blog/digital-products , https://www.printful.com/blog/digital-products-to-sell , https://www.inkfluenceai.com/digital-product-ideas (Oct 2026)
S7 Etsy: help.etsy.com article above; sizes Letter/A4/A5 and zip: https://www.listifyai.net/blog/what-files-to-include-etsy-digital-download , https://crevio.co/blog/sell-printables-on-etsy (undated)
S8 accessibility: sources in section 2
S9 KDP help pages (section 2)
S10 KDP via search snippet (same)
S11 IngramSpark/Lulu (section 2)

## 6. Top 10 for this scope
Ranked by how common x fits headless x checkable in CI.

1. Print/POD interior preflight (task 30). Common for authors, planners, zines. `print_readiness` gives ppi, bleed, fonts. All numeric. Size L.
2. Email-size shrink with budget (3, 16). Every pitch and lead magnet. Bytes are exact. Size S.
3. Etsy/Payhip delivery check: sizes Letter/A4/A5, file count, 20 MB cap, ZIP (18, 19). Size S-M.
4. Strip metadata and hidden data before sending (13, 12). `doc_hidden_info` counts. Size S.
5. Accessibility pass (28). 32 rules, strong in PdfCraft. Demand rising with EU rules [guess on strength]. Size M.
6. Media kit page/file check: 1-3 pages, fonts, title, file name, links (1, 4). Size M.
7. Ebook/lead-magnet finishing: bookmarks, title/author, page numbers, preview extract (15, 21, 24). Size M.
8. Contract and invoice checks: keyword checklist, sequential numbers, totals (10, 11). Size S-M.
9. Per-row batches: certificates, per-brand kits, per-buyer copies (6, 25, 26). DesignCraft data merge + PdfCraft verification. Size M.
10. Print-fix tools: hairlines, grey/CMYK conversion, trim/bleed boxes (32, 35, 34). Size S-M.

Suggested skill names [guess]: `pdf-delivery-qa` (3, 4, 13, 16, 19 + size budget), `print-ready-qa` (30-32, 34), `pdf-accessible-qa` (28), `media-kit` (1, 2, 4, 6, 7).

## 7. Cross-app workflows
- DesignCraft -> PdfCraft: export, then `print_readiness` / `doc_reduce` / `accessibility_check` as the QA gate. This is the main loop.
- PhotoCraft/LightCraft -> DesignCraft: finished photos, headshots and thumbnails placed in the kit; PdfCraft checks effective ppi after.
- VectorCraft -> DesignCraft: logo SVG placed (or pasted as paths) in kit, invoice, certificate. Keeps print sharp at any size.
- EffectCraft/FilmCraft -> PdfCraft: a still frame (`render`) used as the sample page or cover; stats chart animations are not a PDF job.
- PdfCraft `render` (PNG) -> PhotoCraft/VectorCraft: page previews for Etsy listing images and Gumroad cover mockups [guess].
- DesignCraft `file.exportBatch` -> PdfCraft `doc_combine`/`page_number` -> `doc_batch` optimize: one product pack (planner in 3 sizes + instructions) in one pass.
