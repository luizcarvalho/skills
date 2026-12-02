# 01 - Running list

## Original timing
Whole reel, 0.00-23.43 s. Hidden only under full-screen takeovers (Letter dive
7.83-8.55, Banknote 18.2-19.15, Impact frame 19.2-20.0, Press front 21.55-22.9).
During Layer explode it is part of the frame and becomes the "LIST" sheet.

## One-liner
(Not described in the newspaper - it is the device that frames all the others.)

## Look
A vertical "table of contents" card pinned top-left.

- Card: x 16 to 332 px, y 224 to 1126 px (about 316 x 902 px). Fill `#153126`
  (forest) at about 96 % opacity, corner radius 14 px, 1.5 px hairline border in gold
  `#C4A45A` at about 60 % opacity, soft shadow (0 6 px 24 px rgba(0,0,0,.35)).
- Header row (y about 254): "IN THIS VIDEO" - mono caps, 15 px, letter-spacing 0.25 em,
  gold. Right-aligned counter "02 / 20" - mono, 15 px, cream/white, updates on every
  effect change (zero-padded).
- 20 rows, row pitch about 38 px, starting y about 304. Each row: index "01"..."20" in
  mono 13 px (gold, 70 %), then the name in sans semibold 24 px.
  - **Past** rows (already shown): white `#FFFFFF`, 100 %.
  - **Active** row: a white rounded pill (radius 8, full card width minus 16 px
    margins, height 32 px) behind it; text turns forest `#153126`, index turns grey.
  - **Upcoming** rows: white at about 45-55 % opacity (sage grey `#89988E`).
- Divider hairline (white 15 %) under row 20, then the footer "+ 40 more effects" in
  white sans bold 24 px.
- **CTA state** (from 11.9 s, when the VO says "40 more effects", until the end): the
  footer becomes a gold pill (`#C4A45A` fill, dark `#201004` text, radius 8). It
  stays gold for the rest of the reel.
- Row names (exact): Running list, Live cursor, Clone row, Day dial, Predict keys,
  Orbit ring, Code body, Post wall, Letter dive, Comment drop, Layer explode, Sketch
  words, Blade slice, Head stack, Rack focus, Banknote, Impact frame, Dolly zoom,
  Press front, Paper tear.

## Motion timeline (30 fps)
- Frame 0: card fully visible with row 02 already active (row 01 "Running list" is
  "past" from the start - the list itself is effect 01).
- On each effect start: the white pill **slides** down one row in 3 frames (ease-in-out),
  passing through an intermediate frame where it straddles both rows; the text colours
  of the leaving/entering rows cross-fade over the same 3 frames; the counter digits
  swap on the middle frame (no roll).
- 11.9 s: footer pill fills gold in 2-3 frames (left-to-right wipe or plain fade).
- When a full-screen takeover ends, the card is simply there again (hard cut).

## Build recipe
1. Make it a data-driven component: `items[20]`, `activeIndex(t)` from the cue table,
   `ctaGold(t) = t >= 11.9`.
2. Render as HTML/CSS in the seek(t) engine (or a Remotion component). The pill's `top`
   interpolates between rows: `top = row0 + pitch*(i-1 + ease(clamp((t-t_i)/0.1,0,1)))`.
3. Composite on top of everything except full-screen takeovers.

## Sound
None of its own (the effect SFX carry each change). Optional: a very quiet "tick"
(-24 dB) on every pill move.

## Gotchas
- Keep the text crisp: render at 2x and downscale, or use real vector text, not a
  video overlay - small 13 px mono becomes mush after IG compression otherwise.
- The card overlaps the man's left shoulder region; keep the subject framed right of
  x about 350 px.

