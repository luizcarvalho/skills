# 06 - Orbit ring

## Original timing
Frames 136-166 at 30 fps = 4.533-5.567 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 4.28 s in the transcript, so the effect lands +0.25 s after it. Detail: pill f136.

## One-liner
"Orbit ring. Type goes round the head, behind it and in front."

## Look
The words "ORBIT RING ·" (repeated twice around the circle: "ORBIT RING · ORBIT RING ·")
set in caps in an editorial serif, wrapped on a 3-D ring (a tilted ellipse) around the
man's head at about mouth/neck height, like a planetary ring.

Measured on the full-resolution frame at 4.95 s:
- The ring projects as an ellipse about **500 x 320 px** (x about 340-840, y about
  880-1200), centred at about (590, 1040) - roughly the nose/mouth of a face whose cap
  top is at y 800. It is tilted strongly toward the camera: the **back** of the ring
  passes at cap/forehead height (y about 880-940, letters peeking above and beside the
  head) and the **front** passes at the chin/neck (y about 1180-1220). Slight roll
  following the head.
- Each letter is a flat billboard facing the camera, positioned on the 3-D circle, so
  letters at the sides are compressed in spacing.
- **Front half** letters: larger (cap height about 80 px, e.g. "RING"), warm gold
  `#C9A95E` with a subtle dark shadow, fully opaque, drawn **in front of** the man.
- **Back half** letters: smaller (cap height about 50 px), cream/white at 70-85 %, drawn
  **behind** the man (occluded by the matte), slightly blurred (depth).

## Motion timeline (30 fps, t0 = 4.45 s)
- f0-f6: letters fly in from all around (from beyond the frame toward the ring) and
  settle on the ring, staggered by letter, with blur - or the ring scales from 2.0 to
  1.0 while fading in.
- f6-f28: ring rotates continuously about the vertical axis, about 180 degrees per
  second (letters travel left->right across the front, pass behind the head on the
  way back). It follows the head position each frame.
- f28-f32: ring expands outward and fades (or letters scatter) as Code body wipes in.

## Build recipe
1. Needs `matte/` and `track.json` (face box for the ring centre, roll).
2. Simplest form that matches the original (validated, `scripts/fx_prototypes.py`
   block "06"): place glyph i at `phi = 2*pi*i/N + omega*t` on the **projected
   ellipse** `x = cx + 250*cos(phi)`, `y = cy + 160*sin(phi)` with `cx = face centre x +
   30`, `cy = forehead_y + 0.45*face_height`. `sin(phi) > 0` (lower half) = front;
   size and opacity grow with `depth = (sin(phi)+1)/2` (about 50 -> 80 px cap height).
   A true 3-D ring (rotate a circle about X, perspective focal about 1400 px) gives the
   same picture plus slight size asymmetry - use it if you need the head roll.
3. Draw order: room -> back glyphs -> `me` (matte) -> front glyphs.
4. Colour/opacity/scale as functions of depth z.
5. Canvas 2D or three.js; text as textures or `fillText` with `setTransform`.

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 4.47, 4.62 s - 0.2-0.3 s mid swell -> whoosh.
A short whoosh as the ring forms.
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

