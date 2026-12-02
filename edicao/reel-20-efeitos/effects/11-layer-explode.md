# 11 - Layer explode

## Original timing
Frames 375-412 at 30 fps = 12.500-13.767 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 12.26 s in the transcript, so the effect lands +0.24 s after it. Detail: pill f375; 3-D void f379-f406; live again f407.

## One-liner
"Layer explode. The frame in its real sheets."

## Look
The whole composited frame (room + man + Running list + title) shrinks into a 3-D
object floating in a dark void (`#0B1511`, near-black green), then **separates into
its real layers** - five parallel translucent sheets spaced along the depth axis, seen
in a three-quarter isometric view, each with a thin white 1 px outline (wireframe
rectangle) and a mono caps label on its top edge:

| Sheet (back -> front) | Label | Content |
| --- | --- | --- |
| 1 | ROOM | The clean plate (room only) |
| 2 | TYPE | The words "layer / explode" in a big white editorial serif (two lines, about 110 px) |
| 3 | ME | The man's matte cut-out (live, talking) |
| 4 | LIST | The Running-list card |
| 5 | SOUND | The audio waveform as a horizontal bar graph, white for the part already played, red-pink `#C2405A` for the rest |

Labels: white mono caps about 30 px, letter-spaced, placed just above the top-right
corner of each sheet: "SOUND", "LIST", "ME", "TYPE", "ROOM" - they cascade diagonally
because the sheets are offset in depth.

Geometry of the exploded hold, measured on the full-resolution frame at 13.2 s (screen
px, corners TL, TR, BR, BL). The sheets are big - each about 590 x 1200 px on screen:

| Sheet | TL | TR | BR | BL | Label at |
| --- | --- | --- | --- | --- | --- |
| SOUND (front) | (80, 270) | (670, 200) | (650, 1610) | (110, 1460) | (610, 186) |
| ROOM (back) | (540, 336) | (1056, 300) | (1016, 1380) | (560, 1250) | (1016, 280) |

Interpolate LIST, ME, TYPE evenly between them (offset per sheet about +115 px x at the
left edge, +97 px x / +25 px y at the top-right corner). Content placement on screen:
"layer / explode" serif (cap height about 110 px) at x 650-1030, y 340-650 (on TYPE,
back-right); the man at x about 320-820, y about 780-1480 (on ME); the panel at x
290-440, y 420-980 (on LIST); the waveform bars at x 120-640, y 1230-1400 (on SOUND).

## Motion timeline (30 fps, t0 = 12.45 s; note: "layer" text appears at 12.6 before
the split)
- f0-f2: whip: the full frame scales down (1 -> 0.55) and rotates to about
  rotateY(-25deg) rotateX(8deg) with motion blur - a fast pull-back. The title text
  "layer" is already on the TYPE layer at the top-right of the frame (white serif with
  dark shadow).
- f2-f8: the frame keeps receding and turning (perspective), "explode" fades in as the
  second line of the title.
- f8-f12: **explode**: sheets separate along Z (spacing about 90 px in world units),
  each acquiring its white outline; labels type on.
- f12-f24: hold, slow orbit (rotateY drifts about 6 degrees); the man keeps talking on the
  ME sheet; the waveform's played/unplayed boundary moves with time.
- f24-f30: sheets collapse back together (Z spacing -> 0), outlines fade.
- f30-f37: the frame flies back toward the camera, rotating back to face-on, and
  scales up to full screen with motion blur, landing on the normal live shot (row 11
  still active) for 2-3 frames before Sketch words hard-cuts in.

## Build recipe
1. Needs `plate.png`, `matte/`, the Running-list render as a separate RGBA layer, a
   title RGBA layer, and the waveform (compute RMS per 10 ms from `aroll.wav`, draw
   bars).
2. three.js scene (the `kinetic-reel` / `motion-design` engines both run WebGL in the
   headless Chromium with SwiftShader): 5 `PlaneGeometry(1080,1920)` with each layer as
   a texture (`transparent: true`), plus `EdgesGeometry` line outlines, plus label
   sprites. Camera keyframes for the whip and the hold orbit; layer Z offsets
   keyframed for explode/collapse.
3. Update textures every frame (the man and the waveform are live).
4. Motion blur on whip frames: render 6 sub-frames and average.
5. Without three.js (validated for the exploded hold, `scripts/fx_prototypes.py` block
   "11"): `cv2.getPerspectiveTransform` from the full frame to each sheet's quad
   (interpolate between the measured SOUND and ROOM quads above), `warpPerspective`
   each RGBA layer back to front at about 92 % opacity, then draw the 2 px outline and
   the label. Animate by interpolating the quads from the full-frame rectangle.

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 12.57 s - 0.3 s low-mid whoosh on the 3-D whip.
A 0.3 s low-mid whoosh on the 3-D whip; the bed returns at 12.5 s.
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

## Gotchas
- The SOUND sheet is the front-most and lowest: draw it near the bottom third so it
  does not cover the face.
- Keep everything inside the void - no room visible outside the sheets.

