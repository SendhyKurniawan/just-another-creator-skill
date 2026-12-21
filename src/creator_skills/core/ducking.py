import math

from creator_skills.domain import Finding, Levels, Report


def _mean_db(values: list[float]) -> float:
    # why: dB values average as energy, not as a plain mean
    return 10 * math.log10(sum(10 ** (v / 10) for v in values) / len(values))


def check_ducking(
    voice: Levels,
    music: Levels,
    min_gap_db: float = 10.0,
    min_recover_db: float = 6.0,
    gate_db: float = -45.0,
    min_gap_s: float = 1.0,
) -> Report:
    """Music sits min_gap_db under the voice while it speaks, and comes back up min_recover_db in long gaps."""
    if abs(len(voice.rms_db) - len(music.rms_db)) > 1 or voice.step_s != music.step_s:
        raise ValueError(
            f"voice and music stems differ in length ({len(voice.rms_db)} vs {len(music.rms_db)} windows); export both over the same range"
        )
    n = min(len(voice.rms_db), len(music.rms_db))
    speech = [v > gate_db for v in voice.rms_db[:n]]
    if not any(speech):
        raise ValueError("voice stem has no speech")
    m = music.rms_db[:n]
    talk = [i for i in range(n) if speech[i]]
    depth = _mean_db([voice.rms_db[i] for i in talk]) - _mean_db([m[i] for i in talk])
    ok = depth >= min_gap_db
    depth_f = Finding(
        "duck-depth",
        ok,
        f">= {min_gap_db:.1f} dB under the voice",
        f"{depth:.1f} dB",
        ""
        if ok
        else "lower the music while someone talks: FilmCraft essentialSound ducking.reduceDb, or run duck",
    )
    gaps, run = [], []
    for i in range(n + 1):
        if i < n and not speech[i]:
            run.append(i)
            continue
        if len(run) * voice.step_s >= min_gap_s:
            gaps += run
        run = []
    if not gaps:
        recover_f = Finding("duck-recover", True, f"music back up in gaps >= {min_gap_s:.1f} s", "no gap")
    else:
        rise = _mean_db([m[i] for i in gaps]) - _mean_db([m[i] for i in talk])
        ok = rise >= min_recover_db
        recover_f = Finding(
            "duck-recover",
            ok,
            f">= {min_recover_db:.1f} dB above its level under speech",
            f"{rise:.1f} dB",
            "" if ok else "let the music come back up in pauses: shorten the ducking release, or run duck",
        )
    return Report(music.path, "ducking", (depth_f, recover_f))
