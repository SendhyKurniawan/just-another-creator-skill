"""ArtCraft app registry. Facts remade from Vinciux99/artcraft-claude-skills (MIT), see THIRD_PARTY_NOTICES.md."""

import os
import sys
from dataclasses import dataclass
from pathlib import Path

from creator_skills.adapters import tools


@dataclass(frozen=True)
class App:
    id: str
    name: str
    port: int
    token_file: str | None = None


APPS = {
    a.id: a
    for a in (
        App("filmcraft", "FilmCraft", 9876),
        App("effectcraft", "EffectCraft", 9877),
        App("photocraft", "PhotoCraft", 7878, token_file="~/.photocraft-control.token"),
        App("vectorcraft", "VectorCraft", 7979),
    )
}


def _install_dirs(app: App) -> list[Path]:
    if sys.platform == "win32":
        roots = [os.environ.get("ProgramFiles"), os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")]
        return [Path(r) / app.name for r in roots if r]
    # shortcut: macOS paths come from the upstream kit and are unverified; Linux has no known install dir yet.
    return [Path.home() / ".artcraft" / "bin", Path(f"/Applications/{app.name}.app/Contents/MacOS")]


def cli(app_id: str) -> Path | None:
    app = APPS[app_id]
    exe = f"{app.id}-cli" + (".exe" if sys.platform == "win32" else "")
    if os.environ.get(tools.env_key(f"{app.id}-cli")):
        return tools.find(f"{app.id}-cli")
    return tools.find(exe) or next((d / exe for d in _install_dirs(app) if (d / exe).is_file()), None)


def run(app_id: str, *args: str, timeout: float = 600) -> str:
    exe = cli(app_id)
    if exe is None:
        raise tools.ToolMissing(
            f"{APPS[app_id].name} CLI not found; install ArtCraft or set {tools.env_key(app_id + '-cli')}"
        )
    return tools.run(exe, *args, timeout=timeout)
