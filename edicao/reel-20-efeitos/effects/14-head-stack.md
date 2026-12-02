# 14 - Head stack

## Original timing
Frames 476-508 at 30 fps = 15.867-16.967 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 15.76 s in the transcript, so the effect lands +0.11 s after it. Detail: pill f476.

## One-liner
"Head stack. Tiles pile on a moving head, then topple."

## Look
Small rectangular **name tiles** (like keyboard keycaps / label-maker tags) stacked on top
of the man's cap, tracking his head as he moves. Each tile:
- White `#F7F5F0` rounded rect (radius 6), 1.5 px dark border `#1C1C1C`, small hard
  shadow (0 3 px 0 rgba(0,0,0,.35)) so they look like thick tiles.
- Text in mono: the **first word big and bold** (about 44 px), the second word small
  (about 22 px), baseline-aligned: "Press front", "Blade slice", "Dolly zoom",
  "Banknote", "Live cursor" (names of *other* effects in the reel).
- Measured on the full-resolution frame at 16.4 s: **every tile is the same size,
  about 228 x 66 px** (fixed width, text left-aligned - not hugging the text).

Main stack on the cap (bottom -> top): Press front, Blade slice, Dolly zoom, Banknote,
Live cursor. Tile tops at y 722, 659, 594, 537, 475 (pitch about 62 px, tiles overlap a
few px); left edges at x 454, 428, 419, 396, 390 - the stack leans left as it rises,
each tile rotated +/-2 degrees. The bottom tile rests on the cap crown (cap top about
y 790 here, logo at about y 819).

A second stack of three lands on his left shoulder (screen right), rotated about
15 degrees clockwise: Letter dive, Orbit ring, Day dial, bounding boxes x 747-1014,
y 971-1204 (tiles same 228 px size).

## Motion timeline (30 fps, t0 = 15.85 s)
- f0-f12: tiles **drop in from above the frame** one at a time (every 2-3 frames), each
  falling with gravity (ease-in) with vertical motion blur, landing with a tiny bounce
  (squash 3 %) on the previous tile. Shoulder tiles drop in parallel from f4.
- f12-f20: hold. The whole stack follows the head's x/y each frame with a slight
  lag (spring: stiffness 300, damping 20), so it sways as he moves.
- f20-f30: **topple**: the stack tips over to the right as a chain - each tile rotates
  (30 -> 120 degrees) and flies right/down off frame with heavy motion blur, upper
  tiles first; shoulder tiles slide off too.

## Build recipe
1. Needs `track.json` (crown point = top of the cap). Optional matte to let the cap brim
   overlap the bottom tile edge (not needed in the original).
2. Simple 2-D rigid-body sim (matter.js in the browser engine, or pymunk) with the
   crown as a moving kinematic platform: deterministic seed, step at 30 fps with
   4 sub-steps. Or keyframe by hand: positions are few.
3. Draw tiles as HTML/canvas; motion blur via sub-frame averaging.

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 15.78, 16.11, 16.26, 16.42, 16.84 s - tile-landing taps 4.4 kHz, low thump 16.84 on the topple.
Light taps for the tiles landing (`hf-pop`), a low thump on the topple.
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

