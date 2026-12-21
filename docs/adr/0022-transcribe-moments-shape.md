# Transcribe, moments, shape: Transcript file, rule scores, edge-safe cut lists

Status: accepted (2026-12-21)

## Decision
- Domain (appended, nothing else changes). `Word` (ADR 0021) is reused. New:
  - `Moment(start_s, end_s, score: float, reasons: tuple[str, ...])`, frozen.
  - No `Transcript` type: a transcript is `list[Word]` in source order. Sentence ends are read from the word text (a word ending in `. ! ?`).
- File formats (JSON, UTF-8):
  - Transcript: `{"source": "name.mp4", "words": [{"text": "hi", "start": 0.0, "end": 0.4}]}`, seconds (same names as FilmCraft `transcript.set`, which counts ticks).
  - Moments: `{"source": "name.mp4", "moments": [{"start_s": 12.0, "end_s": 18.0, "score": 0.83, "reasons": ["loud", "keyword:wow"]}]}`, best first.
  - Shape output is the plain cut list text file (`START END` lines, ADR 0008) so `reel --cuts` reads it unchanged.
- Adapters:
  - `adapters/transcript.py`: `read(path) -> list[Word]` (ValueError names the problem: missing key, end before start, words out of order; FileNotFoundError), `write(path, source, words)`, `parse_inspect(log) -> list[Word]`, `generate(video, model="whisper-base", language="auto") -> list[Word]`.
  - `generate` runs one FilmCraft `run` script: `file.import`, `file.newSequenceFromClip`, `transcript.generate`, `transcript.inspect`. Word times come from `inspect` (ticks, 254016000000 per second; checked with `transcript.set` then `inspect` on this machine). Live only. The installed FilmCraft build here has no whisper feature ("built without the `whisper` feature"), so `generate` was never run against real speech; the failure message is passed on with the `transcript.downloadModel` hint. No SRT fallback was needed.
  - `adapters/moments.py`: `write(path, source, moments)`, `read(path) -> list[Moment]`.
  - Loudness comes from the existing `audio.levels` (RMS per 0.1 s). No new ffmpeg call.
- Core (imports domain only):
  - `core/moments.py`: `rank(words, levels: Levels, keywords: tuple[str, ...] = (), window_s=8.0, step_s=2.0, top=10) -> list[Moment]`. Tuned values: the first guesses held on the fixtures and stayed (weights 0.5/0.3/0.2, 12 dB, 8 s, 2 s, lead 0.4, tail 0.6, max 60, gap 0.5, aftermath 0.3). Per window, score 0 to 1 = 0.5 loud + 0.3 keyword + 0.2 speech rate. Loud: window peak RMS minus the clip median RMS, scaled (12 dB over median = 1). Keyword: share of keywords found (case-insensitive word match). Windows overlapping a better one by half or more are dropped. Speech rate: words per second over the clip median, capped at 1. `reasons` names the parts that scored (`loud`, `keyword:X`, `fast`). Laughter is not scored: no rule-based detector is reliable; a loud burst with few words is already covered by `loud`.
  - `core/shape.py`: `shape(moment, words, info: MediaInfo, max_s=60.0, lead_s=0.4, tail_s=0.6) -> Segment`. Start: move back to the start of the sentence that holds `moment.start_s` (setup), then back `lead_s` into the gap before the first word, never into the word before it. End: move forward to the end of the sentence that holds `moment.end_s` (payoff), then `tail_s` of aftermath into the gap after the last word. If longer than `max_s`, cut the setup first, then the aftermath, and still end on a sentence end. Clamp to `0..duration`. Never lands inside a word. Where there is no sentence punctuation (whisper often omits it), a gap between words over 0.5 s counts as a sentence break.
  - `shape_all(moments, words, info, ...) -> CutList`: shape each, merge overlaps, keep source order.
  - `core/reel.py`: `check_cutlist(cuts, info, target, words: list[Word] | None = None)`. With `words=None` it behaves as today (same findings, same order). With words, three findings are added after `duration`: `no_setup` (a range starts mid-sentence: the first word is not the first word of a sentence and the word before it ends under 0.15 s earlier), `no_aftermath` (less than 0.3 s of room after the last word, or the range ends mid-sentence), `mid_word` (a start or end falls strictly inside a word). Hints say how far to move.
- CLI:
  - `transcribe VIDEO --out FILE.json`: writes the transcript. Exit 0 ok; 2 bad input, video missing, FilmCraft or the speech model missing (message says `transcript.downloadModel`; no ffmpeg fallback: speech recognition is AI). Extra flags `--model`, `--language`.
  - `moments VIDEO --transcript FILE [--keywords a,b,c] [--window S] [--top N] --out FILE.json`: levels + rank + write. Exit 0 ok; 2 bad input (bad transcript, `--window` or `--top` not above 0).
  - `shape VIDEO --transcript FILE --moments FILE.json [--pick 1,3] [--max S] [--target NAME] --out FILE.txt`: shape the chosen moments (default all), write the cut list with `cutlist.write`, check against `--target` (default youtube-shorts), print the `check_cutlist` report with words. Exit 0 all ok, 1 a finding failed (as `reel-qa` today), 2 bad input.
  - `reel` gains `--transcript FILE` (optional): passes the words to `check_cutlist`. Without it, nothing changes.
- Skills: new `skills/transcribe-moments` (transcribe, moments, pick with the creator, shape, then `reel`; keyword advice; the cold open / clean exit rules from roadmap section 5). `skills/highlight-reel` gets one line pointing to it for choosing ranges.

## Tests (generated fixtures, no AI, ADR 0003)
- Transcript JSON fixture written by the test (a few sentences, known times). `tests/test_transcript_adapter.py`: round trip, each bad shape raises. `generate` is not run in CI; its mapping function is tested on a canned FilmCraft output string.
- `tests/test_moments_core.py`: planted loud spike plus a keyword in one window ranks first over a keyword-only and a loud-only window; no keywords still ranks the spike first; overlap drop; ties stable.
- Fixture clip with a tone burst at a known second (existing generator in `conftest.py`) for one end-to-end `moments` CLI test in `tests/test_cli.py`: the top moment contains the burst.
- `tests/test_shape_core.py`: start moves to sentence start, end to sentence end, never inside a word, `max_s` respected and still on a sentence end, clamps at 0 and duration, gap-based sentence breaks without punctuation, merge of overlaps.
- `tests/test_reel_core.py`: old calls unchanged; each new finding fails on a hand-made bad cut list and passes on the shaped one. A shaped list always passes (round trip test).

## Rejected
- A `Transcript` dataclass: it would hold only `list[Word]` and a source name; the JSON file carries the name.
- Reading the transcript as SRT/VTT: loses word times. SRT stays the fallback only when FilmCraft gives nothing finer.
- Our own speech recognition or a whisper dependency: AI in CI and a heavy dependency (ADR 0003, 0004).
- Laughter detection: no rule that works without a model. Skill tells the agent to read the transcript for it.
- Making `check_cutlist` require words: breaks `reel` and its tests; the new rules are opt-in.
- A separate `check_shape` function: it would repeat the order, range and duration checks.
- Applying `shape` inside `reel`: the creator must see and edit the cut list first (roadmap: checkpoints).

## Consequences
- `check_cutlist` gets an optional 4th argument; `reel` gets an optional `--transcript`. Both default to today's behaviour. Interface change: needs the COO's OK.
- Domain gains `Moment`. `adapters` gains `transcript.py`, `moments.py`. `core` gains `moments.py`, `shape.py`. Three new commands, one skill, site `SKILLS` list, glossary (Moment, Setup, Aftermath), foundation rows, CLAUDE.md feature map.
- Build order: domain, core (moments, shape, check), adapters, CLI, skill and docs; commit each floor.
