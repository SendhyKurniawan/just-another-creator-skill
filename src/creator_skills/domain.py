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
class Cue:
    start_s: float
    end_s: float
    text: str


@dataclass(frozen=True)
class Captions:
    path: str
    cues: tuple[Cue, ...]


@dataclass(frozen=True)
class CropKey:
    t_s: float
    x: int
    y: int


@dataclass(frozen=True)
class CropPlan:
    source: str
    w: int
    h: int
    out_w: int
    out_h: int
    keys: tuple[CropKey, ...]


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
    caption_line_chars: int = 42
    caption_lines: int = 2
    caption_cps: float = 17.0
    caption_min_s: float = 0.8
    caption_max_s: float = 7.0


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


@dataclass(frozen=True)
class Segment:
    start_s: float
    end_s: float


@dataclass(frozen=True)
class CutList:
    source: str
    segments: tuple[Segment, ...]


@dataclass(frozen=True)
class Chapter:
    start_s: float
    title: str


@dataclass(frozen=True)
class ImageInfo:
    path: str
    width: int
    height: int
    format: str
    has_alpha: bool
    size_bytes: int


@dataclass(frozen=True)
class EmoteKind:
    name: str
    sizes: tuple[int, ...]
    max_bytes: int


@dataclass(frozen=True)
class Slot:
    x: float
    y: float
    w: float
    h: float


@dataclass(frozen=True)
class SlotStats:
    slot: Slot
    motion: float
    edge: float


@dataclass(frozen=True)
class AudioHealth:
    path: str
    noise_floor_db: float
    speech_db: float
    hum_hz: int | None
    hum_db: float
    clipped_samples: int
    dc_offset: float


@dataclass(frozen=True)
class FixPlan:
    denoise: bool
    noise_floor_db: float
    hum_hz: int | None
    remove_dc: bool
    dc_offset: float


@dataclass(frozen=True)
class Levels:
    path: str
    step_s: float
    rms_db: tuple[float, ...]


@dataclass(frozen=True)
class ArtKind:
    name: str
    width: int
    height: int | None
    min_width: int
    min_height: int
    max_bytes: int
    formats: tuple[str, ...]
    safe: tuple[float, float] | None
    exact_width: bool


@dataclass(frozen=True)
class AlphaInfo:
    path: str
    codec: str | None
    pix_fmt: str | None
    has_alpha: bool


@dataclass(frozen=True)
class Box:
    """Pixel rectangle, edges inclusive."""

    x0: int
    y0: int
    x1: int
    y1: int


@dataclass(frozen=True)
class Word:
    text: str
    start_s: float
    end_s: float


@dataclass(frozen=True)
class Moment:
    start_s: float
    end_s: float
    score: float
    reasons: tuple[str, ...]
