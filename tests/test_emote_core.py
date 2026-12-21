from creator_skills.core.emote import check_set, check_source
from creator_skills.domain import EmoteKind, ImageInfo

KIND = EmoteKind("k", (112, 56, 28), 1000)


def img(size, fmt="png", alpha=True, nbytes=500, w=None):
    return ImageInfo(f"e-{size}.png", w or size, size, fmt, alpha, nbytes)


def good():
    return {s: img(s) for s in KIND.sizes}


def failed(r):
    return [f.check for f in r.findings if not f.ok]


def test_good_set_passes():
    assert check_set(good(), KIND).passed


def test_each_flaw_names_its_check():
    for change, check in [
        ({56: img(56, w=60)}, "square"),
        ({56: img(56, fmt="jpeg")}, "png"),
        ({56: img(56, alpha=False)}, "alpha"),
        ({56: img(56, nbytes=2000)}, "bytes"),
    ]:
        assert failed(check_set({**good(), **change}, KIND)) == [check]


def test_missing_and_extra_sizes():
    s = good()
    del s[28]
    assert failed(check_set(s, KIND)) == ["sizes"]
    assert failed(check_set({**good(), 99: img(99)}, KIND)) == ["sizes"]


def test_source_checks():
    assert check_source(img(256), KIND).passed
    assert failed(check_source(img(256, w=300), KIND)) == ["square"]
    assert failed(check_source(img(64), KIND)) == ["min-size"]
    assert failed(check_source(img(256, alpha=False), KIND)) == ["alpha"]
