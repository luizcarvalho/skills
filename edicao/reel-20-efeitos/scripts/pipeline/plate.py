"""Clean plate from frontal moments all over the raw take (he sits in different spots, so the median sees the wall behind him)."""
import json, subprocess, numpy as np, cv2, mediapipe as mp, os
from mediapipe.tasks.python import vision, BaseOptions
B = os.path.dirname(os.path.abspath(__file__)); MD = os.path.expanduser('~/.cache/fx-models'); W, H = 1080, 1920
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=f'{MD}/selfie_multiclass.tflite'), output_confidence_masks=True))
d = json.load(open(f'{B}/facescan.json'))
ts = [r['t'] for r in d if 'yaw' in r and abs(r['yaw']) < 12][::5]
frs, cov = [], []
for t in ts:
    raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', os.environ.get('VIDEO', f'{B}/video.mp4'), '-frames:v', '1', '-vf', 'scale=1080:1920',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    im = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
    a = 1 - seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(im))).confidence_masks[0].numpy_view()
    frs.append(im); cov.append(cv2.dilate((a > .25).astype(np.uint8), np.ones((61, 61), np.uint8)).astype(bool))
frs = np.array(frs); cov = np.array(cov); print('frames', len(frs))
plate = np.zeros((H, W, 3), np.float32)
for y in range(0, H, 160):
    st = frs[:, y:y + 160].astype(np.float32); st[cov[:, y:y + 160]] = np.nan
    with np.errstate(all='ignore'): plate[y:y + 160] = np.nanmedian(st, 0)
hole = np.isnan(plate[..., 0]).astype(np.uint8) * 255; print('hole px', int(hole.sum() / 255))
plate = cv2.inpaint(np.nan_to_num(plate).astype(np.uint8), hole, 9, cv2.INPAINT_TELEA)
cv2.imwrite(f'{B}/plate.png', cv2.cvtColor(plate, cv2.COLOR_RGB2BGR))
