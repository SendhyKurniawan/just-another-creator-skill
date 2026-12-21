---
name: highlight-reel
description: Cut the best moments of a long video (stream, podcast, match, vlog) into one short highlight clip from a list of time ranges, then check it against the platform. Use when the user wants a "highlight reel", "best bits", "clip this stream", "supercut", or a short made from several parts of one long video.
---

# Highlight reel

A reel is a promise kept fast: every range earns its seconds or goes. The tool joins the ranges and checks the file. You pick the moments and write the cut list.

## 1. Find the moments

Probe the source for its length, then watch or scrub it:
```
uvx creator-skills probe <video>
```
Good moments have a clear start and a payoff: the joke and the laugh, the play and the reaction, the question and the sharp answer. Use what you have to find them: chat spikes, the user's own timestamps, a transcript, loud parts of the audio. Note each one as a start and an end time. For a long talking video, the `transcribe-moments` skill ranks moments and writes a cut list with clean sentence edges.

## 2. Write the cut list

A text file, one range a line, in the order the reel plays:
```
# reel for the Friday stream
12:04 12:19      # the bet
1:02:40 1:03:02  # the comeback
1:47:10.5 1:47:21
```
Times are seconds (`725.5`) or `m:ss` / `h:mm:ss`, with decimals if you need them. `#` starts a comment.

- Ranges run forward and never overlap. To show something out of order, cut it in an editor instead.
- Start each range a beat before the moment (0.5-1 s of setup) and end it just after the payoff, before the energy drops.
- The total must fit the target: Shorts and Reels 3 min, TikTok 10 min.

## 3. Cut and check

```
uvx creator-skills reel <video> --cuts <cuts.txt> --target <name> --out <out.mp4>
```
See `uvx creator-skills targets` for names. It checks the cut list first. If the list fails, nothing is rendered and the findings name the bad ranges by line order: `order` (overlap or backwards), `inside` (past the end of the source, or end before start), `min_length` (under 0.5 s), `duration` (too long for the target). Fix the list and run it again.

A good list is cut (FilmCraft when it is installed, FFmpeg otherwise) and the new file gets the export check: `passed`, `findings`. Exit 0 pass, 1 fail, 2 for bad input or a missing tool.

The reel keeps the source shape. For a vertical reel from a landscape source, run the `shorts-vertical` skill on the reel output; check against a landscape target such as `youtube-1080p` first. Add captions last, with the `subtitle-cutting` skill.

## 4. Craft the check cannot see

- **Open strong**: the first range is the best one or the most curious one. Viewers decide in the first 2 seconds.
- **Hard cuts are fine** when each range starts on action. If a jump feels rough, start the next range a little later, on movement.
- **Sound at the joins**: a cut in the middle of a word or a loud music change hurts more than a picture jump. Move the edge to a pause.
- **Context**: if a moment needs setup the viewer did not see, add a caption or drop the moment.
- **End clean**: finish on the payoff or a reaction, not a fade into nothing.

Audio levels can jump between ranges. Run the `loudness-qa` skill on the reel.

## 5. Report

Done when `reel` exits 0 and you have watched every join. Report in 2-3 lines: target, number of ranges and total length, PASS/FAIL.

Not checked: whether the moments are good. The tool cannot see or hear. Watch it.
