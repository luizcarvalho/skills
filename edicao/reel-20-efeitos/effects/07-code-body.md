# 07 - Code body

## Original timing
Frames 167-204 at 30 fps = 5.567-6.833 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 5.30 s in the transcript, so the effect lands +0.27 s after it. Detail: pill f167; scan wipe in from top.

## One-liner
"Code body. The code that made this reel, in his shape."

## Look
Two layers of monospaced source code - literally the Python that renders the reel
(paths like `/Users/<autor>/reel-edits/...`, the SFX `PEAK` table, `def hit(t, name, db)`,
the cue lists...).

- **Background**: the room is darkened to about 40 % and tinted green (multiply by
  about (0.75, 1.05, 0.85)) - it stays recognisable - with a wall of faint code text
  (mono 22-26 px, line height 30 px) in grey-green `#6E7F73` at about 50 % on top.
- **The man**: a solid **two-tone silhouette textured with code**. Clothes (the grey /
  blue-grey hoodie) become maroon `#9A3B46`; skin, cap and hands become cream `#F2EADA`;
  both shaded by the video's luminance so the face stays readable. Over that, a dense
  bold mono text texture (about 13 px, line height 14 px, no gaps) modulates the
  brightness: glyph pixels at full colour, the gaps between glyphs at about 42 % of
  the colour (not black). He is still recognisable and talking.
- In the first frames a coarse version appears: big pixel blocks (mosaic about 18 px)
  with large code chars inside, resolving into the fine text-art in about 8 frames.

## Motion timeline (30 fps, t0 = 5.55 s)
- f0-f4: **scan-line wipe in** from the top: a horizontal bright line moves down,
  above it the code world, below it the live shot.
- f4-f12: mosaic -> fine text-art resolve (character cell size 22 -> 12 px).
- f12-f25: hold; background code scrolls up slowly (about 2 px/frame), characters in
  the body re-roll every 2-3 frames.
- f25-f29: **scan-line wipe out** from the bottom upward (the live shot returns below
  a rising line); the last frame shows a thin bright horizontal seam.

## Build recipe
1. Needs `matte_hard/`.
2. Load a big text file: the actual script used to build the reel (nice touch: it is
   "the code that made this reel"). Render the background code once as a tall image
   and scroll it.
3. Body (validated against the original frame, see `scripts/fx_prototypes.py`, block
   "07"):
   - `ln` = video luma stretched between its 5th and 95th percentile inside the matte;
   - `cloth = (H in 85..135 (OpenCV hue, blue-greys)) or (S < 45 and V < 180)`;
   - `bodycol = cloth ? #9A3B46 * (0.55 + 0.9*ln) : #F2EADA * (0.45 + 0.6*ln)`;
   - render the code text once as a full-frame white-on-black mask `tmask` (bold mono
     13 px, 14 px lines, the text stream continuing line after line);
   - `body = bodycol * (0.42 + 0.58*tmask)`; re-roll `tmask` (shift the text stream)
     every 2-3 frames so the characters flicker.
   Tested and rejected: drawing one glyph per cell coloured by the raw video on black -
   the body disappears into the dark background.
4. Mask the body layer with the matte, composite over the background.
5. Wipe masks: `y < line_y(t)`.

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 5.45, 5.57, 6.11 s - low-mid hit at the wipe + a 10 ms 11 kHz glitch tick at 6.11.
A low-mid hit on the scan-line wipe, plus a 10 ms digital glitch tick near the end (`tv-switch-off-noise` style).
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

## Gotchas
- Thin, non-bold glyphs vanish after IG compression; keep the texture bold.
- Keep the Running-list card on top and fully legible (it is in the original).

