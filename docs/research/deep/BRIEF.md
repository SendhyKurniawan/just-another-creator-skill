# Shared brief: deep ArtCraft creator research (round 2)

Project: D:/Projects/creator-skills, an open-source library of tested agent skills for creator work. Each skill = SKILL.md workflow + a `creator-skills` CLI check that runs in CI on generated fixtures, no AI (ADR 0003). ArtCraft apps first, free tools (FFmpeg, ImageMagick, Inkscape, Ghostscript, qpdf, etc.) as fallback.
Round 1 report (baseline, go well BEYOND it, do not repeat it): docs/research/artcraft-creator-needs.md. Built already: export-qa, loudness-qa, subtitle-cutting, shorts-vertical (with moving crop), highlight-reel.

The owner said round 1 was too thin. This round must be deeper:
- At least 25 distinct creator jobs for EACH app in your scope (not 5-8). Think through the full creator week: planning, making, packaging, publishing, selling, sponsor work, community, merch, admin.
- Cover many creator types: YouTubers, streamers, VTubers, short-form, podcasters, photographers, illustrators, musicians, newsletter/course/ebook creators, small brands, coaches, wedding/event creators.
- Evidence: Reddit is blocked for search. Try old.reddit.com URLs via fetch, Google results that show reddit snippets, Hacker News, product forums (Adobe, Canva, Descript, CapCut, Lightroom, Affinity, OBS, Twitch UserVoice), YouTube Creator Insider, Product Hunt, G2/Capterra 1-3 star reviews, Fiverr/Etsy/Upwork gig counts and prices, job posts, creator surveys (2025-2026). Each claim gets a URL and date. Guesses marked [guess].
- Platform specs from official pages only; when the official page fails, say so.
- Look at the app itself: run its CLI `help` and `commands` (filter by keyword) and `describe` on the commands you name, so each mapped command really exists. Do not change any files outside your report.

Each need row: need | creator type | evidence (URL, date) | app commands (real ids) | CI check without AI (what is measured) | free fallback | size S/M/L.
End with: your top 10 for your scope, ranked by demand x fits the app headless x checkable in CI; plus "cross-app workflows" where your apps feed another ArtCraft app.
Never put the owner's name, email or personal details into searches. Reply with a 10-line summary only.

App CLIs (all installed):
- FilmCraft C:/Program Files/FilmCraft/filmcraft-cli.exe (video edit)
- EffectCraft C:/Program Files/EffectCraft/effectcraft-cli.exe (motion graphics)
- PhotoCraft C:/Program Files/PhotoCraft/photocraft-cli.exe (photo edit, compositing)
- LightCraft C:/Program Files/LightCraft/lightcraft-cli.exe (photo library + raw developer)
- VectorCraft C:/Program Files/VectorCraft/vectorcraft-cli.exe (vector)
- DesignCraft C:/Program Files/DesignCraft/designcraft-cli.exe (page layout, multi-page, data merge)
- PdfCraft C:/Program Files/PdfCraft/pdfcraft-cli.exe (PDF info, render, text, edit, combine)

## UPDATE from the owner (overrides the evidence parts above)
Do NOT build the list from complaints, gaps or pain points. Build it from what creators actually DO and NEED to make their content: the real, everyday tasks in their workflow, from idea to published post (and the selling/sponsor side). Think "a creator's task list for one video / one stream / one photo set / one product launch", step by step.
- Sources: how-to guides, creator workflow videos and blog posts, course outlines (YouTube/Skillshare/Domestika syllabi), platform creator academies (YouTube Creator, TikTok Creator, Twitch Creator Camp, Instagram Creators), tool tutorials, template marketplaces (what templates sell = what tasks people do), job posts for editors/designers (task lists), official platform specs.
- Each row: task | creator type | how often (per video / weekly / once) | source (URL, date) | app commands (real ids) | CI check without AI | free fallback | size S/M/L.
- Still at least 25 tasks per app. Rank the top 10 by how common the task is x fits the app headless x checkable in CI. Complaint evidence is optional now.
