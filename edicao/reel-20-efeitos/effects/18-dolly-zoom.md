# 18 - Dolly zoom

## Original timing
Frames 600-647 at 30 fps = 20.000-21.600 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 20.20 s in the transcript, so the effect lands -0.20 s after it. Detail: live again f600 with pill still on 17; pill 18 at f613.

## One-liner
"Dolly zoom. The wall rushes forward, the man holds his size."

## Look
The "Vertigo" / contra-zoom: the background (wall, framed print, ceiling corner, plant)
grows and rushes toward the camera, the perspective of the room appears to compress,
while the man stays exactly the same size and position. The framed print goes from
about 280 px wide to about 560 px, sliding outward to the right; the ceiling corner
moves up and out. Room slightly darker as it grows (vignette). Running list unchanged.

## Motion timeline (30 fps, t0 = 20.00 s)
- f0-f9: normal live shot (Impact frame just cut out).
- f9-f40: background scale 1.0 -> about 1.9 about a vanishing point slightly above-left
  of his head (x about 520, y about 420), with an ease-in-out (slow start, fast middle,
  soft end). Optional subtle perspective shear (top grows faster than bottom) to sell
  a real dolly.
- f40-f45: hold at max, then hard cut back to normal framing (the next effect starts
  on a normal shot - the original snaps back at about 21.40).

## Build recipe
1. Needs `plate.png` (clean plate - essential, because scaling the live frame would
   also scale the man) and `matte/`.
2. Per frame: `room = warpAffine(plate, scale s(t) about the vanishing point)` (or use a
   depth map from Depth-Anything to scale near/far planes differently for real
   parallax: far wall s(t), mid objects s(t)^0.7).
3. Optional: where the live frame shows the room *not* covered by the plate's inpainted
   zone, you can scale the live room too (`live*(1-matte)` with the matte hole filled by
   the plate) - keeps real light flicker.
4. Composite `me = live*matte` unscaled on top.
5. Vignette increase with s: multiply by a radial gradient (edges -15 %).

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 20.39, 20.47 s - heavy low hit at the start of the move.
A heavy low hit at the start of the move (`sharp-bass-riser` ending / sub drop).
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

## Gotchas
- Plate quality decides everything: any ghost of the man in the plate grows to 2x and
  becomes obvious. Re-check the plate behind his shoulders.
- The plate's inpainted hole (where he never moved) **grows with the scale** and can
  peek out past his silhouette. Put the vanishing point inside the head (as above) so
  the hole expands mostly behind him, cap s at about 1.9, and fill the hole with a
  generative fill rather than Telea inpaint if it shows (tested: Telea leaves smears).
- Build the plate from the raw A-roll, before any overlay is burned in. If the plate
  contains the Running list or captions, they scale with the room (seen in testing).

