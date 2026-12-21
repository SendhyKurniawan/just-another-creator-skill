"""Helper for the verify-creator-skills skill.

uv run python .claude/skills/verify-creator-skills/vcs.py fixtures RUN_DIR
uv run python .claude/skills/verify-creator-skills/vcs.py run RUN_DIR NAME -- creator-skills ARGS...
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import static_ffmpeg.run

ROOT = Path(__file__).resolve().parents[3]
FFMPEG, FFPROBE = static_ffmpeg.run.get_or_fetch_platform_executables_else_raise()

CLIPS = {
    "good": ("testsrc=size=1080x1920:rate=30", True),
    "fps15": ("testsrc=size=1080x1920:rate=15", True),
    "noaudio": ("testsrc=size=1080x1920:rate=30", False),
    "landscape": ("testsrc=size=1920x1080:rate=30", True),
}

GOOD_SRT = """1
00:00:00,000 --> 00:00:01,500
Short and easy to read.
"""

BAD_SRT = """1
00:00:00,000 --> 00:00:00,400
This caption line is far too long to fit inside the forty two character limit at all.
"""

CUTS = "# start end\n0.0 0.8\n1.2 2.0\n"
BAD_CUTS = "1.5 1.0\n"


def fixtures(run: Path) -> None:
    d = run / "fixtures"
    d.mkdir(parents=True, exist_ok=True)
    for name, (src, audio) in CLIPS.items():
        args = [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", src]
        args += ["-f", "lavfi", "-i", "sine=frequency=440", "-c:a", "aac", "-shortest"] if audio else []
        subprocess.run(
            [*args, "-t", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(d / f"{name}.mp4")], check=True
        )
    for name, text in {
        "good.srt": GOOD_SRT,
        "bad.srt": BAD_SRT,
        "cuts.txt": CUTS,
        "bad_cuts.txt": BAD_CUTS,
    }.items():
        (d / name).write_text(text, encoding="utf-8")
    (run / "evidence").mkdir(exist_ok=True)
    print(json.dumps({"fixtures": sorted(p.name for p in d.iterdir()), "evidence": str(run / "evidence")}))


def run(run_dir: Path, name: str, cmd: list[str]) -> int:
    env = {**os.environ, "CREATOR_SKILLS_FFMPEG": FFMPEG, "CREATOR_SKILLS_FFPROBE": FFPROBE}
    p = subprocess.run(
        ["uv", "run", "--project", str(ROOT), *cmd],
        check=False,
        capture_output=True,
        text=True,
        env=env,
        cwd=run_dir / "fixtures",
    )
    record = {"command": cmd, "exit": p.returncode, "stdout": p.stdout.strip(), "stderr": p.stderr.strip()}
    (run_dir / "evidence").mkdir(parents=True, exist_ok=True)
    (run_dir / "evidence" / f"{name}.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(json.dumps(record))
    return p.returncode


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "fixtures":
        fixtures(Path(sys.argv[2]))
    elif len(sys.argv) >= 6 and sys.argv[1] == "run" and sys.argv[4] == "--":
        sys.exit(run(Path(sys.argv[2]), sys.argv[3], sys.argv[5:]))
    else:
        sys.exit(__doc__)
