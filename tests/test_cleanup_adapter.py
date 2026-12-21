from creator_skills.adapters import audio
from creator_skills.domain import FixPlan


def test_clean_reads_clean(voices):
    h = audio.health(voices["clean"])
    assert (
        h.noise_floor_db <= -60 and h.hum_hz is None and h.clipped_samples == 0 and abs(h.dc_offset) < 0.001
    )
    assert -40 < h.speech_db < -25


def test_noise_raises_the_floor(voices):
    assert -50 < audio.health(voices["noisy"]).noise_floor_db < -38


def test_hum_found_at_its_mains_frequency(voices):
    for name, hz in (("hum50", 50), ("hum60", 60)):
        h = audio.health(voices[name])
        assert h.hum_hz == hz and h.hum_db >= 10


def test_clipping_counted(voices):
    assert audio.health(voices["clipped"]).clipped_samples >= 100


def test_dc_read(voices):
    assert abs(audio.health(voices["dc"]).dc_offset - 0.05) < 0.005


def test_clean_removes_hum_and_noise_and_keeps_speech(voices, tmp_path):
    before = audio.health(voices["hum50"])
    plan = FixPlan(
        denoise=True, noise_floor_db=before.noise_floor_db, hum_hz=50, remove_dc=False, dc_offset=0.0
    )
    after = audio.health(audio.clean(voices["hum50"], plan, tmp_path / "out.wav"))
    assert after.hum_db < 10
    assert before.speech_db - after.speech_db < 3


def test_clean_removes_dc(voices, tmp_path):
    plan = FixPlan(denoise=False, noise_floor_db=-90.0, hum_hz=None, remove_dc=True, dc_offset=0.05)
    assert abs(audio.health(audio.clean(voices["dc"], plan, tmp_path / "out.wav")).dc_offset) < 0.002


def test_clean_denoises_noisy_voice(voices, tmp_path):
    before = audio.health(voices["noisy"])
    plan = FixPlan(
        denoise=True, noise_floor_db=before.noise_floor_db, hum_hz=None, remove_dc=False, dc_offset=0.0
    )
    after = audio.health(audio.clean(voices["noisy"], plan, tmp_path / "out.wav"))
    assert before.noise_floor_db - after.noise_floor_db >= 6
    assert before.speech_db - after.speech_db < 3
