import json

import pytest

from creator_skills.adapters import artcraft, moments, tools, transcript
from creator_skills.domain import Moment, Word

TICKS = 254016000000
# why: shaped like the real `filmcraft-cli run` output, captured from transcript.set then transcript.inspect
INSPECT = "\n".join(
    json.dumps(x)
    for x in (
        {"id": "file.import", "line": 1, "ok": True, "result": {"errors": [], "items": [1]}},
        {"id": "transcript.generate", "line": 3, "ok": True, "result": {"item": 1, "words": 2}},
        {
            "id": "transcript.inspect",
            "line": 4,
            "ok": True,
            "result": {
                "words": [
                    {"i": 0, "text": "Hello", "start": 0, "end": TICKS // 2},
                    {"i": 1, "text": "there.", "start": TICKS, "end": TICKS * 3 // 2},
                ]
            },
        },
    )
)
WORDS = [Word("Hello", 0.0, 0.5), Word("there.", 1.0, 1.5)]


def test_round_trip(tmp_path):
    p = tmp_path / "t.json"
    transcript.write(p, "a.mp4", WORDS)
    assert transcript.read(p) == WORDS
    assert json.loads(p.read_text())["words"][0] == {"text": "Hello", "start": 0.0, "end": 0.5}


@pytest.mark.parametrize(
    "doc",
    [
        "{",
        '{"words": 3}',
        '{"words": [{"text": "a", "start": 1}]}',
        '{"words": [{"text": "a", "start": 2, "end": 1}]}',
        '{"words": [{"text": "a", "start": 2, "end": 3}, {"text": "b", "start": 1, "end": 1.5}]}',
    ],
)
def test_bad_files_raise_value_error(tmp_path, doc):
    p = tmp_path / "t.json"
    p.write_text(doc)
    with pytest.raises(ValueError, match="t.json"):
        transcript.read(p)


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        transcript.read(tmp_path / "none.json")


def test_parse_inspect_reads_words_in_seconds():
    assert transcript.parse_inspect(INSPECT) == WORDS


def test_parse_inspect_failure_names_the_command():
    bad = json.dumps(
        {"id": "transcript.generate", "ok": False, "error": "built without the `whisper` feature"}
    )
    with pytest.raises(tools.ToolFailed, match="whisper"):
        transcript.parse_inspect(bad)


def test_generate_runs_filmcraft_and_parses(tmp_path, monkeypatch):
    video = tmp_path / "a.mp4"
    video.write_bytes(b"x")
    seen = []
    monkeypatch.setattr(artcraft, "run", lambda *a, **k: seen.append(a) or INSPECT)
    assert transcript.generate(video) == WORDS
    assert seen[0][:2] == ("filmcraft", "run")


def test_generate_without_filmcraft_is_tool_missing(tmp_path, monkeypatch):
    video = tmp_path / "a.mp4"
    video.write_bytes(b"x")

    def gone(*a, **k):
        raise tools.ToolMissing("FilmCraft CLI not found")

    monkeypatch.setattr(artcraft, "run", gone)
    with pytest.raises(tools.ToolMissing):
        transcript.generate(video)


def test_moments_round_trip(tmp_path):
    p = tmp_path / "m.json"
    ms = [Moment(12.0, 18.0, 0.83, ("loud", "keyword:wow"))]
    moments.write(p, "a.mp4", ms)
    assert moments.read(p) == ms
    with pytest.raises(ValueError, match="m.json"):
        p.write_text('{"moments": [{"start_s": 1}]}')
        moments.read(p)
