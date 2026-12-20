import pytest

from creator_skills.adapters import captions
from creator_skills.domain import Captions, Cue

SRT = "\ufeff1\r\n00:00:01,000 --> 00:00:02,500\r\nHello there,\r\nfriend.\r\n\r\n2\r\n01:02:03,040 --> 01:02:04,000\r\nBye\r\n"


def test_read_handles_bom_crlf_and_multiline(tmp_path):
    p = tmp_path / "a.srt"
    p.write_bytes(SRT.encode("utf-8"))
    caps = captions.read(p)
    assert caps.path == str(p)
    assert caps.cues == (Cue(1.0, 2.5, "Hello there,\nfriend."), Cue(3723.04, 3724.0, "Bye"))


def test_write_then_read_round_trips(tmp_path):
    caps = Captions("x", (Cue(0.0, 1.234, "One\nTwo"), Cue(61.5, 3600.0, "Three")))
    out = captions.write(caps, tmp_path / "out.srt")
    text = out.read_text(encoding="utf-8")
    assert text.startswith("1\n00:00:00,000 --> 00:00:01,234\nOne\nTwo\n\n2\n00:01:01,500 --> 01:00:00,000\n")
    assert captions.read(out).cues == caps.cues


def test_bad_files_raise_value_error(tmp_path):
    empty = tmp_path / "empty.srt"
    empty.write_text("\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no cues"):
        captions.read(empty)
    bad = tmp_path / "bad.srt"
    bad.write_text("1\n00:00:01 --> 00:00:02\nHi\n", encoding="utf-8")
    with pytest.raises(ValueError, match="cue 1"):
        captions.read(bad)
    with pytest.raises(FileNotFoundError):
        captions.read(tmp_path / "missing.srt")
