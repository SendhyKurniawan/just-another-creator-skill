from creator_skills.domain import Finding, LoudnessInfo, Report, Target


def check_loudness(info: LoudnessInfo, target: Target) -> Report:
    low, high = target.loudness_lufs
    i, tp, lra = info.integrated_lufs, info.true_peak_db, info.lra
    findings = [
        Finding(
            "loudness",
            low <= i <= high,
            f"{low:.1f} to {high:.1f} LUFS",
            f"{i:.1f} LUFS",
            f"{'raise' if i < low else 'lower'} the mix by about {abs((low + high) / 2 - i):.1f} dB",
        ),
        Finding(
            "true_peak",
            tp <= target.true_peak_max_db,
            f"<= {target.true_peak_max_db:.1f} dBTP",
            f"{tp:.1f} dBTP",
            f"put a true-peak limiter at {target.true_peak_max_db - 0.5:.1f} dBTP on the master",
        ),
        Finding(
            "lra",
            lra <= target.lra_max,
            f"<= {target.lra_max:.1f} LU",
            f"{lra:.1f} LU",
            "compress the dialogue or ride quiet and loud parts closer together",
        ),
    ]
    return Report(
        info.path,
        target.name,
        tuple(f if not f.ok else Finding(f.check, True, f.expected, f.actual) for f in findings),
    )
