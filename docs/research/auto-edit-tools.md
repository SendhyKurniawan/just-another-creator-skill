# Auto-edit tools for creators: what they do, what they get wrong

Read on 2026-12-21. Every source was read that day unless it says otherwise. [guess] = my opinion, no source.

Limits of this research (be honest about them):
- Reddit blocked our search and fetch tools. Real-user complaints below come from Trustpilot, Adobe/Blackmagic forums, App Store, Capterra/G2 snippets. No Reddit threads were read.
- Many "review" blogs are written by competitors (Ssemble, BIGVU, Eklipse blog, eesel, cut.pro). I mark them "(competitor blog)". Their prices often disagree with the vendor page. Vendor pages win.
- Prices change often. Re-check before quoting.

## 1. Tool by tool

Columns: approve = how the user approves. "One click" = tool runs and hands over a result. "Checkpoint" = user can review a step before the next.

### Clip-finder tools (long video in, short clips out)

| Tool | Auto features (what it does) | Input | Approve | Price (vendor page) |
|---|---|---|---|---|
| Opus Clip | Moment picking by spoken words on all plans; by visuals, sound, emotion, genre only on Pro/Business. Virality score (paid). AI B-roll, auto-post, dubbing (Pro). Brand templates | Long video or link | One click, then edit clips in an editor | Free $0, Starter $15, Pro $29, Business custom. [opus.pro/pricing](https://www.opus.pro/pricing) |
| Submagic | Magic Clips from long video (up to 3 h), caption templates, B-roll (Storyblocks on Pro+), AI hook title listed | Video up to 2/5/30 min for captioning; long video for clips | One click, then edit | Starter $19 (yr $12), Pro $39 (yr $23), Business $69 (yr $41). 45/120/300 credits. [submagic.co/pricing](https://www.submagic.co/pricing) |
| Vizard | AI clipping, auto B-roll row, brand templates, scheduler, credits = 1 min of clipping. Yearly price did not render | Long video or link | One click, then edit | Free 60 credits; Studio $800/mo; Creator/Business did not render. [vizard.ai/pricing](https://vizard.ai/pricing). Competitor-blog prices: $14.50/$19.50 from a Nov 2026 snapshot via [cut.pro](https://cut.pro/en/blog/is-vizard-worth-it-pricing-2026) |
| Riverside Magic Clips | Clips from a Riverside recording; Magic Clips use no credits; AI B-roll, translation, animated clips use credits; AI agent for edit/repurpose; MCP on Grow plan | Riverside recording (own studio) | One click, review clips | Pro ~$24/mo yearly ($29 monthly), Grow ~$34 ($39). Page said it is a staging copy. [riverside.com/pricing](https://riverside.com/pricing) |
| Munch, Klap | Clip extraction and captions | Long video | One click | Prices conflict across competitor pages [guess: not worth quoting]. [roundup](https://www.submagic.co/vs/getmunch-vs-klap) (competitor) |

### Stream tools (Twitch/Kick/YouTube VOD in, clips out)

| Tool | Auto features | Input | Approve | Price |
|---|---|---|---|---|
| Eklipse | AI flags highlights in VODs, voice command to mark moments, vertical export, captions, scheduling. Best for FPS/battle royale. Weak for Just Chatting and strategy (Eklipse's own blog admits it) | Twitch/Kick/YouTube VOD link | One click, then edit | Premium $24.99/mo, $179.99/yr (Eklipse blog, promotional, but internally inconsistent about a free plan). [source](https://blog.eklipse.gg/featured/eklipse-gg-review.html). Capterra lists a free tier with watermark: [Capterra](https://www.capterra.com/p/10015243/Eklipse/reviews/) |
| StreamLadder | Clip Editor (manual layout: face cam + gameplay, captions, stickers, emotes, TTS, AI silence removal). ClipGPT finds moments, adds captions, hashtags, hooks (Creator and Pro, 30 clips per stream). Auto-post | Twitch/Kick link, clips | Checkpoint style: you place layout yourself; ClipGPT is one click | Free; Starter $15; Creator $27; Pro $39. [streamladder.com/pricing](https://streamladder.com/pricing) |

### Editors with AI (timeline or transcript)

| Tool | Auto features | Input | Approve | Price |
|---|---|---|---|---|
| Descript | Edit by transcript. Underlord agent: filler words, bad takes, B-roll suggestion, social clips, Studio Sound. 20+ AI tools. Video generation on Creator | Any recording | Checkpoints: you see every change in the transcript | Free; Hobbyist $16 (yr) / $24; Creator $24 / $35; Business $50 / $65. Media hours 10/30/40; AI credits 400/800/1,500. [descript.com/pricing](https://www.descript.com/pricing) |
| Captions app (Mirage) | AI Edit (cuts scenes, adds B-roll, sound in one tap), AI Zoom, Eye Contact, Denoise, AI Dubbing (29 languages), subtitles 91+ languages, AI avatars, creative agent that turns long video or YouTube link into clips. 20+ models | Phone or desktop video | One tap for AI Edit; you see credit cost before approving each job | Web: Max $29.99 (500 credits), Frontier $69.99 (1,400). [captions.ai/pricing](https://www.captions.ai/pricing). App Store: Basic $9.99/mo, $64.99/yr. [App Store](https://apps.apple.com/us/app/captions-ai-short-form-video/id1541407007) |
| CapCut | Auto captions, beat-sync auto cut to music, script-to-video, TTS, background removal, AI effects, templates. Many AI items behind Pro | Phone or desktop video | Checkpoint (it is a normal editor) | Pro $19.99/mo or $179.99/yr in the US (CapCut-quoted in [eesel](https://www.eesel.ai/blog/capcut-reviews), competitor blog, Oct 2026 update). Pricing changed 2026-03-25 per [BIGVU](https://bigvu.tv/blog/capcut-free-vs-pro-what-2026s-restructure-gives-you/) (competitor blog) |
| Gling | Remove silences, bad takes, filler words. Text trimmer, captions, auto zoom framing, multicam, AI B-roll, speech enhance, YouTube title and chapters. Exports XML to Premiere, Final Cut, Resolve | Raw talking-head recording | Checkpoint: you review cuts, restore with a double-click, finish in your NLE | Free 1 h; Plus $10 (yr) / $20; Pro $20 / $40; Elite $50 / $100. [gling.ai/pricing](https://www.gling.ai/pricing). Multicam only when exporting to Resolve or Final Cut (same page FAQ) |
| AutoPod | Premiere plug-ins: Multi-Camera Editor (up to 10 cameras and mics), Jump Cut Editor (silence), Social Clip Creator (16:9, 4:5, 9:16, optional auto-reframe, watermark, end page) | Premiere project with one mic per person | Checkpoint: result is a normal Premiere sequence | $29/mo per computer, 30-day trial on monthly. [autopod.fm/pricing](https://autopod.fm/pricing), [autopod.fm](https://autopod.fm/) |

### Pro editors (built-in AI)

| Tool | Auto features | Price |
|---|---|---|
| Premiere Pro | Enhance Speech, Auto Reframe (focal point tracking), Scene Edit Detection (cut, sub-clip, marker), Text-Based Editing, filler word detection, Speech to Text (18+ languages, speakers), caption translation (27 languages), Auto Ducking, Remix (retime music), Auto Color, Color Match, Morph Cut, Media Intelligence search, Generative Extend. All are checkpoint-style (user sees the result on the timeline). [Adobe AI page](https://www.adobe.com/products/premiere/ai-video-editing.html) | Included in Creative Cloud; Generative Extend has limited free use. Page has no dollar amounts |
| DaVinci Resolve 20 (Studio) | IntelliScript (timeline from a script, picks best takes), Multicam SmartSwitch (active speaker by audio and lip movement), IntelliCut (silence removal, split dialogue per speaker), Animated Subtitles, Magic Mask v2, Audio Assistant, Dialogue Matcher, Music Extender, Detect Music Beats, Voice Convert. [Blackmagic press release, 2025-04-04](https://www.blackmagicdesign.com/media/partial/release/20250404-02) | Studio about $295 (secondary reports, vendor page did not show it). Free version exists. I could not confirm which of these are Studio-only [guess: most AI items are Studio] |

### New: agent-driven editors (closest to what we are building)

| Tool | What | Source |
|---|---|---|
| Cardboard (YC W26) | Browser editor, you prompt, it cuts. Aimed at marketing teams. Launch HN 2026-02-26. About $60/mo (news site). A Product Hunt user said the agent keeps asking questions on vague prompts | [HN](https://news.ycombinator.com/item?id=47170174), [YC](https://www.ycombinator.com/launches/PM3-cardboard-agentic-video-editor), [startuphub](https://startuphub.ai/news/claudes-corner-cardboard-yc-w2026) |
| MakeMyClip editor | MIT, Claude Code drives it via a skill, edits are a timeline JSON you can inspect | [GitHub](https://github.com/MakeMyClip/editor) |
| VibeClip, OpenChatCut, Palmier Pro, WeftCut | Open-source editors that an LLM agent operates (ffmpeg, whisper, MCP) | [VibeClip](https://www.producthunt.com/p/vibeclip), [OpenChatCut](https://www.producthunt.com/products/openchatcut?launch=openchatcut), [Palmier](https://www.ycombinator.com/launches/QtT-palmier-pro-an-open-source-video-editor-your-agents-can-operate) |
| Riverside AI agent + MCP | Paid-plan agent for edit/repurpose | [riverside.com/pricing](https://riverside.com/pricing) |

Takeaway [guess]: "agent edits video" is now a crowded launch category. None found has a tested-command layer like ours. I did not check them hands-on.

## 2. Feature matrix (what each tool automates)

Y = vendor page or app store lists it. ? = not confirmed by a source I read. Blank = not found.

| Feature | Opus | Submagic | Vizard | Riverside | Eklipse | StreamLadder | Descript | Captions | CapCut | Gling | AutoPod | Premiere | Resolve 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Moment pick / virality score | Y (score paid) | Y (clips) | Y | Y | Y (game events) | Y (ClipGPT) | Y (social clips) | Y (agent) | basic | | Y (social clip creator) | | |
| Auto zoom / face tracking | ? | ? | ? | | | layout manual | | Y (AI Zoom) | ? | Y (auto framing) | auto-reframe option | Auto Reframe | Magic Mask |
| Auto B-roll | Y | Y | ? | Y (credits) | | | Y (suggest) | Y | | Y | | | |
| Auto transitions | | | | | | | | Y (AI Edit) | templates | | | Morph Cut | |
| Beat sync | | | | | | | | | Y | | | Remix (music length) | Y (beat markers, music extender) |
| Color / look | | | | | | | | | Y | | | Auto Color, Color Match | Dialogue Matcher is audio only; Magic Mask |
| Caption styles | Y | Y (templates) | Y | Y (narrow) | Y | Y | Y | Y | Y | SRT only | | Y | Y (animated) |
| Emoji / SFX | ? | ? (sfx not on pricing page) | | | Y (sfx, memes per blog) | stickers | | Y (sound) | Y | | | | |
| Hook text / title | | Y (AI hook title) | | Y (Magic Hooks per review) | | Y (ClipGPT hooks) | | | | Y (YT title) | | | |
| Multi-cam | | | | Y (own studio) | | | | | | Y (Resolve/FCP export) | Y (core) | manual | Y (SmartSwitch) |
| Dubbing / voice | Y (Pro) | | | Y (translation) | | | Y | Y (29 languages) | TTS | | | caption translate | Voice Convert |
| Thumbnail / title gen | | | | Y (AI thumbnails, Grow) | | | | | | Y (title, chapters) | | | |
| Silence / filler cut | | | | | | Y | Y | Y | | Y (core) | Y (core) | Y | Y (IntelliCut) |
| Speech cleanup | | | | Y | | | Y | Y (denoise) | Y | Y | | Enhance Speech | voice isolation (not described as AI) |

Sources: the vendor pages above. Blanks mean "not seen", not "does not exist".

## 3. Complaints from real users (with URLs)

| Tool | Complaint | Source (read 2026-12-21) |
|---|---|---|
| Opus Clip | Trustpilot 3.9/5, 549 reviews, 21% one-star. Credits expired and refused, unrequested renewals, "Failed" clipping runs, quality downgraded unless you pay to upscale, no email/contact form | [Trustpilot](https://www.trustpilot.com/review/www.opus.pro) |
| Opus Clip | Virality score inconsistent; low-scored clips sometimes beat "winners" (competitor blogs) | [BIGVU](https://bigvu.tv/blog/opus-clips-worth-the-hype), [quso](https://quso.ai/blog/opus-clip-review) |
| Submagic | Trustpilot 4.5/5, 871 reviews. Negatives: refund refused after auto-renew, "most glitchy software", cancellation blocked behind card update, surprise upgrade charge | [Trustpilot](https://www.trustpilot.com/review/submagic.co) |
| Submagic | Auto B-roll can be off-topic for niche subjects; real tests give about 14 to 19 clips per video (blogs, unverified) | [ucstrategies](https://ucstrategies.com/news/submagic-review-2026-pricing-features-is-it-worth-it-for-creators/), [makerstack](https://makerstack.co/reviews/submagic-review/) |
| Descript | Trustpilot 2.3/5, 306 reviews, 45% one-star. "AI features are ridiculously expensive and will eat up all of your monthly credits", timeline editing bugs, billing without warning, hard to cancel | [Trustpilot](https://www.trustpilot.com/review/descript.com) |
| Eklipse | AI "only captures 5-10 usable clips from a 2-hour stream"; paid user said AI misses engaging moments; slow support; peak queues; weak outside FPS | [Trustpilot](https://www.trustpilot.com/review/eklipse.gg?page=2), [Eklipse blog](https://blog.eklipse.gg/featured/eklipse-gg-review.html) |
| Vizard | Credits run out; charged after cancel; cuts a second early or late; edit only on web; refund/credit loss on cancel (some from competitor cut.pro) | [cut.pro](https://cut.pro/en/blog/is-vizard-worth-it-pricing-2026), [Capterra](https://www.capterra.com/p/10009818/Vizard/reviews/) |
| Riverside Magic Clips | Topic found, but clip boundaries and edit not usable as-is; settings not kept on new clips; auto-generates clips unasked; narrow font/color options | [Capterra](https://www.capterra.com/p/10004414/Riverside/reviews/), [G2](https://www.g2.com/products/riverside/reviews), [Blitzcut](https://blitzcutai.com/blog/riverside-magic-clips-review-2026) (competitor) |
| Captions app | Long processing waits (one user: about 3 hours), AI result differs from prompt and credits charged to fix, credits drain fast on eye contact/lip sync | [App Store](https://apps.apple.com/us/app/captions-ai-short-form-video/id1541407007), [Capterra](https://www.capterra.com/p/10014909/Captions/reviews/) |
| CapCut | Trustpilot 1.2/5 per eesel (competitor blog); cancel problems, double billing, support only bots | [eesel](https://www.eesel.ai/blog/capcut-reviews), [Trustpilot](https://uk.trustpilot.com/review/capcut.com) |
| Gling | AI sometimes misreads intros or good takes; plan on manual check; desktop-only; hour caps do not roll over | [Gling pricing](https://www.gling.ai/pricing), [Creati](https://creati.ai/ai-tools/gling-ai) |
| AutoPod | You map tracks and set up the sequence by hand first; switches can land early or late; does not replace sync, audio repair, trimming, caption style, B-roll choice | [diyai review](https://diyai.io/ai-tools/video-generation/reviews/autopod-review/) |
| Premiere Auto Reframe | Stops tracking after updates, pushes subject off-frame on 9:16, freezes at 45%, fixed by GPU driver or rollback. Threads are 2023-2024; no 2025 threads found | [Adobe forum](https://community.adobe.com/t5/premiere-pro-bugs/auto-reframe-sequence-making-strange-decisions/idc-p/14440056), [forum](https://community.adobe.com/t5/premiere-pro-discussions/premier-pro-auto-reframe-no-longer-working/td-p/13537018) |
| Premiere Scene Edit Detection | Playback could freeze on some media (April 2026 release 26.2 notes) | [Adobe release notes](https://helpx.adobe.com/ua/premiere/desktop/whats-new/release-notes.html) |
| Resolve 20 SmartSwitch | Failed to cut a 2-person, 3-camera talk; froze at 25%; finished but changed nothing. Mostly beta-era (spring 2025) | [forum](https://forum.blackmagicdesign.com/viewtopic.php?p=1146730), [forum](https://forum.blackmagicdesign.com/viewtopic.php?p=1142296) |
| Resolve 20 multicam | Crash on adding files to a decomposed multicam clip; vertical multicam cuts off on reframe (May 2025 reply says still a problem) | [forum](https://forum.blackmagicdesign.com/viewtopic.php?p=1151739), [forum](https://forum.blackmagicdesign.com/viewtopic.php?p=978125) |
| AI clip tools in general | Clip start/end often a little off; "AI cuts where a thought ends, pro cuts where the energy is" (competitor opinion) | [Blitzcut](https://blitzcutai.com/blog/riverside-magic-clips-review-2026) |

Pattern across tools [guess from the table above]: billing and credit complaints are louder than quality complaints. Quality complaints are about clip boundaries, missed moments and off-topic B-roll.

## 4. Creative steps a pro editor does, and how the tools do

Rating is my judgement from the sources above plus [guess] where marked. "Auto" = tools do it. "Weak" = a pro still wins.

| Pro step | Automated? | Where tools are weak (evidence) |
|---|---|---|
| Assemble rough cut, drop silence, filler, bad takes | Auto, good | Gling/Descript/AutoPod/IntelliCut do it. Still misreads intros and good takes ([Gling notes](https://creati.ai/ai-tools/gling-ai)). Pro keeps pauses that carry meaning [guess] |
| Pick the best moment | Auto, mixed | Tools pick topics. Pros pick by energy and payoff. Eklipse 5-10 usable clips per 2 h; clip edges off ([Trustpilot](https://www.trustpilot.com/review/eklipse.gg?page=2), [Blitzcut](https://blitzcutai.com/blog/riverside-magic-clips-review-2026)). Non-action streams weak ([Eklipse blog](https://blog.eklipse.gg/featured/eklipse-gg-review.html)) |
| Set clip start and end (cold open, clean exit) | Weak | Clip boundaries are the most repeated clip-tool complaint (Riverside, Vizard, Opus). Cutting a hook in the first 3 seconds is [guess: still human] |
| Write the hook / title | Partial | Submagic, StreamLadder ClipGPT, Gling generate text. No source shows it is tested against results [guess] |
| Multicam switching | Auto, ok | AutoPod, SmartSwitch, Gling. Early/late switches, setup by hand; SmartSwitch failures in forum. Pros pick reaction shots and wide shots for meaning [guess] |
| Reframe to 9:16 and keep the subject | Auto, flaky | Auto Reframe regressions ([Adobe forum](https://community.adobe.com/t5/premiere-pro-bugs/auto-reframe-sequence-making-strange-decisions/idc-p/14440056)). Two subjects, screen share and gameplay + face cam still need layout by hand (StreamLadder asks you to place layout) |
| Captions: timing and style | Auto, good | Everyone has it. Riverside style options narrow. Pro still fixes names, jargon, line breaks [guess] |
| B-roll choice | Partial, weak | Off-topic footage on niche subjects ([ucstrategies](https://ucstrategies.com/news/submagic-review-2026-pricing-features-is-it-worth-it-for-creators/)). B-roll that adds meaning, not decoration [guess] |
| Pacing, zooms, punch-ins | Partial | Captions AI Zoom, Gling auto framing. No source tests if zooms land on the right word [guess] |
| Music pick, beat sync, ducking | Auto for sync and ducking; weak for pick | Premiere Auto Ducking and Remix, Resolve beat markers and Music Extender, CapCut beat cut. Choosing music that fits the mood [guess: human] |
| Dialogue cleanup, loudness | Auto, good | Enhance Speech, Studio Sound, Resolve Audio Assistant. Premiere is described as a "studio" claim only by the vendor ([Adobe](https://www.adobe.com/products/premiere/ai-video-editing.html)); artifacts on rough audio [guess] |
| Colour and look | Auto basic only | Auto Color, Color Match are corrections only. A consistent look across a series is a human call [guess] |
| Sound effects and emoji | Partial | CapCut, Captions add sound. Taste-based; no source tests it [guess] |
| Thumbnail and title test | Weak | Riverside AI thumbnails (Grow plan), Gling title ideas. No source shows tested results |
| Dubbing | Auto, newer | Opus (Pro), Captions (29 languages), Descript, Riverside. Lip-sync quality not tested here [guess] |
| Final QA (export spec, safe zones, loudness, legal) | Not auto | I found no tool that checks platform specs before export [guess; absence of evidence, searched only vendor pages] |
| Brand consistency | Partial | Opus brand templates (1/1/4 by plan), Vizard brand kit |
| Stream moment mark in real time | Partial | Eklipse voice command is the only one found |

## 5. What this means for creator-skills (opinion, [guess])

1. The big tools are one-click and credit-priced. Users complain about billing and clip edges, not about speed. A free, local, checkable command set wins on cost and trust.
2. Where tools are weakest and our fixed commands can be strongest: clip boundary rules (cold open, clean exit, no mid-word cut), spec and loudness QA before export, caption cleanup (names, line breaks), reframe sanity checks (subject inside safe zone), multicam switch rules you can see and tune.
3. Checkpoint beats one-click for trust. Gling and AutoPod, which output an editable timeline, have fewer quality complaints than one-click clippers [guess: based on complaint themes, not counted].
4. Agent editors (Cardboard, MakeMyClip, VibeClip, Riverside agent) are arriving. Our edge is "every creative step is a fixed, tested command", plus no cloud upload.
5. Not covered: TikTok-native tools (TikTok editor), YouTube Create, Veed, Kapwing, Pictory, Wisecut, TimeBolt, Recut, Klap, Munch were only seen in roundups. Check them before any claim about them. No Reddit data. No pricing for Eklipse/Vizard from a vendor page (503 and render errors).
