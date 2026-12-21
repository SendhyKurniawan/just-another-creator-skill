# Moving crop from focus keys: CropKey, crop_plan(focus=...), read_focus

Status: accepted (2026-12-21)

## Decision
- Domain adds `CropKey(t_s, x, y)`: where the crop box's top-left sits at time `t_s` (source pixels).
- `CropPlan` becomes `(source, w, h, out_w, out_h, keys: tuple[CropKey, ...])`, keys non-empty and in time order. A fixed crop is one key at 0. `x`/`y` leave CropPlan, so a crop is described one way only.
- `core.vertical.crop_plan(info, target, focus: Sequence[tuple[float, float]] = ((0.0, 0.5),)) -> CropPlan`: one CropKey per (time, focus). ValueError when times do not rise, a focus is outside 0-1, or a time is past the clip's end.
- The crop moves in a straight line between keys and holds before the first and after the last key. Both backends follow that rule.
- `adapters.cutlist.read_focus(path) -> list[tuple[float, float]]`: one `TIME FOCUS` a line, same time formats and `#` comments as cut lists.
- `adapters.render.reframe(plan, out)`: FilmCraft writes one Motion position keyframe per key (`effects.setParam` with `keyframe: true`, linear); ffmpeg uses a `crop` filter whose x/y are expressions of `t`.
- CLI `vertical VIDEO --target T --out OUT [--focus F | --track FILE]`; output `crop` becomes `{w, h, keys: [{t, x, y}]}`.

## Rejected
- Automatic subject or face tracking: needs vision, which CI cannot check without AI (ADR 0003). The agent picks the keys by looking at frames.
- A second `MovingCropPlan` type: two ways to render the same thing.
- Bezier or eased motion: linear first.

## Consequences
Interface change, owner OK 2026-12-21. Callers updated: `cli._vertical`, `render.reframe`, tests, `skills/shorts-vertical`. The `crop` field in `vertical` JSON output changes shape.
