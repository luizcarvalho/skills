# 15 - Rack focus

## Original timing
Frames 509-546 at 30 fps = 16.967-18.233 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 16.66 s in the transcript, so the effect lands +0.31 s after it. Detail: pill f509.

## One-liner
"Rack focus. The room goes soft, the man stays sharp."

## Look
A simulated lens focus pull: the room behind him progressively defocuses into big soft
bokeh (the framed print becomes a pale blurred rectangle, the lamp a glowing blob),
while the man stays tack-sharp. Highlights bloom slightly as they blur (like real
lens bokeh, not a flat gaussian). No zoom, no colour change. Running list stays sharp
on top.

## Motion timeline (30 fps, t0 = 16.90 s)
- f0-f4: still sharp (the rack starts on "focus").
- f4-f30: blur radius ramps 0 -> about 28 px (at 1080 wide) with an ease-in-out
  (smoothstep). Most of the change happens f8-f22.
- f30-f37: hold at max blur, then hard cut to Banknote.

## Build recipe
1. Needs `plate.png` and `matte/`.
2. Blur the **clean plate**, not the live frame - blurring the live frame drags the man's
   dark silhouette into the room (a halo). Use the plate under the man and the live
   frame elsewhere: `room_t = live_t*(1-dilate(matte)) + plate*dilate(matte)`, then
   blur `room_t`.
3. Lens-like blur: disc (bokeh) kernel instead of gaussian - `cv2.filter2D` with a
   normalised disc of radius r, applied in **linear light** (decode sRGB -> linear,
   blur, re-encode) so highlights bloom. Optionally weight by depth (Depth-Anything)
   so the far wall blurs more than the chair.
4. Composite `me = live*matte` on top of the blurred room; feather matte 1 px.

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 16.93 s - low swell.
Only a low swell; the bed is building.
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

## Gotchas
- Hair/cap-edge halos are the tell. Use the best matte you have here (RVM).

