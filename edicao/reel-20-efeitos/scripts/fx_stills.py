"""Validated stills for effects-list-reel: Impact frame (17), Banknote engraving (16), Press-front halftone (19).
Usage: ~/.venvs/fx/bin/python -I fx_stills.py <video> <out.jpg> ~/.cache/fx-models
Test frame is t=15.0 s of the source post; change frame_at(...) for your own clip, and loop over frames for video."""
import sys, subprocess, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
SRC, OUT, MD = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 1080, 1920
CREAM, INK = (227, 238, 244), (8, 8, 7)
def frame_at(t):
    raw = subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-ss',str(t),'-i',SRC,'-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(H,W,3).copy()
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=f'{MD}/selfie_multiclass.tflite'),output_confidence_masks=True))
face = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=f'{MD}/face_landmarker.task'),num_faces=1))
mpimg = lambda im: mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
def matte(im):
    return cv2.GaussianBlur((1.0-seg.segment(mpimg(im)).confidence_masks[0].numpy_view()).astype(np.float32),(0,0),1.2)
def facebox(im):
    lm = face.detect(mpimg(im)).face_landmarks[0]
    xs = np.array([p.x for p in lm])*W; ys = np.array([p.y for p in lm])*H
    return xs.min(), ys.min(), xs.max(), ys.max()   # forehead..chin box
def portrait_crop(im, A, fb, out_w, out_h, face_frac):
    """scale+translate so the face box height = face_frac*out_h, face centred, cap top near top."""
    x0,y0,x1,y1 = fb; fh = y1-y0; s = face_frac*out_h/fh
    cx = (x0+x1)/2; top = y0-0.55*fh   # include the cap
    M = np.float32([[s,0,out_w/2-s*cx],[0,s,-s*top+0.04*out_h]])
    return cv2.warpAffine(im,M,(out_w,out_h),borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(A,M,(out_w,out_h)), M

live = frame_at(15.0); A = matte(live); fb = facebox(live)

# ---- 17 Impact frame: punch-in, solid hoodie, lines masked by silhouette ----
img, a, M = portrait_crop(live, A, fb, W, H, 0.34)
hard = a > 0.5
g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
for _ in range(2): g = cv2.bilateralFilter(g, 9, 60, 60)
edges = cv2.adaptiveThreshold(g,255,cv2.ADAPTIVE_THRESH_MEAN_C,cv2.THRESH_BINARY,21,9)==0
edges = cv2.morphologyEx(edges.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8)).astype(bool)
ink = edges | (g < 60)
fy1 = M[1,1]*fb[3]+M[1,2]   # chin y in crop
body = hard & (np.mgrid[0:H,0:W][0] > fy1+30)
fcx = M[0,0]*(fb[0]+fb[2])/2+M[0,2]; fcy = M[1,1]*(fb[1]+fb[3])/2+M[1,2]
rng = np.random.default_rng(3); lines = np.zeros((H,W),np.uint8)
for _ in range(240):
    ang = rng.uniform(0,2*np.pi); w = rng.uniform(0.002,0.011); r0 = rng.uniform(150,260)
    pts=[(fcx+r0*np.cos(ang),fcy+r0*np.sin(ang)),(fcx+3000*np.cos(ang-w),fcy+3000*np.sin(ang-w)),(fcx+3000*np.cos(ang+w),fcy+3000*np.sin(ang+w))]
    cv2.fillPoly(lines,[np.int32(pts)],255)
halo = cv2.dilate(hard.astype(np.uint8),np.ones((41,41),np.uint8)).astype(bool)
pos = np.full((H,W,3),CREAM,np.uint8)
pos[(lines>0)&~halo] = INK
pos[hard & ink] = INK
pos[body] = INK
cv2.drawContours(pos, cv2.findContours(hard.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0], -1, INK, 5)
txt = np.zeros((H,W),np.uint8)
(tw,th),_ = cv2.getTextSize('IMPACT',cv2.FONT_HERSHEY_DUPLEX,7.0,42)
cv2.putText(txt,'IMPACT',((W-tw)//2,1330),cv2.FONT_HERSHEY_DUPLEX,7.0,255,42)
dark = pos[...,0] < 128
pos[(txt>0)&dark] = CREAM; pos[(txt>0)&~dark] = INK
neg = 255-pos

# ---- 16 Banknote engraving, oval portrait from face-tracked crop ----------
OW, OH = 600, 800
img, a, _ = portrait_crop(live, A, fb, OW, OH, 0.30)
c = cv2.createCLAHE(1.6,(8,8)).apply(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY))
c = cv2.GaussianBlur(c,(0,0),1.0).astype(np.float32)/255
c = c*a + 0.62*(1-a)                       # flat mid-tone ground behind him, like the medallion
c = np.clip(c,0,1)**0.75                    # lift mid-tones so skin reads light
yy,xx = np.mgrid[0:OH,0:OW].astype(np.float32)
warp = cv2.GaussianBlur(c,(0,0),10)*14     # gentle: lines bend with the forms, do not swirl
l1 = 0.5+0.5*np.sin(2*np.pi*(yy+warp)/5.0)
l2 = 0.5+0.5*np.sin(2*np.pi*((yy*0.866+xx*0.5)+warp)/4.5)
d = 1-c
inkm = (l1 < d*0.95) | ((l2 < (d-0.55)*1.8) & (d>0.55))
eng = np.full((OH,OW,3),(225,237,236),np.uint8); eng[inkm] = (52,63,48)
oval = np.zeros((OH,OW),np.uint8); cv2.ellipse(oval,(OW//2,OH//2),(OW//2-20,OH//2-20),0,0,360,255,-1)
eng[oval==0] = (225,237,236)
cv2.ellipse(eng,(OW//2,OH//2),(OW//2-20,OH//2-20),0,0,360,(52,63,48),6)

# ---- 19 halftone on a rotated lattice (no image rotation) -----------------
PW, PH, p = 580, 880, 9
img,_,_ = portrait_crop(live, A, fb, PW, PH, 0.40)
gray = cv2.GaussianBlur(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY),(0,0),p/3).astype(np.float32)/255
gray = np.clip((gray-0.08)/0.85,0,1)
ht = np.full((PH,PW),255,np.uint8)
ang = np.deg2rad(45); u = np.array([np.cos(ang),np.sin(ang)])*p; v = np.array([-np.sin(ang),np.cos(ang)])*p
R = int(np.hypot(PW,PH)/p)+2
for i in range(-R,R):
    for j in range(-R,R):
        x,y = PW/2+i*u[0]+j*v[0], PH/2+i*u[1]+j*v[1]
        if -p<x<PW+p and -p<y<PH+p:
            m = gray[int(np.clip(y,0,PH-1)),int(np.clip(x,0,PW-1))]
            r = p/2*np.sqrt(1-m)*1.2
            if r>0.5: cv2.circle(ht,(int(round(x*4)),int(round(y*4))),int(round(r*4)),0,-1,cv2.LINE_AA,shift=2)
half = np.dstack([np.where(ht<128,20,218),np.where(ht<128,26,232),np.where(ht<128,31,239)]).astype(np.uint8)

def th(img,label):
    im = cv2.resize(img,(360,640)); cv2.putText(im,label,(8,28),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,200,255),2); return im
cv2.imwrite(OUT,np.hstack([th(pos,'17 impact +'),th(neg,'17 impact -'),th(eng,'16 engraving'),th(half,'19 halftone')]))
print('face box',[round(v) for v in fb])
