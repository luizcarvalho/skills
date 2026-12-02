# 19 - Press front

## Original timing
Frames 648-686 at 30 fps = 21.600-22.900 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 21.28 s in the transcript, so the effect lands +0.32 s after it. Detail: takeover hard cut f648.

## One-liner
"Press front. This page, printed every frame in one ink, live in the photo."

## Look
A full-page broadsheet front page in **one ink** (warm near-black `#1F1A14` on newsprint
`#EFE8DA`, faint paper texture). Everything - text, rules, photo - in that single ink.
The photo is the **live** man as a coarse **halftone** (round dots about 9 px pitch,
45 degree screen), talking.

Layout (1080x1920), top to bottom:
1. **Ears + masthead** (y 40-230): left ear box "Final Edition / This page is on sale for
   1.2 seconds"; right ear box "Late News / Comment EDIT to get access to these";
   centre masthead "The Daily Reel" in a condensed serif, about 120 px.
2. **Folio rule** (y about 280): "<SEUSITE.COM>" left - "FRIDAY, NOVEMBER 6, 2026"
   centre - "SET BY CLAUDE" right, small caps 18 px between two hairlines.
3. **Headline** (y 330-470): "20 VIDEO EFFECTS" condensed serif caps about 140 px,
   full width. **Deck**: "in 20 seconds, built by Claude." italic serif about 72 px.
4. **Three columns** (y 580-1500):
   - Left column (about 230 px): "The List / BY <SEU NOME>", section "The first
     nine", then italic run-in heads with one-liners: *Live cursor.* A cursor named
     Claude moves the man. *Clone row.* Six more, all talking. *Day dial.* The head is
     the hub, the room a printed clock face. *Predict keys.* A keyboard types the name,
     three real suggestions. *Orbit ring.* Type goes round the head, behind it and in
     front. *Code body.* The code that made this reel, in his shape. *Post wall.* One
     square per real day posted. *Letter dive.* Through the stem of a letter and back
     to the live shot. *Comment drop.* Four letters fall into a comment box.
   - Centre: the halftone photo (about 580 x 880 px) with a dotted/beaded border, caption
     in italic: "<Seu Nome>, reading the list, in his chair."
   - Right column: "The ask" - Comment EDIT to get access to these, plus 40 more
     effects. "The rest" - *Layer explode.* The frame in its real sheets. *Sketch
     words.* One word drawn in pencil. *Blade slice.* One white hairline, two halves
     slide apart, still talking. *Head stack.* Tiles pile on a moving head, then
     topple. *Rack focus.* The room goes soft, the man stays sharp. *Banknote.* A live
     engraved portrait. The number is real. *Impact frame.* Pure ink, negative and
     positive, focus lines off the face. *Dolly zoom.* The wall rushes forward, the man
     holds his size. *Press front.* This page, printed every frame in one ink, live in
     the photo. *Paper tear.* The page rips in two on the word, the shot below it.
5. **Bottom band** (y 1520-1900), four boxes separated by vertical rules:
   - "In This Reel" index with dot leaders: Live cursor 0:00, Day dial 0:02, Comment
     EDIT 0:09, Layer explode 0:12, Sketch words 0:13, Blade slice 0:14, Head stack
     0:15, Banknote 0:18, Impact frame 0:19, Dolly zoom 0:20, Press front 0:21.
   - Pull quote, italic serif about 52 px: "Comment EDIT to get access to these, plus
     40 more effects." Under it "Correction - Mr. Berkovits read the names. Claude
     made the effects. This edition regrets any confusion."
   - Boxed ad: "AI Video Editing Masterclass / BY <NOME> / Comment EDIT to get access."
     Under it "Weather - Indoors. Dark green walls, one tall plant."
   - "Follow - On Instagram, TikTok and YouTube: @<seu.perfil>." and "Colophon - Read
     aloud by <Seu Nome>. Set, cut and printed by Claude, one frame at a time,
     in one ink."

Body copy: book serif (EB Garamond) 17-19 px, justified, hyphenated, 1.2 line height.

## Motion timeline (30 fps, t0 = 21.55 s)
- f0: hard cut in, page fully composed (no build-on).
- f0-f38: static page; only the halftone photo is live. Optional: 1 % slow push-in.
- f38-: handed to Paper tear (20).

## Build recipe
1. Lay out the page in HTML/CSS (CSS columns, `text-align: justify; hyphens: auto`) in
   the seek(t) engine - it is a static layout.
2. Halftone per frame (Python) - validated, see `scripts/fx_stills.py`:
   face-tracked crop `portrait_crop(frame, matte, facebox, 580, 880, face_frac=0.40)`,
   grayscale, blur sigma p/3, levels `clip((g-0.08)/0.85)`. **Do not rotate the image**
   (rotating and rotating back leaves diamond-shaped empty borders). Instead walk a
   lattice rotated 45 degrees, `u=(cos45, sin45)*p, v=(-sin45, cos45)*p`, around the crop
   centre; at each lattice point sample the luma and draw a dot of radius
   `p/2*sqrt(1-luma)*1.2` (anti-aliased, `shift=2` sub-pixel). Pitch p = 9 px.
   Ink `#1F1A14` on `#EFE8DA`. Export as PNG sequence and place it as the photo.
3. Paper texture: multiply a subtle noise/fibre texture over the whole page; slight
   ink spread (blur 0.5 px, then threshold-soft) to make type look printed.
4. Rewrite the copy for the new reel (names, dates, handle, CTA keyword), keeping the
   tone: dry, newspaper-wry ("This edition regrets any confusion").

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 21.49, 21.57, 21.73 s - heavy low hit on the cut (press clunk / shutter).
A heavy low hit on the cut in (press clunk / `camera-shutter`).
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

## Validated layout
`scripts/fx_full_pages.py` sets the whole page from this spec (ears, masthead, folio,
headline, three columns with the run-in one-liners, beaded-rule halftone photo, bottom
band with index, pull quote, ad box, weather, follow, colophon); compare in
original. Book-serif body copy should be justified and hyphenated (the prototype is
ragged-right because PIL has no justification; HTML/CSS gives it for free).

