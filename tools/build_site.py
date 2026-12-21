"""Build the GitHub Pages site into site/: uv run python tools/build_site.py [--check]

--check exits 1 when site/ differs from a fresh build (used by tests/test_site.py).
"""

import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent.parent
OUT = ROOT / "site"
BASE = "https://sendhykurniawan.github.io/just-another-creator-skill/"
REPO = "https://github.com/SendhyKurniawan/just-another-creator-skill"
INSTALL = "uv tool install git+https://github.com/SendhyKurniawan/just-another-creator-skill"
NAME = "just-another-creator-skill"
TAGLINE = "AI agent skills for YouTube, TikTok and Twitch creators"
HOME_DESC = (
    "Free, open-source AI agent skills for YouTubers, TikTokers and Twitch streamers. Every skill ships "
    "with a real check on the output file: export specs, LUFS loudness, captions, thumbnails, emotes, OBS."
)
GROUPS = ["Video", "Captions", "Audio", "Graphics", "Live streaming", "Tools"]

SKILLS = [
    {
        "slug": "export-qa",
        "group": "Video",
        "title": "Video export checker for YouTube Shorts, TikTok and Reels",
        "desc": "Check a video export against YouTube Shorts, TikTok, Instagram Reels or YouTube specs "
        "before upload: resolution, frame rate, length, codec and audio. Free agent skill.",
        "card": "Is this export ready for Shorts, TikTok, Reels or YouTube? Finds and fixes size, fps, "
        "length, codec and audio problems.",
        "intro": "A video that looks fine in the editor can still be rejected, cropped or squashed by the "
        "platform. This skill checks the exported file itself against the platform's delivery spec, then "
        "tells the agent how to fix what failed at the source.",
        "checks": [
            ("resolution", "the frame size matches the target, for example 1080x1920 for Shorts"),
            ("fps", "a standard frame rate: 23.976 to 60"),
            ("duration", "under the platform cap: 3 min for Shorts and Reels, 10 min for TikTok"),
            ("video_codec", "a codec the platform takes, such as H.264"),
            ("audio", "an audio track is there, in AAC (or Opus on YouTube)"),
        ],
        "commands": [
            "creator-skills export-qa video.mp4 --target youtube-shorts",
            "creator-skills targets",
        ],
        "limits": "Loudness (use loudness-qa), safe zones under the app buttons, and whether the video "
        "is any good.",
        "related": ["loudness-qa", "shorts-vertical", "subtitle-cutting"],
    },
    {
        "slug": "shorts-vertical",
        "group": "Video",
        "title": "Turn a 16:9 video into a 9:16 Short, TikTok or Reel",
        "desc": "Crop a landscape video to vertical 9:16 for YouTube Shorts, TikTok or Instagram Reels, "
        "with a fixed focus or a moving track, then check the result. Free agent skill.",
        "card": "Turn a 16:9 video into a 9:16 Short, TikTok or Reel by cropping where you point, then "
        "check it.",
        "intro": "A vertical crop keeps about a third of a 16:9 frame. The craft is picking which third. "
        "The agent sets a focus from 0 (left) to 1 (right), or a track of time and focus keys when the "
        "subject moves. The tool does the maths and the render, then checks the new file.",
        "checks": [
            ("crop", "the crop box stays inside the frame and follows the focus or the track"),
            ("export check", "the output passes the target's resolution, fps, length, codec and audio rules"),
        ],
        "commands": [
            "creator-skills vertical video.mp4 --target youtube-shorts --out short.mp4 --focus 0.4",
            "creator-skills vertical video.mp4 --target tiktok --out short.mp4 --track track.txt",
        ],
        "limits": "Whether the subject is in the frame. Watch the start, middle and end.",
        "related": ["export-qa", "highlight-reel", "animated-captions"],
    },
    {
        "slug": "highlight-reel",
        "group": "Video",
        "title": "Highlight reel maker: cut a stream's best moments into one clip",
        "desc": "Join the best moments of a long stream, podcast or match into one short clip from a list "
        "of time ranges, then check it against the platform. Free agent skill.",
        "card": "Join the best moments of a long stream or podcast into one short clip from a list of time "
        "ranges.",
        "intro": "The agent finds the moments and writes a cut list, one time range a line. The tool checks "
        "the list, joins the ranges and checks the new file against the platform.",
        "checks": [
            ("cut list", "ranges run forward, never overlap and sit inside the video"),
            ("export check", "the reel fits the target: Shorts and Reels 3 min, TikTok 10 min"),
        ],
        "commands": ["creator-skills reel stream.mp4 --cuts cuts.txt --target youtube-1080p --out reel.mp4"],
        "limits": "Whether the moments are good, and sound at the joins. Watch every join.",
        "related": ["shorts-vertical", "loudness-qa", "silence-cut"],
    },
    {
        "slug": "silence-cut",
        "group": "Video",
        "title": "Remove silences and dead air from talking video",
        "desc": "Cut the pauses out of a talking head, course, podcast or tutorial video automatically, "
        "then check that no long pause is left. Free agent skill, no AI needed.",
        "card": "Cut the dead air out of talking video, then check no long pause is left.",
        "intro": "Dead air is the cheapest thing to cut, and viewers feel it at once. The tool finds the "
        "pauses, joins the speech between them, then looks for pauses again in the new file.",
        "checks": [
            ("pause", "no pause left is longer than the limit (0.5 s by default)"),
        ],
        "commands": [
            "creator-skills silence-cut talk.mp4 --out tight.mp4 --min-pause 0.5 --keep 0.15",
            "creator-skills silence-qa talk.mp4 --max-pause 0.8",
        ],
        "limits": "Whether a removed pause mattered, and filler words. Listen to the joins.",
        "related": ["audio-cleanup-qa", "export-qa", "subtitle-cutting"],
    },
    {
        "slug": "scenes",
        "group": "Video",
        "title": "Detect scene cuts in a long video and list the shots",
        "desc": "Find the hard cuts in a stream VOD, wedding, course or screen recording and write one shot "
        "a line as a cut list. Free agent skill, no AI needed.",
        "card": "Find the shot boundaries in a long recording and write them as a cut list.",
        "intro": "A long recording is hard to cut by eye. The tool finds where the picture changes, "
        "writes the shots to a file and hands it to the highlight reel.",
        "checks": [
            ("shots", "one start and end per shot, in time order, the first at 0 and the last at the end"),
            ("min_shot", "no shot shorter than the minimum (1 s by default)"),
        ],
        "commands": ["creator-skills scenes vod.mp4 --out shots.txt --threshold 0.3 --min-shot 1.0"],
        "limits": "Whether each cut is a real scene change, and which shots are worth keeping.",
        "related": ["highlight-reel", "silence-cut", "chapters-qa"],
    },
    {
        "slug": "chapters-qa",
        "group": "Video",
        "title": "YouTube chapters checker: timestamps YouTube accepts",
        "desc": "Write and check YouTube chapters (description timestamps): starts at 0:00, at least 3 "
        "chapters, each 10 s or longer, times in order. Free agent skill.",
        "card": "Write and check YouTube chapters (the timestamp list in a description).",
        "intro": "Chapters let a viewer jump to the part they came for, but YouTube ignores a list that "
        "breaks its rules. The tool checks the list against the video and can write it back clean.",
        "checks": [
            ("first", "the first chapter starts at 0:00"),
            ("count", "at least 3 chapters"),
            ("order", "times strictly rising"),
            ("min_length", "every chapter is at least 10 s long"),
            ("titles", "every chapter has a title"),
            ("inside", "every start is inside the video"),
        ],
        "commands": ["creator-skills chapters-qa chapters.txt --video video.mp4 --fix clean.txt"],
        "limits": "Whether the times match the real topic changes and the titles are good.",
        "related": ["end-screen-and-outro-kit", "export-qa", "thumbnail-pack"],
    },
    {
        "slug": "end-screen-and-outro-kit",
        "group": "Video",
        "title": "YouTube end screen checker and outro maker",
        "desc": "Check a video is ready for YouTube end screens: at least 25 s long, a 5 to 20 s outro and "
        "quiet slots for the elements. Can add a plain outro. Free agent skill.",
        "card": "Make sure a video ends right: an outro of the right length with empty, quiet slots for end "
        "screen elements.",
        "intro": "YouTube puts clickable elements on top of the last seconds of a video. They only work if "
        "the video ends in the right shape. The tool checks that, and can append a plain outro.",
        "checks": [
            ("length", "the video is at least 25 s long (YouTube rule)"),
            ("outro", "the outro is 5 to 20 s long (YouTube rule)"),
            ("quiet", "the element slots are flat and still, so the elements stay readable"),
        ],
        "commands": [
            "creator-skills end-screen-qa video.mp4 --outro-start 312",
            "creator-skills end-screen-build video.mp4 --out with-outro.mp4 --seconds 10",
        ],
        "limits": "Adding the elements (do that in YouTube Studio) and whether the outro looks good.",
        "related": ["chapters-qa", "export-qa", "thumbnail-pack"],
    },
    {
        "slug": "subtitle-cutting",
        "group": "Captions",
        "title": "SRT subtitle checker: line length, reading speed and timing",
        "desc": "Check and fix SRT subtitles so they are easy to read on a phone: line length, lines per "
        "cue, reading speed, cue length and timing. Burns captions in. Free agent skill.",
        "card": "Captions easy to read on a phone: line length, lines, reading speed and timing. Rewraps "
        "and burns in.",
        "intro": "Most short-form video is watched with the sound off. A caption only works if the viewer "
        "can read it before it goes away. The tool checks the SRT, rewraps long cues without changing the "
        "words, and can burn the captions into the video.",
        "checks": [
            ("line_length", "at most 42 characters a line (32 on vertical targets)"),
            ("lines", "at most 2 lines a cue"),
            ("reading_speed", "at most 17 characters a second"),
            ("duration", "each cue on screen 0.8 to 7 s"),
            ("timing", "cues in order, no overlap"),
        ],
        "commands": [
            "creator-skills subtitles-qa captions.srt --target youtube-shorts --fix fixed.srt",
            "creator-skills burn-in video.mp4 fixed.srt --out captioned.mp4",
        ],
        "limits": "Spelling, whether the text matches the speech, and text hidden by the app buttons.",
        "related": ["animated-captions", "shorts-vertical", "export-qa"],
    },
    {
        "slug": "animated-captions",
        "group": "Captions",
        "title": "Animated captions: word pop and karaoke for Shorts and TikTok",
        "desc": "Make animated word-by-word captions (pop or karaoke) for YouTube Shorts, TikTok and Reels "
        "from an SRT, and check they stay in the safe zone. Free agent skill.",
        "card": "Word pop or karaoke captions for vertical video, burned in or as a see-through clip, kept in "
        "the safe zone.",
        "intro": "Captions that pop word by word hold the eye. The tool draws them into the video, or renders "
        "a see-through clip to lay over it in an editor, then checks what is on screen.",
        "checks": [
            ("visible", "something is drawn during every cue"),
            ("safe", "the text stays out from under the app buttons and the description"),
            ("lingers", "nothing is left on screen between cues"),
            ("overlap", "each cue ends before the next one starts"),
        ],
        "commands": [
            (
                "creator-skills captions-animate captions.srt --target youtube-shorts --video short.mp4 "
                "--out out.mp4 --style karaoke"
            ),
            "creator-skills captions-animate-qa out.mp4 captions.srt --base short.mp4",
        ],
        "limits": "Spelling, colour contrast on busy footage. The safe zone uses third-party figures.",
        "related": ["subtitle-cutting", "shorts-vertical", "lower-third-pack"],
    },
    {
        "slug": "loudness-qa",
        "group": "Audio",
        "title": "LUFS loudness checker and normalizer for YouTube and TikTok",
        "desc": "Check a video's loudness before upload: integrated LUFS, true peak and loudness range, and "
        "make a normalized copy at about -14 LUFS. Free agent skill.",
        "card": "Too quiet, too loud or clipping? Checks LUFS, true peak and loudness range, and makes a "
        "normalized copy.",
        "intro": "Platforms turn loud videos down and leave quiet ones quiet. A mix that peaks over 0 dBTP "
        "distorts after the platform re-encodes it. The tool measures the file, not the meters in the editor, "
        "and can write a normalized copy with the video untouched.",
        "checks": [
            ("loudness", "integrated loudness between -16 and -12 LUFS"),
            ("true_peak", "true peak at most -1 dBTP"),
            ("lra", "loudness range at most 12 LU"),
        ],
        "commands": [
            "creator-skills loudness-qa video.mp4 --target youtube-1080p",
            "creator-skills loudness-qa video.mp4 --target youtube-1080p --fix fixed.mp4",
        ],
        "limits": "Whether the voice is clear over the music, and clipping already baked into the "
        "recording. The window is common practice, not a published platform rule.",
        "related": ["music-ducking-qa", "audio-cleanup-qa", "export-qa"],
    },
    {
        "slug": "music-ducking-qa",
        "group": "Audio",
        "title": "Music ducking checker: keep background music under the voice",
        "desc": "Check that background music drops under the voice while someone talks and comes back up "
        "in the pauses, and fix it with a ducked music stem. Free agent skill.",
        "card": "Music sits under the voice while someone talks and comes back up in the pauses.",
        "intro": "A good mix keeps the voice clear and lets the music breathe in the pauses. The tool "
        "measures the voice stem and the music stem, and can write a ducked music stem.",
        "checks": [
            ("duck-depth", "under speech, the music is at least 10 dB below the voice"),
            ("duck-recover", "in pauses of 1 s or more, the music comes back up by at least 6 dB"),
        ],
        "commands": [
            "creator-skills ducking-qa voice.wav music.wav",
            "creator-skills duck voice.wav music.wav --out music-ducked.wav",
        ],
        "limits": "It needs two separate stems: it does not split a mixed file. How it sounds.",
        "related": ["loudness-qa", "audio-cleanup-qa", "silence-cut"],
    },
    {
        "slug": "audio-cleanup-qa",
        "group": "Audio",
        "title": "Audio cleanup: find and fix noise, hum, clipping and DC offset",
        "desc": "Check a voice recording for background noise, 50/60 Hz mains hum, clipping and DC offset, "
        "fix it, and prove the fix did not hurt the voice. Free agent skill.",
        "card": "Finds noise, mains hum, clipping and DC offset, fixes them, and proves the fix did not hurt "
        "the voice.",
        "intro": "Bad audio loses viewers faster than bad picture. The tool measures four problems, fixes "
        "three of them, then measures again to prove the repair worked.",
        "checks": [
            ("noise_floor", "the quietest parts are below -50 dB (hiss, fan, room)"),
            ("hum", "no 50 or 60 Hz mains tone stands out"),
            ("dc_offset", "the wave sits on centre"),
            ("clipping", "no flattened peaks (not fixable: re-record lower)"),
            ("after a fix", "the noise floor fell 6 dB or more and the voice lost 3 dB or less"),
        ],
        "commands": [
            "creator-skills cleanup-qa voice.wav",
            "creator-skills cleanup-qa voice.wav --fix clean.wav",
        ],
        "limits": "Artefacts like an underwater voice, room echo and sibilance. Listen to the result.",
        "related": ["loudness-qa", "music-ducking-qa", "silence-cut"],
    },
    {
        "slug": "thumbnail-pack",
        "group": "Graphics",
        "title": "YouTube thumbnail size checker and maker",
        "desc": "Make and check YouTube thumbnails for videos (16:9), Shorts (9:16) and podcasts (1:1): "
        "format, ratio, minimum size and 50 MB limit, with A/B variants. Free agent skill.",
        "card": 'Make and check YouTube thumbnails, with variants for A/B "Test and compare".',
        "intro": "The tool crops and scales a picture into a file YouTube accepts, and checks the numbers. "
        "For YouTube's A/B test, the agent makes 2 or 3 variants that differ in one clear thing.",
        "checks": [
            ("format", "JPG or PNG"),
            ("ratio", "16:9 for video, 9:16 for Shorts, 1:1 for podcasts"),
            ("min_size", "at least 640 px on the short side"),
            ("file_size", "50 MB at most"),
        ],
        "commands": [
            "creator-skills thumbnail source.png --out thumb.jpg --kind video --focus 0.4",
            "creator-skills thumbnail-qa thumb.jpg",
        ],
        "limits": "Legibility, contrast, face position and the timestamp corner. Look at it at phone size.",
        "related": ["channel-art", "emote-pack", "end-screen-and-outro-kit"],
    },
    {
        "slug": "channel-art",
        "group": "Graphics",
        "title": "YouTube banner and Twitch banner, offline screen and panel sizes",
        "desc": "Make and check channel art: YouTube banner (2560x1440, safe area), Twitch profile banner, "
        "Twitch offline screen and Twitch panels. Free agent skill.",
        "card": "YouTube banner, Twitch profile banner, offline screen and panels at the right size and safe "
        "area.",
        "intro": "The tool crops and scales a picture to the right size for each kind of channel art, "
        "checks the numbers, and prints the safe box where the name and face must sit.",
        "checks": [
            ("youtube-banner", "2560x1440, 6 MB, safe box 1546x423 in the middle"),
            ("twitch-banner", "1200x480, 10 MB"),
            ("twitch-offline", "1920x1080, 10 MB"),
            ("twitch-panel", "320 px wide, any height"),
        ],
        "commands": [
            "creator-skills channel-art art.png --kind youtube-banner --out banner.jpg",
            "creator-skills channel-art-qa banner.jpg --kind youtube-banner",
        ],
        "limits": "What sits inside the safe box, legibility and contrast. Only the YouTube banner "
        "minimum is official; the rest are third-party figures.",
        "related": ["thumbnail-pack", "emote-pack", "stream-scenes-kit"],
    },
    {
        "slug": "emote-pack",
        "group": "Graphics",
        "title": "Twitch emote and sub badge maker: 112, 56 and 28 px",
        "desc": "Turn one square image into a Twitch emote set (112/56/28 px) or sub badge set (72/36/18 px) "
        "and check size, PNG transparency and file size. Free agent skill.",
        "card": "One square image to a spec-correct Twitch emote set (112/56/28 px) or sub-badge set.",
        "intro": "The tool checks the source art, writes every size, and checks the set. The agent then "
        "looks at the smallest file to see if the art still reads when tiny.",
        "checks": [
            ("source", "square, at least 112 px, transparent background"),
            ("sizes", "exactly 112, 56 and 28 px for emotes; 72, 36 and 18 px for badges"),
            ("alpha", "a real RGBA PNG"),
            ("bytes", "under 1 MB per emote, 25 KB per badge (third-party figures)"),
        ],
        "commands": [
            "creator-skills emote-pack art.png --kind twitch-emote --out emotes/",
            "creator-skills emote-qa emotes/ --kind twitch-emote",
        ],
        "limits": "Animated emotes, YouTube and Discord emoji, and whether the art reads at 28 px.",
        "related": ["channel-art", "stream-scenes-kit", "thumbnail-pack"],
    },
    {
        "slug": "lower-third-pack",
        "group": "Graphics",
        "title": "Lower third maker: name and title overlays with alpha",
        "desc": "Make name-and-title lower thirds as transparent ProRes or WebM clips, one or a whole guest "
        "list from a CSV, and check them. Free agent skill.",
        "card": "Name-and-title lower thirds as transparent clips, one or a whole guest list from a CSV.",
        "intro": "A lower third is the name and title bar at the bottom of the picture. The tool renders it "
        "as a clip with a see-through background to lay over the video, then checks it.",
        "checks": [
            ("alpha", "a real see-through background"),
            ("duration", "on screen 4 to 8 s"),
            ("safe", "inside the centre 90% of the frame"),
            ("fit", "the name and title stay inside the plate"),
        ],
        "commands": [
            'creator-skills lower-third --name "Ada Lovelace" --title "Analyst" --out ada.mov',
            "creator-skills lower-thirds guests.csv --out clips/ --format webm",
        ],
        "limits": "Whether it looks good, covers a face, or your editor reads the alpha.",
        "related": ["animated-captions", "stream-scenes-kit", "end-screen-and-outro-kit"],
    },
    {
        "slug": "stream-scenes-kit",
        "group": "Live streaming",
        "title": "OBS stinger transitions, starting soon screens and stream alerts",
        "desc": "Make and check OBS stream graphics: stinger transitions with the transition point, looping "
        "starting soon / BRB / ending screens, and follow alerts. Free agent skill.",
        "card": "OBS stinger transitions, looping starting soon / BRB / ending screens, and follow or sub "
        "alerts.",
        "intro": "Three clips for OBS. The tool builds them and checks the measurable part, including the "
        "exact transition point to type into OBS.",
        "checks": [
            ("stinger", "real alpha, 0.5 to 2 s, under 50 MB, a fully covered frame at the transition point"),
            ("scene", "matches the stream canvas, 10 to 60 s, no jump at the loop seam"),
            ("alert", "real alpha, 3 to 8 s, a 25-character username still fits the plate"),
        ],
        "commands": [
            "creator-skills stinger wipeInFromLeft --out stinger.webm",
            'creator-skills scene starting --text "STARTING SOON" --out starting.mp4',
            'creator-skills alert "Ada_Lovelace" --out alert.webm',
        ],
        "limits": "How it looks, sound, and whether OBS reads the alpha on your machine. Test a switch.",
        "related": ["emote-pack", "channel-art", "lower-third-pack"],
    },
    {
        "slug": "transcribe-moments",
        "group": "Video",
        "title": "Find the best moments of a long video and cut them on clean sentences",
        "desc": "Transcribe a video with local whisper in FilmCraft, rank its best moments by loudness, "
        "keywords and speech rate, and cut each one on sentence edges for a Short or highlight reel. "
        "Free agent skill.",
        "card": "Find the best moments of a long video and cut them on clean sentence edges: no mid-word "
        "cuts, setup and payoff kept.",
        "intro": "Clip tools often cut a moment too tight: it starts mid-sentence or stops before the "
        "payoff. This skill transcribes the video, scores windows by loud peaks, your keywords and speech "
        "rate, then grows each pick to whole sentences with a beat of room, and checks the edges.",
        "checks": [
            ("no_setup", "each range starts at the start of a sentence"),
            ("no_aftermath", "each range ends on a sentence end with a beat after it"),
            ("mid_word", "no cut lands inside a spoken word"),
        ],
        "commands": [
            "creator-skills transcribe talk.mp4 --out transcript.json",
            "creator-skills moments talk.mp4 --transcript transcript.json --keywords wow --out moments.json",
            "creator-skills shape talk.mp4 --transcript transcript.json --moments moments.json --out cuts.txt",
        ],
        "limits": "Whether a moment is funny. Laughter is not scored. Transcribing needs FilmCraft with "
        "speech-to-text and a model, so it runs on your machine, not in CI.",
        "related": ["highlight-reel", "shorts-vertical", "silence-cut"],
    },
    {
        "slug": "artcraft",
        "group": "Tools",
        "title": "Drive the ArtCraft apps from an AI agent with MCP",
        "desc": "How an AI agent drives the free ArtCraft apps (FilmCraft, EffectCraft, PhotoCraft, "
        "VectorCraft) through MCP or their CLI: setup, live vs headless, troubleshooting.",
        "card": "How the agent drives the ArtCraft apps: MCP setup, live vs headless, troubleshooting.",
        "intro": "The other skills say what good work is. This one says how to drive the apps: find what is "
        "installed, pick MCP or the CLI, choose live or headless mode, and follow safe ground rules like "
        "working on a copy.",
        "checks": [
            ("doctor", "lists every ArtCraft app CLI and FFmpeg it can find"),
        ],
        "commands": ["creator-skills doctor"],
        "limits": "The apps are alpha: when the docs and the app disagree, trust the app's --help.",
        "related": ["export-qa", "thumbnail-pack", "stream-scenes-kit"],
    },
]
BY_SLUG = {s["slug"]: s for s in SKILLS}

FAQ = [
    (
        "What is just-another-creator-skill?",
        (
            "A set of free, open-source skills for AI agents such as Claude Code. Each skill teaches the agent a "
            "creator job, like cutting a Short or making Twitch emotes, and ships with a command that checks the "
            "real output file."
        ),
    ),
    (
        "Does the check use AI?",
        (
            "No. Every check measures the file with plain code (FFmpeg and the ArtCraft apps): sizes, frame "
            "rates, LUFS, timings, transparency. The same file always gets the same answer."
        ),
    ),
    (
        "What do I need to install?",
        (
            "uv, plus either the free ArtCraft apps or FFmpeg. Install the checker with uv, then copy the skill "
            "folders into your agent's skills folder."
        ),
    ),
    (
        "Which platforms does it cover?",
        (
            "YouTube (videos, Shorts, chapters, end screens, thumbnails, banners), TikTok, Instagram Reels, "
            "Twitch (emotes, badges, banners, panels) and OBS (stingers, scenes, alerts)."
        ),
    ),
    ("Is it free?", "Yes. It is MIT licensed, and ArtCraft and FFmpeg are free and open source."),
]


def page(*, path, title, desc, body, ld):
    """path is the page's folder relative to the site root: '' for home, 'skills/x/' for a skill."""
    up = "../" * path.count("/")
    url = BASE + path
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#f7f8fa" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1115" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{up}style.css">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{NAME}: {TAGLINE}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(title)}">
<meta name="twitter:description" content="{escape(desc)}">
<meta name="twitter:image" content="{BASE}og.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="top"><nav><a class="brand" href="{up or "./"}">{NAME}</a>
<a href="{up}#skills">Skills</a><a href="{up}#install">Install</a><a href="{up}#roadmap">Roadmap</a><a href="{up}#faq">FAQ</a>
<a href="{REPO}">GitHub</a></nav></header>
<main>
{body}
</main>
<footer><p>{NAME} is MIT licensed. Built on <a href="https://github.com/storytold">ArtCraft</a> and
<a href="https://ffmpeg.org/">FFmpeg</a>. Source on <a href="{REPO}">GitHub</a>.</p></footer>
</body>
</html>
"""


def card(s, up):
    return (
        f'<a class="card" href="{up}skills/{s["slug"]}/"><h3>{s["slug"]}</h3><p>{escape(s["card"])}</p></a>'
    )


def install_block(skill=None):
    copy = f"the <code>{skill}</code> folder" if skill else "the skill folders you want"
    return f"""<ol class="steps">
<li>Install <a href="https://docs.astral.sh/uv/">uv</a>, and the free <a href="https://github.com/storytold">ArtCraft</a> apps or FFmpeg.</li>
<li>Install the checker: <pre><code>{INSTALL}</code></pre></li>
<li>Copy {copy} from <a href="{REPO}/tree/master/skills"><code>skills/</code></a> into <code>~/.claude/skills/</code>, plus <code>artcraft</code>.</li>
<li>Run <code>creator-skills doctor</code> to see what it found.</li>
</ol>"""


def home():
    grid = "\n".join(
        f'<h3 class="group">{g}</h3>\n<div class="grid">'
        + "".join(card(s, "") for s in SKILLS if s["group"] == g)
        + "</div>"
        for g in GROUPS
    )
    faq = "\n".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in FAQ)
    body = f"""<section class="hero">
<h1>AI agent skills that prove their own output</h1>
<p class="lead">Free, open-source skills for YouTubers, TikTokers and Twitch streamers. Every skill ships with a
check that measures the real file, with no AI. A job is done when the file passes, not when the model says so.</p>
<p class="btns"><a class="btn primary" href="#install">Get started</a><a class="btn" href="{REPO}">View on GitHub</a></p>
</section>
<section>
<h2>How it works</h2>
<div class="grid">
<div class="card"><h3>1. The agent does the work</h3><p>It drives the free ArtCraft apps (FilmCraft, EffectCraft, PhotoCraft, VectorCraft), or FFmpeg when they are not installed.</p></div>
<div class="card"><h3>2. A real check runs</h3><p>A <code>creator-skills</code> command measures the file: size, fps, LUFS, safe zones, reading speed, file limits.</p></div>
<div class="card"><h3>3. Pass, or fix and check again</h3><p>One JSON line out. Exit 0 pass, 1 fail, 2 missing tool or bad input. Many checks write a fixed copy.</p></div>
</div>
</section>
<section id="skills">
<h2>{len(SKILLS)} skills</h2>
{grid}
</section>
<section id="install">
<h2>Install</h2>
{install_block()}
<p>Then ask your agent in plain words: "make this a vertical Short", "is my audio too quiet for YouTube?",
"turn this art into Twitch emotes".</p>
</section>
<section>
<h2>Use the checker directly</h2>
<pre><code>creator-skills export-qa video.mp4 --target youtube-shorts
creator-skills loudness-qa video.mp4 --target youtube-1080p --fix fixed.mp4
creator-skills targets</code></pre>
</section>
<section id="roadmap">
<h2>Roadmap</h2>
<ol class="steps">
<li><strong>Checks and exact builds</strong> (done): {len(SKILLS)} skills that measure and make files to platform rules.</li>
<li><strong>Understand the footage</strong> (done): <code>transcribe</code>, <code>moments</code>, <code>shape</code>, <code>track</code>, <code>scenes</code>.</li>
<li><strong>The pipeline</strong> (next): <code>make shorts</code> and <code>make reel</code> with a <code>plan.json</code>, checkpoints, <code>--auto</code>, a style file and <code>revise</code>.</li>
<li><strong>Creative picture and sound</strong>: layout, zoom, transitions, beats, look, sound effects, music, overlays, B-roll, hooks.</li>
<li><strong>Package and learn</strong>: best-frame thumbnails, all-platform export, metadata checks, learn a style from a reference video.</li>
</ol>
<p>Details: <a href="{REPO}/blob/master/docs/roadmap.md">docs/roadmap.md</a>.</p>
</section>
<section id="faq">
<h2>FAQ</h2>
{faq}
</section>"""
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": NAME,
            "url": BASE,
            "description": HOME_DESC,
        },
        {
            "@context": "https://schema.org",
            "@type": "SoftwareSourceCode",
            "name": NAME,
            "description": HOME_DESC,
            "url": BASE,
            "codeRepository": REPO,
            "programmingLanguage": "Python",
            "license": "https://opensource.org/licenses/MIT",
            "author": {
                "@type": "Person",
                "name": "SendhyKurniawan",
                "url": "https://github.com/SendhyKurniawan",
            },
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in FAQ
            ],
        },
    ]
    return page(path="", title=f"{NAME}: {TAGLINE}", desc=HOME_DESC, body=body, ld=ld)


def skill_page(s):
    path = f"skills/{s['slug']}/"
    checks = "\n".join(f"<li><code>{escape(n)}</code>: {escape(m)}</li>" for n, m in s["checks"])
    cmds = escape("\n".join(s["commands"]))
    related = "".join(card(BY_SLUG[r], "../../") for r in s["related"])
    body = f"""<nav class="crumbs"><a href="../../">Home</a> / <a href="../../#skills">Skills</a> / {s["slug"]}</nav>
<article>
<p class="group">{s["group"]}</p>
<h1>{escape(s["title"])}</h1>
<p class="lead">{escape(s["intro"])}</p>
<h2>What it checks</h2>
<ul class="checks">
{checks}
</ul>
<h2>Commands</h2>
<pre><code>{cmds}</code></pre>
<p>Each command prints one JSON line with <code>passed</code> and <code>findings</code>. Exit 0 pass, 1 fail, 2 missing tool or bad input.</p>
<h2>Not checked</h2>
<p>{escape(s["limits"])}</p>
<h2>Install</h2>
{install_block(s["slug"])}
<p>Full agent instructions: <a href="{REPO}/blob/master/skills/{s["slug"]}/SKILL.md">skills/{s["slug"]}/SKILL.md</a>.</p>
</article>
<section>
<h2>Related skills</h2>
<div class="grid">{related}</div>
</section>"""
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "TechArticle",
            "headline": s["title"],
            "description": s["desc"],
            "url": BASE + path,
            "image": BASE + "og.png",
            "isPartOf": {"@type": "WebSite", "name": NAME, "url": BASE},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE},
                {"@type": "ListItem", "position": 2, "name": s["slug"], "item": BASE + path},
            ],
        },
    ]
    return page(path=path, title=f"{s['title']} | {NAME}", desc=s["desc"], body=body, ld=ld)


def not_found():
    body = f"""<section class="hero"><h1>Page not found</h1>
<p class="lead">That page does not exist. Try the <a href="{BASE}">home page</a> or the
<a href="{BASE}#skills">list of skills</a>.</p></section>"""
    html = page(path="", title=f"Page not found | {NAME}", desc=HOME_DESC, body=body, ld={})
    # why: 404.html is served at any depth, so relative asset links would break; it must not be indexed
    html = html.replace('href="favicon.svg"', f'href="{BASE}favicon.svg"').replace(
        'href="style.css"', f'href="{BASE}style.css"'
    )
    return html.replace('content="index, follow"', 'content="noindex"').replace('href="#', f'href="{BASE}#')


def build():
    folders = {p.name for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").exists()}
    if folders != set(BY_SLUG):
        sys.exit(f"skills/ and SKILLS differ: {sorted(folders ^ set(BY_SLUG))}")
    files = {"index.html": home(), "404.html": not_found()}
    files |= {f"skills/{s['slug']}/index.html": skill_page(s) for s in SKILLS}
    urls = [BASE] + [f"{BASE}skills/{s['slug']}/" for s in SKILLS]
    files["sitemap.xml"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls)
        + "</urlset>\n"
    )
    files["robots.txt"] = f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n"
    return files


def main():
    files = build()
    if "--check" in sys.argv:
        stale = [
            p for p, text in files.items() if not (OUT / p).exists() or (OUT / p).read_text("utf-8") != text
        ]
        if stale:
            sys.exit(f"site/ is out of date, run: uv run python tools/build_site.py\n{stale}")
        return
    for p, text in files.items():
        (OUT / p).parent.mkdir(parents=True, exist_ok=True)
        (OUT / p).write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {len(files)} files to {OUT}")


if __name__ == "__main__":
    main()
