---
name: verify-creator-skills
description: Drive the creator-skills CLI the way a user (or a skill in skills/) does, on generated fixture clips, and save proof. Use after changing a command, an adapter, a target in platforms.json or a skill's steps, when unit tests pass but you need to see the real command work end to end.
---

# Verify creator-skills

The surface is one short-lived CLI, `creator-skills <command>`. It prints one JSON line. Exit 0 = pass, 1 = fail (findings), 2 = tool missing or bad input. There is no server: each drive is one command in a run folder. `tools/verify.py` is the unit/CI gate; this skill is the "does it really work" check.

## Launch

From the repo root:

1. `uv sync` (once).
2. Pick a run folder outside the repo: `RUN="$TEMP/creator-skills-verify/<short-id>"`. A new id per run, so runs never share files.
3. `uv run python .claude/skills/verify-creator-skills/vcs.py fixtures "$RUN"`

Ready when it prints `{"fixtures": [...], "evidence": "..."}`. It makes in `$RUN/fixtures/`:

| File | What it is |
|---|---|
| `good.mp4` | 1080x1920, 30 fps, h264 + aac, 2 s (passes export-qa for tiktok/reels/shorts) |
| `fps15.mp4` | same but 15 fps (fails fps) |
| `noaudio.mp4` | no audio track (fails audio) |
| `landscape.mp4` | 1920x1080, 30 fps (input for vertical and reel) |
| `good.srt` / `bad.srt` | one clean cue / one cue too long and too short |
| `cuts.txt` / `bad_cuts.txt` | two good ranges / one range with end before start |

The sine tone measures about -21.8 LUFS, so `loudness-qa` on `good.mp4` fails by design and `--fix` has real work to do.

## Doctor

`uv run creator-skills doctor`. Read `can_*` flags. Without env vars `ffmpeg`/`ffprobe` may be `null`; the helper's `run` sets `CREATOR_SKILLS_FFMPEG` and `CREATOR_SKILLS_FFPROBE` to the static ffmpeg build, so every drive has the fallback. FilmCraft paths (`filmcraft-cli` not null) are tried first by burn-in, vertical, reel, probe. Report which backend a run used if it matters.

## Drive

Always through the helper, so the command, stdout, stderr and exit code are saved:

```
uv run python .claude/skills/verify-creator-skills/vcs.py run "$RUN" <proof-name> -- creator-skills <command> <args>
```

It runs in `$RUN/fixtures/`, so use bare fixture names. Write rendered output into evidence: `--out ../evidence/<name>.mp4`. Recipes per feature: `features/README.md`.

## Evidence

- Each drive writes `$RUN/evidence/<proof-name>.json` (`command`, `exit`, `stdout`, `stderr`).
- A command that writes a file is proved twice: its own JSON, plus a second view of the file: `... run "$RUN" <name>-probe -- creator-skills probe ../evidence/<name>.mp4` (or `export-qa` on it).
- Prove both sides: one input that passes (exit 0) and one that fails with the expected `check` names (exit 1). Exit 2 is a failed proof unless the recipe expects it.
- Use the real CLI only. No calls into `creator_skills` Python functions, no mocks.

## Cleanup

`rm -rf "$RUN/fixtures"`. Keep `$RUN/evidence/`: that is the proof; give its path in the report. Nothing keeps running, so there is nothing to kill. If FilmCraft was used and left a window open, close only one you started.

## Helpers

- `vcs.py fixtures RUN_DIR`: make the fixtures above and `RUN_DIR/evidence/`.
- `vcs.py run RUN_DIR NAME -- CMD...`: run `uv run --project <repo> CMD...` in `RUN_DIR/fixtures`, save `RUN_DIR/evidence/NAME.json`, exit with the command's exit code.
