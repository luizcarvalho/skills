# 00 - Hook caption (opening title)

Not one of the 20 effects, but it is on screen for the first 2 s of the post.

## Original timing
0.00-1.95 s (frames 0-58). On from frame 0, cut off (no fade) at about frame 58,
right as Day dial's wipe is about to start / Clone row is on screen.

## Look
(All coordinates measured on full-resolution 1080x1920 frames.)
- Position: centred at x about 697 (the area right of the Running-list panel).
- Line 1: "Doors open again in 24 hours!" - white bold sans (Inter Bold about 52 px), no
  box, 3 px black outline plus a soft black drop shadow (0, 2 px, blur 6, 60 %). Text
  spans about x 375-1035, baseline about y 345.
- Lines 2-4: "20 video effects" / "in 20 seconds," / "built by Claude" - black Inter
  ExtraBold about 66 px, each line in its own white rounded rectangle (radius about
  12 px). The three boxes together occupy x 432-963 (widest line 531 px) and y 398-672,
  i.e. a line pitch of about 91 px - boxes touch / overlap slightly (the IG "classic"
  caption style). Box width hugs each line.
- It sits above the man's head and above the Live cursor's selection box.

## Motion
Static. No entrance animation (it is there on frame 0, so the thumbnail carries it).
Exit: hard cut.

## Build recipe
Plain HTML/CSS overlay or ASS subtitle with `BorderStyle=3` (opaque box) for lines 2-4
and `BorderStyle=1, Outline=3, Shadow=2` for line 1. Keep it inside the 4:5 safe area
(y 285-1635 would be ideal; the original ignores this for line 1 - it is fine on Reels).

## Sound
None.

