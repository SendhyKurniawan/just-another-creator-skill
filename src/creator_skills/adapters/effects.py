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


# why: only pulseRings was proven to loop exactly at 7, 10 and 20 s on EffectCraft 0.26 (ADR 0019 floor 2); the other Backgrounds presets jump at the seam
LOOP_PRESET = "pulseRings"
KINDS = {"starting": "#101030", "brb": "#301010", "ending": "#103020"}
STINGER_PRESETS = (
    "wipeInFromLeft",
    "wipeInFromRight",
    "wipeInFromTop",
    "wipeInFromBottom",
    "diagonalSweepIn",
)
ALERT_PLATE = (510, 820, 900, 160)


def _effectcraft_run(steps: Sequence[tuple[str, dict]]) -> None:
    """One `run --commands` process: EffectCraft state does not carry across calls."""
    with tempfile.TemporaryDirectory() as work:
        script = Path(work) / "steps.jsonl"
        script.write_text(
            "\n".join(json.dumps({"command": c, "params": p}) for c, p in steps), encoding="utf-8"
        )
        artcraft.run("effectcraft", "run", "--commands", str(script), "--json")


def _render_step(out: Path, fmt: str, alpha: bool) -> list[tuple[str, dict]]:
    if fmt == "h264":
        p = {"format": "h264"}
    elif fmt == "prores":
        p = {"format": "prores", "proresProfile": "4444"}
    else:
        p = {"format": "webm", "webmCodec": "vp9"}
    if alpha:
        p["channels"] = "rgba"
    return [("renderQueue.add", {**p, "output": str(out)}), ("renderQueue.render", {})]


def _hex(color: str) -> tuple[int, int, int]:
    c = color.lstrip("#")
    if len(c) != 6 or any(ch not in "0123456789abcdefABCDEF" for ch in c):
        raise ValueError(f"colour must be #RRGGBB, got {color}")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def _need_ffmpeg() -> Path:
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    return exe


def _alpha_enc(fmt: str) -> tuple[str, list[str]]:
    if fmt == "prores":
        return "yuva444p10le", ["-c:v", "prores_ks", "-profile:v", "4444"]
    return "yuva420p", ["-c:v", "libvpx-vp9", "-auto-alt-ref", "0"]


def stinger(
    preset: str,
    color: str,
    seconds: float,
    out: Path,
    fmt: str = "webm",
    backends: tuple[str, ...] = BACKENDS,
) -> Path:
    """A full-screen wipe with alpha: clear, then covered, then (the wipe keeps covering) held to the end. First backend that works wins.

    The ffmpeg fallback always wipes left to right: `preset` only steers EffectCraft."""
    _check_fmt(fmt)
    r, g, b = _hex(color)
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    def ec(work: Path) -> None:
        steps = [
            ("comp.new", {"name": "stinger", "width": W, "height": H, "frameRate": FPS, "duration": seconds}),
            ("layer.newSolid", {"name": "cover", "color": color}),
            ("anim.applyBuiltinPreset", {"preset": preset}),
            *_render_step(out, fmt, True),
        ]
        _effectcraft_run(steps)

    def ff(work: Path) -> None:
        pix, enc = _alpha_enc(fmt)
        # why: geq on a small rgba frame, then scale up: per-pixel maths at 1080p is far too slow
        a = f"255*lt(X,W*clip(T/({seconds}*0.67),0,1))"
        src = f"color=c=black:s=480x270:r={FPS}:d={seconds},format=rgba,geq=r={r}:g={g}:b={b}:a='{a}'"
        vf = f"{src},scale={W}:{H}:flags=neighbor,format={pix}"
        tools.run(
            _need_ffmpeg(), "-v", "error", "-y", "-f", "lavfi", "-i", vf, *enc, "-pix_fmt", pix, str(out)
        )

    return _first_working({"effectcraft": ec, "ffmpeg": ff}, out, backends)


def scene(
    kind: str,
    text: str,
    seconds: float,
    size: tuple[int, int],
    out: Path,
    backends: tuple[str, ...] = BACKENDS,
) -> Path:
    """A looping starting-soon / BRB / ending screen (h264) whose last frame leads back into its first."""
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)}, got {kind}")
    w, h = size
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    bg = KINDS[kind]

    def ec(work: Path) -> None:
        steps = [
            ("comp.new", {"name": "scene", "width": w, "height": h, "frameRate": FPS, "duration": seconds}),
            ("layer.newSolid", {"name": "bg", "color": bg}),
            ("anim.applyBuiltinPreset", {"preset": LOOP_PRESET}),
            ("layer.newText", {"text": text, "position": [w / 2, h / 2], "size": h // 8, "fill": "#ffffff"}),
            *_render_step(out, "h264", False),
        ]
        _effectcraft_run(steps)

    def ff(work: Path) -> None:
        r, g, b = _hex(bg)
        f = work / "t.txt"
        f.write_text(text, encoding="utf-8")
        # why: a whole number of 2 s sine cycles fits in `seconds`, so the last frame leads back to the first
        cycles = max(round(seconds / 2), 1)
        lum = f"{max(r, g, b) + 24}+24*sin(2*PI*T*{cycles}/{seconds}+X/{w / 8})"
        vf = (
            f"color=c={bg.replace('#', '0x')}:s={w}x{h}:r={FPS}:d={seconds},format=yuv420p,geq=lum='{lum}':cb=128:cr=128,"
            f"drawtext=fontfile='{_esc(Path(_font()))}':textfile='{_esc(f)}':fontcolor=white:fontsize={h // 8}"
            ":x=(w-text_w)/2:y=(h-text_h)/2"
        )
        tools.run(
            _need_ffmpeg(),
            *("-v", "error", "-y", "-f", "lavfi", "-i", vf),
            *("-c:v", "libx264", "-pix_fmt", "yuv420p", str(out)),
        )

    return _first_working({"effectcraft": ec, "ffmpeg": ff}, out, backends)


def alert(
    name: str, out: Path, fmt: str = "webm", seconds: float = 5.0, backends: tuple[str, ...] = BACKENDS
) -> Path:
    """A plate with `name` on it, fading in, with alpha. An empty name renders the plate alone (the fit reference)."""
    _check_fmt(fmt)
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    x, y, pw, ph = ALERT_PLATE

    def ec(work: Path) -> None:
        steps: list[tuple[str, dict]] = [
            ("comp.new", {"name": "alert", "width": W, "height": H, "frameRate": FPS, "duration": seconds}),
            (
                "layer.newShape",
                {
                    "kind": "rect",
                    "name": "plate",
                    "size": [pw, ph],
                    "fill": "#7a2cff",
                    "position": [x + pw / 2, y + ph / 2],
                },
            ),
            ("anim.applyBuiltinPreset", {"preset": "fadeIn"}),
        ]
        if name:
            steps += [
                # why: EffectCraft centres point text on `position`, so a long name grows both ways
                (
                    "layer.newText",
                    {"text": name, "position": [x + pw / 2, y + ph / 2 + 18], "size": 52, "fill": "#ffffff"},
                ),
                ("anim.applyBuiltinPreset", {"preset": "fadeIn"}),
            ]
        _effectcraft_run([*steps, *_render_step(out, fmt, True)])

    def ff(work: Path) -> None:
        pix, enc = _alpha_enc(fmt)
        draw = ""
        if name:
            f = work / "n.txt"
            f.write_text(name, encoding="utf-8")
            draw = (
                f",drawtext=fontfile='{_esc(Path(_font()))}':textfile='{_esc(f)}':fontcolor=white:fontsize=52"
                f":x={x + pw // 2}-text_w/2:y={y + ph // 2}-text_h/2:enable='gte(t,0.5)'"
            )
        # why: overlay writes alpha, drawbox does not (ADR 0018)
        base = f"color=c=black@0:s={W}x{H}:r={FPS}:d={seconds},format={pix}"
        plate = f"color=c=0x7a2cff:s={pw}x{ph}:r={FPS}:d={seconds},format={pix}"
        graph = f"[0][1]overlay={x}:{y}:enable='gte(t,0.5)':format=auto{draw},format={pix}"
        tools.run(
            _need_ffmpeg(),
            *("-v", "error", "-y", "-f", "lavfi", "-i", base, "-f", "lavfi", "-i", plate),
            *("-filter_complex", graph, *enc, "-pix_fmt", pix, str(out)),
        )

    return _first_working({"effectcraft": ec, "ffmpeg": ff}, out, backends)
