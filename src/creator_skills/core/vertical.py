from creator_skills.domain import CropPlan, MediaInfo, Target


def _even(v: float, limit: int) -> int:
    return min(round(v / 2) * 2, limit - limit % 2)


def crop_plan(info: MediaInfo, target: Target, focus_x: float = 0.5) -> CropPlan:
    """Largest box with the target's aspect, centred on focus_x (0 left, 1 right), inside the frame."""
    if not info.width or not info.height:
        raise ValueError(f"{info.path} has no video frame size")
    sw, sh = info.width, info.height
    if sw * target.height > sh * target.width:
        h = _even(sh, sh)
        w = _even(h * target.width / target.height, sw)
    else:
        w = _even(sw, sw)
        h = _even(w * target.height / target.width, sh)
    focus = min(max(focus_x, 0.0), 1.0)
    x = round(min(max(focus * sw - w / 2, 0), sw - w))
    return CropPlan(info.path, x=x, y=(sh - h) // 2, w=w, h=h, out_w=target.width, out_h=target.height)
