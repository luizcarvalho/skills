# 20 - Paper tear

## Original timing
Frames 687-703 at 30 fps = 22.900-23.467 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 22.28 s in the transcript, so the effect lands +0.62 s after it. Detail: tear f687-f693 (word 'tear' at 22.76 s); live+panel with row 20 from f692.

## One-liner
"Paper tear. The page rips in two on the word, the shot below it."

## Look
The Press front page (19) rips **vertically** down the middle along a jagged, irregular
tear line (slightly left of centre, x about 420-470, wandering +/-30 px). The torn edges
show white paper fibres (a 6-12 px ragged white/cream deckle with tiny fibre hairs) and
a soft shadow on the live shot below. The two halves pull apart: the left half slides
left, the right half slides right and also **rotates and curls** (it pivots outward
about 8-15 degrees, its torn edge lifting so you see a sliver of the paper's back, slightly
darker). Underneath: the normal live shot, with the Running list (row 20 active)
already there.

## Motion timeline (30 fps, t0 = 22.85 s)
- f0: the tear appears as a thin jagged crack from top to bottom (instant, like the
  paper splitting), halves separate by about 6 px.
- f1-f3: halves accelerate apart (left: -60 -> -220 px; right: +60 -> +300 px), right
  half rotates 0 -> 10 degrees clockwise about its top-right corner, slight scale up
  (lifting toward camera), drop shadows grow.
- f4-f8: halves fly out of frame (left half off the left edge, right half off right
  with more rotation), motion blur.
- f9 onward: live shot only.

## Build recipe
1. Render the final Press front frame(s) (keep the halftone live during the tear).
2. Tear path: a polyline from (x0, 0) to (x0, 1920) with fractal noise (midpoint
   displacement, 6 levels, roughness 0.55) -> left mask = left of the path.
3. Edge fibres: along the path, draw a white band (width 6-12 px noise-varying) on
   each half's torn edge, plus 200-400 short white hair strokes perpendicular to the
   edge (random length 2-10 px, 1 px wide, 60 % opacity).
4. Per frame: transform each half (translate + rotate about its outer corner), add a
   drop shadow (black, blur 20 px, 35 %) on the live frame under it, composite.
5. Optional 3-D curl for the right half: three.js plane with a vertex shader bending the
   torn edge toward the camera; render the back face slightly darker.

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 22.98, 23.09, 23.18 s - 0.5 s broadband noise 4.7-5.9 kHz -> paper rip.
A 0.5 s paper rip starting on the tear frame (22.98 s); the bed falls off to the end.
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

