# 08 - Post wall

## Original timing
Frames 205-234 at 30 fps = 6.833-7.833 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 6.40 s in the transcript, so the effect lands +0.43 s after it. Detail: pill f205.

## One-liner
"Post wall. One square per real day posted."

## Look
A dark data card, like a GitHub contribution graph of the creator's posting history,
docked to the right of the Running-list card at the top of the frame.

- Card: x about 345 to 1065, y about 220 to 640 (about 720 x 420 px). Fill
  `#141F1A`, radius 14, 1 px border white 8 %.
- Top-left label: tiny legend square + "DAY 538" - mono caps, "DAY" 20 px grey,
  number 26 px white (the gold accent appears on the final value).
- Top-right: big counter "1,586" mono 56 px white + "POSTS" mono caps 18 px,
  letter-spaced. Final value turns gold `#C4A45A`.
- Grid: about 32 columns x 13 rows of 18 px squares, 4 px gaps. One square = one day.
  Colours by number of posts that day: empty = `#1E2A24` outline only; 1 = `#5E6B63`;
  2 = `#8A958D`; 3 = `#C9CEC6`; 4+ = `#F2EEE4` (cream). A few "special" days are
  gold `#B89A55` (launches/viral posts). Some dark-green filled squares `#1F3A2C`.
- Bottom-left legend: "□ 00 DAYS" tiny mono grey.

## Motion timeline (30 fps, t0 = 6.75 s)
- f0-f3: card drops in from above (y -440 -> 0) with snap-in ease, grid empty.
- f3-f20: squares fill **row by row from the bottom up**, left to right within a row
  (like time passing), each square popping in (scale 0 -> 1 in 2 frames). Counters run
  in sync: DAY 038 -> 105 -> 197 -> 309 -> 440 -> 563 -> 564; POSTS 55 -> 179 -> 461 ->
  749 -> 1,213 -> 1,707 -> 1,711 (fast ease-out, mono digits, comma separators).
- f20-f26: hold at the final value (gold counter).
- f26-f30: card slides back up out of frame (ease-in, motion blur).

## Build recipe
1. Use **real data** (the point of the effect): export daily post counts (Instagram
   Graph API / the user's `auto` app / rizamo `list_network_posts`) -> array of days.
2. Map to the grid column-major or row-major; reveal index = `floor(progress *
   N)`; counters = cumulative sums at the revealed index.
3. HTML/CSS grid or canvas; render in the seek(t) engine.

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 6.92, 7.05, 7.39, 7.52 s - repeated ticks over the bed while the grid fills.
Rapid ticks while the squares fill, over the bed.
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

