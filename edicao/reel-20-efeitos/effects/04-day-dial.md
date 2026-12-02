# 04 - Day dial

## Original timing
Frames 73-102 at 30 fps = 2.433-3.433 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 2.14 s in the transcript, so the effect lands +0.29 s after it. Detail: pill f73; conic wipe f73-f81.

## One-liner
"Day dial. The head is the hub, the room a printed clock face."

## Look
The room is replaced by cream paper (`#F0EADE`, faint paper grain), and a printed clock
face is centred on the man's head (hub = between the eyes / forehead):

- Dial centred at about (610, 900) for a face whose forehead is at about (590, 860) -
  i.e. hub = forehead. Radius about 300 px (dial spans about x 310-910). Thin black
  outer ring (2 px) plus an inner tick ring: 60 minute ticks (short, 1.5 px) and 12 hour
  ticks (longer, 3 px).
- Hour numerals 1-12 in a condensed editorial serif, about 48 px, upright (not
  rotated), black, on the radius about 265 px.
- Between numerals the word "day" in small italic serif (about 26 px), set along the
  circle (rotated tangent to it).
- A big **hand**: a soft black wedge/shadow (a thin triangle with a long blurred
  falloff, like a sundial shadow) from the hub to beyond the frame edge, with the word
  "dial" in italic serif, white/cream, running along it near the hub. At its "rest"
  position it becomes a thin gold hairline (`#C4A45A`) pointing to 12.
- The man (matte) sits in front of the dial; his head covers the centre - "the head is
  the hub".
- A soft drop shadow of the man falls on the paper (offset 0, 12 px, blur 30, 35 %).

## Motion timeline (30 fps, t0 = 2.40 s)
- f0-f8 **conic wipe in**: the cream/dial world is revealed by a clock-hand sweep -
  a conic (angular) mask centred on the hub rotating clockwise from 12 o'clock through
  360 degrees in about 8 frames; the leading edge is the black wedge/hand (with a
  motion-blur smear). Everything already swept is cream + dial; the rest is still the
  room.
- f8-f22: the hand keeps sweeping slowly (about 1 revolution), the "dial" label riding
  on it; it slows to rest on 12 as a thin gold line around f14-f18.
- f22-f30 **conic wipe out**: the hand sweeps again and wipes the room back in
  (reverse mask), ending exactly on the cut to Predict keys.

## Build recipe
1. Needs `matte/`, `track.json` (hub = cx, cy - 40 px).
2. Pre-draw the dial as a vector (SVG/canvas) once; translate it to the hub every frame
   (it follows small head moves, which sells "the head is the hub").
3. Mask: `theta(x,y) = atan2(x-cx, cy-y)` normalised to [0,1); `reveal = theta <
   progress(t)`; feather the edge 6-10 px. Paper+dial where revealed, live frame
   elsewhere; then composite `me` on top everywhere the paper shows.
4. Hand: draw a long thin triangle at angle `progress*360`, black at 85 %, with a
   gaussian blur that grows with distance from the hub (render 2-3 blurred copies at
   increasing blur and mix).

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 2.43, 2.56, 2.71, 2.85, 3.10 s - periodic transients every ~0.14 s, bright (3-4.6 kHz) -> clock ticks; bed enters 2.29.
A clock tick every ~4 frames (0.14 s) for the whole sweep (`light-clock-tick` / `tick`). The music bed comes in here (2.3 s).
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

## Gotchas
- The hand passes behind the man, not over his face: draw it in the BEHIND layer.
- The Running-list card stays on top of the paper.

