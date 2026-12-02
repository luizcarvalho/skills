"""Synthesised SFX + ~81 BPM bass-heavy bed, placed on the effect frames; mixed under the VO."""
import numpy as np, soundfile as sf, os
from scipy.signal import butter, sosfilt
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000; FPS = 30
vo, _ = sf.read(f'{B}/vo.wav'); DUR = len(vo) / SR
N = int(DUR * SR); rng = np.random.default_rng(3)
t_ = lambda d: np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def env(n, a, d): e = np.exp(-np.arange(n) / (d * SR)); k = int(a * SR); e[:k] *= np.linspace(0, 1, k) if k else 1; return e
def norm(x): return x / (np.abs(x).max() + 1e-9)

def click(): x = t_(0.03); return norm(np.sin(2 * np.pi * 3200 * x) * env(len(x), 0, 0.004) + hp(rng.normal(0, 1, len(x)), 2000) * env(len(x), 0, 0.002))
def key(): x = t_(0.05); return norm(bp(rng.normal(0, 1, len(x)), 1500, 6000) * env(len(x), 0, 0.008) + 0.5 * np.sin(2 * np.pi * 180 * x) * env(len(x), 0, 0.01))
def pop(f0=700, f1=280): x = t_(0.09); ph = 2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(x))) / SR; return norm(np.sin(ph) * env(len(x), 0.002, 0.025))
def thud(): x = t_(0.25); ph = 2 * np.pi * np.cumsum(np.geomspace(140, 45, len(x))) / SR; return norm(np.sin(ph) * env(len(x), 0.002, 0.06) + 0.3 * lp(rng.normal(0, 1, len(x)), 800) * env(len(x), 0, 0.02))
def ding(f=1568): x = t_(0.9); return norm((np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * f * 2.01 * x) + 0.25 * np.sin(2 * np.pi * f * 3.02 * x)) * env(len(x), 0.003, 0.22))
def whoosh(d=0.45, lo=300, hi=4000, rise=False):
    x = rng.normal(0, 1, int(d * SR)); n = len(x); out = np.zeros(n); k = 8
    for j in range(k):   # moving band, crossfaded in k chunks
        u = j / (k - 1); u = u if rise else 1 - abs(2 * u - 1) * 0.6
        c = lo * (hi / lo) ** u
        seg = bp(x, c * 0.6, min(c * 1.6, SR / 2 - 100))
        w = np.exp(-0.5 * ((np.arange(n) / n - j / (k - 1)) / (0.6 / k)) ** 2)
        out += seg * w
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** (1.5 if not rise else 0.6)
    if rise: e = np.linspace(0, 1, n) ** 2.5
    return norm(out * e)
def impact():
    x = t_(1.2); ph = 2 * np.pi * np.cumsum(np.geomspace(150, 38, len(x))) / SR
    body = np.tanh(2.5 * np.sin(ph)) * env(len(x), 0.002, 0.35)
    crack = lp(rng.normal(0, 1, len(x)), 2500) * env(len(x), 0, 0.03)
    return norm(body + 0.6 * crack)
def shing():
    x = t_(0.8); s = sum(np.sin(2 * np.pi * f * x + rng.uniform(0, 6)) / (1 + q) for q, f in enumerate([3150, 4720, 6010, 7340, 8890]))
    return norm(s * env(len(x), 0.001, 0.18) + 0.6 * hp(rng.normal(0, 1, len(x)), 5000) * env(len(x), 0, 0.03))
def glitch(d=0.25):
    n = int(d * SR); x = np.zeros(n); p = 0
    while p < n:
        L = int(rng.uniform(0.008, 0.03) * SR); f = rng.choice([220, 440, 880, 1760, 3520])
        seg = np.sign(np.sin(2 * np.pi * f * np.arange(L) / SR)) * rng.uniform(.3, 1)
        x[p:p + L] = seg[:max(0, min(L, n - p))]; p += L + int(rng.uniform(0, .01) * SR)
    return norm(np.round(x * 6) / 6 * np.linspace(1, .4, n))
def scratch(d=0.7):
    x = bp(rng.normal(0, 1, int(d * SR)), 1800, 7000); n = len(x)
    am = np.clip(np.interp(np.arange(n), np.linspace(0, n, 30), rng.uniform(0, 1, 30)), 0, 1) ** 2
    return norm(x * am * np.sin(np.pi * np.linspace(0, 1, n)) ** .3)
def rip(d=0.32):
    n = int(d * SR); g = np.zeros(n)
    for _ in range(260): p = int(rng.uniform(0, n - 400)); g[p:p + 400] += rng.normal(0, 1, 400) * np.hanning(400) * rng.uniform(.2, 1)
    return norm(bp(g, 900, 6000) + 0.4 * lp(rng.normal(0, 1, n), 500) * np.linspace(1, 0, n))
def clunk(): return norm(thud() * 1.0 + 0.6 * np.pad(click(), (0, int(.25 * SR) - len(click()))))

mix = np.zeros(N)
import json
SCH = json.load(open(f'{B}/schedule.json'))
NEW = {k: s0 for k, s0, e0 in SCH['fx']}
# SFX below are written as frames of the reference cut (effect starts OLD); they are remapped onto the current schedule
OLD = {'02': 0, '03': 37, '04': 73, '05': 109, '06': 140, '07': 170, '08': 206, '09': 242, '10': 272, '11': 384, '12': 413,
       '13': 439, '14': 475, '15': 505, '16': 534, '17': 556, '18': 580, '19': 628, '20': 663}
def remap(fr):
    k = max((kk for kk in OLD if OLD[kk] <= fr), key=lambda kk: OLD[kk])
    return NEW[k] + (fr - OLD[k])
def hit(frame, x, db):
    p = int(remap(frame) / FPS * SR); g = 10 ** (db / 20); e = min(N, p + len(x))
    if p < N: mix[p:e] += x[:e - p] * g

# ---- 02 Live cursor
hit(5, click(), -20); hit(10, click(), -22); hit(10, whoosh(.18, 400, 2500), -28); hit(15, whoosh(.25, 400, 2500), -28)
# ---- 03 Clone row
hit(37, whoosh(.35, 200, 3000), -20); hit(67, whoosh(.25, 300, 4000), -24)
# ---- 04 Day dial (sweep + ticks)
hit(73, whoosh(.3, 500, 6000), -22)
for q in range(8): hit(74 + q, click(), -30)
hit(100, whoosh(.3, 500, 6000), -24)
# ---- 05 Predict keys
hit(109, whoosh(.2, 300, 2000), -28)
for q in range(12): hit(113 + 2 * q, key(), -22)
hit(136, ding(1760), -26)
# ---- 06 Orbit ring
hit(140, whoosh(.6, 200, 5000, rise=False), -20)
# ---- 07 Code body
hit(170, glitch(.18), -26); hit(200, glitch(.15), -28)
# ---- 08 Post wall
hit(206, whoosh(.2, 300, 3000), -24)
for q in range(14): hit(209 + q * 1.2, pop(1200 + 40 * q, 900), -32)
hit(226, ding(2093), -30)
# ---- 09 Letter dive
hit(242, whoosh(.15, 800, 5000), -24)
for q in range(5): hit(245 + q * 1.4, key(), -22)
hit(254, whoosh(.35, 200, 6000, rise=True), -20); hit(263, thud(), -22)
# ---- 10 Comment drop + CTA
hit(272, pop(500, 300), -24)
for q in range(4): hit(274 + q, pop(900, 600), -26)
for q in range(4): hit(291 + q, thud(), -26)
hit(299, ding(1319), -22)
for t0 in SCH['cta']: hit(t0, pop(800, 500), -26)
hit(SCH['footer'], click(), -24)
# ---- 11 Layer explode
hit(384, whoosh(.3, 150, 4000), -18); hit(391, whoosh(.5, 300, 6000), -22); hit(405, whoosh(.3, 4000, 300), -20)
# ---- 12 Sketch words
hit(414, scratch(.25), -26); hit(422, scratch(.35), -26); hit(431, scratch(.15), -28)
# ---- 13 Blade slice
hit(450, shing(), -18); hit(462, thud(), -24)
# ---- 14 Head stack
for q, fr in enumerate((479, 481, 484, 478, 480, 482, 484, 486)): hit(fr, thud(), -26 if q < 3 else -30)
hit(495, whoosh(.3, 400, 3000), -24)
for q in range(5): hit(497 + q, key(), -30)
# ---- 15 Rack focus
hit(509, whoosh(.8, 150, 1200, rise=True), -26)
# ---- 16 Banknote (digits)
for q in range(5): hit(535 + 2.4 * q, click(), -18)
hit(547, ding(2637), -26)
# ---- 17 Impact frame (bass hits on the red negative frames)
for fr in (557, 561, 572): hit(fr, impact(), -12)
# ---- 18 Dolly zoom
hit(590, whoosh(1.0, 150, 5000, rise=True), -18)
# ---- 19 Press front
hit(628, clunk(), -14); hit(628, click(), -18)
# ---- 20 Paper tear
hit(668, rip(.35), -20)   # after the word "tear", quieter, so the word stays clear

# ---- music bed: ~81 BPM, bass heavy
bpm = 81; beat = 60 / bpm; bed = np.zeros(N); tt = np.arange(N) / SR
def kick(): x = t_(.4); ph = 2 * np.pi * np.cumsum(np.geomspace(110, 42, len(x))) / SR; return np.sin(ph) * env(len(x), .001, .12)
def hat(): x = t_(.06); return hp(rng.normal(0, 1, len(x)), 7000) * env(len(x), 0, .012)
ST = {k: s0 / FPS for k, s0, e0 in SCH['fx']}
start = ST['04'] - 0.13       # bed enters just before Day dial, as in the reference (2.3 s there)
b0 = start
roots = [55.0, 43.65, 65.41, 49.0]   # A1 F1 C2 G1
q = 0
while b0 < DUR:
    p = int(b0 * SR)
    def add(x, g):
        e = min(N, p + len(x)); bed[p:e] += x[:e - p] * g
    add(kick(), .9)
    ph = int((b0 + beat / 2) * SR)
    h = hat(); e = min(N, ph + len(h)); bed[ph:e] += h[:e - ph] * .25
    f = roots[(q // 4) % 4]; x = t_(beat * .95)
    bass = np.tanh(1.8 * (np.sin(2 * np.pi * f * x) + .4 * np.sin(2 * np.pi * 2 * f * x))) * env(len(x), .01, beat * .8)
    add(bass, .55)
    if q % 2 == 1:
        x = t_(.25); ch = sum(np.sin(2 * np.pi * f * m * x) for m in (4, 5, 6)) * env(len(x), .002, .08); add(lp(ch, 3000), .12)
    b0 += beat; q += 1
# level curve: enters 2.3, drops out under the CTA (9.9-12.0 s), peaks under Impact/Dolly (18.5-21.0), fades at the end
c0, c1 = SCH['cta'][0] / FPS - .2, ST['11'] - .15; p0, p1 = ST['17'] - .2, ST['19'] - .1
cur = np.interp(tt, [0, start, start + .01, c0, c0 + .2, c1, c1 + .15, p0, p0 + .2, p1, p1 + .6, DUR - .5, DUR],
                    [0, 0, .75, .75, .12, .12, .8, .8, 1.0, 1.0, .8, .8, 0])
bed *= cur
# ---- final mix
v = np.pad(vo, (0, N - len(vo)))
vrms = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)); v = v * (0.18 / vrms)
brms = np.sqrt(np.mean(bed[int((start + .5) * SR):int(c0 * SR)] ** 2)); bed = bed * (0.18 * 10 ** (-9 / 20) / brms)
out = v + bed + mix * 0.9
out = np.tanh(out * 1.1) / 1.1
out = out / max(1.0, np.abs(out).max() / 0.95)
sf.write(f'{B}/out/mix.wav', np.stack([out, out], 1), SR)
sf.write(f'{B}/out/sfx_music_only.wav', np.stack([bed + mix * .9] * 2, 1), SR)
print('mix ok', round(DUR, 2))
