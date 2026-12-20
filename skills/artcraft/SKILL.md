---
name: artcraft
description: Drive the ArtCraft apps (FilmCraft video, EffectCraft motion, PhotoCraft raster, VectorCraft vector; free open-source Adobe-style apps by storytold) through MCP or their CLI, and set up or fix their MCP servers. Use when another creator-skills skill says "drive the app", or when the user asks to connect, set up or troubleshoot an ArtCraft app.
---

# ArtCraft control

This skill is only HOW to drive the apps. WHAT good work looks like lives in the craft skills (`export-qa`, ...). The apps are alpha: when this page and the installed app disagree, trust `<app>-cli --help` and `<app>-cli describe <command-id>`.

## 1. Find what is installed

Run `uvx creator-skills doctor`. It prints the path of every app CLI (`filmcraft-cli`, `effectcraft-cli`, `photocraft-cli`, `vectorcraft-cli`) and of `ffmpeg`/`ffprobe`. On Windows the CLIs sit next to the app (`%ProgramFiles%\<App>\<app>-cli.exe`) and are not on PATH. Point to another copy with `CREATOR_SKILLS_<APP>_CLI=<path>`.

No app and no FFmpeg → tell the user to install ArtCraft from https://github.com/storytold (the Launcher installs all apps) or FFmpeg, then stop.

## 2. Pick the channel (first that works)

1. **MCP tools from the app are in your tool list** (`command_list`, `command_run`, `*_inspect`, `render_*`): use them.
2. **A shell on the user's machine**: call the CLI with its full path. One command per call, JSON out, exit 0 ok / 1 command failed / 2 usage error.
3. **A cloud sandbox** is another machine: it cannot reach the user's app. Only prepare files (`.jsonl` command scripts, `.srt`, media lists).
4. **Last resort**: computer use on the window. Prefer menus and command ids over shortcuts with `[` `]` (they break on non-US keyboards).

## 3. Live or headless

| Mode | Server args | Use when |
|---|---|---|
| Live (bridge) | `mcp --bridge 127.0.0.1:<port>` | the user wants to watch; screenshots and `ui_*` tools work. The app must already run with `--control <port>` |
| Headless | `mcp` | file jobs; always starts; no window |

| App | Port | Extra |
|---|---|---|
| FilmCraft | 9876 | no auth |
| EffectCraft | 9877 | no auth |
| PhotoCraft | 7878 | token file `~/.photocraft-control.token`; file access only inside `--automation-read-root` / `--automation-write-root` (use the Pictures folder) |
| VectorCraft | 7979 | no auth |

Never edit a project file headless while the same project is open in the app: two writers lose work. Use live mode instead.

## 4. Set up MCP (only when asked, or when tools are missing)

Ask before editing any config and back it up first. Never print tokens.

Claude Code, once per app (Windows path shown; macOS: `$HOME/.artcraft/bin/<app>-cli`):
```
claude mcp add --scope user filmcraft -- "C:\Program Files\FilmCraft\filmcraft-cli.exe" mcp --bridge 127.0.0.1:9876
claude mcp add --scope user filmcraft-headless -- "C:\Program Files\FilmCraft\filmcraft-cli.exe" mcp
```
PhotoCraft live adds `--control-token-file <home>/.photocraft-control.token`; PhotoCraft headless adds `--automation-read-root <dir> --automation-write-root <dir>`.

Claude Desktop: the same command and args under `mcpServers` in `claude_desktop_config.json` (Windows `%APPDATA%\Claude\`, Store install also `%LOCALAPPDATA%\Packages\Claude_*\LocalCache\Roaming\Claude\`; macOS `~/Library/Application Support/Claude/`). Double the backslashes. Fully quit and reopen Claude after.

Launcher for live mode: start the app with `--control <port>` (PhotoCraft also with the token file and roots). Then check: `command_list` returns a non-empty list.

## 5. Ground rules for every app

- **Discover, don't guess.** `command_list {"filter": "..."}` or `<app>-cli commands <filter>`, then `describe <id>` for exact params. Unknown params are rejected with the accepted list: read it, fix, retry once.
- **Work on a copy.** Open, then save-as a new file before the first change (CLI: `--save-as`). Never overwrite the user's project or media.
- **Explicit targets.** Pass ids (`clips`, `item`, `layers`, `ids`) instead of relying on the selection. Re-inspect after any step that creates or moves things; ids come from inspect, never from memory.
- **Small steps, then look.** After each visible change render a frame or screenshot and look at it. Wrong → undo (`edit.undo`).
- **Long jobs.** Exports and filters can be jobs: pass `"wait": true`, or poll `jobs.list` and cancel with `jobs.cancel`.
- **Save and export only with the user's OK**, to a new path. Then check the output with the matching check (video: `uvx creator-skills export-qa <file> --target <name>`).
- **Close the control port when done.** FilmCraft, EffectCraft and VectorCraft have no auth on it.

App quirks worth knowing before you start:
- FilmCraft time is in ticks: 254,016,000,000 per second; commands also take `seconds`, `frame` or `timecode`. Offline media makes export exit 1: check `media.status` first.
- EffectCraft: keyframe `time` is layer time, `render_frame` is comp time; pass `timeBase: "comp"` for moved layers. Name layers when you create them.
- PhotoCraft: path-taking `file.*` commands are refused over automation; use `doc_open` / `doc_save` / `doc_export` inside the roots.
- VectorCraft: units are points, y down, origin top-left of the first artboard; batch steps can reference earlier results as `"$N"`.

## 6. Troubleshooting

| Symptom | Fix |
|---|---|
| Live server "disconnected" at start | App was not running with `--control`. Start it via the launcher, then re-enable the server; or use headless |
| Port in use | Quit every window of that app; no two apps on one port |
| `command not found` / spawn error | Use the full CLI path; macOS: the CLI may be a separate download into `~/.artcraft/bin/` |
| macOS "developer cannot be verified" | `xattr -dr com.apple.quarantine <cli path>` |
| Config change ignored (Windows) | Claude from the Store reads the copy under `%LOCALAPPDATA%\Packages\Claude_*` |
| App crashes or blank window | Launch once with `WGPU_BACKEND=vulkan` (or `dx12`) |
| Edits not visible in the window | You are on the headless server: switch to live |

Control facts adapted from Vinciux99/artcraft-claude-skills (MIT); see THIRD_PARTY_NOTICES.md.
