# 09 - Letter dive

## Original timing
Frames 235-265 at 30 fps = 7.833-8.867 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 7.60 s in the transcript, so the effect lands +0.23 s after it. Detail: takeover cut f235 (panel hidden); live+panel back f257 with row 09.

## One-liner
"Letter dive. Through the stem of a letter and back to the live shot."

## Look
A cream page (`#F0EADE`) with the word **"dive."** in a huge high-contrast editorial serif
(Didone-like, Bodoni works, lowercase). Measured on the full-resolution frame: the word
spans x 32-1049 (about 94 % of the width) and y 760-1247 (ascender top to baseline,
about 490 px), so the font size is about 600 px. The
letters are **windows**: the live video of the man shows through the letterforms
(text used as a mask), the page is opaque cream around them. The final period is a
solid dot of the video too.

Then the camera **dives into the stem of the "i"**: the word scales up enormously
around a point inside the i's stem until the stem fills the whole frame - and since the
stem is a window onto the live shot, we land back on the full live frame.

## Motion timeline (30 fps, t0 = 7.83 s)
- f0-f2: **wipe**: cream page drops in from the top over the live shot (hard edge
  moving down), the Running list goes with the live shot.
- f3-f9: **type-on**: "d", "i", "v", "e", "." appear one per ~1.5 frames (no fade, each
  letter just appears, the next letter slightly offset in x as kerning settles).
- f9-f12: hold "dive." centred.
- f12-f21: **dive**: scale about the anchor point (inside the i stem, about 45 % up the
  stem) with an exponential ease-in: scale 1 -> 1.4 -> 2.5 -> 5 -> 12 -> 40. The dot of
  the i flies off the top. Horizontal shift so the stem stays centred.
- f21-f23: the stem now covers the frame: the result is the plain live shot; the
  Running list is back on (row 09 active).

## Build recipe
1. Render the word as a mask (SVG `<text>` or canvas path) at high resolution (vector,
   so the zoom stays sharp - do not scale a raster).
2. Per frame: `out = cream`, then `out = mix(out, live_frame, letter_mask(t))` where the
   mask is the word transformed by `scale(t)` about the anchor. The live frame itself
   is **not** scaled (the letters are windows onto a static-framed video).
3. The cut back to live at f21 is invisible if the stem fully covers the frame
   (check the stem width x scale > 1080 px).
4. Type-on: show glyphs `[:n(t)]`, keeping final positions fixed (lay out the full
   word first, then reveal).

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 7.98, 8.15 s - two bright hits (type-on, then dive).
Two bright hits: one as the word types on, one on the dive into the stem.
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

