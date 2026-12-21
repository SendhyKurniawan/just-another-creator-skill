from collections.abc import Sequence
from itertools import pairwise

from creator_skills.domain import CutList, MediaInfo, Segment


def shots(times: Sequence[float], info: MediaInfo, min_shot_s: float = 1.0) -> CutList:
    """Shots between cut times. A cut that would leave a shot shorter than min_shot_s (either side) is dropped."""
    kept, pos = [], 0.0
    for t in sorted(times):
        if t - pos >= min_shot_s and info.duration_s - t >= min_shot_s:
            kept.append(t)
            pos = t
    edges = [0.0, *kept, info.duration_s]
    return CutList(info.path, tuple(Segment(a, b) for a, b in pairwise(edges)))
