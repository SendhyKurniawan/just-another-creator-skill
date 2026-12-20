import ast
from pathlib import Path

PKG = Path(__file__).parent.parent / "src" / "creator_skills"
ALLOWED = {
    "domain": set(),
    "core": {"domain"},
    "adapters": {"domain", "adapters"},
}


def _internal_imports(path: Path) -> set[str]:
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        names = [node.module or ""] if isinstance(node, ast.ImportFrom) else []
        names += [a.name for a in node.names] if isinstance(node, ast.Import) else []
        found |= {n.split(".")[1] for n in names if n.startswith("creator_skills.")}
    return found


def test_layers_import_only_downward():
    problems = []
    for path in PKG.rglob("*.py"):
        layer = path.relative_to(PKG).parts[0].removesuffix(".py")
        if layer in ALLOWED:
            bad = _internal_imports(path) - ALLOWED[layer] - {layer}
            problems += [f"{path.name} ({layer}) imports {b}" for b in sorted(bad)]
    assert not problems, "layers import only downward: domain -> core -> adapters -> cli\n" + "\n".join(
        problems
    )
