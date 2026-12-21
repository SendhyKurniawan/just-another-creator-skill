# creator-skills roadmap: from checks to a creative editor

Written 2026-12-21. Goal: a creator gives a video (or a link to their own VOD) and gets finished, platform-ready videos back.
**Semi-auto** (default): the agent proposes and the creator approves at checkpoints. **Full-auto** (`--auto`): the agent makes every creative choice and only shows the result.
Every creative step is a fixed, tested `creator-skills` command. The agent never writes a one-off script.

Out of scope for now: DesignCraft, LightCraft, PdfCraft (set aside by the owner), photographer, print and PDF work.

## 1. Where we are: the 17 skills

Kind: **check** = measures a file and says pass or fail. **build** = makes a file from exact input (no choices). **creative** = makes a choice an editor would make.

| Skill | Commands | Kind | Who makes the creative choice today |
|---|---|---|---|
| export-qa | `export-qa` | check | — |
| loudness-qa | `loudness-qa --fix` | check + build | — |
| subtitle-cutting | `subtitles-qa --fix`, `burn-in` | check + build | the person writes or fixes the SRT |
| shorts-vertical | `vertical --focus/--track` | build | the person gives the focus or track file |
| highlight-reel | `reel --cuts` | check + build | the person writes the cut list |
| chapters-qa | `chapters-qa --fix` | check + build | the person writes the chapters |
| silence-cut | `silence-cut`, `silence-qa` | build + check | rule (pause length), no taste |
| music-ducking-qa | `ducking-qa`, `duck` | check + build | — |
| audio-cleanup-qa | `cleanup-qa --fix` | check + build | — |
| thumbnail-pack | `thumbnail-qa`, `thumbnail` | check + build | the person picks the image and the focus |
| end-screen-and-outro-kit | `end-screen-qa`, `end-screen-build` | check + build | — |
| emote-pack | `emote-pack`, `emote-qa` | build + check | the person brings the art |
| channel-art | `channel-art-qa`, `channel-art` | check + build | the person brings the art |
| lower-third-pack | `lower-third(s)`, `lower-third-qa` | build + check | the person gives name and title |
| animated-captions | `captions-animate`, `-qa` | build + check | style choice only (pop, karaoke) |
| stream-scenes-kit | `stinger`, `scene`, `alert` + `-qa` | build + check | preset choice only |
| artcraft | `doctor` | control | — |

**Verdict:** a strong quality-control desk and a good set of "make this exact file" tools. **Zero commands make a creative choice.** Every choice (which moments, where to crop, what to zoom, which look, which music, which frame for the thumbnail) still comes from the person or from the agent writing ad-hoc reasoning with no tool behind it. Also missing: one command that runs a whole job from start to end.

## 2. The gap: what a pro editor does that has no command

| Editor step | Today | Needed |
|---|---|---|
| Get the footage, make a transcript | by hand | `ingest` (local file or the creator's own VOD link) + `transcribe` (local whisper, words with times) |
| Find the good moments | by hand | `moments`: scored list from rules (loud spikes, laughter, chat speed, keywords, speech speed, scene changes) |
| Shape each moment (setup, payoff, aftermath) | by hand | `shape`: grows each moment to a clean start/end, snapped to pauses and sentence ends |
| Split a long stream into topic videos | no | `segments`: 3-5 min one-topic videos from the transcript and moments |
| Pick the hook / cold open | no | `hook`: best 3-8 s line, moved to the front |
| Follow the face for vertical | needs a track file | `track`: face/subject track file, feeds `vertical --track` |
| Gameplay + facecam in one vertical frame | no | `layout`: stacks a facecam box over gameplay (split, picture-in-picture), checked inside the safe zone |
| Punch-in zooms on emphasis | no | `zoom`: keyed zooms on laughs, shouts, key words; face-aware |
| Transitions between cuts | no (`reel` hard-cuts) | `reel --transition` + rules (when to dissolve, when to hard-cut) |
| Cut on the beat | no | `beats` + `reel --snap beats` |
| Color look | no | `look`: LUT or preset per style, plus shot match |
| B-roll / pop-ins over talk | no | `broll`: places clips from the creator's own library on matching words |
| Sound effects on cuts and zooms | no | `sfx`: whoosh, hit, riser from the creator's library, placed by rule |
| Music bed that fits the length | `duck` only | `music`: picks by mood/BPM from the library, fits the length, then ducks |
| Hook text, emoji pops, callouts | no | `overlay`: text and sticker pops from a cue list |
| Thumbnail frame | the person picks | `frames`: best frames (face open, sharp, high contrast), then `thumbnail` |
| Title, description, tags | no | `meta-qa`: checks length and keyword rules; the agent writes the words |
| Export all platforms at once | one command per file | `pack`: one source, every target, every check |
| Change only what the feedback names | no | `revise`: edits the same project file by segment id |
| Remember the creator's taste | no | `style`: a house-style file (captions, zoom strength, look, transitions, music, loudness) every command reads |
| Copy a reference video's style | no | `learn-style`: measures a reference (cut rate, caption look, zoom rate, loudness) into a style file |

## 3. The sky version

One pipeline, many fixed commands, one project folder.

```
creator-skills make shorts  VOD --style mystyle.json [--auto]
creator-skills make reel    VOD --style ... [--auto]
creator-skills make talking-head RAW --style ... [--auto]     # silence cut, captions, zooms, music, look
creator-skills make podcast-clips EPISODE --style ... [--auto]
```

Each `make` is a fixed recipe of the commands below. It writes a project folder with `plan.json` (every choice, with its reason) and stops at checkpoints unless `--auto`:

1. **Shortlist**: scored moments, the agent's picks, why. Creator approves or swaps.
2. **Rough cut**: shaped cuts rendered fast. Creator approves or notes changes.
3. **Final**: polished render + every QA check + thumbnails + metadata. Creator approves upload.

Feedback at any checkpoint goes to `revise` (same project, only the named parts change) and, if it is a lasting taste rule, into the style file. That is how the tool learns a creator without AI in the tool itself.

**Rule for every new command:** the tool measures and renders. The AI only chooses from lists the tool made, and every choice is written into `plan.json`. The CI checks run on generated fixtures (a click track for beats, a moving colour block for tracking, a fixture transcript JSON for moments), never on AI output (ADR 0003 stays).

## 4. Build order

Each item = foundation check + ADR, then a builder. Sizes: S/M/L.

**Phase 1: understand the footage (feeds everything)**
1. `transcribe` (M): local whisper via FilmCraft `transcript.generate`, export words with times; fixture = a given transcript JSON in CI.
2. `moments` (M): rule scores per window, ranked JSON. Check: fixture with a planted loud spike and keyword is ranked first.
3. `shape` (S): grow moments to pauses and sentence ends; extend `check_cutlist` with no-setup / no-aftermath rules.
4. `track` (M): subject track file from frames (motion/face box, no AI model in CI: moving colour block fixture).
5. `scenes` (S): FilmCraft `clip.sceneEditDetection`, ffmpeg scene filter fallback.

**Phase 2: the pipeline skeleton**
6. Project folder + `plan.json` type (L): the one source of truth every command reads and writes.
7. `make shorts` and `make reel` with checkpoints and `--auto` (L).
8. `style` file (M): read by captions, zoom, look, transitions, loudness.
9. `revise` (M): change one segment in the plan, re-render only that part.

**Phase 3: creative picture and sound**
9b. `layout` for gameplay + facecam Shorts (M): the most common streamer Short; tools make the user place it by hand.
10. `zoom` (M), 11. `reel --transition` (S), 12. `beats` + snap (M), 13. `look` (S), 14. `sfx` (M), 15. `music` fit + duck (M), 16. `overlay` (hook text, emoji, callouts) (M), 17. `broll` (M), 18. `segments` + `hook` (M).

**Phase 4: package and learn**
19. `frames` best-frame picker for thumbnails (M), 20. `pack` all platforms (S), 21. `meta-qa` (S), 22. `learn-style` from a reference (L), 23. `make talking-head`, `make podcast-clips` (M each).

## 5. Rules carried over (remade in fresh words, from editing practice)

- A moment is setup, payoff, aftermath. Cutting only the peak feels abrupt.
- Inside one video keep source order; do not jump far without a reason.
- Zoom only where it is earned (a laugh, a shout, a reveal), not on a timer.
- Feedback changes the same project, never a new copy.
- Captions never show sound tags like [laughs] unless the creator wants them.
- Before showing a cut, check it against every rule the creator already gave.

## 6. What the market check says (docs/research/auto-edit-tools.md)

- Paid one-click tools (Opus Clip, Eklipse, Vizard, Submagic, Riverside) are credit-priced; the loudest complaints are billing, then **clip edges** (start and end off, key moments missed) and off-topic B-roll.
- Tools that give an editable timeline with checkpoints (Gling, AutoPod, Descript) get fewer quality complaints [guess]. This backs semi-auto as the default.
- No tool found checks platform specs, safe zones and loudness before export. That is already our strongest part.
- Pros still win on: clip boundaries and cold opens, hooks, B-roll and music choice, zooms and SFX by taste, one look across a series. These are exactly Phase 1 `shape`/`hook` and Phase 3 + the `style` file.

**Our edge to build on:** free, local (no cloud upload), every creative step a visible, tunable, tested command, checkpoints by default, QA built in.
**Priority change from this:** `shape` (clip edge rules: cold open, clean exit, no mid-word cut) is the first creative command after `transcribe`/`moments`, and `layout` joins Phase 3 early.
