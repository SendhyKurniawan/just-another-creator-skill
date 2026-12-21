import json
from pathlib import Path

import pytest

from creator_skills.adapters import alpha, artcraft, effects, tools
from creator_skills.domain import Box


class Stub:
    """Stands in for effectcraft-cli: records arguments, writes the file the real one would."""

    def __init__(self, fail_build=False):
        self.calls: list[tuple[str, ...]] = []
        self.scripts: list[list[dict]] = []
        self.values: list[dict] = []
        self.fail_build = fail_build

    def __call__(self, app, *args, **kw):
        assert app == "effectcraft"
        self.calls.append(args)
        if args[0] == "run":
            script = Path(args[2])
            steps = [json.loads(line) for line in script.read_text().splitlines()]
            self.scripts.append(steps)
            if self.fail_build:
                raise tools.ToolFailed('edit.clear: no layer "x"')
            Path(steps[-1]["params"]["path"]).write_bytes(b"tpl")
        else:
            self.values.append(json.loads(Path(args[args.index("--values") + 1]).read_text()))
            Path(args[args.index("--out") + 1]).write_bytes(b"clip")
        return ""


@pytest.fixture
def stub(monkeypatch):
    s = Stub()
    monkeypatch.setattr(artcraft, "run", s)
    return s


def test_build_template_steps(stub, tmp_path):
    out = effects.build_template("lower-third", ["A", "B"], tmp_path / "t.ectemplate")
    assert out.is_file()
    assert [s["command"] for s in stub.scripts[0]] == [
        "templates.create",
        "edit.clear",
        "edit.clear",
        "essential.exportTemplate",
    ]
    assert stub.scripts[0][1]["params"] == {"layers": ["A"]}


def test_build_template_fails_loudly(monkeypatch, tmp_path):
    monkeypatch.setattr(artcraft, "run", Stub(fail_build=True))
    with pytest.raises(tools.ToolFailed):
        effects.build_template("lower-third", ["x"], tmp_path / "t.ectemplate")


@pytest.mark.parametrize(
    ("fmt", "flags"),
    [
        ("prores", ["--format", "prores", "--prores", "4444"]),
        ("webm", ["--format", "webm", "--webm-codec", "vp9"]),
    ],
)
def test_render_template_args(stub, tmp_path, fmt, flags):
    tpl = tmp_path / "t.ectemplate"
    tpl.write_bytes(b"x")
    effects.render_template(tpl, {"Name": "Ada"}, tmp_path / "o.mov", fmt)
    args = list(stub.calls[0])
    assert (
        all(f in args for f in flags)
        and "--channels" in args
        and args[args.index("--channels") + 1] == "rgba"
    )
    assert stub.values == [{"Name": "Ada"}]


def test_render_template_bad_format(tmp_path):
    with pytest.raises(ValueError):
        effects.render_template(tmp_path / "t", {}, tmp_path / "o", "gif")


def test_lower_third_effectcraft_route(stub, tmp_path):
    out = effects.lower_third("Ada", "Analyst", tmp_path / "o.mov", backends=("effectcraft",))
    assert out.is_file() and stub.values == [{"Name": "Ada", "Title": "Analyst"}]


def test_lower_third_falls_back_to_ffmpeg(monkeypatch, tmp_path):
    def missing(*a, **k):
        raise tools.ToolMissing("EffectCraft CLI not found")

    monkeypatch.setattr(artcraft, "run", missing)
    out = effects.lower_third("O'Neil: Ada", "CEO", tmp_path / "o.mov")
    assert alpha.probe(out).has_alpha
    assert alpha.box(out, 0) is None
    b = alpha.box(out, 3)
    assert b == Box(140, 785, 899, 934)


def test_lower_third_ffmpeg_webm(monkeypatch, tmp_path):
    monkeypatch.setattr(artcraft, "run", lambda *a, **k: (_ for _ in ()).throw(tools.ToolMissing("x")))
    out = effects.lower_third("Ada", "CEO", tmp_path / "o.webm", fmt="webm")
    assert alpha.probe(out).has_alpha
    assert alpha.box(out, 3) is not None


def test_nothing_installed(monkeypatch, tmp_path):
    def missing(*a, **k):
        raise tools.ToolMissing("x")

    monkeypatch.setattr(artcraft, "run", missing)
    monkeypatch.setenv("CREATOR_SKILLS_FFMPEG", "nope")
    with pytest.raises(tools.ToolMissing):
        effects.lower_third("Ada", "CEO", tmp_path / "o.mov")
