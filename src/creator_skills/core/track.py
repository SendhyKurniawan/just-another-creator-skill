import itertools
import statistics

from creator_skills.domain import Finding, Report


def smooth(samples: list[tuple[float, float | None]], max_speed: float = 0.5) -> list[tuple[float, float]]:
    """Focus keys from raw samples: None holds the last focus (0.5 first), median of 3, then at most max_speed focus widths a second."""
    if max_speed <= 0:
        raise ValueError(f"max_speed must be above 0, got {max_speed}")
    held, last = [], 0.5
    for _, x in samples:
        last = last if x is None else x
        held.append(last)
    padded = [held[0], *held, held[-1]] if held else []
    med = [statistics.median(padded[i : i + 3]) for i in range(len(held))]
    keys: list[tuple[float, float]] = []
    for (t, _), f in zip(samples, med, strict=True):
        if keys:
            step = max_speed * (t - keys[-1][0])
            f = min(max(f, keys[-1][1] - step), keys[-1][1] + step)
        keys.append((round(t, 3), round(f, 3)))
    return keys


def check_track(keys: list[tuple[float, float]], max_speed: float) -> Report:
    """The fastest step between two keys is no faster than max_speed (focus widths a second)."""
    fastest = max((abs(b - a) / (tb - ta) for (ta, a), (tb, b) in itertools.pairwise(keys)), default=0.0)
    ok = round(fastest, 3) <= max_speed
    finding = Finding(
        "speed",
        ok,
        f"<= {max_speed:g} per s",
        f"{fastest:.2f} per s",
        "" if ok else "smooth the track: a larger --every or a lower --max-speed, or fix the key by hand",
    )
    return Report("track", "focus keys", (finding,))
