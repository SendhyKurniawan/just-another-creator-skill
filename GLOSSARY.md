# Glossary
- **Skill**: one folder `skills/<name>/` with SKILL.md that tells an agent how to do one creator job well.
- **Check**: an automatic pass/fail test of an output file (no AI). Every skill has at least one.
- **Target**: a platform's requirements (size, fps, length, codec, loudness). Also called: preset, spec.
- **MediaInfo**: facts read from a media file.
- **LoudnessInfo**: loudness facts read from a file: integrated LUFS, true peak (dBTP), loudness range (LRA, LU).
- **Finding**: one check result. **Report**: all findings for one file; passes only if all pass.
- **Fixture**: a tiny media file the tests generate with FFmpeg (testsrc, sine). Never real footage.
- **Backend**: what does the work: ArtCraft (first) or FFmpeg (fallback).
