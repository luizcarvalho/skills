# Shared toolkit

Every effect file assumes these shared layers exist. Build them once per A-roll clip.
Work at the delivery size, 1080x1920 at 30 fps. Store everything as PNG sequences
(`frames/%05d.png`, `matte/%05d.png` and so on) so any engine (seek(t) HTML, Remotion,
ffmpeg, Python) can composite them.

## 0. Environment

Installed on this machine (2026-12-01): `~/.venvs/fx` with CPU torch, demucs,
mediapipe 1.2.3 (Tasks API), opencv, scipy, soundfile, numpy, pillow. Models in
`~/.cache/fx-models/`: `selfie_multiclass.tflite` (person matte) and
`face_landmarker.task` (face box / landmarks). Recreate with:

```bash
python3 -m venv ~/.venvs/fx
~/.venvs/fx/bin/pip install --index-url https://download.pytorch.org/whl/cpu torch torchaudio
~/.venvs/fx/bin/pip install demucs soundfile opencv-python-headless numpy pillow scipy mediapipe
mkdir -p ~/.cache/fx-models && cd ~/.cache/fx-models
curl -sSLO https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite
curl -sSLO https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task
# (rename the first to selfie_multiclass.tflite, or pass the path)
# optional upgrades: RobustVideoMatting (stabler hair edges), Depth-Anything-V2 (parallax)
```

Working, tested reference code: `scripts/fx_stills.py` (matte, face box,
`portrait_crop`, Impact frame, Banknote engraving, halftone) and
`scripts/fx_plate_rack_dolly_blade.py` (clean plate, Rack focus, Dolly zoom, Blade
slice). Run with `~/.venvs/fx/bin/python -I script.py <video> <out.jpg> ~/.cache/fx-models`.

## 1. Extract frames

```bash
ffmpeg -i aroll.mp4 -vf "scale=1080:1920,fps=30" frames/%05d.png
ffmpeg -i aroll.mp4 -vn -c:a pcm_s16le aroll.wav
```

## 2. Word timestamps (cue table)

Use faster-whisper large-v3 on the GPU (`~/.venvs/whisper`, needs
`LD_LIBRARY_PATH=$NV/cublas/lib:$NV/cudnn/lib:/usr/lib/wsl/lib`, NV = venv
site-packages/nvidia). `word_timestamps=True`. Convert to a cue table:
`effect_start = start of the first word of its name`, `effect_end = start of the next
effect's name minus about 2 frames`. Effects hit **on the first syllable**.

## 3. Person matte (alpha of the man) - the backbone

Needed by: 02, 03, 04, 06, 07, 11, 12, 13 (optional), 14 (occlusion), 15, 18, 19.

- Best: RobustVideoMatting (`rvm_mobilenetv3`, downsample_ratio 0.25 for 1080p) - stable
  edges, keeps the cap brim and hair.
- Good enough (tested here): MediaPipe Tasks `ImageSegmenter` with
  `selfie_multiclass.tflite`, `output_confidence_masks=True`; alpha =
  `1 - confidence_masks[0]` (class 0 is background), then temporal smoothing
  `alpha_t = 0.6*alpha_t + 0.4*alpha_{t-1}` and `cv2.GaussianBlur(alpha,(0,0),1.2)`.
  It is soft around hands; fine for everything except Clone row and Rack focus edges.
- rembg (`u2net_human_seg`) per frame is slow but crisp; smooth it the same way.

Save as 8-bit grayscale PNG `matte/%05d.png`. Also save `matte_hard` (threshold 0.5,
dilated 2 px) for effects that need a crisp silhouette (Code body text fill, Impact
frame).

## 4. Clean plate (the room without the man)

Needed by: 15 Rack focus, 18 Dolly zoom, 11 Layer explode (ROOM sheet), 03 Clone row.

The camera is locked, so: for every pixel take the temporal **median of the frames where
that pixel is NOT covered by the matte** (dilate the matte 25 px first). Pixels the man
never uncovers (the torso centre) get filled with `cv2.inpaint(..., cv2.INPAINT_TELEA)`
or a generative fill - nobody sees them sharply because these effects blur or scale
the plate. One still image, `plate.png`.

Tested: `np.nanmedian` over about 12 frames with the matte dilated 51 px works for the
walls and ceiling; the centre hole (torso) comes out as Telea smears, which Rack focus
hides completely and Dolly zoom hides only if the vanishing point is inside the head.
Use frames **without burned-in overlays** - a frame with captions leaked caption text
into the test plate.

## 4b. Face box and `portrait_crop`

MediaPipe `FaceLandmarker` -> min/max of the 478 landmarks = forehead-to-chin box
`(x0, y0, x1, y1)`. Full-screen portrait looks (Impact frame, Banknote, Press front) are
framed by face size, not fixed coordinates:

```python
def portrait_crop(im, A, fb, out_w, out_h, face_frac):
    x0, y0, x1, y1 = fb; fh = y1 - y0; s = face_frac * out_h / fh
    cx = (x0 + x1) / 2; top = y0 - 0.55 * fh          # include the cap
    M = np.float32([[s, 0, out_w/2 - s*cx], [0, s, -s*top + 0.04*out_h]])
    return (cv2.warpAffine(im, M, (out_w, out_h), borderMode=cv2.BORDER_REPLICATE),
            cv2.warpAffine(A, M, (out_w, out_h)), M)
```

face_frac: Impact frame 0.34, Banknote oval 0.30-0.36, Press front photo 0.40.

## 5. Head / face track

Needed by: 04 Day dial (hub centre), 06 Orbit ring (ring centre + tilt), 14 Head stack
(stack anchor on the cap), 02 Live cursor (bounding box), 13 Blade slice (cut through the
mouth line).

MediaPipe Face Landmarker per frame -> per-frame
`{cx, cy}` (midpoint between the eyes), `crown_y` (top of the cap = top of the matte
column above the face, scan the matte upward from the forehead landmark), `roll`
(angle of the eye line), `scale` (inter-ocular distance). Smooth with a One-Euro filter
(min_cutoff 1.0, beta 0.02) or a centred 5-frame moving average. Save `track.json`.

## 6. Layer order convention

From back to front: `ROOM (plate or live frame)` -> `BEHIND layer (dial, code, paper,
clones, ring back half)` -> `ME (frame * matte)` -> `FRONT layer (ring front half,
keyboard, tiles, cursor)` -> `captions` -> `Running list panel` -> `full-screen
takeovers` (cover everything, including the panel).

## 7. SFX placement

The author's own code (visible in Code body) places every sound so its **peak** lands on
the hit frame:

```python
PEAK = {"airy-short-whoosh": 0.62, "hf-whoosh": 0.59, "mouse-click": 0.04,
        "record-scratch-stop": 0.07, "camera-shutter": 0.33, "hf-impact-bass-2": 0.13,
        "short-shutter-click": 0.15, "pen-turn-click": 0.47, "hf-pop": 0.12, "tick": 0.01,
        "hf-impact-bass-1": 0.07, "tv-switch-off-noise": 0.18, "hf-whoosh-cinematic": 2.54,
        "sharp-bass-riser": 0.86, "cash-register-success": 0.166, "hf-typing": 0.45,
        "light-clock-tick": 0.3}
def hit(t, name, db):
    """an SFX placed so its PEAK lands on t"""
    return (round(max(0.0, t - PEAK.get(name, 0.0)), 3), name, db)
```

Measure `PEAK` for your own files: `argmax(abs(samples))/sr`. The library also lists
"synthetic-bubble-pop", "clean-ding", "taiko-hit".

**What the published audio actually does** (measured by splitting the original with
`demucs --two-stems=vocals` and running onset detection on `no_vocals.wav`; full data
in `timeline.json` -> `audio`):

- Every effect has its own SFX onsets, listed with times and spectral character in each
  effect file's **Sound** section. Exact sample files are not identifiable, but the
  character (click / tick / whoosh / bass impact / rip) and the times are measured.
- VO and the music+SFX stem sit at the same loudness (both about -19 dB RMS overall).
- Music bed: bass-heavy (almost all energy < 200 Hz), about 81 BPM (162 double-time).
  0-2.3 s only SFX; bed enters on Day dial (2.3 s); dip 4.5-5.5 s; full 6.0-10.0 s;
  **drops out 10.5-12.1 s under the CTA** ("to get access to these plus 40 more
  effects"); back at 12.5 s; dip at 15.0 s (Blade slice); builds to its peak (-13 dB
  RMS) 19.0-21.5 s (Impact frame, Dolly zoom, Press front); falls off to the end.
- The strings "8.84 drop" and "silent gap (16.0-16.5)" visible in the Code body text
  come from an earlier cut of the author's script; the published mix has its gap at
  10.5-12.1 s instead. Follow the measured curve above.
- Mix targets that reproduce it: the bed is **loud** - only about 0-4 dB under the VO in
  the busy sections (it does not mask speech because it lives below 200 Hz; high-pass
  nothing, low-pass the bed at about 2 kHz if your track is brighter). Short SFX peak
  at about the VO level; the Impact hits peak above it. Mute the bed under the CTA.

## 8. Render / encode

```bash
ffmpeg -framerate 30 -i out/%05d.png -i mix.wav -c:v libx264 -pix_fmt yuv420p \
  -crf 16 -preset slow -c:a aac -b:a 192k -movflags +faststart final.mp4
```

## 9. Easing vocabulary used across the reel

- `snap-in`: 4-6 frames, cubic-bezier(0.2, 0.9, 0.2, 1) with 3-5 % overshoot.
- `whip-out`: 3-4 frames, ease-in cubic + directional motion blur (smear 40-80 px).
- `slide-pill`: 3 frames ease-in-out (the Running-list highlight).
- Motion blur on anything that moves faster than ~40 px/frame: render 4-8 sub-frames
  and average, or `cv2.filter2D` with a line kernel along the velocity.
