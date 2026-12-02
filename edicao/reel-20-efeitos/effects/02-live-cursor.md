# 02 - Live cursor

## Original timing
Frames 0-37 at 30 fps = 0.000-1.267 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 0.00 s in the transcript, so the effect lands +0.00 s after it. Detail: pill already on row 02 at frame 0.

## One-liner
"Live cursor. A cursor named Claude moves the man."

## Look
A Figma-style multiplayer cursor: black arrow pointer (about 44 px tall, white 2 px
outline) with a name tag under-right of the tip: rounded rect `#153126` fill, 1 px gold
border, white sans 22 px "Claude".

It draws a **selection bounding box** around the man's head and torso, design-tool
style: 2 px gold `#C4A45A` stroke, 8 white square handles (12 px, gold 1.5 px stroke) at
corners and edge midpoints, and a gold pill above the top edge showing live
dimensions in mono, dark text: "377 x 580", "381 x 584", "385 x 593"... (numbers jitter
as the box resizes - the "×" is a real multiplication sign).

Then the cursor **drags the man**: the cut-out subject (matte) is translated and
slightly scaled while the room behind stays put; the hole is filled by the clean plate.
Fast drags carry strong horizontal motion blur on the man only.

## Motion timeline (30 fps, t0 = 0.05 s)
(Coordinates measured on full-resolution frames.)
- f0-f4: cursor enters from the right edge (x 1080 -> 980, y about 440, near the hook
  caption) and dives down-left to the man, ease-out, tag trailing by 1 frame.
- f5-f9: cursor **drags out** the box from the top-left (556, 774) to the bottom-right
  handle (936, 1360) - box grows from 0 to full in 5 frames (about 380 x 586 px, which is
  why the pill reads "381 × 584"); the dimension pill sits centred above the top edge at
  y about 730.
- f10-f14: cursor grabs the bottom-left handle region and drags left: the man (inside
  the box) slides left about 60 px with motion blur; box follows him.
- f15-f24: drags back right about 110 px (blur), then small settle (overshoot 8 px).
- f25-f32: box nudges/resizes a little (dimension numbers tick: 375x578 -> 379x585 ->
  385x593), cursor wiggles near the bottom-centre handle.
- f33-f35: box, handles, pill and cursor vanish (hard cut) as Clone row starts.

## Build recipe
1. Needs `matte/` and `plate.png` (shared.md 3-4) and the head/body bounding box from
   `track.json` (or the matte's bbox).
2. Per frame: `bg = plate`; `me = frame*matte` shifted by `offset(t)` (keyframed as
   above), composite `bg + me`. Where offset is 0 just use the live frame.
3. Motion blur on `me` only: average 6 sub-frame shifts along the drag vector.
4. Draw the box around the **head and chest only**, not the matte's bounding box (that
   includes the arms and gets far too wide - found in testing): x = face centre +/- 190,
   top = cap top - 25, height 586 (about 380 x 586 px), moving with the drag offset.
   Handles at the 8 anchor points; pill text = `f"{w} × {h}"` with the box size in px -
   let it jitter by a few px as the box resizes (377 x 580 -> 385 x 593 in the original).
5. Cursor path: spline through keyframes, tip exactly on the handle being dragged.

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 0.25, 0.37, 0.49, 0.61, 0.78 s - very short (<0.1 s) clicks, centroid 9-13 kHz -> mouse clicks.
Use 5 crisp mouse clicks (`mouse-click`), one on each cursor action: arrival, start of the box drag, grab, release, re-grab.
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

## Gotchas
- The hook caption (00) ends at y 672; keep the box top (about 774) and its pill (about
  730) below it.
- Do not move the panel or the caption with the man; only the matte layer moves.

