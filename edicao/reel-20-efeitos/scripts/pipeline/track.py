"""Head track for every frame: matte-based estimate (works in profile), calibrated per take with landmark boxes."""
import numpy as np, json
m = np.load('mattes.npy'); raw = json.load(open('faces_raw.json')); cuts = json.load(open('edit.json'))['cut_frames']
FH = 360.0
def est(i):
    a = m[i] > 128; rows = np.where(a.any(1))[0]; crown = rows.min() * 2
    y0 = crown + 200; y1 = y0 + FH
    band = a[int(y0 / 2):int(y1 / 2)]; ys, xs = np.nonzero(band)
    cx = xs.mean() * 2 if len(xs) else 540
    return np.array([cx - 160, y0, cx + 160, y1, crown], float)
E = np.array([est(i) for i in range(len(m))])
out = np.zeros((len(m), 5))
for k in range(len(cuts) - 1):
    s, e = cuts[k], cuts[k + 1]
    det = [i for i in range(s, e) if raw[i]]
    off = np.median([np.array(raw[i]) - E[i, :4] for i in det], 0) if len(det) > 0.5 * (e - s) else np.array([60., -50., 90., -70.])  # profile takes: landmarks unreliable, measured offset
    blk = E[s:e].copy(); blk[:, :4] += off
    for c in range(5):
        v = np.pad(blk[:, c], 3, mode='edge'); blk[:, c] = np.convolve(v, np.ones(7) / 7, 'valid')
    out[s:e] = blk
    print(k, len(det), 'offset', off.round())
np.save('faces.npy', out)   # x0,y0,x1,y1,crown
