# 05 - Predict keys

## Original timing
Frames 103-135 at 30 fps = 3.433-4.533 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 3.22 s in the transcript, so the effect lands +0.21 s after it. Detail: hard cut f101; pill f103.

## One-liner
"Predict keys. A keyboard types the name, three real suggestions."

## Look
An iOS-style keyboard floating at chest height, in front of the man (over his hands),
centred, about 700 px wide (x 190-890), top edge y about 1180, height about 300 px.

- Input bar on top: dark `#153126` rounded pill (radius 18), white sans 30 px text
  showing what is typed, a blinking caret, and a circular send button (white circle with
  a dark up-arrow) on the right.
- Suggestion strip: three cream chips (`#E9E2D3`), dark sans 24 px, showing **real
  predictions** for the current partial word (the original shows e.g.
  "Pred | Predict | Prepare", then "k | keys | keep", "key | keys | keyboard",
  finally "| impact |" predicting the next item).
- Keys: QWERTY rows on cream key caps `#F3EFE6` (radius 8, 1 px darker bottom
  shadow), black sans 26 px lowercase. Specials (shift, delete, 123, return) are dark
  forest keys with white glyphs. Space bar cream with "space".
- Pressed key shows the iOS **key pop** balloon (enlarged key above the finger
  position) for 2 frames.
- The finished word "keys" in the input bar turns gold `#C4A45A` when it matches.

## Motion timeline (30 fps, t0 = 3.30 s)
- f0-f4: keyboard rises from below the frame (y +400 -> 0) with ease-out and a slight
  overshoot; it is semi-opaque glass for the first 2 frames.
- f4-f26: types "Predict keys" - one character every 2 frames (12 chars + space = 26
  frames). Each press: key pop on, input text appends, suggestion chips re-rank.
- f26-f30: the typed text glows gold, suggestions show the next effect name
  ("impact" / "orbit") as a cheeky prediction.
- f30-f33: keyboard drops away down (ease-in, motion blur).

## Build recipe
1. HTML/CSS component in the seek(t) engine: `typed = text[:floor((t-t0-4/30)*15)]`.
2. Suggestions: a small dictionary lookup (prefix -> 3 most common words) so they look
   real; force the middle chip to be the target word once 3+ letters match.
3. No matte needed (it floats in front of everything). Optional: put the man's hands
   in front of the keyboard's bottom row using the matte cropped to the hands region,
   so it reads as "he is typing".

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 3.39, 3.47, 3.62, 3.82, 4.19, 4.31 s - irregular short clicks 2.3-4.8 kHz -> keyboard typing.
Keyboard typing - one click per typed character (`hf-typing` or single key clicks).
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

