"""Validate the effects-list-reel recipes on live frames of the source post."""
import sys, subprocess, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

SRC, OUT = sys.argv[1], sys.argv[2]
W, H = 1080, 1920
CREAM, INK = (227, 238, 244), (8, 8, 7)  # BGR of #F4EEE3, #070808


def frame_at(t):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-ss', str(t), '-i', SRC,
                          '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()


seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=f'{sys.argv[3]}/selfie_multiclass.tflite'),
    output_confidence_masks=True))


def matte(img):
    r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB)))
    bg = r.confidence_masks[0].numpy_view()  # class 0 = background
    a = 1.0 - bg
    return cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.2)


# ---- clean plate: per-pixel median of uncovered samples -------------------
times = [14.9, 15.0, 15.1, 16.9, 17.0, 20.0, 20.1, 20.2, 23.15, 23.25, 23.35, 12.1]
stack, cover = [], []
for t in times:
    f = frame_at(t); a = matte(f)
    stack.append(f.astype(np.float32))
    cover.append(cv2.dilate((a > 0.3).astype(np.uint8), np.ones((51, 51), np.uint8)))
stack, cover = np.array(stack), np.array(cover).astype(bool)
masked = np.where(cover[..., None], np.nan, stack)
plate = np.nanmedian(masked, axis=0)
hole = np.isnan(plate[..., 0]).astype(np.uint8)
plate = np.nan_to_num(plate).astype(np.uint8)
plate = cv2.inpaint(plate, hole * 255, 9, cv2.INPAINT_TELEA)

live = frame_at(15.0)
A = matte(live)
A3 = A[..., None]

# ---- 15 Rack focus: blur plate-filled room in linear light with a disc kernel
def disc(r):
    k = np.zeros((2 * r + 1, 2 * r + 1), np.float32); cv2.circle(k, (r, r), r, 1, -1); return k / k.sum()
Ad = cv2.dilate((A > 0.2).astype(np.float32), np.ones((25, 25), np.uint8))[..., None]
room = live * (1 - Ad) + plate * Ad
lin = (room / 255.0) ** 2.2
rack = (cv2.filter2D(lin, -1, disc(28)) ** (1 / 2.2)) * 255
rack = (rack * (1 - A3) + live * A3).astype(np.uint8)

# ---- 18 Dolly zoom (one frame at s=1.9) -----------------------------------
s, vx, vy = 1.9, 520, 420
M = np.float32([[s, 0, vx * (1 - s)], [0, s, vy * (1 - s)]])
dolly = cv2.warpAffine(plate, M, (W, H))
dolly = (dolly * (1 - A3) + live * A3).astype(np.uint8)

# ---- 17 Impact frame -------------------------------------------------------
g = cv2.cvtColor(live, cv2.COLOR_BGR2GRAY)
g = cv2.bilateralFilter(g, 9, 75, 75)
edges = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 15, 6)
ink = (edges == 0) | (g < 70)
hard = A > 0.5
pos = np.full((H, W, 3), CREAM, np.uint8)
rng = np.random.default_rng(3)
cx, cy = 560, 430
lines = np.zeros((H, W), np.uint8)
for _ in range(220):
    ang = rng.uniform(0, 2 * np.pi); w = rng.uniform(0.002, 0.012); r0 = 330
    pts = [(cx + r0 * np.cos(ang), cy + r0 * np.sin(ang)),
           (cx + 3000 * np.cos(ang - w), cy + 3000 * np.sin(ang - w)),
           (cx + 3000 * np.cos(ang + w), cy + 3000 * np.sin(ang + w))]
    cv2.fillPoly(lines, [np.int32(pts)], 255)
pos[(lines > 0) & ~hard] = INK
pos[hard & ink] = INK
txt = np.zeros((H, W), np.uint8)
cv2.putText(txt, 'IMPACT', (30, 1300), cv2.FONT_HERSHEY_DUPLEX, 7.2, 255, 40)
under_dark = (pos[..., 0] < 128)
pos[(txt > 0) & under_dark] = CREAM
pos[(txt > 0) & ~under_dark] = INK
neg = 255 - pos

# ---- 16 Banknote engraving (portrait crop) ---------------------------------
crop = cv2.cvtColor(live[180:1180, 190:890], cv2.COLOR_BGR2GRAY)
crop = cv2.createCLAHE(2.0, (8, 8)).apply(crop)
crop = cv2.GaussianBlur(crop, (0, 0), 1.5).astype(np.float32) / 255
yy, xx = np.mgrid[0:crop.shape[0], 0:crop.shape[1]].astype(np.float32)
warp = cv2.GaussianBlur(crop, (0, 0), 25) * 40
lines1 = 0.5 + 0.5 * np.sin(2 * np.pi * (yy + warp) / 7.0)
lines2 = 0.5 + 0.5 * np.sin(2 * np.pi * ((yy * 0.866 + xx * 0.5) + warp) / 6.0)
dark = 1 - crop
inkmask = (lines1 < dark * 0.95) | ((lines2 < (dark - 0.55) * 1.6) & (dark > 0.55))
eng = np.full(crop.shape + (3,), (225, 237, 236), np.uint8)  # #ECEDE1 BGR
eng[inkmask] = (52, 63, 48)  # #303F34 BGR

# ---- 19 Press front halftone -------------------------------------------------
gray = cv2.cvtColor(live[180:1180, 190:890], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
h, w = gray.shape; pitch = 9
Mr = cv2.getRotationMatrix2D((w / 2, h / 2), 45, 1.0)
rot = cv2.warpAffine(gray, Mr, (w, h), borderMode=cv2.BORDER_REFLECT)
ht = np.full((h, w), 255, np.uint8)
for y in range(0, h, pitch):
    for x in range(0, w, pitch):
        m = rot[y:y + pitch, x:x + pitch].mean()
        r = pitch / 2 * np.sqrt(max(0, 1 - m)) * 1.15
        if r > 0.4: cv2.circle(ht, (x + pitch // 2, y + pitch // 2), int(round(r)), 0, -1, cv2.LINE_AA)
ht = cv2.warpAffine(ht, cv2.invertAffineTransform(Mr), (w, h), borderValue=255)
half = np.dstack([np.where(ht < 128, 20, 218), np.where(ht < 128, 26, 232), np.where(ht < 128, 31, 239)]).astype(np.uint8)

# ---- 13 Blade slice -----------------------------------------------------------
P0, P1 = np.array([0, 1150.]), np.array([1080, 880.])
d = (P1 - P0) / np.linalg.norm(P1 - P0); n = np.array([-d[1], d[0]])
yy2, xx2 = np.mgrid[0:H, 0:W]
side = (xx2 - P0[0]) * n[0] + (yy2 - P0[1]) * n[1]
def shift(img, v):
    return cv2.warpAffine(img, np.float32([[1, 0, v[0]], [0, 1, v[1]]]), (W, H))
sl, gap = 70, 7
up = shift(live, -sl * d + gap * n * -1); lo = shift(live, sl * d + gap * n)
blade = np.zeros_like(live)
blade[side < -gap] = up[side < -gap]
blade[side > gap] = lo[side > gap]

# ---- contact sheet -------------------------------------------------------------
def th(img, label):
    im = cv2.resize(img, (360, 640)) if img.shape[0] != 640 else img
    if im.shape[:2] != (640, 360): im = cv2.resize(im, (360, 640))
    cv2.putText(im, label, (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
    return im
row1 = np.hstack([th(live, 'live'), th((np.dstack([A] * 3) * 255).astype(np.uint8), 'matte'),
                  th(plate, 'clean plate'), th(rack, '15 rack focus'), th(dolly, '18 dolly s=1.9')])
row2 = np.hstack([th(pos, '17 impact +'), th(neg, '17 impact -'), th(eng, '16 engraving'),
                  th(half, '19 halftone'), th(blade, '13 blade slice')])
cv2.imwrite(OUT, np.vstack([row1, row2]))
print('ok', OUT)
