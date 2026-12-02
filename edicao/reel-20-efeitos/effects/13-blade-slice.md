# 13 - Blade slice

## Original timing
Frames 446-475 at 30 fps = 14.867-15.867 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 14.68 s in the transcript, so the effect lands +0.19 s after it. Detail: hard cut f446; pill f447; hairline f459; halves rejoin f470.

## One-liner
"Blade slice. One white hairline, two halves slide apart, still talking."

## Look
A single **white hairline** (1.5-2 px, pure white, slight glow) cuts the whole frame on
a diagonal - from lower-left (x 0, y about 1150) to upper-right (x 1080, y about 880),
about 14 degrees, passing through his mouth/beard line. Then the frame is two pieces:
the upper half and the lower half **slide apart along the cut line** (in opposite
directions, parallel to the line), opening a black gap and exposing black at the outer
edges where each piece no longer covers. He keeps talking across the split.

- Slide distance: about 60-80 px each piece (upper piece moves up-left along the line,
  lower piece moves down-right); a perpendicular separation of about 10-14 px gives a
  visible black seam.
- The Running-list card is *not* sliced (it stays on top, intact).

## Motion timeline (measured frame by frame on the original, 30 fps)
Measured with the white-pixel and black-pixel share along the cut line and the black
share at the right frame edge:
- f458 (15.267 s): the white hairline, **one frame only**, across the full frame.
- f459: the halves **jump** apart instantly (no ease-in) - the right frame edge is
  already 52 % black, seam open.
- f459-f469: the seam keeps **widening linearly** (black along the line 13.5 % ->
  21.4 %), i.e. the halves keep drifting apart at a constant slow speed while he talks.
  Use an initial jump of about 55 px along the line + 6 px apart, then +3 px along /
  +0.6 px apart per frame.
- f470: snaps almost shut (seam 5 %); f471: clean live frame.

## Build recipe
1. No matte needed. Line through points P0, P1; unit direction d, normal n.
2. Mask `upper = dot((x,y)-P0, n) < 0`.
3. `out = black; out[upper] = shift(frame, -s*d - g*n)[upper']; out[lower] =
   shift(frame, +s*d + g*n)[lower']` - shift each half as a whole, then mask by the
   shifted line so the seam is clean.
4. Draw the hairline on top (anti-aliased, white, add a 4 px blur copy at 40 % for glow)
   only during f0-f3, then let the seam itself read as the cut.
5. Optional: pick the line so it passes through the mouth (from `track.json`) - this is
   what makes "still talking" land.

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 15.35 s - 70 ms bright transient (3.9 kHz) on the hairline -> blade 'shing'.
A 70 ms bright 'shing' exactly on the hairline frame (f459). The bed dips at 15.0 s to make room.
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

