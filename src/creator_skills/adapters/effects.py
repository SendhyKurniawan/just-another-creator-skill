import json
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path

from creator_skills.adapters import artcraft, tools
from creator_skills.adapters.render import _first_working

BACKENDS = ("effectcraft", "ffmpeg")
FORMATS = ("prores", "webm")
# why: the built-in lower-third ships a preview gradient that makes the alpha render opaque (ADR 0018)
PREVIEW_BG = "Preview Background (delete over footage)"
W, H, FPS, SECONDS = 1920, 1080, 30, 6
PLATE = (140, 785, 760, 150)


def _check_fmt(fmt: str) -> None:
    if fmt not in FORMATS:
        raise ValueError(f"format must be one of {', '.join(FORMATS)}, got {fmt}")


def build_template(builtin: str, drop: Sequence[str], out: Path) -> Path:
    """Make an .ectemplate from a built-in one, deleting the named layers. Fails if a layer is not there."""
    out = out.resolve()
    steps = [("templates.create", {"id": builtin})]
    steps += [("edit.clear", {"layers": [name]}) for name in drop]
    steps.append(("essential.exportTemplate", {"path": str(out)}))
    with tempfile.TemporaryDirectory() as work:
        script = Path(work) / "build.jsonl"
        script.write_text(
            "\n".join(json.dumps({"command": c, "params": p}) for c, p in steps), encoding="utf-8"
        )
        artcraft.run("effectcraft", "run", "--commands", str(script), "--json")
    if not out.is_file():
        raise tools.ToolFailed(f"EffectCraft wrote no template at {out}")
    return out


def render_template(template: Path, values: Mapping[str, str], out: Path, fmt: str = "prores") -> Path:
    """Render one template instance with alpha: ProRes 4444 (.mov) or VP9 (.webm)."""
    _check_fmt(fmt)
    if not template.is_file():
        raise FileNotFoundError(template)
    out = out.resolve()
    codec = (
        ["--format", "prores", "--prores", "4444"]
        if fmt == "prores"
        else ["--format", "webm", "--webm-codec", "vp9"]
    )
    with tempfile.TemporaryDirectory() as work:
        vals = Path(work) / "values.json"
        vals.write_text(json.dumps(dict(values)), encoding="utf-8")
        args = ["render", "--template", str(template.resolve()), "--values", str(vals), "--out", str(out)]
        artcraft.run("effectcraft", *args, *codec, "--channels", "rgba")
    return out


def _font() -> str:
    # shortcut: three common font paths, no font search; add one when a user's system has none of them
    for f in (
        "C:/Windows/Fonts/arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(f).is_file():
            return f
    raise tools.ToolFailed("no font found for drawtext (Arial or DejaVu Sans)")


def _esc(p: Path) -> str:
    return p.as_posix().replace(":", r"\:")


def _effectcraft(name: str, title: str, out: Path, fmt: str, work: Path) -> None:
    tpl = build_template("lower-third", [PREVIEW_BG], work / "lower-third.ectemplate")
    render_template(tpl, {"Name": name, "Title": title}, out, fmt)


def _ffmpeg(name: str, title: str, out: Path, fmt: str, work: Path) -> None:
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    pix = "yuva444p10le" if fmt == "prores" else "yuva420p"
    enc = (
        ["-c:v", "prores_ks", "-profile:v", "4444"]
        if fmt == "prores"
        else ["-c:v", "libvpx-vp9", "-auto-alt-ref", "0"]
    )
    # why: text goes through files so quotes and colons in a name never reach the filter parser
    texts = []
    for i, (s, size, y) in enumerate(((name, 56, 800), (title, 36, 870))):
        f = work / f"t{i}.txt"
        f.write_text(s, encoding="utf-8")
        texts.append(
            f"drawtext=fontfile='{_esc(Path(_font()))}':textfile='{_esc(f)}':fontcolor=white"
            f":fontsize={size}:x=180:y={y}:enable='gte(t,0.5)'"
        )
    x, y, w, h = PLATE
    # why: overlay writes alpha, drawbox does not (ADR 0018)
    graph = f"[0][1]overlay={x}:{y}:enable='gte(t,0.5)':format=auto,{','.join(texts)},format={pix}"
    tools.run(
        exe,
        *(
            "-v",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c=black@0:s={W}x{H}:r={FPS}:d={SECONDS},format={pix}",
        ),
        *("-f", "lavfi", "-i", f"color=c=0x428bff:s={w}x{h}:r={FPS}:d={SECONDS},format={pix}"),
        *("-filter_complex", graph, *enc, "-pix_fmt", pix, str(out)),
    )


def lower_third(
    name: str, title: str, out: Path, fmt: str = "prores", backends: tuple[str, ...] = BACKENDS
) -> Path:
    """Render a name + title lower third with alpha. First backend that works wins; ToolMissing only when none is installed."""
    _check_fmt(fmt)
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    jobs = {
        "effectcraft": lambda work: _effectcraft(name, title, out, fmt, work),
        "ffmpeg": lambda work: _ffmpeg(name, title, out, fmt, work),
    }
    return _first_working(jobs, out, backends)
