import json
import tempfile
from pathlib import Path

from creator_skills.adapters import artcraft, effects, tools
from creator_skills.domain import Box, Captions

FPS = 30
TAIL_S = 0.5


def _ffmpeg() -> Path:
    exe = tools.find("ffmpeg")
    if exe is None:
        raise tools.ToolMissing("ffmpeg not found; install FFmpeg or set CREATOR_SKILLS_FFMPEG")
    return exe


def burn(video: Path, ass_text: str, out: Path) -> Path:
    """Draw an ASS caption file (text from core.animated_captions.to_ass) into the video with ffmpeg's libass filter."""
    if not video.is_file():
        raise FileNotFoundError(video)
    exe = _ffmpeg()
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        # why: the ass filter parses its argument; a plain name leaves only the drive colon to escape
        ass = Path(work) / "captions.ass"
        ass.write_text(ass_text, encoding="utf-8")
        plain = ass.as_posix().replace(":", r"\:")
        tools.run(
            exe,
            *(
                "-v",
                "error",
                "-y",
                "-i",
                str(video.resolve()),
                "-vf",
                f"ass='{plain}'",
            ),
            *("-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", str(out)),
        )
    return out


def _cue_template(size: tuple[int, int], safe: Box, seconds: float, out: Path) -> Path:
    w, _ = size
    s = safe
    box = [s.x0, s.y1 - 340, s.x1 - s.x0 + 1, 340]
    steps = [
        (
            "comp.new",
            {"name": "cue", "width": size[0], "height": size[1], "frameRate": FPS, "duration": seconds},
        ),
        ("layer.newText", {"text": "Caption", "size": round(w * 0.078), "box": box, "justify": "center"}),
        ("layer.applyTextPreset", {"preset": "bounceInWords"}),
        ("essential.setPrimary", {"comp": "cue"}),
        ("essential.addProperty", {"comp": "cue", "layer": 1, "path": "Text.Source Text", "name": "Text"}),
        ("essential.exportTemplate", {"path": str(out)}),
    ]
    with tempfile.TemporaryDirectory() as work:
        script = Path(work) / "cue.jsonl"
        script.write_text(
            "\n".join(json.dumps({"command": c, "params": p}) for c, p in steps), encoding="utf-8"
        )
        artcraft.run("effectcraft", "run", "--commands", str(script), "--json")
    if not out.is_file():
        raise tools.ToolFailed(f"EffectCraft wrote no template at {out}")
    return out


def overlay(caps: Captions, out: Path, size: tuple[int, int], safe: Box, style: str = "pop") -> Path:
    """Alpha clip (ProRes 4444): one EffectCraft clip per cue, placed at its cue time over a clear base."""
    if style != "pop":
        raise ValueError(
            "the alpha clip supports only style pop (EffectCraft text presets are not word-timed); use burn for karaoke"
        )
    if artcraft.cli("effectcraft") is None:
        raise tools.ToolMissing(
            "EffectCraft CLI not found; install ArtCraft, or use burn (captions-animate --video)"
        )
    exe = _ffmpeg()
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    # shortcut: one render and one ffmpeg input per cue, so past ~20 cues this may be slow; chunk the SRT then
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        longest = max(c.end_s - c.start_s for c in caps.cues)
        tpl = _cue_template(size, safe, max(1.0, round(longest, 2)), work / "cue.ectemplate")
        clips = [
            effects.render_template(tpl, {"Text": " ".join(c.text.split())}, work / f"cue{i}.mov")
            for i, c in enumerate(caps.cues)
        ]
        total = caps.cues[-1].end_s + TAIL_S
        pix = "yuva444p10le"
        base = f"color=c=black@0:s={size[0]}x{size[1]}:r={FPS}:d={total:g},format={pix}"
        parts, last = [], "0"
        for i, c in enumerate(caps.cues, 1):
            parts.append(
                f"[{i}]trim=duration={c.end_s - c.start_s:g},setpts=PTS-STARTPTS+{c.start_s:g}/TB[c{i}]"
            )
            parts.append(
                f"[{last}][c{i}]overlay=format=auto:enable='between(t,{c.start_s:g},{c.end_s:g})'[o{i}]"
            )
            last = f"o{i}"
        graph = ";".join(parts) + f";[{last}]format={pix}[v]"
        inputs = [a for p in clips for a in ("-i", str(p))]
        tools.run(
            exe,
            *(
                "-v",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                base,
                *inputs,
                "-filter_complex",
                graph,
                "-map",
                "[v]",
            ),
            *("-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", pix, str(out)),
        )
    return out
