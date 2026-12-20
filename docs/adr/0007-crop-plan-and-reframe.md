# One fixed crop per clip: CropPlan, core.vertical, render.reframe

Status: accepted (2026-12-21)

## Decision
- Domain adds `CropPlan(source, x, y, w, h, out_w, out_h)`: a crop box in source pixels and the output size. One crop for the whole clip.
- `core.vertical.crop_plan(info, target, focus_x=0.5) -> CropPlan`: the largest box with the target's aspect, centred on `focus_x` (0 left, 1 right; for a portrait-to-landscape crop it is the vertical centre), kept inside the frame, even sizes.
- `adapters.render.reframe(plan, out) -> Path`: FilmCraft first, ffmpeg `crop,scale` fallback; shares the private first-backend-wins loop with `burn_in`.
- CLI `vertical VIDEO --target T --out OUT [--focus F]`: plan, reframe, probe, `check_export`.

## Rejected
- A general `render(plan, out)`: still only one plan type.
- Subject or face tracking: needs vision, which CI cannot check without AI (ADR 0003).
- Keyframed (moving) crops: not asked for yet.

## Consequences
All additive; `crop_plan` gains `focus_x` over the earlier sketch. No existing caller changes.
