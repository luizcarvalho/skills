# 16 - Banknote

## Original timing
Frames 547-575 at 30 fps = 18.233-19.200 s (measured from the Running-list highlight and hard cuts; see `timeline.json`). The name's first word starts at 17.96 s in the transcript, so the effect lands +0.27 s after it. Detail: takeover hard cut f547 (value box empty), digits type f548-f560.

## One-liner
"Banknote. A live engraved portrait. The number is real."

## Look
The whole 1080x1920 frame becomes a vertical banknote, intaglio-engraved style, in
one green ink `#303F34` (range `#2E4A3B`-`#3E5545`) on pale paper `#ECEDE1`:

- **Border**: guilloche frame - fine wavy line patterns (dense sine-wave lines), corner
  boxes with the denomination "174,953." in a serif (about 40 px) in all four corners.
- **Top centre**: serial number box "AI 17495335 VE" in **red** `#B23A3A` serif caps.
- **Portrait**: a large oval medallion (about 760 x 1040 px, x 220-980, y 80-1120) with a
  guilloche ring border; around the ring, microtext in caps along the ellipse: "AI VIDEO
  EDITING MASTERCLASS · ONE HUNDRED AND SEVENTY-FOUR THOUSAND NINE HUNDRED AND
  FIFTY-THREE DOLLARS AND ...". Inside: the **live** man rendered as a line engraving -
  parallel/contour hatch lines whose thickness follows image darkness (classic
  "engraved portrait" / steel-engraving look), monochrome green. He keeps talking.
- **Value panel** under the oval: cream box with the big number in a condensed
  didone serif (about 170 px): "174,953." and below it "AI VIDEO EDITING MASTERCLASS" in
  serif caps (about 34 px).
- **Bottom**: a rosette seal (concentric guilloche circle about 260 px) with "<Nome> /
  Berkovits" in italic serif and "INSTRUCTOR" in tiny caps; under it a small box: "THIS
  NOTE IS NOT MONEY. / THE NUMBER IS REAL." Horizontal guilloche bands left and right
  of the seal.

## Motion timeline (30 fps, t0 = 18.20 s)
- f0: hard cut in. The value box is empty for 1 frame.
- f1-f12: the number **types on digit by digit** (each digit appears, no roll):
  "1" -> "17" -> "174" -> "174," -> "174,9" -> "174,95" -> "174,953" -> "174,953.";
  the corner denominations update in sync ("17", "174", "174,9"...).
- f12-f29: hold, live engraved portrait talking; a tiny slow push-in (scale 1.00 ->
  1.02).
- f29: hard cut to Impact frame (there is a 1-2 frame flash of the live shot between
  them in the original).

## Build recipe
1. Static plate: design the note once (SVG): guilloche via parametric curves -
   `r(theta) = R + a*sin(k*theta + phase)` drawn 40-80 times with phase steps; borders
   as sine-wave line bands; microtext with `<textPath>` on the ellipse.
2. Live engraving of the portrait, per frame (Python/OpenCV) - validated, see
   `scripts/fx_stills.py`:
   - **face-tracked crop**, never fixed coordinates: `portrait_crop(frame, matte,
     facebox, 600, 800, face_frac≈0.30-0.36)` for a 600x800 oval;
   - grayscale, CLAHE (clip 1.6, 8x8), blur sigma 1.0, scale to [0,1];
   - background inside the medallion = flat mid-tone: `c = c*matte + 0.62*(1-matte)`;
   - **gamma 0.75** (`c**0.75`) so skin reads light - without it the face goes muddy;
   - contour warp: `warp = GaussianBlur(c, sigma 10) * 14` (gentle; 40+ makes the lines
     swirl and the face unreadable);
   - line screen 1: `0.5+0.5*sin(2*pi*(y + warp)/5.0)`; line screen 2 (cross-hatch,
     30 degrees): `0.5+0.5*sin(2*pi*((0.866*y + 0.5*x) + warp)/4.5)`;
   - ink = `l1 < d*0.95  OR  (l2 < (d-0.55)*1.8 AND d > 0.55)` with `d = 1-c`;
   - paper `#ECEDE1`, ink `#303F34`; mask to the oval, 6 px oval rule, composite onto
     the note.
   - Render the oval at 2x and downscale with INTER_AREA, or IG compression turns the
     5 px line screen into moire.
3. Number: real metric (the original says "the number is real" - followers / students /
   revenue). Type-on as text in the engine.

## Sound
Measured on the music/SFX stem (demucs) of the original: onsets at 18.29, 18.38, 18.51, 18.64, 18.77 s - 5 hits ~0.12 s apart synced to the digits typing -> register/typewriter clicks.
Five clicks ~0.12 s apart, one per digit typed (register / typewriter clicks; `cash-register-success` works for the first).
Place each file with `hit(t, name, db)` from `shared.md` so its peak lands on the measured time.

## Validated layout
`scripts/fx_full_pages.py` draws the whole note from this spec (guilloche bands, corner
boxes, red serial, oval with rosette ring + microtext, live engraving, value panel,
testing: the medallion background must be **dark** (`c = c*matte + 0.30*(1-matte)`,
not mid-grey), and the original crops tighter (face about 0.40-0.42 of the oval
height) with more contrast than the 0.33 used in the prototype - raise both for a
closer match.

