from creator_skills.core.cleanup import check_fix, check_health, plan_fix
from creator_skills.domain import AudioHealth

CLEAN = AudioHealth("a.wav", -60.0, -20.0, None, 0.0, 0, 0.0)


def bad(**kw):
    return AudioHealth(**{**CLEAN.__dict__, **kw})


def failed(report):
    return {f.check for f in report.findings if not f.ok}


def test_clean_audio_passes():
    assert check_health(CLEAN).passed


def test_each_problem_fails_its_own_check():
    assert failed(check_health(bad(noise_floor_db=-40.0))) == {"noise_floor"}
    assert failed(check_health(bad(hum_hz=50, hum_db=25.0))) == {"hum"}
    assert failed(check_health(bad(clipped_samples=300))) == {"clipping"}
    assert failed(check_health(bad(dc_offset=-0.05))) == {"dc_offset"}


def test_plan_covers_fixable_problems_only():
    p = plan_fix(bad(noise_floor_db=-40.0, hum_hz=60, hum_db=20.0, clipped_samples=9, dc_offset=0.04))
    assert (p.denoise, p.hum_hz, p.remove_dc, p.noise_floor_db, p.dc_offset) == (True, 60, True, -40.0, 0.04)
    p = plan_fix(CLEAN)
    assert (p.denoise, p.hum_hz, p.remove_dc) == (False, None, False)


def test_fix_must_drop_floor_and_keep_speech():
    before = bad(noise_floor_db=-40.0, hum_hz=50, hum_db=20.0)
    plan = plan_fix(before)
    good = bad(noise_floor_db=-55.0, speech_db=-21.0)
    assert check_fix(before, good, plan).passed
    assert failed(check_fix(before, bad(noise_floor_db=-43.0), plan)) == {"noise_drop"}
    assert failed(check_fix(before, bad(noise_floor_db=-55.0, speech_db=-30.0), plan)) == {"speech_level"}
    assert failed(check_fix(before, bad(noise_floor_db=-55.0, hum_hz=50, hum_db=15.0), plan)) == {"hum"}
