# 03 - Clone row

## Original timing
Frames 38-72 at 30 fps = 1.267-2.433 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 0.92 s in the transcript, so the effect lands +0.35 s after it. Detail: pill moves f38; punch-in cut f37.

## One-liner
"Clone row. Six more, all talking."

## Look
A hard punch-in (scale about 1.08, centred on the face) on the cut, then six smaller
copies of the man appear **behind** him, three on each side, receding in a V towards a
vanishing point just above his head - like a chorus line in perspective. Each clone is
the live, talking matte of the man (same frames, optionally offset 2-4 frames each so
mouths are not in perfect sync). Clones are scaled 0.62, 0.50, 0.42 (nearest to
farthest), placed at x offsets about +/-190, +/-300, +/-390 px from the main subject and
progressively higher (y -40, -70, -95 px), slightly darker (brightness 85 %, 75 %, 65 %)
and with a little depth blur on the farthest pair. The room stays visible between them.
The main man is in front of all of them (normal size).

## Motion timeline (30 fps, t0 = 1.20 s)
- f0: hard cut with punch-in (no clones).
- f2-f9: clones slide out from *behind* the main man to their slots, nearest first,
  staggered 1 frame each (ease-out, 6 frames each), with horizontal motion blur while
  moving.
- f10-f30: hold, everyone talking.
- f31-f35: clones whip back in behind him (or whip out sideways) in 3-4 frames with
  heavy motion blur; punch-in releases at the next effect cut.

## Build recipe
1. `me_t = frame_t * matte_t` (shared.md 3).
2. Background = live frame with the main subject (so the room is real) - or plate.
3. For k in clones (back to front): `clone = scale(me_{t-lag_k}, s_k)`, darken, shift to
   slot, alpha-composite. Draw farthest first.
4. Composite the main `me_t` last, full size, then apply the 1.08 punch-in to the
   whole composite.
5. Motion blur during slides: sub-frame averaging of the clone layer.

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 1.21 s - 0.5 s low+mid swell, centroid 1.4 kHz -> whoosh/thump on the punch-in.
One short whoosh/low swell whose peak lands on the punch-in cut (`hf-whoosh`, `airy-short-whoosh`).
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

## Gotchas
- Clone edges show matte errors more than anything else (they sit on the dark wall):
  feather 1-2 px and slightly erode.
- Keep clones out from under the Running-list panel on the left (the left trio is
  partly hidden by the card in the original - that is fine).

