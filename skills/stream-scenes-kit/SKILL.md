---
name: stream-scenes-kit
description: Make and check live-stream graphics for OBS: a stinger transition (alpha clip with a transition point), looping starting soon / BRB / ending screens, and follow or sub alert clips with a username. Use when the user wants a "stinger", "OBS transition", "starting soon screen", "BRB", "ending screen", "stream alert", or "follow alert".
---

# Stream scenes kit

Three clips for OBS. The tool builds them and checks the measurable part. You make them look good.

## 1. Stinger (scene transition)

A stinger is a short clip with a see-through background. It covers the screen, then uncovers it. OBS switches scenes at the moment the screen is fully covered: the **Transition Point**.

```
uvx creator-skills stinger wipeInFromLeft --out stinger.webm [--color "#7a2cff" --seconds 1.5 --point S --format webm|prores]
uvx creator-skills stinger-qa stinger.webm [--point S]
```
Findings: `alpha` (real alpha, clear at frame 0), `duration` (0.5 to 2 s), `size` (under 50 MB), `cover` (a frame exists where the screen is covered), `point` (that frame is within 2 frames of the declared point). The `point` fix text prints the number to type into OBS in milliseconds.

- Without `--point`, the clip is checked against itself. Use `--point` when you declared the point on purpose, for example from your editor.
- In OBS: Scene Transitions, +, Stinger, pick the file, set Transition Point Type to Time, type the milliseconds. (OBS fields: Time or Frame. Official source: the OBS Studio locale file for the Stinger transition. OBS has no written guide for it.)
- Format: WebM with alpha is the usual choice for OBS and is small; ProRes 4444 also works but is large [third party advice]. All numbers (0.5 to 2 s, 2 frames, 50 MB) are this project's guesses, not OBS rules.
- The cover test uses the clip's own peak: 98% of it, and the peak must hide at least 90% of the screen. Built for wipes. For a dissolve, a flip or a pixel fade, the alpha can ease in slowly: look at the curve (`uvx creator-skills stinger-qa` prints the cover frame; sample more with ffmpeg `alphaextract,signalstats`) and decide the point by eye.
- Only the wipe presets are known to work with the FFmpeg fallback; the fallback always wipes left to right.

## 2. Looping scene (starting soon, BRB, ending)

```
uvx creator-skills scene starting --text "STARTING SOON" --out starting.mp4 [--seconds 12 --canvas 1920x1080]
uvx creator-skills scene-qa screen.mp4 [--canvas 1920x1080]
```
Kinds: `starting`, `brb`, `ending` (they differ in colour). Findings: `size` (equals your stream canvas), `duration` (10 to 60 s), `seam` (the step from the last frame back to the first is no bigger than twice a normal step).

- In OBS add it as a Media Source with Loop on.
- The built background is EffectCraft's `pulseRings`. It was measured to loop exactly at 7, 10 and 20 s. The other background presets (slowFog, auroraVeil, scrollingStripes, bokehDrift) jump at the seam; `scene-qa` will say so. checkerScroll loops only at some lengths.
- Make your own loop in another tool? Run `scene-qa` on it.
- A countdown is better made in OBS itself (a baked one cannot be live). Not built here.
- No sound is made or checked.

## 3. Alert with a username

```
uvx creator-skills alert "Ada_Lovelace" --out alert.webm [--format webm|prores]
uvx creator-skills alert-qa alert.webm --empty plate.webm
```
`alert` builds your clip, and checks a 25-character version of the name (Twitch names go up to 25, third party source) so a short name never hides an overflow. Findings: `alpha`, `duration` (3 to 8 s), `fit` (the name stays inside the plate). If `fit` fails the plate is too small for long names: shorten the text or change the template.

For `alert-qa` on your own clip, `plate.webm` is the same alert rendered with an empty name.

The alert is one plate with the name on it. Where it sits on screen (away from gameplay or the webcam) is yours to place in OBS.

## 4. Make it your own

The look is built from EffectCraft presets. To restyle, edit live with the `artcraft` skill. These commands do not change the look.

## 5. Report

Done when the command exits 0 (1 = a check failed, 2 = bad input or no tool). Report in 2-3 lines: what was built, format and length, PASS/FAIL per finding, the file path, and for a stinger the point in ms.

Not checked: how it looks, sound, whether OBS reads the alpha on your machine. Add it in OBS and test a switch.
