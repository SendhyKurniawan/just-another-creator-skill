import os
import shutil
import subprocess
from pathlib import Path


class ToolMissing(Exception):
    """No backend program was found. The CLI exits 2 on this."""


class ToolFailed(Exception):
    """A backend program ran but failed."""


def env_key(name: str) -> str:
    return "CREATOR_SKILLS_" + name.upper().replace("-", "_")


def find(name: str) -> Path | None:
    override = os.environ.get(env_key(name))
    if override:
        return Path(override) if Path(override).is_file() else None
    found = shutil.which(name)
    return Path(found) if found else None


def run(exe: Path, *args: str, timeout: float = 600, stderr: bool = False) -> str:
    try:
        r = subprocess.run(
            [str(exe), *args],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as e:
        raise ToolFailed(f"{exe.name} timed out after {timeout:g} s") from e
    if r.returncode:
        raise ToolFailed(
            f"{exe.name} {' '.join(args[:2])} exit {r.returncode}: {(r.stderr or r.stdout).strip()[-500:]}"
        )
    return r.stderr if stderr else r.stdout
