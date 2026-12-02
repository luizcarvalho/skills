# 17 - Impact frame

## Original timing
Frames 576-599 at 30 fps = 19.200-20.000 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 18.90 s in the transcript, so the effect lands +0.30 s after it. Detail: takeover hard cut f576; negative flashes f579, f581, f583, f592, f594 (strongest frame diffs).

## One-liner
"Impact frame. Pure ink, negative and positive, focus lines off the face."

## Look
Anime/manga "impact frame": the live man reduced to **two-tone ink** - pure black
`#070808` and cream `#F4EEE3`, nothing else - with **radial speed/focus lines** bursting
outward from behind his head, and the word **"IMPACT"** in a heavy grotesk (Archivo
Black / Inter Black, about 190 px, tight tracking) across the lower-middle (baseline y
about 1260), full width.

- Ink look: threshold of the face with strong contour lines (the edges of features
  drawn as black strokes, like a stencil / ink drawing); the hoodie a solid black (or
  cream in negative) mass; cap with the "LA" logo kept as line art.
- Focus lines: 150-250 thin tapered wedges radiating from a centre just above his
  head, varying widths/lengths, leaving a clean zone around the head; also below the
  title, the lines continue as a "floor" of radial streaks.
- Two states:
  - **Positive**: cream background, black lines/ink; face light with black linework;
    hoodie black; "IMPACT" cream on the black hoodie zone (inverted where it overlaps).
  - **Negative**: everything inverted (black background, cream lines, dark face with
    cream linework); "IMPACT" black on cream.

## Motion timeline (30 fps, t0 = 19.20 s)
Flicker pattern **measured frame by frame** on the original (f576-f599, L = untouched
live frame, N = negative, P = positive):

```
f576 L | 577-578 N N | 579-580 P P | 581-582 N N | 583-591 P x9 | 592-593 N N | 594-599 P x6 | f600 live
LNNPPNNPPPPPPPPPNNPPPPPP
```

States are held **on twos** (each negative hit lasts exactly 2 frames). The negative
pairs land on the two bass-impact SFX (19.30 s and 19.71 s). "IMPACT" is static and
present on every stylised frame. The radial lines **re-randomise** every 2 frames (boil)
so they shimmer. Validated as video: `scripts/fx_motion_test.py` ->

## Build recipe (per frame, Python/OpenCV) - validated, see `scripts/fx_stills.py`
1. **Punch in first.** The original is not the normal framing: the face (forehead-chin
   landmark box) is about 34 % of the frame height, the cap top near y 80. Use
   `portrait_crop(frame, matte, facebox, 1080, 1920, face_frac=0.34)` (scale + translate
   from the MediaPipe face box, cap included with `top = y0 - 0.55*face_h`). Apply the
   same transform to the matte.
2. `g = gray`; bilateral filter twice (d 9, 60, 60) to flatten skin.
3. Line art: `adaptiveThreshold(g, 255, MEAN_C, BINARY, blockSize=21, C=9) == 0`, then
   a 2x2 morphological open to drop speckle. Ink = `edges OR g < 60`.
4. **Body is a solid mass**: everything in the matte below `chin_y + 30` is ink (the
   hoodie reads as one black shape, as in the original). Draw the silhouette contour
   (`findContours` on the hard matte) 5 px thick.
5. Focus lines: about 240 thin triangles from the **face centre**, inner radius random
   150-260 px, angular half-width 0.002-0.011 rad, to off-frame. Only draw them outside
   `dilate(matte, 41x41)` - masking by the silhouette, not by a fixed disk, is what keeps
   the lines "off the face" without a blank circle. Re-randomise every 2 frames.
6. Positive = cream background + ink; negative = `255 - positive`.
7. "IMPACT": heavy grotesk, centred, baseline about y 1330; colour per pixel is the
   opposite of what is under it (cream over the black hoodie in the positive state).
8. Apply the flicker sequence.

Tested on the source frame at 15.0 s: the output matches the original's positive and
negative frames (solid hoodie, line-art face, radial lines from the head, inverted
title).

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 19.30, 19.71 s - loudest SFX of the reel (-15 dB), centroid ~670 Hz -> bass impact hits, exactly on the negative flashes.
The two loudest SFX of the reel (-15 dB): bass impact hits (`hf-impact-bass-1`, `hf-impact-bass-2`) on the negative flashes (19.30 and 19.71 s). The bed peaks from here to 21.5 s.
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

