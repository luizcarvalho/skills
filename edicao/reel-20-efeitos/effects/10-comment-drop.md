# 10 - Comment drop (and the CTA block)

## Original timing
Frames 266-374 at 30 fps = 8.867-12.500 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 8.60 s in the transcript, so the effect lands +0.27 s after it. Detail: pill f266; CTA captions inside: f300 'Comment EDIT', f315, f333; footer gold f357.

## One-liner
"Comment drop. Four letters fall into a comment box."

## Look
Instagram-style comment UI floating top-right, next to the Running-list card.

(All coordinates measured on full-resolution frames.)
- **Comment composer**: white card x 358-1037, y 500-656 (679 x 156 px, radius 16, soft
  shadow); the text row sits in its upper half (y about 550). Left: round avatar (the creator's face, 44 px, mint-green ring).
  Placeholder "Add a comment..." grey sans 24 px with a caret. Right: "Post" button,
  grey pill (inactive) -> forest `#153126` pill with white text (active).
- **The four letters "EDIT"**: heavy grotesk caps (Archivo Black / Arial Black, cap
  height about 150 px, font about 200 px), hovering just above the composer: x about
  490-910, y about 340-490. They are **two-tone by the background**: forest green where they
  sit over the light ceiling, cream where they sit over the dark wall (render with a
  luminance-threshold of the plate under them, or `mix-blend-mode: difference` tuned).
- **Posted comment** (after drop): white card x 357-1037, y 404-560 (it moves up about
  100 px from the composer position when it posts), avatar, "<seu.perfil> · now" (bold handle,
  grey time), body "**EDIT** to get access to these + 40 more" (EDIT in extra-bold),
  red heart icon right with a like counter under it.
- **Reply** card below, x 437-1037, y 578-676 (indented 80 px, 98 px tall): grey avatar, "you · now", body
  "EDIT", outline heart.
- **CTA captions** (on his chest): the three boxes occupy x about 352-976 (centre x
  about 664, not the frame centre) and y 1198-1464 (pitch about 89 px); white rounded
  boxes, black extra-bold sans about 64 px, same as the hook caption: "Comment **EDIT**" / "to get access to these" / "+ 40 more
  effects" - same style as the hook caption (00).

## Motion timeline (30 fps, t0 = 8.85 s)
- f0-f3: composer card fades/scales in (0.92 -> 1.0, opacity 0 -> 1).
- f2-f6: letters E, D, I, T pop in above the box, one per frame, each with a small
  upward overshoot.
- f6-f17: hold (he says "comment drop").
- f17-f22: letters **fall** one by one (stagger 1 frame, gravity ease-in, about 120 px
  drop) into the box; each letter is clipped at the box's top edge so it disappears
  *into* it. As each lands the input text updates: "E" -> "ED" -> "EDI" -> "EDIT".
- f22-f24: the input autocompletes to "EDIT to get access to these + 40 more"; the
  Post button turns forest green.
- f24-f27 (9.65 s): **post**: the composer morphs into the posted comment card (height
  grows, handle line appears above, heart appears). Heart counter starts at 1.
- 10.00 s: reply card "you · now / EDIT" pops in below (scale 0.9 -> 1, 3 frames).
- 10.0-12.3 s: like counter ticks up 1 -> 2 -> 3 -> ... -> 8 (every ~8 frames), the
  reply's heart turns red at about 11.1 s.
- Captions: "Comment EDIT" at 10.00, "to get access to these" at 10.50, "+ 40 more
  effects" at 11.10 (first 2 frames at 40 % then full). Each line just appears (no
  slide), stacked.
- 11.90 s: the Running-list footer "+ 40 more effects" turns into a gold pill (see 01).
- 12.30 s: everything is grabbed into Layer explode (11) - the comment UI and captions
  disappear on the cut into the 3-D move (and the reply card greys out at 12.3).

## Build recipe
1. HTML/CSS in the seek(t) engine. Letters as absolutely positioned spans with
   per-letter `translateY(t)` and a `clip-path` at the composer's top edge.
2. Two-tone letters: draw the word twice, once in forest and once in cream, each masked
   by `plate_luma > 0.5` / `< 0.5` under the word.
3. Captions: reuse the hook-caption component.
4. Swap the keyword for the user's automation keyword (ex.: `QUERO`) and the handle.

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 9.69, 9.81, 10.55 s - two pops on 'post', a quiet 7.8 kHz pop for the reply.
A hit on the composer entrance (8.95), two pops when the comment posts (9.69, 9.81), a quiet high pop when the reply appears (10.55). **The music bed drops out from 10.5 to 12.1 s** - the CTA is heard almost dry.
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

