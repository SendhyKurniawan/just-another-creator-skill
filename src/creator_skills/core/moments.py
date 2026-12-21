import statistics

from creator_skills.domain import Levels, Moment, Word

LOUD_SPAN_DB = 12.0  # why: a peak 12 dB over the clip's median level is a shout, not a stress


def _clamp(x: float) -> float:
    return max(0.0, min(1.0, x))


def rank(
    words: list[Word],
    levels: Levels,
    keywords: tuple[str, ...] = (),
    window_s: float = 8.0,
    step_s: float = 2.0,
    top: int = 10,
) -> list[Moment]:
    """Windows scored 0.5 loud + 0.3 keyword + 0.2 speech rate, best first, no two overlapping by half or more."""
    if window_s <= 0 or step_s <= 0 or top <= 0:
        raise ValueError("window, step and top must be above 0")
    rms = levels.rms_db
    if not rms:
        return []
    duration = len(rms) * levels.step_s
    median_db = statistics.median(rms)
    wanted = {k.lower().strip(" .,!?") for k in keywords if k.strip()}
    starts = [i * step_s for i in range(int(duration / step_s) + 1) if i * step_s < duration]
    inside = {t: [w for w in words if t <= w.start_s < min(t + window_s, duration)] for t in starts}
    rates = [len(ws) / window_s for ws in inside.values()]
    median_rate = statistics.median(rates)
    scored = []
    for t in starts:
        end = min(t + window_s, duration)
        chunk = rms[int(t / levels.step_s) : max(int(end / levels.step_s), int(t / levels.step_s) + 1)]
        loud = _clamp((max(chunk) - median_db) / LOUD_SPAN_DB)
        found = sorted({w.text.lower().strip(" .,!?") for w in inside[t]} & wanted)
        kw = len(found) / len(wanted) if wanted else 0.0
        fast = _clamp((len(inside[t]) / window_s - median_rate) / median_rate) if median_rate else 0.0
        score = 0.5 * loud + 0.3 * kw + 0.2 * fast
        reasons = (
            (["loud"] if loud >= 0.5 else [])
            + [f"keyword:{k}" for k in found]
            + (["fast"] if fast >= 0.5 else [])
        )
        if score > 0:
            scored.append(Moment(t, end, round(score, 3), tuple(reasons)))
    scored.sort(key=lambda m: (-m.score, m.start_s))
    kept: list[Moment] = []
    for m in scored:
        if all(min(m.end_s, k.end_s) - max(m.start_s, k.start_s) < (m.end_s - m.start_s) / 2 for k in kept):
            kept.append(m)
    return kept[:top]
