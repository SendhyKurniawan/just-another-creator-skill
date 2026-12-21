from creator_skills.domain import AudioHealth, Finding, FixPlan, Report

MAX_DC = 0.01


def _f(check: str, ok: bool, expected: str, actual: str, fix: str) -> Finding:
    return Finding(check, ok, expected, actual, "" if ok else fix)


def _hummy(h: AudioHealth, max_hum_db: float) -> bool:
    return h.hum_hz is not None and h.hum_db >= max_hum_db


def check_health(h: AudioHealth, max_floor_db: float = -50.0, max_hum_db: float = 10.0) -> Report:
    hum = _hummy(h, max_hum_db)
    return Report(
        h.path,
        "audio-cleanup",
        (
            _f(
                "noise_floor",
                h.noise_floor_db <= max_floor_db,
                f"<= {max_floor_db:.0f} dB",
                f"{h.noise_floor_db:.1f} dB",
                "run cleanup-qa --fix OUT to denoise",
            ),
            _f(
                "hum",
                not hum,
                f"< {max_hum_db:.0f} dB tone over its neighbours",
                f"{h.hum_hz} Hz, +{h.hum_db:.1f} dB" if hum else "none",
                "run cleanup-qa --fix OUT to notch out the hum",
            ),
            _f(
                "clipping",
                h.clipped_samples == 0,
                "0 clipped samples",
                f"{h.clipped_samples} clipped samples",
                "re-record at lower gain; clipping cannot be fixed reliably",
            ),
            _f(
                "dc_offset",
                abs(h.dc_offset) <= MAX_DC,
                f"|offset| <= {MAX_DC}",
                f"{h.dc_offset:.4f}",
                "run cleanup-qa --fix OUT to remove the offset",
            ),
        ),
    )


def plan_fix(h: AudioHealth, max_floor_db: float = -50.0, max_hum_db: float = 10.0) -> FixPlan:
    return FixPlan(
        denoise=h.noise_floor_db > max_floor_db,
        noise_floor_db=h.noise_floor_db,
        hum_hz=h.hum_hz if _hummy(h, max_hum_db) else None,
        remove_dc=abs(h.dc_offset) > MAX_DC,
        dc_offset=h.dc_offset,
    )


def check_fix(
    before: AudioHealth,
    after: AudioHealth,
    plan: FixPlan,
    min_drop_db: float = 6.0,
    max_speech_loss_db: float = 3.0,
    max_hum_db: float = 10.0,
) -> Report:
    drop = before.noise_floor_db - after.noise_floor_db
    loss = before.speech_db - after.speech_db
    findings = [
        _f(
            "speech_level",
            loss <= max_speech_loss_db,
            f"loss <= {max_speech_loss_db:.0f} dB",
            f"{loss:.1f} dB lost",
            "less denoise: the clean-up damaged the voice",
        )
    ]
    if plan.denoise:
        findings.append(
            _f(
                "noise_drop",
                drop >= min_drop_db,
                f">= {min_drop_db:.0f} dB",
                f"{drop:.1f} dB",
                "denoise was too weak",
            )
        )
    if plan.hum_hz:
        gone = not _hummy(after, max_hum_db)
        findings.append(
            _f("hum", gone, "gone", "gone" if gone else f"+{after.hum_db:.1f} dB", "hum is still there")
        )
    if plan.remove_dc:
        ok = abs(after.dc_offset) <= MAX_DC
        findings.append(
            _f("dc_offset", ok, f"|offset| <= {MAX_DC}", f"{after.dc_offset:.4f}", "offset is still there")
        )
    return Report(after.path, "audio-cleanup", tuple(findings))
