"""One command for every check: uv run python tools/verify.py"""

import subprocess
import sys

STEPS = [
    ["python", "tools/agent_checks.py", "all"],
    ["uv", "run", "ruff", "check", "."],
    ["uv", "run", "ruff", "format", "--check", "."],
    ["uv", "run", "pytest", "-q"],
    ["uv", "run", "creator-skills", "targets"],
]

for step in STEPS:
    print("->", " ".join(step), flush=True)
    if subprocess.run(step, check=False).returncode:
        sys.exit(f"verify failed at: {' '.join(step)}")
print("verify: all green")
