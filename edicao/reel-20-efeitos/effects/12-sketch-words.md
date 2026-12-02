# 12 - Sketch words

## Original timing
Frames 413-445 at 30 fps = 13.767-14.867 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 13.60 s in the transcript, so the effect lands +0.17 s after it. Detail: hard cut f413; pill f414.

## One-liner
"Sketch words. One word drawn in pencil."

## Look
The room is replaced by a light paper background (`#F5ECE1`, warm white, very faint
horizontal ruled lines in pencil grey at 8 % every ~70 px, subtle grain), the man stays
live in front (matte) with a soft contact shadow. Running list stays on top.

Top-right, to the right of the panel. Measured on the full-resolution frame, the whole
drawing spans x 365-1027, y 331-614:
- "sketch" in small pencil handwriting (Reenie Beanie / Caveat / Ink Free, about 70 px,
  graphite `#3A3A3A`, slightly rotated -3 degrees) at x about 380-550, y about 331-420,
  above-left of the main word (overlapping the top of the "w").
- "words" in a big serif (Bodoni/Playfair-like, lowercase, about 330 px font) spanning
  x 380-1023, y 376-607 (the hatch fill), drawn as a **pencil sketch**: double/loose graphite outlines (two slightly offset, jittery strokes) and
  an interior filled with **diagonal cross-hatching in red pencil** (`#8E2A2A`,
  45 degree strokes, some 135 degree strokes for density), not a flat fill.
- A gold/ochre pencil underline (`#B89A55`, wobbly, about 6 px thick, tapered ends)
  under "words" at y about 636, spanning x about 370-1060.

## Motion timeline (30 fps, t0 = 13.75 s)
- f0: hard cut to the paper world (bg swap; the man and panel unchanged).
- f1-f9: "sketch" is **written on** (stroke reveal along the glyph paths, left to
  right, about 1 letter per 1.5 frames).
- f9-f18: "words" outline is drawn letter by letter (stroke reveal), the faint
  construction line first, then the hatching fills in per letter (hatch strokes
  appearing in 2-3 passes).
- f18-f22: underline swipes left -> right.
- f22-f33: hold; the pencil lines "boil" (re-jitter every 3 frames, 1 px) to look
  hand-drawn.
- f33: hard cut back to the live room for Blade slice.

## Build recipe
1. Needs `matte/`.
2. Get glyph outlines (opentype.js in the browser engine, or fontTools in Python) ->
   SVG paths. Stroke reveal: `stroke-dasharray = length; stroke-dashoffset =
   length*(1-p)`.
3. Hatching: clip a pattern of thin red lines (rough.js "hachure" fill does this out
   of the box: `rough.path(d, {fill: '#8E2A2A', fillStyle: 'cross-hatch', hachureGap:
   5, roughness: 1.4})`) - rough.js also gives the doubled sketchy outline.
4. Boil: re-seed rough.js every 3 frames.
5. Composite: paper -> drawing -> `me` -> panel.

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 13.77, 13.90, 14.02, 14.31, 14.42, 14.52 s - dense broadband scratches 2.6-5.2 kHz -> pencil scribble.
Pencil scribble foley - dense scratchy transients for the whole write-on.
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

