"""Repo checks for agent-written code. Stdlib only.

  python tools/agent_checks.py boundaries [--changed | FILE...]
  python tools/agent_checks.py comments
  python tools/agent_checks.py all [--changed]
  python tools/agent_checks.py hook        (PostToolUse hook: reads the tool JSON on stdin)

Exit 1 with one line per problem. Each line names the fix.
"""

import os
import re
import subprocess
import sys

ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    "out",
    "bin",
    "obj",
    "Packages",
    "DevPackages",
    "__pycache__",
    ".claude",
    "tools",
}
EXTS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte", ".py", ".lua", ".luau", ".cs"}
C_LIKE = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte", ".cs"}
RUNTIME_PAIRS = [{"client", "server"}, {"renderer", "main"}]
ROBLOX = {
    "serverscriptservice": "server",
    "serverstorage": "server",
    "starterplayer": "client",
    "starterplayerscripts": "client",
    "startergui": "client",
    "replicatedstorage": "shared",
    "replicatedfirst": "client",
}
PER_FILE = {".py": "uv run ruff check --fix {file} && uv run ruff format {file}"}
EXTERNAL_NS = {"system", "sandbox", "microsoft", "editor", "unity", "unityengine"}


def rel_parts(path):
    parts = os.path.relpath(os.path.normpath(path), ROOT).replace("\\", "/").lower().split("/")
    while parts and parts[0] in {"src", "code", "electron"}:
        parts = parts[1:]
    return [p.removeprefix("electron-") for p in parts]


def import_specs(path, text):
    ext = os.path.splitext(path)[1]
    if ext in C_LIKE - {".cs"}:
        return re.findall(
            r"""(?:\bfrom\s+|\bimport\s*\(\s*|\brequire\s*\(\s*|^\s*import\s+)['"]([^'"]+)['"]""",
            text,
            re.MULTILINE,
        )
    if ext == ".py":
        return re.findall(r"^\s*from\s+(\.*[\w.]*)\s+import\b", text, re.MULTILINE) + re.findall(
            r"^\s*import\s+([\w.]+)", text, re.MULTILINE
        )
    if ext in {".lua", ".luau"}:
        return re.findall(r"\brequire\s*\(\s*([^)\n]+)\)", text)
    if ext == ".cs":
        return re.findall(r"^\s*(?:global\s+)?using\s+(?:static\s+)?([\w.]+)\s*;", text, re.MULTILINE)
    return []


def resolve(path, spec):
    """Project-relative parts of an import target, or None for third-party code."""
    ext = os.path.splitext(path)[1]
    here = os.path.dirname(path)
    s = spec.strip().strip("'\"")
    if s.startswith("."):
        if ext == ".py":
            dots = len(s) - len(s.lstrip("."))
            base = here
            for _ in range(dots - 1):
                base = os.path.dirname(base)
            return rel_parts(os.path.join(base, *filter(None, s[dots:].split("."))))
        return rel_parts(os.path.join(here, s))
    if ext in C_LIKE - {".cs"}:
        m = re.match(r"^(?:@|~|#)?/?(?:src/)?(.+)$", s)
        local = s[:2] in {"@/", "~/", "#/"} or s.startswith("src/")
        return [p.lower() for p in m.group(1).split("/")] if local else None
    if ext == ".py":
        top = s.split(".")[0]
        if not any(os.path.isdir(os.path.join(ROOT, d, top)) for d in ("", "src")):
            return None
        return rel_parts(os.path.join(ROOT, *s.split(".")))
    tokens = [t.lower() for t in re.findall(r"[A-Za-z_]\w*", s)]
    if ext == ".cs":
        return None if not tokens or tokens[0] in EXTERNAL_NS else tokens[1:]
    # shortcut: Luau instance paths are matched by names only; script.Parent hops out of a feature are not caught.
    if "packages" in tokens or "_index" in tokens:
        return None
    tokens = [
        t
        for t in tokens
        if t not in {"game", "script", "parent", "getservice", "waitforchild", "findfirstchild"}
    ]
    if tokens and tokens[0] in ROBLOX:
        tokens = [ROBLOX[tokens[0]]] + tokens[1:]
    return tokens


def feature(parts):
    return parts[parts.index("features") + 1] if "features" in parts[:-1] else None


def runtime(parts):
    return parts[0] if parts and any(parts[0] in p for p in RUNTIME_PAIRS) else None


def is_shared(parts):
    return "shared" in parts[:2] and not feature(parts)


def check_file(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    src = rel_parts(path)
    if os.path.splitext(path)[1] == ".cs":
        ns = re.search(r"^\s*namespace\s+([\w.]+)", text, re.MULTILINE)
        if ns:
            src = [t.lower() for t in ns.group(1).split(".")[1:]] + src[-1:]
    shown = os.path.relpath(path, ROOT).replace("\\", "/")
    for spec in import_specs(path, text):
        tgt = resolve(path, spec)
        if not tgt:
            continue
        f, g = feature(src), feature(tgt)
        if f and g and f != g:
            yield f"{shown}: imports features/{g} from features/{f}. Features are islands: move the shared part to shared/, or wire both features together in the app entry."
        elif is_shared(src) and (g or runtime(tgt)):
            yield f"{shown}: shared/ imports {'features/' + g if g else runtime(tgt)}. shared/ is the bottom layer: move this code into that feature or runtime."
        elif {runtime(src), runtime(tgt)} in RUNTIME_PAIRS:
            yield f"{shown}: {runtime(src)} code imports {runtime(tgt)} code. Only shared/ crosses runtimes: move the common part there."


def git(*args):
    r = subprocess.run(
        ["git", *args],
        check=False,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if r.returncode:
        sys.exit(f"agent_checks: git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def changed_files():
    names = git("diff", "HEAD", "--name-only", "--diff-filter=AM").splitlines()
    names += git("ls-files", "--others", "--exclude-standard").splitlines()
    return [os.path.join(ROOT, n) for n in names if os.path.splitext(n)[1] in EXTS]


def all_files():
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        yield from (os.path.join(d, f) for f in files if os.path.splitext(f)[1] in EXTS)


COMMENT = {".py": r"^\s*#", ".lua": r"^\s*--", ".luau": r"^\s*--"}
KEEP = re.compile(
    r"why:|shortcut:|eslint-|biome-ignore|prettier-ignore|@ts-|noqa|type:\s*ignore|pyright:|fmt:|"
    r"selene:|stylua:|^\s*#!|^\s*--!|^\s*///|license|copyright|spdx",
    re.IGNORECASE,
)


def added_lines():
    """(file, line_no, text) for every line added since HEAD, untracked files included."""
    out, cur, n = [], None, 0
    for line in git("diff", "HEAD", "-U0", "--no-color").splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            n = int(re.search(r"\+(\d+)", line).group(1))
        elif line.startswith("+") and cur:
            out.append((cur, n, line[1:]))
            n += 1
    for name in git("ls-files", "--others", "--exclude-standard").splitlines():
        try:
            with open(os.path.join(ROOT, name), encoding="utf-8") as f:
                out += [(name, i, t.rstrip("\n")) for i, t in enumerate(f, 1)]
        except (UnicodeDecodeError, OSError):
            continue
    return out


def check_comments():
    # shortcut: only whole-line comments are caught, not trailing ones; add a tokenizer if agents start hiding them there.
    for name, n, text in added_lines():
        ext = os.path.splitext(name)[1]
        pattern = r"^\s*(//|/\*|\*)" if ext in C_LIKE else COMMENT.get(ext)
        if pattern and re.match(pattern, text) and not KEEP.search(text):
            yield (
                f"{name}:{n}: new comment. Say it with a name, a type or a check instead. "
                "Only an outside constraint (why: ...) or a known limit (shortcut: ...) may stay."
            )


def hook():
    """Exit 2 so Claude Code shows the problems to the agent right after its edit."""
    import json

    path = json.load(sys.stdin).get("tool_input", {}).get("file_path", "")
    ext = os.path.splitext(path)[1]
    if ext not in EXTS or not os.path.isfile(path):
        return 0
    problems = list(check_file(path))
    shown = os.path.relpath(path, ROOT).replace("\\", "/")
    if os.path.isdir(os.path.join(ROOT, ".git")):
        problems += [p for p in check_comments() if p.startswith(shown + ":")]
    if ext in PER_FILE:
        r = subprocess.run(
            PER_FILE[ext].format(file=f'"{path}"'),
            check=False,
            cwd=ROOT,
            shell=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if r.returncode:
            problems.append((r.stdout + r.stderr).strip()[-3000:])
    print("\n".join(problems), file=sys.stderr)
    return 2 if problems else 0


def main(argv):
    cmd, rest = (argv[0], argv[1:]) if argv else ("all", [])
    if cmd == "hook":
        return hook()
    problems = []
    if cmd in {"boundaries", "all"}:
        files = (
            changed_files()
            if "--changed" in rest
            else [os.path.abspath(p) for p in rest if p != "--changed"] or list(all_files())
        )
        for p in files:
            if os.path.isfile(p) and os.path.splitext(p)[1] in EXTS:
                problems += check_file(p)
    if cmd in {"comments", "all"}:
        problems += check_comments()
    if cmd not in {"boundaries", "comments", "all"}:
        sys.exit(__doc__)
    print("\n".join(problems), file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
