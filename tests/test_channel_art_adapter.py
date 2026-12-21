from creator_skills.adapters import channel_art


def test_four_kinds_load():
    kinds = channel_art.load_kinds()
    assert sorted(kinds) == ["twitch-banner", "twitch-offline", "twitch-panel", "youtube-banner"]


def test_youtube_banner_fields():
    k = channel_art.load_kinds()["youtube-banner"]
    assert (k.width, k.height, k.min_width, k.min_height) == (2560, 1440, 2560, 1440)
    assert k.max_bytes == 6 * 1024 * 1024 and k.formats == ("jpeg", "png") and k.safe == (0.604, 0.294)


def test_panel_is_exact_width_any_height():
    k = channel_art.load_kinds()["twitch-panel"]
    assert k.height is None and k.exact_width and k.width == 320 and k.safe is None
