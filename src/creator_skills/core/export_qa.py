from creator_skills.domain import Finding, MediaInfo, Report, Target

FPS_TOLERANCE = 0.01


def _num(x: float | None) -> str:
    return "none" if x is None else f"{x:g}"


def _rules(info: MediaInfo, t: Target) -> list[Finding]:
    size = f"{info.width}x{info.height}" if info.width else "no video"
    fps_ok = info.fps is not None and any(abs(info.fps - f) < FPS_TOLERANCE for f in t.fps)
    long_ok = t.max_duration_s is None or info.duration_s <= t.max_duration_s
    if info.audio_codec is None:
        audio_ok, audio_fix = not t.audio_required, "add an audio track (silence is fine)"
    else:
        audio_ok, audio_fix = info.audio_codec in t.audio_codecs, f"re-encode audio to {t.audio_codecs[0]}"
    return [
        Finding(
            "resolution",
            (info.width, info.height) == (t.width, t.height),
            f"{t.width}x{t.height}",
            size,
            f"scale or crop to {t.width}x{t.height}",
        ),
        Finding(
            "fps",
            fps_ok,
            " | ".join(_num(f) for f in t.fps),
            _num(info.fps),
            f"export at one of {', '.join(_num(f) for f in t.fps)} fps",
        ),
        Finding(
            "duration",
            0 < info.duration_s and long_ok,
            f"0-{_num(t.max_duration_s)} s" if t.max_duration_s else "> 0 s",
            f"{info.duration_s:.2f} s",
            f"trim to {_num(t.max_duration_s)} s or less",
        ),
        Finding(
            "video_codec",
            info.video_codec in t.video_codecs,
            " | ".join(t.video_codecs),
            info.video_codec or "none",
            f"re-encode video to {t.video_codecs[0]}",
        ),
        Finding(
            "audio",
            audio_ok,
            " | ".join(t.audio_codecs) + ("" if t.audio_required else " or none"),
            info.audio_codec or "none",
            audio_fix,
        ),
    ]


def check_export(info: MediaInfo, target: Target) -> Report:
    findings = tuple(
        f if not f.ok else Finding(f.check, True, f.expected, f.actual) for f in _rules(info, target)
    )
    return Report(info.path, target.name, findings)
