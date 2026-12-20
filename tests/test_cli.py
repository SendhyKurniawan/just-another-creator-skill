import json

import pytest

from creator_skills.adapters import specs
from creator_skills.cli import main


def run(capsys, *argv):
    code = main(list(argv))
    return code, json.loads(capsys.readouterr().out)


def test_good_clip_passes_shorts(capsys, clips):
    code, out = run(capsys, "export-qa", str(clips["good"]), "--target", "youtube-shorts")
    assert (code, out["passed"]) == (0, True)


@pytest.mark.parametrize("clip,check", [("fps15", "fps"), ("noaudio", "audio"), ("landscape", "resolution")])
def test_flawed_clip_fails_with_named_check(capsys, clips, clip, check):
    code, out = run(capsys, "export-qa", str(clips[clip]), "--target", "youtube-shorts")
    assert code == 1
    assert [f["check"] for f in out["findings"] if not f["ok"]] == [check]


def test_unknown_target_exits_2(capsys, clips):
    code, out = run(capsys, "export-qa", str(clips["good"]), "--target", "myspace")
    assert code == 2 and "youtube-shorts" in out["message"]


def test_missing_file_exits_2(capsys):
    assert run(capsys, "probe", "no-such-file.mp4")[0] == 2


def test_every_target_loads():
    assert all(specs.target(n).width > 0 for n in specs.names())


def test_doctor_reports_backends(capsys):
    code, out = run(capsys, "doctor")
    assert code == 0 and out["tools"]["ffprobe"]


def test_loudness_qa_fails_quiet_clip_then_fix_passes(capsys, clips, tmp_path):
    code, out = run(capsys, "loudness-qa", str(clips["good"]), "--target", "tiktok")
    assert code == 1 and [f["check"] for f in out["findings"] if not f["ok"]] == ["loudness"]
    fixed = tmp_path / "fixed.mp4"
    code, out = run(capsys, "loudness-qa", str(clips["good"]), "--target", "tiktok", "--fix", str(fixed))
    assert (code, out["passed"], out["file"]) == (0, True, str(fixed))
    assert run(capsys, "export-qa", str(fixed), "--target", "tiktok")[0] == 0


def test_loudness_qa_no_audio_exits_2(capsys, clips):
    code, out = run(capsys, "loudness-qa", str(clips["noaudio"]), "--target", "tiktok")
    assert code == 2 and "audio track" in out["message"]
