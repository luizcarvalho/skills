"""Per-frame person matte (half res, uint8), face box (smoothed per take), and a clean plate."""
import json, subprocess, numpy as np, cv2, mediapipe as mp, os
from mediapipe.tasks.python import vision, BaseOptions
B = os.path.dirname(os.path.abspath(__file__)); MD = os.path.expanduser('~/.cache/fx-models')
W, H = 1080, 1920
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=f'{MD}/selfie_multiclass.tflite'), output_confidence_masks=True))
face = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=f'{MD}/face_landmarker.task'), num_faces=1))
raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', f'{B}/base.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
N = len(fr); cuts = json.load(open(f'{B}/edit.json'))['cut_frames']
mattes = np.zeros((N, H // 2, W // 2), np.uint8); boxes = []
for i in range(N):
    im = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(fr[i]))
    a = 1 - seg.segment(im).confidence_masks[0].numpy_view()
    mattes[i] = (cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)
    r = face.detect(im).face_landmarks
    if r:
        xs = np.array([p.x for p in r[0]]) * W; ys = np.array([p.y for p in r[0]]) * H
        boxes.append([xs.min(), ys.min(), xs.max(), ys.max()])
    else: boxes.append(None)
np.save(f'{B}/mattes.npy', mattes); json.dump(boxes, open(f'{B}/faces_raw.json','w'))
