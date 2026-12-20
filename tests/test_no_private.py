from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
TERMS = ROOT / ".private_terms"
SKIP = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache"}


@pytest.mark.skipif(not TERMS.exists(), reason="local-only list of words that must never be published")
def test_no_private_terms_in_repo():
    terms = [t.strip().lower() for t in TERMS.read_text(encoding="utf-8").splitlines() if t.strip()]
    hits = []
    for path in ROOT.rglob("*"):
        if path.is_file() and path != TERMS and not SKIP & set(path.relative_to(ROOT).parts):
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            hits += [f"{path.relative_to(ROOT)}: {t}" for t in terms if t in text]
    assert not hits, "\n".join(hits)
