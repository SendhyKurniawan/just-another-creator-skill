import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent


def test_site_is_built_from_current_skills():
    r = subprocess.run(
        [sys.executable, "tools/build_site.py", "--check"],
        check=False,
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0, r.stderr


def test_every_skill_page_is_in_the_sitemap():
    sitemap = (ROOT / "site" / "sitemap.xml").read_text(encoding="utf-8")
    for skill in (ROOT / "skills").iterdir():
        assert f"/skills/{skill.name}/</loc>" in sitemap
