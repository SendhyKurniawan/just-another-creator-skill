from itertools import pairwise

from creator_skills.core.moments import rank
from creator_skills.domain import Levels, Word


def clip(spikes=(), seconds=60, step=0.1):
    rms = [-30.0] * int(seconds / step)
    for t in spikes:
        for k in range(int(t / step), int((t + 1) / step)):
            rms[k] = -10.0
    return Levels("a.mp4", step, tuple(rms))


def talk(seconds=60, extra=()):
    words = [Word(f"w{i}", i * 0.5, i * 0.5 + 0.3) for i in range(seconds * 2)]
    for t, text in extra:
        words[int(t * 2)] = Word(text, t, t + 0.3)
    return words


def test_spike_plus_keyword_ranks_first():
    words = talk(extra=[(10, "wow"), (31, "wow")])
    top = rank(words, clip(spikes=(31, 50)), ("wow",))
    assert top[0].start_s <= 31 < top[0].end_s
    assert {"loud", "keyword:wow"} <= set(top[0].reasons)
    others = [m.score for m in top if not m.start_s <= 31 < m.end_s]
    assert others and top[0].score > max(others)


def test_spike_alone_still_ranks_first_without_keywords():
    top = rank(talk(), clip(spikes=(40,)))
    assert top[0].start_s <= 40 < top[0].end_s and top[0].reasons == ("loud",)


def test_fast_speech_scores_and_overlaps_are_dropped():
    words = [w for w in talk() if not 20 <= w.start_s < 28] + [
        Word(f"f{i}", 20 + i * 0.1, 20.1 + i * 0.1) for i in range(80)
    ]
    top = rank(sorted(words, key=lambda w: w.start_s), clip())
    assert top[0].end_s > 20 and "fast" in top[0].reasons
    spans = sorted((m.start_s, m.end_s) for m in top)
    assert all(b[0] - a[0] >= 4 for a, b in pairwise(spans))


def test_top_limit_and_bad_input():
    assert len(rank(talk(), clip(spikes=(5, 25, 45)), top=2)) == 2
    assert rank([], Levels("a", 0.1, ())) == []
    try:
        rank([], clip(), window_s=0)
    except ValueError:
        pass
    else:
        raise AssertionError
