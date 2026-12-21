import json
import subprocess

import pytest
from conftest import FFMPEG

from creator_skills.adapters import cutlist, specs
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


LONG_SRT = "1\n00:00:00,000 --> 00:00:09,000\n" + " ".join(["word"] * 24) + "\n"


def test_subtitles_qa_fails_long_cue_then_fix_passes(capsys, tmp_path):
    srt = tmp_path / "long.srt"
    srt.write_text(LONG_SRT, encoding="utf-8")
    code, out = run(capsys, "subtitles-qa", str(srt), "--target", "tiktok")
    assert code == 1 and {f["check"] for f in out["findings"] if not f["ok"]} == {"line_length", "duration"}
    fixed = tmp_path / "fixed.srt"
    code, out = run(capsys, "subtitles-qa", str(srt), "--target", "tiktok", "--fix", str(fixed))
    assert (code, out["passed"], out["file"]) == (0, True, str(fixed))


def test_subtitles_qa_broken_file_exits_2(capsys, tmp_path):
    srt = tmp_path / "bad.srt"
    srt.write_text("1\nnot a time\nHi\n", encoding="utf-8")
    code, out = run(capsys, "subtitles-qa", str(srt), "--target", "tiktok")
    assert code == 2 and "cue 1" in out["message"]


def test_burn_in_output_still_passes_delivery(capsys, clips, tmp_path):
    srt = tmp_path / "a.srt"
    srt.write_text("1\n00:00:00,200 --> 00:00:01,500\nHello\n", encoding="utf-8")
    out_file = tmp_path / "burned.mp4"
    code, out = run(capsys, "burn-in", str(clips["good"]), str(srt), "--out", str(out_file))
    assert (code, out["file"]) == (0, str(out_file.resolve()))
    assert run(capsys, "export-qa", str(out_file), "--target", "tiktok")[0] == 0


def test_vertical_turns_landscape_into_passing_short(capsys, clips, tmp_path):
    out_file = tmp_path / "short.mp4"
    code, out = run(
        capsys, "vertical", str(clips["landscape"]), "--target", "youtube-shorts", "--out", str(out_file)
    )
    assert (code, out["passed"]) == (0, True)
    assert out["file"] == str(out_file.resolve())
    assert out["crop"] == {"w": 608, "h": 1080, "keys": [{"t": 0.0, "x": 656, "y": 0}]}


def test_vertical_focus_alone_still_works(capsys, clips, tmp_path):
    code, out = run(
        capsys,
        *(
            "vertical",
            str(clips["landscape"]),
            "--target",
            "youtube-shorts",
            "--out",
            str(tmp_path / "f.mp4"),
        ),
        *("--focus", "0"),
    )
    assert (code, out["crop"]["keys"]) == (0, [{"t": 0.0, "x": 0, "y": 0}])


def test_vertical_track_moves_crop(capsys, clips, tmp_path):
    track = tmp_path / "track.txt"
    track.write_text("# pan right\n0 0\n0.8 1\n", encoding="utf-8")
    code, out = run(
        capsys,
        *(
            "vertical",
            str(clips["landscape"]),
            "--target",
            "youtube-shorts",
            "--out",
            str(tmp_path / "t.mp4"),
        ),
        *("--track", str(track)),
    )
    assert (code, out["passed"]) == (0, True)
    assert [(k["t"], k["x"]) for k in out["crop"]["keys"]] == [(0.0, 0), (0.8, 1312)]


def test_vertical_track_and_focus_together_exit_2(capsys, clips, tmp_path):
    track = tmp_path / "track.txt"
    track.write_text("0 0.5\n", encoding="utf-8")
    with pytest.raises(SystemExit) as e:
        run(
            capsys,
            *(
                "vertical",
                str(clips["landscape"]),
                "--target",
                "youtube-shorts",
                "--out",
                str(tmp_path / "x.mp4"),
            ),
            *("--track", str(track), "--focus", "0.2"),
        )
    assert e.value.code == 2


def test_vertical_bad_track_line_exits_2(capsys, clips, tmp_path):
    track = tmp_path / "track.txt"
    track.write_text("0 0.5\nnope\n", encoding="utf-8")
    code, out = run(
        capsys,
        *(
            "vertical",
            str(clips["landscape"]),
            "--target",
            "youtube-shorts",
            "--out",
            str(tmp_path / "x.mp4"),
        ),
        *("--track", str(track)),
    )
    assert (code, out["error"]) == (2, "ValueError")


def test_vertical_bad_focus_exits_2(capsys, clips, tmp_path):
    code, out = run(
        capsys,
        "vertical",
        str(clips["landscape"]),
        "--target",
        "youtube-shorts",
        "--out",
        str(tmp_path / "x.mp4"),
        "--focus",
        "2",
    )
    assert (code, out["error"]) == (2, "ValueError")


def test_reel_joins_ranges_into_passing_short(capsys, clips, tmp_path):
    cuts, out_file = tmp_path / "cuts.txt", tmp_path / "reel.mp4"
    cuts.write_text("# two bits\n0 0.8\n1.0 1.8\n", encoding="utf-8")
    code, out = run(
        capsys,
        "reel",
        str(clips["good"]),
        "--cuts",
        str(cuts),
        "--target",
        "youtube-shorts",
        "--out",
        str(out_file),
    )
    assert (code, out["passed"]) == (0, True)
    assert out["file"] == str(out_file.resolve())


def test_reel_bad_list_fails_before_render(capsys, clips, tmp_path):
    cuts, out_file = tmp_path / "cuts.txt", tmp_path / "reel.mp4"
    cuts.write_text("0 1.5\n1.0 1.8\n", encoding="utf-8")
    code, out = run(
        capsys,
        "reel",
        str(clips["good"]),
        "--cuts",
        str(cuts),
        "--target",
        "youtube-shorts",
        "--out",
        str(out_file),
    )
    assert (code, out["passed"]) == (1, False)
    assert {f["check"] for f in out["findings"] if not f["ok"]} == {"order"}
    assert not out_file.exists()


@pytest.fixture(scope="module")
def long_clip(tmp_path_factory):
    out = tmp_path_factory.mktemp("long") / "long.mp4"
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=5", "-t", "40"]
    subprocess.run([*cmd, "-c:v", "libx264", "-pix_fmt", "yuv420p", str(out)], check=True)
    return out


def test_chapters_qa_good_list_passes(capsys, long_clip, tmp_path):
    f = tmp_path / "c.txt"
    f.write_text("Chapters:\n0:00 Intro\n0:12 Middle\n0:27 End\n", encoding="utf-8")
    code, out = run(capsys, "chapters-qa", str(f), "--video", str(long_clip))
    assert (code, out["passed"]) == (0, True)


def test_chapters_qa_bad_list_fails_and_fix_normalises(capsys, long_clip, tmp_path):
    f = tmp_path / "c.txt"
    f.write_text("0:00 Intro\n0:03 Quick\n0:20 End\n", encoding="utf-8")
    code, out = run(capsys, "chapters-qa", str(f), "--video", str(long_clip))
    assert code == 1
    assert {x["check"] for x in out["findings"] if not x["ok"]} == {"min_length"}
    fixed = tmp_path / "fixed.txt"
    f.write_text("Chapters\n0:00 Intro\n0:12 Middle\n0:27 End\n", encoding="utf-8")
    code, out = run(capsys, "chapters-qa", str(f), "--video", str(long_clip), "--fix", str(fixed))
    assert code == 0 and fixed.read_text(encoding="utf-8") == "0:00 Intro\n0:12 Middle\n0:27 End\n"


def test_silence_cut_removes_the_pause_and_passes(capsys, speech, tmp_path):
    out_file = tmp_path / "tight.mp4"
    code, out = run(capsys, "silence-qa", str(speech["gap"]), "--max-pause", "0.6")
    assert (code, out["passed"]) == (1, False)
    code, out = run(capsys, "silence-cut", str(speech["gap"]), "--out", str(out_file))
    assert (code, out["passed"]) == (0, True)
    assert run(capsys, "silence-qa", str(out_file), "--max-pause", "0.6")[0] == 0


def test_silence_cut_keep_too_big_exits_2(capsys, speech, tmp_path):
    args = ["silence-cut", str(speech["gap"]), "--out", str(tmp_path / "x.mp4"), "--keep", "0.3"]
    code, out = run(capsys, *args)
    assert (code, out["error"]) == (2, "ValueError")


def test_silence_qa_no_audio_exits_2(capsys, clips):
    code, out = run(capsys, "silence-qa", str(clips["noaudio"]), "--max-pause", "1")
    assert code == 2 and "audio track" in out["message"]


def _emote_src(tmp_path, size="256x256", fmt="rgba"):
    out = tmp_path / "src.png"
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", f"color=red@0.5:size={size},format={fmt}"]
    subprocess.run([*cmd, "-frames:v", "1", str(out)], check=True)
    return out


def test_emote_pack_builds_and_passes(capsys, tmp_path):
    code, out = run(
        capsys,
        "emote-pack",
        str(_emote_src(tmp_path)),
        "--kind",
        "twitch-emote",
        "--out",
        str(tmp_path / "o"),
    )
    assert (code, out["passed"]) == (0, True)
    assert sorted(p.name for p in (tmp_path / "o").iterdir()) == ["src-112.png", "src-28.png", "src-56.png"]
    code, out = run(capsys, "emote-qa", str(tmp_path / "o"), "--kind", "twitch-emote")
    assert (code, out["passed"]) == (0, True)


def test_emote_pack_rejects_bad_source_and_builds_nothing(capsys, tmp_path):
    code, out = run(
        capsys,
        "emote-pack",
        str(_emote_src(tmp_path, "64x64")),
        "--kind",
        "twitch-emote",
        "--out",
        str(tmp_path / "o"),
    )
    assert code == 1 and [f["check"] for f in out["findings"] if not f["ok"]] == ["min-size"]
    assert not (tmp_path / "o").exists()


def test_emote_qa_flags_missing_size(capsys, tmp_path):
    run(
        capsys,
        "emote-pack",
        str(_emote_src(tmp_path)),
        "--kind",
        "twitch-badge",
        "--out",
        str(tmp_path / "o"),
    )
    (tmp_path / "o" / "src-36.png").unlink()
    code, out = run(capsys, "emote-qa", str(tmp_path / "o"), "--kind", "twitch-badge")
    assert code == 1 and [f["check"] for f in out["findings"] if not f["ok"]] == ["sizes"]


def test_emote_unknown_kind_exits_2(capsys, tmp_path):
    code, out = run(capsys, "emote-qa", str(tmp_path), "--kind", "myspace")
    assert code == 2 and "twitch-emote" in out["message"]


def test_thumbnail_qa_passes_good_still(capsys, stills):
    code, out = run(capsys, "thumbnail-qa", str(stills["good"]))
    assert (code, out["passed"]) == (0, True)


@pytest.mark.parametrize("still,check", [("square", "ratio"), ("tiny", "min_size"), ("gif", "format")])
def test_thumbnail_qa_names_failed_check(capsys, stills, still, check):
    code, out = run(capsys, "thumbnail-qa", str(stills[still]))
    assert code == 1 and check in [f["check"] for f in out["findings"] if not f["ok"]]


def test_thumbnail_qa_unknown_kind_exits_2(capsys, stills):
    code, out = run(capsys, "thumbnail-qa", str(stills["good"]), "--kind", "banner")
    assert code == 2 and "video" in out["message"]


@pytest.mark.parametrize("still", ["square", "wide", "good"])
def test_thumbnail_builds_a_passing_file(capsys, stills, tmp_path, still):
    dst = tmp_path / "t.jpg"
    code, out = run(capsys, "thumbnail", str(stills[still]), "--out", str(dst))
    assert (code, out["passed"]) == (0, True)
    code, out = run(capsys, "thumbnail-qa", str(dst))
    assert code == 0


def test_thumbnail_shorts_from_landscape(capsys, stills, tmp_path):
    code, out = run(
        capsys, "thumbnail", str(stills["good"]), "--out", str(tmp_path / "s.png"), "--kind", "shorts"
    )
    assert (code, out["target"]) == (0, "youtube-thumbnail-shorts")


def test_end_screen_build_then_qa_passes(capsys, long_clip, tmp_path):
    out_file = tmp_path / "end.mp4"
    code, out = run(capsys, "end-screen-build", str(long_clip), "--out", str(out_file), "--seconds", "10")
    assert (code, out["passed"]) == (0, True)
    assert run(capsys, "end-screen-qa", str(out_file), "--outro-start", "40")[0] == 0


def test_end_screen_qa_busy_outro_fails_quiet(capsys, long_clip):
    code, out = run(capsys, "end-screen-qa", str(long_clip), "--outro-start", "30")
    assert code == 1
    assert {x["check"] for x in out["findings"] if not x["ok"]} == {"quiet"}


def test_end_screen_qa_outro_past_end_is_not_measured(capsys, long_clip):
    code, out = run(capsys, "end-screen-qa", str(long_clip), "--outro-start", "99")
    assert code == 1
    assert {x["check"] for x in out["findings"] if not x["ok"]} == {"outro", "quiet"}


def test_end_screen_build_short_video_fails_length(capsys, clips, tmp_path):
    code, out = run(capsys, "end-screen-build", str(clips["landscape"]), "--out", str(tmp_path / "e.mp4"))
    assert code == 1
    assert {x["check"] for x in out["findings"] if not x["ok"]} == {"length"}


def test_end_screen_build_bad_seconds_exits_2(capsys, clips, tmp_path):
    args = ["end-screen-build", str(clips["landscape"]), "--out", str(tmp_path / "e.mp4"), "--seconds", "30"]
    assert run(capsys, *args)[0] == 2


def test_cleanup_qa_clean_voice_passes(capsys, voices):
    code, out = run(capsys, "cleanup-qa", str(voices["clean"]))
    assert (code, out["passed"]) == (0, True)


@pytest.mark.parametrize(
    "name,check", [("noisy", "noise_floor"), ("hum50", "hum"), ("clipped", "clipping"), ("dc", "dc_offset")]
)
def test_cleanup_qa_names_the_problem(capsys, voices, name, check):
    code, out = run(capsys, "cleanup-qa", str(voices[name]))
    assert code == 1 and check in {f["check"] for f in out["findings"] if not f["ok"]}


@pytest.mark.parametrize("name", ["noisy", "hum60", "dc"])
def test_cleanup_qa_fix_proves_the_repair(capsys, voices, tmp_path, name):
    code, out = run(capsys, "cleanup-qa", str(voices[name]), "--fix", str(tmp_path / "fixed.wav"))
    assert (code, out["passed"]) == (0, True), out
    assert out["after"]["speech_db"] > out["before"]["speech_db"] - 3


def test_cleanup_qa_clipping_has_no_fix(capsys, voices, tmp_path):
    fixed = tmp_path / "fixed.wav"
    code, _ = run(capsys, "cleanup-qa", str(voices["clipped"]), "--fix", str(fixed))
    assert code == 1 and not fixed.exists()


def test_cleanup_qa_no_audio_exits_2(capsys, clips):
    code, out = run(capsys, "cleanup-qa", str(clips["noaudio"]))
    assert code == 2 and "audio track" in out["message"]


def test_ducking_qa_flat_music_fails_ducked_passes(capsys, stems):
    code, out = run(capsys, "ducking-qa", str(stems["voice"]), str(stems["flat"]))
    assert code == 1 and "duck-depth" in {f["check"] for f in out["findings"] if not f["ok"]}
    code, out = run(capsys, "ducking-qa", str(stems["voice"]), str(stems["ducked"]))
    assert (code, out["passed"]) == (0, True)


def test_duck_fixes_flat_music(capsys, stems, tmp_path):
    out_file = tmp_path / "music.wav"
    code, out = run(capsys, "duck", str(stems["voice"]), str(stems["flat"]), "--out", str(out_file))
    assert (code, out["passed"]) == (0, True) and out_file.is_file()


def test_ducking_qa_silent_voice_exits_2(capsys, stems, tmp_path):
    quiet = tmp_path / "q.wav"
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000", "-t", "6", str(quiet)]
    subprocess.run(cmd, check=True)
    code, out = run(capsys, "ducking-qa", str(quiet), str(stems["flat"]))
    assert code == 2 and "no speech" in out["message"]


def test_channel_art_qa_passes_and_prints_safe_box(capsys, stills, tmp_path):
    dst = tmp_path / "b.png"
    code, out = run(capsys, "channel-art", str(stills["big"]), "--kind", "youtube-banner", "--out", str(dst))
    assert (code, out["passed"]) == (0, True)
    code, out = run(capsys, "channel-art-qa", str(dst), "--kind", "youtube-banner")
    assert (code, out["passed"], out["safe_box"][2:]) == (0, True, [1546, 423])


def test_channel_art_qa_names_failed_check(capsys, stills):
    code, out = run(capsys, "channel-art-qa", str(stills["tiny"]), "--kind", "twitch-banner")
    assert code == 1 and "min_size" in [f["check"] for f in out["findings"] if not f["ok"]]
    assert out["safe_box"] is None


def test_channel_art_small_source_is_not_upscaled(capsys, stills, tmp_path):
    code, out = run(
        capsys,
        "channel-art",
        str(stills["good"]),
        "--kind",
        "youtube-banner",
        "--out",
        str(tmp_path / "b.jpg"),
    )
    assert code == 1 and "min_size" in [f["check"] for f in out["findings"] if not f["ok"]]


def test_channel_art_panel_scaled_to_320(capsys, stills, tmp_path):
    code, out = run(
        capsys, "channel-art", str(stills["tall"]), "--kind", "twitch-panel", "--out", str(tmp_path / "p.png")
    )
    assert (code, out["passed"]) == (0, True)


def test_channel_art_unknown_kind_exits_2(capsys, stills):
    code, out = run(capsys, "channel-art-qa", str(stills["good"]), "--kind", "myspace")
    assert code == 2 and "youtube-banner" in out["message"]


def test_lower_third_qa_names_failures(capsys, alpha_clips):
    code, out = run(capsys, "lower-third-qa", str(alpha_clips["wide"]), "--empty", str(alpha_clips["good"]))
    bad = {f["check"] for f in out["findings"] if not f["ok"]}
    assert code == 1 and bad == {"duration", "safe", "fit"}


def test_lower_third_qa_catches_opaque_alpha(capsys, alpha_clips):
    _, out = run(capsys, "lower-third-qa", str(alpha_clips["opaque"]), "--empty", str(alpha_clips["good"]))
    assert "alpha" in {f["check"] for f in out["findings"] if not f["ok"]}


@pytest.fixture
def no_effectcraft(monkeypatch):
    monkeypatch.setenv("CREATOR_SKILLS_EFFECTCRAFT_CLI", "nope")


def test_lower_third_builds_and_passes(capsys, tmp_path, no_effectcraft):
    out = tmp_path / "ada.mov"
    code, res = run(capsys, "lower-third", "--name", "Ada Lovelace", "--title", "Analyst", "--out", str(out))
    assert (code, res["passed"]) == (0, True)
    assert out.is_file() and not (tmp_path / "ada.empty.mov").exists()


def test_lower_third_too_long_fails_fit(capsys, tmp_path, no_effectcraft):
    code, res = run(capsys, "lower-third", "--name", "A" * 60, "--out", str(tmp_path / "x.mov"))
    assert code == 1 and "fit" in {f["check"] for f in res["findings"] if not f["ok"]}


def test_lower_thirds_batch(capsys, tmp_path, no_effectcraft):
    csv = tmp_path / "guests.csv"
    csv.write_text("name,title\nAda Lovelace,Analyst\nBo Li,Host\n", encoding="utf-8")
    code, res = run(capsys, "lower-thirds", str(csv), "--out", str(tmp_path / "o"), "--format", "webm")
    assert (code, res["passed"]) == (0, True)
    assert sorted(p.name for p in (tmp_path / "o").iterdir()) == ["01-ada-lovelace.webm", "02-bo-li.webm"]


def test_lower_thirds_bad_csv_exits_2(capsys, tmp_path):
    csv = tmp_path / "g.csv"
    csv.write_text("who\nx\n", encoding="utf-8")
    code, _ = run(capsys, "lower-thirds", str(csv), "--out", str(tmp_path / "o"))
    assert code == 2


def _srt(
    tmp_path,
    text="1\n00:00:00,100 --> 00:00:01,000\nhello world\n\n2\n00:00:01,100 --> 00:00:01,900\nsecond cue\n",
):
    p = tmp_path / "c.srt"
    p.write_text(text, encoding="utf-8")
    return p


def test_captions_animate_burn_then_qa(capsys, clips, tmp_path):
    srt, out = _srt(tmp_path), tmp_path / "o.mp4"
    code, res = run(
        capsys,
        "captions-animate",
        str(srt),
        "--target",
        "youtube-shorts",
        "--video",
        str(clips["good"]),
        "--out",
        str(out),
        "--style",
        "karaoke",
    )
    assert (code, res["passed"]) == (0, True)
    code, res = run(capsys, "captions-animate-qa", str(out), str(srt), "--base", str(clips["good"]))
    assert (code, res["passed"]) == (0, True)


def test_captions_animate_bad_srt_fails_lint(capsys, clips, tmp_path):
    srt = _srt(tmp_path, "1\n00:00:00,100 --> 00:00:00,300\nhello\n")
    code, res = run(
        capsys,
        "captions-animate",
        str(srt),
        "--target",
        "youtube-shorts",
        "--video",
        str(clips["good"]),
        "--out",
        str(tmp_path / "o.mp4"),
    )
    assert code == 1 and not res["passed"]


def test_captions_animate_overlay_without_effectcraft_exits_2(capsys, tmp_path, monkeypatch):
    from creator_skills.adapters import artcraft

    monkeypatch.setattr(artcraft, "cli", lambda app: None)
    code, res = run(
        capsys,
        "captions-animate",
        str(_srt(tmp_path)),
        "--target",
        "youtube-shorts",
        "--out",
        str(tmp_path / "o.mov"),
    )
    assert code == 2 and "burn" in res["message"]


def test_doctor_lists_animated_flags(capsys):
    _, res = run(capsys, "doctor")
    assert "can_animated_captions" in res and "can_animated_overlay" in res


def test_stinger_qa_measured_point_passes_wrong_point_fails(capsys, stingers):
    code, out = run(capsys, "stinger-qa", str(stingers["wipe"]))
    assert (code, out["passed"]) == (0, True)
    code, out = run(capsys, "stinger-qa", str(stingers["wipe"]), "--point", "0.5")
    bad = [f for f in out["findings"] if not f["ok"]]
    assert code == 1 and [f["check"] for f in bad] == ["point"] and "ms" in bad[0]["fix"]


def test_stinger_qa_late_point_is_moved(capsys, stingers):
    _, out = run(capsys, "stinger-qa", str(stingers["late"]), "--point", "1.0")
    assert not next(f for f in out["findings"] if f["check"] == "point")["ok"]


def test_stinger_builds_and_passes(capsys, tmp_path, no_effectcraft):
    out = tmp_path / "s.webm"
    code, res = run(capsys, "stinger", "wipeInFromLeft", "--out", str(out))
    assert (code, res["passed"]) == (0, True) and out.is_file()


def test_scene_qa_seamless_and_jump(capsys, loops):
    assert run(capsys, "scene-qa", str(loops["seamless"]), "--canvas", "320x180")[0] == 0
    code, out = run(capsys, "scene-qa", str(loops["jump"]), "--canvas", "320x180")
    assert code == 1 and {f["check"] for f in out["findings"] if not f["ok"]} == {"duration", "seam"}


def test_scene_bad_canvas_exits_2(capsys, tmp_path):
    code, _ = run(capsys, "scene", "brb", "--text", "x", "--out", str(tmp_path / "s.mp4"), "--canvas", "big")
    assert code == 2


def test_scene_builds_and_passes(capsys, tmp_path, no_effectcraft):
    out = tmp_path / "s.mp4"
    code, res = run(
        capsys,
        "scene",
        "starting",
        "--text",
        "SOON",
        "--out",
        str(out),
        "--canvas",
        "320x180",
        "--seconds",
        "10",
    )
    assert (code, res["passed"]) == (0, True) and out.is_file()


def test_alert_builds_and_passes_with_short_name(capsys, tmp_path, no_effectcraft):
    out = tmp_path / "a.webm"
    code, res = run(capsys, "alert", "Ada", "--out", str(out))
    assert (code, res["passed"]) == (0, True) and out.is_file()
    assert [p.name for p in tmp_path.iterdir()] == ["a.webm"]


def test_alert_wide_name_fails_fit(capsys, tmp_path, no_effectcraft):
    code, res = run(capsys, "alert", "W" * 40, "--out", str(tmp_path / "a.webm"))
    assert code == 1 and "fit" in {f["check"] for f in res["findings"] if not f["ok"]}


def test_alert_qa_names_overflow(capsys, alpha_clips):
    code, out = run(capsys, "alert-qa", str(alpha_clips["wide"]), "--empty", str(alpha_clips["good"]))
    assert code == 1 and "fit" in {f["check"] for f in out["findings"] if not f["ok"]}


def test_doctor_has_stream_scenes_flag(capsys):
    assert "can_stream_scenes" in run(capsys, "doctor")[1]
    assert "can_scenes" in run(capsys, "doctor")[1]


def test_track_follows_block_and_vertical_reads_it(capsys, blocks, tmp_path):
    track = tmp_path / "track.txt"
    code, out = run(capsys, "track", str(blocks["moving"]), "--out", str(track))
    assert (code, out["passed"], out["file"]) == (0, True, str(track.resolve()))
    assert out["keys"][0][1] < 0.3 and out["keys"][-1][1] > 0.6
    assert track.read_text(encoding="utf-8").count("\n") == len(out["keys"])
    code, out = run(capsys, "track-qa", str(track), "--max-speed", "0.5")
    assert (code, out["passed"]) == (0, True)
    code, out = run(capsys, "track-qa", str(track), "--max-speed", "0.01")
    assert (code, out["passed"]) == (1, False)


def test_track_of_a_still_clip_is_flat(capsys, blocks, tmp_path):
    code, out = run(capsys, "track", str(blocks["still"]), "--out", str(tmp_path / "t.txt"))
    assert code == 0 and {f for _, f in out["keys"]} == {0.5}


@pytest.mark.parametrize("flag", ["--every", "--max-speed"])
def test_track_bad_number_exits_2(capsys, blocks, tmp_path, flag):
    code, out = run(capsys, "track", str(blocks["still"]), "--out", str(tmp_path / "t.txt"), flag, "0")
    assert code == 2 and "above 0" in out["message"]


def test_scenes_writes_a_cut_list_reel_can_read(capsys, shot_blocks, tmp_path):
    out_file = tmp_path / "shots.txt"
    code, out = run(capsys, "scenes", str(shot_blocks), "--out", str(out_file))
    assert (code, out["count"]) == (0, 3)
    got = cutlist.read(out_file, str(shot_blocks))
    assert [round(s.start_s) for s in got.segments] == [0, 2, 5]


@pytest.mark.parametrize("flag", [["--threshold", "2"], ["--min-shot", "-1"]])
def test_scenes_bad_flag_exits_2(capsys, shot_blocks, tmp_path, flag):
    code, out = run(capsys, "scenes", str(shot_blocks), "--out", str(tmp_path / "s.txt"), *flag)
    assert (code, out["error"]) == (2, "ValueError")


def _burst_clip(tmp_path):
    """10 s of quiet tone with a loud burst at 5 s."""
    out = tmp_path / "burst.mp4"
    tone = "sine=frequency=440:sample_rate=48000,volume='if(between(t,5,6),1,0.05)':eval=frame"
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=10"]
    cmd += [
        "-f",
        "lavfi",
        "-i",
        tone,
        "-t",
        "10",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        str(out),
    ]
    subprocess.run(cmd, check=True)
    return out


def _talk_file(tmp_path):
    words = []
    for i, (text, t) in enumerate(
        [
            ("So", 1.0),
            ("watch.", 1.4),
            ("Wow", 4.6),
            ("that", 5.0),
            ("was", 5.4),
            ("loud.", 5.8),
            ("Okay.", 8.0),
        ]
    ):
        words.append({"text": text, "start": t, "end": t + 0.3})
    p = tmp_path / "t.json"
    p.write_text(json.dumps({"source": "burst.mp4", "words": words}))
    return p


def test_moments_then_shape_then_reel(capsys, tmp_path):
    video, tr = _burst_clip(tmp_path), _talk_file(tmp_path)
    mo = tmp_path / "m.json"
    code, out = run(
        capsys,
        "moments",
        str(video),
        "--transcript",
        str(tr),
        "--keywords",
        "wow",
        "--window",
        "3",
        "--out",
        str(mo),
    )
    top = out["moments"][0]
    assert code == 0 and top["start_s"] <= 5 < top["end_s"] and "loud" in top["reasons"]
    cuts = tmp_path / "cuts.txt"
    code, out = run(
        capsys,
        "shape",
        str(video),
        "--transcript",
        str(tr),
        "--moments",
        str(mo),
        "--pick",
        "1",
        "--out",
        str(cuts),
    )
    assert (code, out["passed"]) == (0, True), out
    first, last = map(float, cuts.read_text().split()[:2])
    assert first == 4.2 and last > 6.1  # sentence "Wow that was loud." with room either side
    code, out = run(
        capsys, "reel", str(video), "--cuts", str(cuts), "--target", "youtube-shorts",
        "--transcript", str(tr), "--out", str(tmp_path / "r.mp4"),
    )  # fmt: skip
    assert "resolution" in [f["check"] for f in out["findings"]]  # edge checks passed, so it rendered


def test_reel_with_transcript_flags_a_cut_inside_a_word(capsys, tmp_path):
    video, tr = _burst_clip(tmp_path), _talk_file(tmp_path)
    cuts = tmp_path / "cuts.txt"
    cuts.write_text("4.95 5.9\n", encoding="utf-8")
    code, out = run(
        capsys, "reel", str(video), "--cuts", str(cuts), "--target", "youtube-shorts",
        "--transcript", str(tr), "--out", str(tmp_path / "r.mp4"),
    )  # fmt: skip
    failed = {f["check"] for f in out["findings"] if not f["ok"]}
    assert code == 1 and {"no_setup", "mid_word"} <= failed


def test_shape_bad_pick_exits_2(capsys, tmp_path):
    video, tr = _burst_clip(tmp_path), _talk_file(tmp_path)
    mo = tmp_path / "m.json"
    run(capsys, "moments", str(video), "--transcript", str(tr), "--out", str(mo))
    code, out = run(
        capsys,
        "shape",
        str(video),
        "--transcript",
        str(tr),
        "--moments",
        str(mo),
        "--pick",
        "99",
        "--out",
        str(tmp_path / "c.txt"),
    )
    assert code == 2 and "--pick" in out["message"]


def test_transcribe_without_filmcraft_exits_2(capsys, tmp_path, monkeypatch):
    from creator_skills.adapters import artcraft, tools

    def gone(*a, **k):
        raise tools.ToolMissing("FilmCraft CLI not found")

    monkeypatch.setattr(artcraft, "run", gone)
    video = _burst_clip(tmp_path)
    code, out = run(capsys, "transcribe", str(video), "--out", str(tmp_path / "t.json"))
    assert code == 2 and "FilmCraft" in out["message"]
