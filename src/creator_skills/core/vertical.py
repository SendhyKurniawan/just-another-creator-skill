import itertools
from collections.abc import Sequence

from creator_skills.domain import CropKey, CropPlan, MediaInfo, Target


def _even(v: float, limit: int) -> int:
    return min(round(v / 2) * 2, limit - limit % 2)


def crop_plan(
    info: MediaInfo, target: Target, focus: Sequence[tuple[float, float]] = ((0.0, 0.5),)
) -> CropPlan:
    """Largest box with the target's aspect, centred on each (time, focus) key (0 left, 1 right), inside the frame."""
    if not info.width or not info.height:
        raise ValueError(f"{info.path} has no video frame size")
    if not focus:
        raise ValueError("focus needs at least one (time, focus) key")
    times = [t for t, _ in focus]
    if any(b <= a for a, b in itertools.pairwise(times)):
        raise ValueError(f"focus times must rise, got {times}")
    if times[0] < 0 or times[-1] > info.duration_s:
        raise ValueError(f"focus times must be inside 0 to {info.duration_s}s, got {times}")
    if any(not 0 <= f <= 1 for _, f in focus):
        raise ValueError(f"focus must be 0 to 1, got {[f for _, f in focus]}")
    sw, sh = info.width, info.height
    if sw * target.height > sh * target.width:
        h = _even(sh, sh)
        w = _even(h * target.width / target.height, sw)
    else:
        w = _even(sw, sw)
        h = _even(w * target.height / target.width, sh)
    y = (sh - h) // 2
    keys = tuple(CropKey(t, round(min(max(f * sw - w / 2, 0), sw - w)), y) for t, f in focus)
    return CropPlan(info.path, w=w, h=h, out_w=target.width, out_h=target.height, keys=keys)
