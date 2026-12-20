from dataclasses import replace

from creator_skills.core.loudness_qa import check_loudness
from creator_skills.domain import LoudnessInfo, Target

TARGET = Target("tiktok", 1080, 1920, (30,), 600, ("h264",), ("aac",), True)
GOOD = LoudnessInfo(path="a.mp4", integrated_lufs=-14.0, true_peak_db=-1.5, lra=6.0)


def failed(info):
    return {f.check for f in check_loudness(info, TARGET).findings if not f.ok}


def test_good_mix_passes():
    report = check_loudness(GOOD, TARGET)
    assert report.passed and report.target == "tiktok" and report.file == "a.mp4"


def test_each_flaw_is_named():
    assert failed(replace(GOOD, integrated_lufs=-23.0)) == {"loudness"}
    assert failed(replace(GOOD, integrated_lufs=-9.0)) == {"loudness"}
    assert failed(replace(GOOD, true_peak_db=0.2)) == {"true_peak"}
    assert failed(replace(GOOD, lra=18.0)) == {"lra"}


def test_window_edges_pass():
    assert failed(replace(GOOD, integrated_lufs=-16.0, true_peak_db=-1.0, lra=12.0)) == set()


def test_failed_finding_has_fix_hint_and_passed_has_none():
    report = check_loudness(replace(GOOD, integrated_lufs=-23.0), TARGET)
    (bad,) = [f for f in report.findings if not f.ok]
    assert bad.fix and bad.actual == "-23.0 LUFS"
    assert all(f.fix == "" for f in report.findings if f.ok)
