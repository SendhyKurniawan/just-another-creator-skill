from dataclasses import dataclass


@dataclass(frozen=True)
class MediaInfo:
    path: str
    width: int | None
    height: int | None
    fps: float | None
    duration_s: float
    video_codec: str | None
    audio_codec: str | None
    size_bytes: int


@dataclass(frozen=True)
class LoudnessInfo:
    path: str
    integrated_lufs: float
    true_peak_db: float
    lra: float


@dataclass(frozen=True)
class Target:
    name: str
    width: int
    height: int
    fps: tuple[float, ...]
    max_duration_s: float | None
    video_codecs: tuple[str, ...]
    audio_codecs: tuple[str, ...]
    audio_required: bool
    loudness_lufs: tuple[float, float] = (-16.0, -12.0)
    true_peak_max_db: float = -1.0
    lra_max: float = 12.0


@dataclass(frozen=True)
class Finding:
    check: str
    ok: bool
    expected: str
    actual: str
    fix: str = ""


@dataclass(frozen=True)
class Report:
    file: str
    target: str
    findings: tuple[Finding, ...]

    @property
    def passed(self) -> bool:
        return all(f.ok for f in self.findings)
