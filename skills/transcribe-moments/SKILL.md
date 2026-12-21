---
name: transcribe-moments
description: Find the best moments of a long video from its speech and sound, then cut each one on clean sentence edges for a highlight reel or Short. Use when the user wants "the best parts", "find the clips", "auto highlights", "cut the funny bit" or a Short from a long stream, podcast or talk.
---

# Transcribe, find moments, shape

Three steps turn a long video into cut lists with clean edges. The tool scores and shapes; you and the user pick.

## 1. Transcribe

```
uvx creator-skills transcribe <video> --out transcript.json
```
Runs local speech-to-text in FilmCraft (`transcript.generate`, whisper) and saves every word with its start and end in seconds. It needs FilmCraft with speech-to-text and a model: if it exits 2, run `filmcraft-cli exec transcript.downloadModel` (or ask the user to install it). A transcript from another tool works too if it has the same shape: `{"words": [{"text", "start", "end"}]}` in seconds.

## 2. Rank the moments

```
uvx creator-skills moments <video> --transcript transcript.json --keywords "wow,no way" --out moments.json
```
Scores 8-second windows: loud peaks (50%), keyword hits (30%), fast speech (20%). Output is best first, each with a score and `reasons` (`loud`, `keyword:...`, `fast`). Add the user's own words as keywords: names, jokes, "let's go". Use `--window` for longer or shorter clips and `--top` for how many.

Read the top few against the transcript. The score is a hint, not taste: drop a loud moment that is only a mic bump, and add laughs or reactions the rules cannot hear. Laughter is not scored.

## 3. Shape and cut

```
uvx creator-skills shape <video> --transcript transcript.json --moments moments.json --pick 1,3 --target youtube-shorts --out cuts.txt
uvx creator-skills reel <video> --cuts cuts.txt --target youtube-shorts --transcript transcript.json --out reel.mp4
```
`shape` grows each pick to whole sentences, so the clip has setup, payoff and a beat of aftermath, and never starts or ends inside a word. Overlapping picks merge. `--max` (default 60 s) trims the setup first. It writes a plain cut list the `highlight-reel` skill reads; edit it by hand if a range is wrong.

`--transcript` on `reel` and the `shape` report check each range: `no_setup` (starts mid-sentence), `no_aftermath` (ends mid-sentence or with no beat after the last word), `mid_word`. Exit 1 means a finding failed; fix the times and run again.

## Craft the check cannot see

- **Cold open**: if a range starts with "and so" or a reply, start one sentence earlier or drop it. Open on the hook.
- **Clean exit**: end on the payoff, not on the next topic's first word.
- **Whisper edits**: punctuation may be missing, so sentences are also split at pauses over 0.5 s. Word times are good to about a tenth of a second; listen to every join.
- Keep ranges in source order; the loudness and caption steps come after, in `loudness-qa` and `subtitle-cutting`.

Report in 2-3 lines: how many moments, which you picked and why, PASS/FAIL. Not checked: whether the moment is funny or true.
