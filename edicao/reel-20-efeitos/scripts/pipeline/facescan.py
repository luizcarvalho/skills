"""Scan the whole raw take at 15 fps: face present, yaw/pitch (deg), jawOpen, plus audio RMS -> facescan.json"""
import subprocess, json, numpy as np, cv2, mediapipe as mp, os, sys
from mediapipe.tasks.python import vision, BaseOptions
D = os.path.dirname(os.path.abspath(__file__)); SRC = os.environ.get('VIDEO', D + '/video.mp4'); MD = os.path.expanduser('~/.cache/fx-models')
FPS = 15; W, H = 540, 960
fl = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=f'{MD}/face_landmarker.task'), num_faces=1,
    output_face_blendshapes=True, output_facial_transformation_matrixes=True, running_mode=vision.RunningMode.VIDEO))
p = subprocess.Popen(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', SRC, '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
out = []; i = 0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    im = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    r = fl.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(im)), int(i * 1000 / FPS))
    rec = {'t': round(i / FPS, 3)}
    if r.face_landmarks:
        M = np.array(r.facial_transformation_matrixes[0])[:3, :3]
        yaw = np.degrees(np.arctan2(-M[2, 0], np.hypot(M[2, 1], M[2, 2]))); pitch = np.degrees(np.arctan2(M[2, 1], M[2, 2]))
        bs = {c.category_name: c.score for c in r.face_blendshapes[0]}
        lm = r.face_landmarks[0]
        rec.update(yaw=round(float(yaw), 1), pitch=round(float(pitch), 1), jaw=round(bs['jawOpen'], 3),
                   cx=round(np.mean([q.x for q in lm]), 3), cy=round(np.mean([q.y for q in lm]), 3))
    out.append(rec); i += 1
json.dump(out, open(D + '/facescan.json', 'w'))
print('frames', i, 'faces', sum('yaw' in r for r in out))
