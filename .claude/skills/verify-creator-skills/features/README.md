# creator-skills verification map

The maintained recipes for proving each user-facing command. Read this, then the feature file.

## Baseline preconditions

- `uv sync` done; fixtures made with `vcs.py fixtures "$RUN"` (see `../SKILL.md`).
- Every drive goes through `vcs.py run "$RUN" <proof-name> -- creator-skills ...` and runs in `$RUN/fixtures/`.
- Rendered files go to `../evidence/`.

## Proof and skip reporting

- Proof = the evidence JSON: command, stdout, stderr, exit code. Name the feature id in the proof name (`eqa-good`, `reel-bad`).
- A command that writes a file also needs a second view of that file (`probe` or `export-qa`).
- Prove one passing and one failing input per feature.
- If a backend is missing (`doctor` says `can_* false`), report the feature as not verified with that reason. Do not count the other backend's run as proof of the missing one.

## Features

- [export-qa](./export-qa.md): check a finished video against a target.
- [loudness-qa](./loudness-qa.md): measure and fix loudness.
- [subtitles](./subtitles.md): check/fix an SRT, burn it into a video.
- [vertical](./vertical.md): crop a landscape video to a vertical target.
- [reel](./reel.md): join time ranges into one clip.
- [doctor, probe, targets](./tools.md): backend status, media facts, target list.
