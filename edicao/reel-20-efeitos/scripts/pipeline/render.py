"""Effects-list reel for Luiz Carvalho - the 20 effects of the effects-list-reel skill,
re-coloured to the Luiz Carvalho palette (red #FB0101, black, white) and laid out for this take.
Usage: ~/.venvs/fx/bin/python -I render.py [first last]   (renders frames to out/fx.mp4 or a test strip)
"""
import sys, os, json, math, subprocess, numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter

B = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
FD = os.environ.get('FONT_DIR', '/mnt/c/Windows/Fonts')   # Arial, Arial Black, Consolas, Bodoni, Ink Free, Georgia, Segoe UI Symbol
_fc = {}
def F(n, s):
    if (n, s) not in _fc: _fc[(n, s)] = ImageFont.truetype(f'{FD}/{n}', s)
    return _fc[(n, s)]
SANS, SANSB, BLACKF, MONO, MONOB = 'arial.ttf', 'arialbd.ttf', 'ariblk.ttf', 'consola.ttf', 'consolab.ttf'
SERIF, SERIFC, SERIFI, SERIFB, PENCIL, BOOK, BOOKI = 'BOD_R.TTF', 'BOD_CR.TTF', 'BOD_I.TTF', 'BOD_B.TTF', 'Inkfree.ttf', 'georgia.ttf', 'georgiai.ttf'
if not os.path.exists(f'{FD}/{SANS}'): SANS = SANSB

# ---------------------------------------------------------------- palette (Luiz Carvalho logo)
RED, BLACK, WHITE = (0xFB, 0x01, 0x01), (0x0B, 0x0B, 0x0B), (255, 255, 255)
PAPER, GREY, DIM = (0xF5, 0xF4, 0xF1), (0x8C, 0x8C, 0x8C), (0x3A, 0x3A, 0x3A)
NAMES = ["Running list", "Live cursor", "Clone row", "Day dial", "Predict keys", "Orbit ring", "Code body",
         "Post wall", "Letter dive", "Comment drop", "Layer explode", "Sketch words", "Blade slice", "Head stack",
         "Rack focus", "Banknote", "Impact frame", "Dolly zoom", "Press front", "Paper tear"]

# ---------------------------------------------------------------- data from the analysis pass
ED = json.load(open(f'{B}/edit.json')); N = int(round(ED['dur'] * FPS))
MAT = np.load(f'{B}/mattes.npy', mmap_mode='r'); FB = np.load(f'{B}/faces.npy')
PLATE = cv2.cvtColor(cv2.imread(f'{B}/plate.png'), cv2.COLOR_BGR2RGB)
PLATE_S = cv2.GaussianBlur(PLATE, (0, 0), 6)
LOGO_W = Image.open(f'{B}/logo_white.png').convert('RGBA'); LOGO = Image.open(f'{B}/logo.png').convert('RGBA')
MARK = Image.open(f'{B}/mark.png').convert('RGBA')
VO, _ = None, None
try:
    import soundfile as sf
    VO, _ = sf.read(f'{B}/vo.wav')
except Exception: pass

# effect windows - computed from the word timestamps: each effect lands 8 frames (~0.27 s) after the first word of its name
def _schedule():
    ws = ED['words']; lag = 8; out = []; p = 0
    def find(w, after=0):
        for q in range(after, len(ws)):
            if ws[q]['w'].lower().startswith(w): return q
        raise KeyError(w)
    firsts = ['live', 'clone', 'day', 'predict', 'orbit', 'code', 'post', 'letter', 'comment', 'layer', 'sketch', 'blade', 'head', 'rack', 'bank', 'impact', 'dolly', 'press', 'paper']
    starts, q = [], 0
    for w in firsts:
        q = find(w, q)
        if w == 'paper': q = find('tear', q); starts.append(round(ws[q]['s'] * FPS) + 4)   # the tear lands on "tear" (+0.14 s, as measured)
        else: starts.append(0 if w == 'live' else round(ws[q]['s'] * FPS) + lag)
        q += 1
    keys = [f'{j:02d}' for j in range(2, 21)]
    st = dict(zip(keys, starts))
    pill = dict(st)
    st['18'] = st['17'] + 24                      # Impact frame is exactly 24 frames (measured flicker); Dolly zoom opens on the live shot
    fx = [(k, st[k], (st[keys[j + 1]] - 1) if j + 1 < len(keys) else N - 1) for j, k in enumerate(keys)]
    c1 = find('coment', find('drop')); cta = (round(ws[c1]['s'] * FPS), round(ws[find('envio', c1)]['s'] * FPS), round(ws[find('todas', c1)]['s'] * FPS))
    footer = round(ws[find('code', c1)]['s'] * FPS) + 6
    return fx, [(pill[k], int(k)) for k in keys], cta, footer
try: FX, PILL, CTA_T, FOOTER_RED = _schedule()
except KeyError:   # validation cut with only the first name spoken: Live cursor over the whole clip
    FX, PILL, CTA_T, FOOTER_RED = [('02', 0, N - 1)], [(0, 2)], (10 ** 6,) * 3, 10 ** 6
json.dump({'fx': FX, 'pill': PILL, 'cta': CTA_T, 'footer': FOOTER_RED}, open(f'{B}/schedule.json', 'w'))

def clip01(u): return min(1.0, max(0.0, u))
def eo(u): u = clip01(u); return 1 - (1 - u) ** 3
def ei(u): u = clip01(u); return u ** 3
def sm(u): u = clip01(u); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
def comp(bg, fg, a):
    a = a[..., None] if a.ndim == 2 else a
    return (bg.astype(np.float32) * (1 - a) + fg.astype(np.float32) * a).astype(np.uint8)
def over(base, layer):
    b = Image.fromarray(base).convert('RGBA'); b.alpha_composite(layer); return np.array(b.convert('RGB'))
def shift(img, dx, dy, border=cv2.BORDER_CONSTANT):
    return cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, dy]]), (img.shape[1], img.shape[0]), borderMode=border)
def hblur(img, n):
    n = int(abs(n)) | 1
    return img if n < 3 else cv2.filter2D(img, -1, np.ones((1, n), np.float32) / n)
def vblur(img, n):
    n = int(abs(n)) | 1
    return img if n < 3 else cv2.filter2D(img, -1, np.ones((n, 1), np.float32) / n)
def matte(i): return cv2.GaussianBlur(cv2.resize(np.asarray(MAT[i]), (W, H)).astype(np.float32) / 255, (0, 0), 1.2)
def face(i):
    x0, y0, x1, y1, crown = FB[i]; return dict(x0=x0, y0=y0, x1=x1, y1=y1, cx=(x0 + x1) / 2, cy=(y0 + y1) / 2, fh=y1 - y0, fw=x1 - x0, crown=crown)
def fill_behind(live, A, k=31):
    # he sits in front of the chair, so no clean plate exists: fill the gap from this frame's own surroundings
    hole = cv2.dilate((A > .15).astype(np.float32), np.ones((k, k), np.float32))
    q = 4; sm_ = cv2.resize(live, (W // q, H // q), interpolation=cv2.INTER_AREA)
    hq = (cv2.resize(hole, (W // q, H // q)) > .5).astype(np.uint8) * 255
    bg = cv2.GaussianBlur(cv2.resize(cv2.inpaint(sm_, hq, 7, cv2.INPAINT_TELEA), (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 5)
    return comp(live, bg, cv2.GaussianBlur(hole, (0, 0), 6))
def paper(col=PAPER, seed=1, amp=2.5):
    n = np.random.default_rng(seed).normal(0, amp, (H, W, 1))
    return np.clip(np.array(col, np.float32) + n, 0, 255).astype(np.uint8)
PAPER_IMG = paper()
def portrait_crop(im, a, f, out_w, out_h, face_frac, xbias=0.0):
    s = face_frac * out_h / f['fh']; cx = f['cx'] + xbias * f['fw']; top = f['y0'] - 0.55 * f['fh']
    M = np.float32([[s, 0, out_w / 2 - s * cx], [0, s, -s * top + 0.04 * out_h]])
    return cv2.warpAffine(im, M, (out_w, out_h), borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(a, M, (out_w, out_h))

# ---------------------------------------------------------------- 01 Running list (black card, red accents, logo)
LOGO_SMALL = LOGO_W.resize((96, int(96 * LOGO_W.height / LOGO_W.width)), Image.LANCZOS)
def panel(i):
    act, prev, sw = 2, 2, 0
    for s, a in PILL:
        if i >= s: prev, act, sw = act, a, s
    u = sm((i - sw) / 3) if i - sw < 3 and prev != act else 1.0
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((16, 224, 332, 1126), 14, fill=BLACK + (238,), outline=RED + (190,), width=2)
    L.alpha_composite(LOGO_SMALL, (34, 236))
    d.text((140, 258), 'NESTE VÍDEO', font=F(MONO, 14), fill=RED, anchor='lm')
    d.text((314, 258), f'{(act if u > .5 else prev):02d} / 20', font=F(MONO, 15), fill=WHITE, anchor='rm')
    py = lerp(304 + 38 * (prev - 1), 304 + 38 * (act - 1), u)
    d.rounded_rectangle((24, py - 16, 324, py + 16), 8, fill=WHITE)
    cur = act if u > .5 else prev
    for j, n in enumerate(NAMES):
        y = 304 + 38 * j
        if abs(y - py) < 17: col, icol = BLACK, RED
        else: col = WHITE if j + 1 < cur else (0x7A, 0x7A, 0x7A); icol = RED + (200,)
        d.text((40, y), f'{j + 1:02d}', font=F(MONO, 13), fill=icol, anchor='lm')
        d.text((72, y), n, font=F(SANSB, 23), fill=col, anchor='lm')
    d.line((32, 1066, 316, 1066), fill=(255, 255, 255, 40), width=1)
    if i >= FOOTER_RED:
        w = 28 + 240 * sm((i - FOOTER_RED) / 3)
        d.rounded_rectangle((28, 1080, max(44, w), 1114), 8, fill=RED)
    d.text((40, 1097), '+ 40 efeitos extras', font=F(SANSB, 22), fill=WHITE, anchor='lm')
    return L

def caption_boxes(lines, top, cx, size, pitch, alphas=None, plain=None, plain_y=None):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if plain: d.text((cx, plain_y), plain, font=F(SANSB, 46), fill=WHITE, anchor='ms', stroke_width=4, stroke_fill=(0, 0, 0))
    y = top
    for j, ln in enumerate(lines):
        al = 255 if alphas is None else alphas[j]
        if al > 0:
            f = F(BLACKF, size) if ln.endswith('EDIT') else F(SANSB, size)
            if ln.endswith('EDIT'):   # "Comente" bold + "EDIT" black weight, EDIT in red
                a_, b_ = 'Comente ', 'EDIT'; fa, fb_ = F(SANSB, size), F(BLACKF, size)
                tw = d.textlength(a_, font=fa) + d.textlength(b_, font=fb_); x0 = cx - tw / 2
                d.rounded_rectangle((x0 - 18, y, x0 + tw + 18, y + pitch - 6), 12, fill=(255, 255, 255, al))
                d.text((x0, y + pitch / 2 - 3), a_, font=fa, fill=(0, 0, 0, al), anchor='lm')
                d.text((x0 + d.textlength(a_, font=fa), y + pitch / 2 - 3), b_, font=fb_, fill=RED + (al,), anchor='lm')
            else:
                x0, _, x1, _ = d.textbbox((cx, 0), ln, font=f, anchor='mt')
                d.rounded_rectangle((x0 - 18, y, x1 + 18, y + pitch - 6), 12, fill=(255, 255, 255, al))
                d.text((cx, y + pitch / 2 - 3), ln, font=f, fill=(0, 0, 0, al), anchor='mm')
        y += pitch
    return L
HOOK = caption_boxes(['20 efeitos de vídeo', 'em 20 segundos,', 'feitos pelo Claude'], 1250, 690, 62, 91,
                     plain='Feito com uma skill do Claude', plain_y=1225)

# ---------------------------------------------------------------- cursor sprite
def draw_cursor(d, x, y, label=True):
    pts = [(0, 0), (0, 44), (11, 33), (20, 52), (27, 49), (18, 30), (33, 30)]
    d.polygon([(x + a, y + b) for a, b in pts], fill=BLACK, outline=WHITE, width=2)
    if label:
        d.rounded_rectangle((x - 8, y + 62, x + 104, y + 98), 8, fill=BLACK, outline=RED, width=2)
        d.text((x + 48, y + 80), 'Claude', font=F(SANSB, 22), fill=WHITE, anchor='mm')

# ================================================================ effects. fx(k, n, i, live, A, f) -> (img, show_panel)
def kf(k, keys):  # piecewise linear keyframes
    xs, ys = zip(*keys); return float(np.interp(k, xs, ys))

def fx02(k, n, i, live, A, f):    # Live cursor
    if k >= 33: return live, True
    off = kf(k, [(0, 0), (10, 0), (14, -48), (22, 40), (24, 32), (40, 32)])
    vel = off - kf(k - 1, [(0, 0), (10, 0), (14, -48), (22, 40), (24, 32), (40, 32)])
    img = live
    if abs(off) > 0.5:
        o = int(round(off)); Ah = np.clip((A - .35) / .3, 0, 1)         # whole-pixel shift + hardened matte: keeps him sharp
        me, am = np.roll(live, o, 1), np.roll(Ah, o, 1)
        if abs(vel) >= 3: me, am = hblur(me, vel * 1.5), hblur(am, vel * 1.5)   # motion blur only while he is being dragged
        img = comp(fill_behind(live, A), me, am)
    GW = int(round(f['fw'] * 1.3 / 2)) * 2; GH = int(round(f['y1'] + 40 - (f['crown'] - 30)))
    cx = min(f['cx'], W - 24 - GW / 2) + off
    gw = GW * eo((k - 5) / 5) if k < 10 else GW + kf(k, [(24, 0), (27, -5), (30, 4), (33, 4)])
    gh = GH * eo((k - 5) / 5) if k < 10 else GH + kf(k, [(24, 0), (27, -8), (30, 6), (33, 6)])
    x0, y0 = cx - GW / 2, f['crown'] - 30; x1, y1 = x0 + gw, y0 + gh
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if k >= 5:
        d.rectangle((x0, y0, x1, y1), outline=RED, width=3)
        for hx in (x0, (x0 + x1) / 2, x1):
            for hy in (y0, (y0 + y1) / 2, y1):
                if (hx, hy) != ((x0 + x1) / 2, (y0 + y1) / 2):
                    d.rectangle((hx - 7, hy - 7, hx + 7, hy + 7), fill=WHITE, outline=RED, width=2)
        lab = f'{int(gw)} × {int(gh)}'
        bx = d.textbbox(((x0 + x1) / 2, y0 - 32), lab, font=F(MONOB, 24), anchor='mm')
        d.rounded_rectangle((bx[0] - 12, bx[1] - 7, bx[2] + 12, bx[3] + 7), 7, fill=RED)
        d.text(((x0 + x1) / 2, y0 - 32), lab, font=F(MONOB, 24), fill=WHITE, anchor='mm')
    if k < 5: px, py = lerp(1080, x0, eo(k / 5)), lerp(440, y0, eo(k / 5))
    elif k < 10: px, py = x1, y1
    elif k < 25: px, py = x0 + 10, y1 - 12
    else: px, py = (x0 + x1) / 2 + 10 * math.sin(k * 1.3), y1 - 6
    draw_cursor(d, px, py)
    return over(img, L), True

def fx03(k, n, i, live, A, f):    # Clone row - hard cut to a pulled-back group shot, clones slide out from behind him
    s0, hx = 0.66, 590.0
    bg = (cv2.GaussianBlur(PLATE, (0, 0), 9).astype(np.float32) * 0.8).astype(np.uint8)
    def place(s, x_head, lift, br):
        M = np.float32([[s, 0, x_head - s * f['cx']], [0, s, H * (1 - s) - lift]])
        return cv2.warpAffine((live * br).astype(np.uint8), M, (W, H)), cv2.warpAffine(A, M, (W, H))
    slots = [(0.60, -560, .55), (0.60, 470, .55), (0.73, -400, .68), (0.73, 330, .68), (0.86, -225, .82), (0.86, 190, .82)]
    img = bg
    for j, (r, dx, br) in enumerate(slots):
        jn = (5 - j) // 2
        def amt(kk): return eo((kk - 2 - jn) / 6) if kk < n - 5 else 1 - ei((kk - (n - 5)) / 4)
        u = amt(k)
        if u <= 0.01: continue
        s = s0 * r; cl, ca = place(s, hx + dx * u, (s0 - s) * 520 * u, br)
        mv = dx * (u - amt(k - 1))
        img = comp(img, hblur(cl, mv), hblur(ca, mv))
    me, am = place(s0, hx, 0, 1.0)
    return comp(img, me, am), True

DIAL_R = 285
def _dial_sprite():
    S = 2 * DIAL_R + 240; D = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(D); c = S / 2
    d.ellipse((c - DIAL_R, c - DIAL_R, c + DIAL_R, c + DIAL_R), outline=BLACK, width=3)
    d.ellipse((c - DIAL_R - 14, c - DIAL_R - 14, c + DIAL_R + 14, c + DIAL_R + 14), outline=RED, width=2)
    for q in range(60):
        a = math.radians(q * 6); r0 = DIAL_R - (18 if q % 5 == 0 else 9)
        d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + DIAL_R * math.sin(a), c - DIAL_R * math.cos(a)), fill=BLACK, width=4 if q % 5 == 0 else 1)
    for h in range(1, 13):
        a = math.radians(h * 30)
        d.text((c + (DIAL_R - 42) * math.sin(a), c - (DIAL_R - 42) * math.cos(a)), str(h), font=F(SERIFC, 50), fill=RED if h == 12 else BLACK, anchor='mm')
        a2 = math.radians(h * 30 + 15)
        t = Image.new('RGBA', (80, 40), (0, 0, 0, 0)); ImageDraw.Draw(t).text((40, 20), 'day', font=F(SERIFI, 24), fill=BLACK, anchor='mm')
        t = t.rotate(-(h * 30 + 15), expand=True, resample=Image.BICUBIC)
        D.alpha_composite(t, (int(c + (DIAL_R - 70) * math.sin(a2) - t.width / 2), int(c - (DIAL_R - 70) * math.cos(a2) - t.height / 2)))
    return D
DIAL = _dial_sprite(); YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def fx04(k, n, i, live, A, f):    # Day dial
    hub = (int(min(f['cx'] - 30, 700)), int(f['y0'] + 0.15 * f['fh']))
    world = Image.fromarray(PAPER_IMG).convert('RGBA')
    world.alpha_composite(DIAL, (hub[0] - DIAL.width // 2, hub[1] - DIAL.height // 2))
    theta = (np.degrees(np.arctan2(XX - hub[0], hub[1] - YY)) + 360) % 360
    if k <= 8: ang = 360 * eo(k / 8); rev = theta < ang
    elif k < n - 8: ang = (360 + 360 * (k - 8) / 18) % 360; rev = np.ones((H, W), bool)
    else: ang = 360 * ei((k - (n - 8)) / 8); rev = theta >= ang
    hand = Image.new('L', (W, H), 0); hd = ImageDraw.Draw(hand); a = math.radians(ang)
    hd.polygon([hub, (hub[0] + 2200 * math.sin(a - .09), hub[1] - 2200 * math.cos(a - .09)), (hub[0] + 2200 * math.sin(a), hub[1] - 2200 * math.cos(a))], fill=210)
    hand = np.array(hand.filter(ImageFilter.GaussianBlur(12)), np.float32)[..., None] / 255
    dial = np.array(world.convert('RGB')).astype(np.float32) * (1 - hand * .8)
    revf = cv2.GaussianBlur(rev.astype(np.float32), (0, 0), 3)
    img = comp(comp(live, dial, revf), live, np.clip((A - .35) / .3, 0, 1))
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.line((hub[0], hub[1], hub[0] + (DIAL_R + 10) * math.sin(a), hub[1] - (DIAL_R + 10) * math.cos(a)), fill=RED, width=4)
    t = Image.new('RGBA', (200, 80), (0, 0, 0, 0)); ImageDraw.Draw(t).text((100, 40), 'dial', font=F(SERIFI, 56), fill=RED, anchor='mm')
    t = t.rotate(90 - ang, expand=True, resample=Image.BICUBIC)
    L.alpha_composite(t, (int(hub[0] + (DIAL_R + 60) * math.sin(a) - t.width / 2), int(hub[1] - (DIAL_R + 60) * math.cos(a) - t.height / 2)))
    return over(img, L), True

KX0, KY0, KW_ = 190, 1250, 700
def fx05(k, n, i, live, A, f):    # Predict keys
    rise = 400 * (1 - eo(k / 4)) - 18 * math.sin(math.pi * clip01((k - 3) / 3)) if k < 7 else 0
    if k > n - 4: rise = 500 * ei((k - (n - 4)) / 4)
    full = 'Predict keys'; m = max(0, min(len(full), (k - 4) // 2 + 1)) if k >= 4 else 0; typed = full[:m]
    done = k >= 27
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); X0, Y0 = KX0, KY0 + rise
    d.rounded_rectangle((X0 - 14, Y0 - 14, X0 + KW_ + 14, Y0 + 312), 22, fill=(20, 20, 20, 225 if k > 1 else 140))
    d.rounded_rectangle((X0, Y0, X0 + KW_, Y0 + 46), 18, fill=BLACK, outline=RED if done else (70, 70, 70), width=2)
    d.text((X0 + 20, Y0 + 23), typed + ('|' if (k // 4) % 2 == 0 and not done else ''), font=F(SANSB, 28), fill=RED if done else WHITE, anchor='lm')
    d.ellipse((X0 + KW_ - 40, Y0 + 7, X0 + KW_ - 8, Y0 + 39), fill=RED if done else WHITE)
    d.text((X0 + KW_ - 24, Y0 + 23), '↑', font=F('seguisym.ttf', 22), fill=WHITE if done else BLACK, anchor='mm')
    chips = ['orbit', 'impact', 'keys'] if done else (['key', 'keys', 'keyboard'] if ' ' in typed else ['Predict', 'Prediction', 'Predicted'])
    cw = (KW_ - 16) / 3
    for j, s in enumerate(chips):
        hot = (done and j == 0) or (not done and s == 'keys')
        d.rounded_rectangle((X0 + j * (cw + 8), Y0 + 54, X0 + j * (cw + 8) + cw, Y0 + 88), 9, fill=RED if hot else (0xE9, 0xE9, 0xE6))
        d.text((X0 + j * (cw + 8) + cw / 2, Y0 + 71), s, font=F(SANSB if hot else SANS, 22), fill=WHITE if hot else (30, 30, 30), anchor='mm')
    last = typed[-1].lower() if typed and k >= 4 and (k - 4) % 2 == 0 else None
    kw, kh = 64, 44
    for r, keys in enumerate(['qwertyuiop', 'asdfghjkl', 'zxcvbnm']):
        ox = X0 + (KW_ - len(keys) * (kw + 6)) / 2
        for j, ch in enumerate(keys):
            x, y = ox + j * (kw + 6), Y0 + 98 + r * (kh + 8)
            if ch == last:
                d.rounded_rectangle((x - 8, y - 56, x + kw + 8, y + kh), 10, fill=WHITE, outline=RED, width=2)
                d.text((x + kw / 2, y - 22), ch, font=F(SANSB, 40), fill=RED, anchor='mm')
            else:
                d.rounded_rectangle((x, y, x + kw, y + kh), 8, fill=(0xF4, 0xF4, 0xF2))
                d.text((x + kw / 2, y + kh / 2), ch, font=F(SANS, 26), fill=BLACK, anchor='mm')
    for x in (X0, X0 + KW_ - 92): d.rounded_rectangle((x, Y0 + 202, x + 92, Y0 + 246), 8, fill=(60, 60, 60))
    y = Y0 + 254
    d.rounded_rectangle((X0, y, X0 + 92, y + kh), 8, fill=(60, 60, 60)); d.text((X0 + 46, y + 22), '123', font=F(SANS, 22), fill=WHITE, anchor='mm')
    sp = last == ' ' or (k >= 4 and (k - 4) % 2 == 0 and m == 8)
    d.rounded_rectangle((X0 + 102, y, X0 + KW_ - 102, y + kh), 8, fill=RED if sp else (0xF4, 0xF4, 0xF2))
    d.text((X0 + KW_ / 2, y + 22), 'space', font=F(SANS, 22), fill=WHITE if sp else BLACK, anchor='mm')
    d.rounded_rectangle((X0 + KW_ - 92, y, X0 + KW_, y + kh), 8, fill=RED); d.text((X0 + KW_ - 46, y + 22), 'return', font=F(SANSB, 20), fill=WHITE, anchor='mm')
    return over(live, L), True

def fx06(k, n, i, live, A, f):    # Orbit ring
    txt = 'ORBIT RING · ORBIT RING · '
    eb = (f['y1'] + 110 - f['crown']) / 2; ea = eb * 1.45
    ecx, ecy = min(f['cx'], W - 0.45 * ea), f['crown'] + eb     # frontal take: ring centred on the head
    sc = 1 + 1.0 * (1 - eo(k / 6)) if k < 6 else (1 + 0.6 * ei((k - (n - 4)) / 4) if k > n - 4 else 1)
    al = clip01(k / 4) * (1 - clip01((k - (n - 3)) / 3))
    back = Image.new('RGBA', (W, H), (0, 0, 0, 0)); front = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    rot = 0.9 + math.pi * k / 30
    for j, ch in enumerate(txt):
        phi = 2 * math.pi * j / len(txt) + rot
        px, py = ecx + ea * sc * math.cos(phi), ecy + eb * sc * math.sin(phi)
        fz = math.sin(phi) > 0; depth = (math.sin(phi) + 1) / 2
        size = int(66 + 64 * depth)
        col = RED + (int(255 * al),) if fz else (255, 255, 255, int(215 * al))
        ImageDraw.Draw(front if fz else back).text((px, py), ch, font=F(SERIFB, size), fill=col, anchor='mm',
                                                   stroke_width=2 if fz else 0, stroke_fill=(255, 255, 255, int(200 * al)))
    back = back.filter(ImageFilter.GaussianBlur(1.3))
    return over(comp(over(live, back), live, A), front), True

CODE_SRC = open(os.path.abspath(__file__)).read().replace('\n', ' · ')
def _code_masks():
    L = Image.new('L', (W, H + 600), 0); d = ImageDraw.Draw(L); per = 84
    for r in range(0, (H + 600) // 30):
        d.text((0, r * 30), CODE_SRC[(r * per) % (len(CODE_SRC) - per):][:per], font=F(MONO, 24), fill=120)
    bg = np.array(L, np.float32) / 255
    bodies = []
    for v in range(3):
        T = Image.new('L', (W, H), 0); d = ImageDraw.Draw(T); per = 140; kk = 977 * v
        for r in range(0, H // 14):
            d.text((0, r * 14), CODE_SRC[kk:kk + per], font=F(MONOB, 13), fill=255); kk = (kk + per) % (len(CODE_SRC) - per)
        bodies.append(np.array(T, np.float32)[..., None] / 255)
    return bg, bodies
CODE_BG, CODE_BODY = _code_masks()
def fx07(k, n, i, live, A, f):    # Code body
    room = cv2.cvtColor(cv2.cvtColor(live, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB).astype(np.float32) * 0.22
    bt = CODE_BG[int(k * 2) % 600:int(k * 2) % 600 + H][..., None]
    world = room * (1 - bt * .6) + np.array([150, 150, 150], np.float32) * bt * .6
    tmask = CODE_BODY[(k // 3) % 3]
    hsv = cv2.cvtColor(live, cv2.COLOR_RGB2HSV).astype(np.float32)
    lum = cv2.cvtColor(live, cv2.COLOR_RGB2GRAY).astype(np.float32)[..., None] / 255
    inside = A > 0.5
    lo_, hi_ = np.percentile(lum[inside], 5), np.percentile(lum[inside], 95)
    ln = np.clip((lum - lo_) / max(hi_ - lo_, 1e-3), 0, 1)
    hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    cloth = (((hue > 95) & (hue < 135) & (sat > 60)) | ((sat < 45) & (val < 90)))[..., None]   # navy shirt / black trousers
    bodycol = np.where(cloth, np.array(RED, np.float32) * (0.45 + 0.9 * ln), np.array([250, 250, 250], np.float32) * (0.42 + 0.62 * ln))
    body = bodycol * (0.40 + 0.60 * tmask)
    world = comp(world.astype(np.uint8), np.clip(body, 0, 255).astype(np.uint8), A)
    if k <= 4: line = H * eo(k / 4); m = (YY < line)
    elif k >= n - 4: line = H * (1 - eo((k - (n - 4)) / 4)); m = (YY < line)
    else: line = None; m = np.ones((H, W), bool)
    img = comp(live, world, m.astype(np.float32))
    if line is not None and 0 < line < H:
        y = int(line); img[max(0, y - 3):y + 3] = RED
        g = slice(max(0, y - 18), min(H, y + 18)); img[g] = np.clip(img[g].astype(np.int16) + np.array([60, 0, 0]), 0, 255).astype(np.uint8)
    return img, True

RAW_SEC = 275
def _sec_states():
    segs = ED['segs']
    ch = json.load(open(f'{B}/front_chunks.json'))
    st = []
    for s in range(RAW_SEC):
        if any(a - .5 <= s + .5 <= b + .5 for a, b in segs): st.append(2)
        elif any(c['s'] <= s + .5 <= c['e'] for c in ch): st.append(1)
        else: st.append(0)
    return st, [c['s'] for c in ch]
SEC_ST, TAKE_T = _sec_states()
def fx08(k, n, i, live, A, f):    # Post wall -> one square per second of raw footage (red = used in this reel)
    dy = -900 * (1 - eo(k / 3)) if k < 3 else (-900 * ei((k - (n - 4)) / 4) if k > n - 4 else 0)
    cnt = int(RAW_SEC * eo((k - 3) / 17)) if k >= 3 else 0
    hot = k >= 20
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    X0, Y0 = 360, 1120 + dy
    d.rounded_rectangle((X0, Y0, X0 + 700, Y0 + 470), 16, fill=(10, 10, 10, 245), outline=RED + (120,), width=2)
    d.rectangle((X0 + 22, Y0 + 30, X0 + 38, Y0 + 46), outline=RED if hot else (120, 120, 120), width=2)
    d.text((X0 + 50, Y0 + 38), 'SEC', font=F(MONO, 20), fill=(150, 150, 150), anchor='lm')
    d.text((X0 + 96, Y0 + 38), f'{cnt:03d}', font=F(MONOB, 28), fill=RED if hot else WHITE, anchor='lm')
    takes = sum(1 for t in TAKE_T if t < cnt)
    d.text((X0 + 590, Y0 + 36), f'{takes}', font=F(MONO, 58), fill=RED if hot else WHITE, anchor='rm')
    d.text((X0 + 600, Y0 + 40), 'TOMADAS', font=F(MONO, 18), fill=(200, 200, 200), anchor='lm')
    cols, rows = 25, 11; pitch = 26.4
    pal = {0: (0x2A, 0x2A, 0x2A), 1: (0xD8, 0xD8, 0xD4), 2: RED}
    for s in range(RAW_SEC):
        r, c = s // cols, s % cols
        x, y = X0 + 22 + c * pitch, Y0 + 84 + (rows - 1 - r) * pitch * 1.25
        if s < cnt:
            pop = clip01((cnt - s) / 8); e = 10 * (1 - pop)
            col = pal[SEC_ST[s]] if (SEC_ST[s] != 2 or hot or s < cnt - 40) else (0xD8, 0xD8, 0xD4)
            d.rectangle((x + e, y + e, x + 21 - e, y + 21 - e), fill=col)
        else:
            d.rectangle((x, y, x + 21, y + 21), outline=(0x30, 0x30, 0x30))
    d.text((X0 + 22, Y0 + 440), '1 quadrado = 1 segundo gravado', font=F(MONO, 18), fill=(150, 150, 150), anchor='lm')
    d.rectangle((X0 + 420, Y0 + 432, X0 + 436, Y0 + 448), fill=RED); d.text((X0 + 446, Y0 + 440), 'usado neste reel', font=F(MONO, 18), fill=WHITE, anchor='lm')
    img = over(live, L)
    return img, True

def _dive_setup():
    fs = 640; d = ImageDraw.Draw(Image.new('L', (1, 1)))
    while d.textlength('dive.', font=F(SERIF, fs)) > 1010: fs -= 10
    x0 = (W - d.textlength('dive.', font=F(SERIF, fs))) / 2; base = 1247
    widths = [d.textlength('dive.'[:j], font=F(SERIF, fs)) for j in range(6)]
    masks = []
    for j in range(1, 6):
        M = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(M)
        dm.text((x0, base), 'dive'[:min(j, 4)], font=F(SERIF, fs), fill=255, anchor='ls'); masks.append(np.array(M, np.float32) / 255)
    P = Image.new('L', (W, H), 0); ImageDraw.Draw(P).text((x0 + widths[4], base), '.', font=F(SERIF, fs), fill=255, anchor='ls')
    im = masks[1] - masks[0]; cols = np.where((im > .5).sum(0) > 30)[0]   # the i stem (x range with tall coverage)
    stem_x = (cols.min() + cols.max()) / 2
    ys = np.where(im[:, int(stem_x)] > .5)[0]; stem_y = ys.max() - 0.45 * (ys.max() - ys.min()) * 0.8
    return masks, np.array(P, np.float32) / 255, (stem_x, stem_y)
DIVE_M, DIVE_P, DIVE_A = _dive_setup()
def fx09(k, n, i, live, A, f):    # Letter dive
    if k >= 21: return live, True
    nl = 0 if k < 3 else min(5, int((k - 3) / 1.4) + 1)
    m = DIVE_M[min(nl, 5) - 1] if nl >= 1 else np.zeros((H, W), np.float32)
    p = DIVE_P if nl >= 5 else np.zeros((H, W), np.float32)
    if k >= 12:
        s = 40 ** ei((k - 12) / 9); ax, ay = DIVE_A
        tx = lerp(ax, W / 2, sm((k - 12) / 6)); ty = lerp(ay, H / 2, sm((k - 12) / 6))
        M = np.float32([[s, 0, tx - s * ax], [0, s, ty - s * ay]])
        m = cv2.warpAffine(m, M, (W, H)); p = cv2.warpAffine(p, M, (W, H))
    world = comp(PAPER_IMG, live, m); world = comp(world, np.full_like(live, RED), p)
    if k < 3:
        edge = int(H * (k + 1) / 3); img = live.copy(); img[:edge] = world[:edge]; return img, k < 1
    return world, False

def fx10(k, n, i, live, A, f):    # Comment drop + CTA
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    BX0, BY0, BX1, BY1 = 358, 1100, 1037, 1256
    letters = 'EDIT'; fE = F(BLACKF, 200)
    tw = d.textlength(letters, font=fE); lx = 690 - tw / 2
    landed = sum(1 for j in range(4) if k >= 18 + j + 3)
    posted = k >= 27
    if not posted:
        sc = lerp(0.92, 1, eo(k / 3)); al = int(255 * clip01(k / 3))
        cx, cy = (BX0 + BX1) / 2, (BY0 + BY1) / 2; hw, hh = (BX1 - BX0) / 2 * sc, (BY1 - BY0) / 2 * sc
        d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), 18, fill=(255, 255, 255, al))
        av = MARK.resize((56, int(56 * MARK.height / MARK.width)))
        d.ellipse((BX0 + 22, BY0 + 48, BX0 + 82, BY0 + 108), fill=(245, 245, 245, al), outline=RED + (al,), width=2)
        L.alpha_composite(av, (int(BX0 + 24), int(BY0 + 78 - av.height / 2)))
        typed = 'EDIT'[:landed]
        if k >= 22: typed = 'EDIT e eu te envio a skill'
        d.text((BX0 + 102, BY0 + 78), typed if typed else 'Adicione um comentário...', font=F(SANSB if typed else SANS, 30),
               fill=(20, 20, 20, al) if typed else (140, 140, 140, al), anchor='lm')
        on = k >= 22
        d.rounded_rectangle((BX1 - 128, BY0 + 55, BX1 - 18, BY0 + 101), 23, fill=RED + (al,) if on else (225, 225, 225, al))
        d.text((BX1 - 73, BY0 + 78), 'Publicar', font=F(SANSB, 22), fill=(255, 255, 255, al) if on else (70, 70, 70, al), anchor='mm')
        # letters pop in above the box, then fall into it
        for j, ch in enumerate(letters):
            if k < 2 + j: continue
            x = lx + d.textlength(letters[:j], font=fE)
            pop = -14 * math.sin(math.pi * clip01((k - 2 - j) / 2))
            fall = 160 * ei((k - 17 - j) / 4) if k >= 17 + j else 0
            y = BY0 - 26 + pop + fall
            g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).text((x, y), ch, font=fE, fill=RED, anchor='ls',
                                                                                 stroke_width=3, stroke_fill=WHITE)
            if fall: g.paste((0, 0, 0, 0), (0, BY0, W, H))
            L.alpha_composite(g)
    else:
        u = eo((k - 27) / 3)
        d.rounded_rectangle((BX0, BY0, BX1, BY1), 18, fill=WHITE)
        d.ellipse((BX0 + 20, BY0 + 22, BX0 + 80, BY0 + 82), fill=(245, 245, 245), outline=RED, width=2)
        av = MARK.resize((52, int(52 * MARK.height / MARK.width))); L.alpha_composite(av, (BX0 + 24, int(BY0 + 52 - av.height / 2)))
        d.text((BX0 + 100, BY0 + 38), 'Luiz Carvalho', font=F(SANSB, 26), fill=(20, 20, 20), anchor='lm')
        d.text((BX0 + 100 + d.textlength('Luiz Carvalho ', font=F(SANSB, 26)), BY0 + 38), '· agora', font=F(SANS, 26), fill=(140, 140, 140), anchor='lm')
        d.text((BX0 + 100, BY0 + 82), 'EDIT', font=F(BLACKF, 32), fill=RED, anchor='lm')
        d.text((BX0 + 196, BY0 + 82), 'e eu te envio a skill', font=F(SANS, 30), fill=(20, 20, 20), anchor='lm')
        d.text((BX0 + 100, BY0 + 122), 'com todas essas edições', font=F(SANS, 30), fill=(20, 20, 20), anchor='lm')
        likes = 1 + max(0, (i - (CTA_T[0])) // 8)
        d.text((BX1 - 40, BY0 + 58), '♥', font=F('seguisym.ttf', 44), fill=RED, anchor='mm')
        d.text((BX1 - 40, BY0 + 100), str(min(likes, 12)), font=F(SANSB, 24), fill=(60, 60, 60), anchor='mm')
        if i >= CTA_T[0]:
            s = lerp(0.9, 1, eo((i - CTA_T[0]) / 3)); RX0, RY0, RX1, RY1 = 437, 1274, 1037, 1372
            cx, cy = (RX0 + RX1) / 2, (RY0 + RY1) / 2
            grey = k >= n - 3
            d.rounded_rectangle((cx - (cx - RX0) * s, cy - (cy - RY0) * s, cx + (RX1 - cx) * s, cy + (RY1 - cy) * s), 14, fill=(225, 225, 225) if grey else WHITE)
            d.ellipse((RX0 + 18, RY0 + 22, RX0 + 72, RY0 + 76), fill=(185, 185, 185))
            d.text((RX0 + 88, RY0 + 32), 'você · agora', font=F(SANS, 22), fill=(120, 120, 120), anchor='lm')
            d.text((RX0 + 88, RY0 + 66), 'EDIT', font=F(BLACKF, 28), fill=(20, 20, 20), anchor='lm')
            d.text((RX1 - 36, RY0 + 49), '♥', font=F('seguisym.ttf', 36), fill=RED if i >= CTA_T[2] else (170, 170, 170), anchor='mm')
    img = over(live, L)
    al = []
    for t0 in CTA_T:
        al.append(0 if i < t0 else (102 if i - t0 < 2 and t0 == CTA_T[2] else 255))
    if i >= CTA_T[0]:
        img = over(img, caption_boxes(['Comente EDIT', 'que eu te envio a skill', 'com todas essas edições'], 1420, 664, 56, 89, alphas=al))
    return img, True

FRONT_Q = np.float32([[80, 270], [670, 200], [650, 1610], [110, 1460]])
BACK_Q = np.float32([[540, 336], [1056, 300], [1016, 1380], [560, 1250]])
SRC_Q = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
def lq(i5): kk = (4 - i5) / 4; return FRONT_Q * (1 - kk) + BACK_Q * kk
TILT_Q = np.mean([lq(j) for j in range(5)], 0)
TYPE_L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); _d = ImageDraw.Draw(TYPE_L)
for _t, _y in (('layer', 1560), ('explode', 1790)):
    _d.text((64, _y + 6), _t, font=F(SERIF, 230), fill=(0, 0, 0, 150), anchor='ls'); _d.text((58, _y), _t, font=F(SERIF, 230), fill=WHITE, anchor='ls')
def fx11(k, n, i, live, A, f):    # Layer explode
    t = i / FPS
    wv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dw = ImageDraw.Draw(wv)
    if VO is not None:
        for q in range(150):
            ts = t - 1.5 + q * 3.0 / 150; a = VO[max(0, int(ts * 48000)):max(0, int(ts * 48000)) + 960]
            hgt = 6 + (np.sqrt(np.mean(a ** 2)) * 900 if len(a) else 0)
            dw.line((60 + q * 6.5, 1500 - hgt, 60 + q * 6.5, 1500 + hgt), fill=WHITE + (255,) if ts < t else RED + (255,), width=4)
    layers = [('ROOM', np.dstack([fill_behind(live, A), np.full((H, W), 255, np.uint8)])),
              ('TYPE', np.array(TYPE_L)), ('ME', np.dstack([live, (A * 255).astype(np.uint8)])),
              ('LIST', np.array(panel(i))), ('SOUND', np.array(wv))]
    if k <= 6: qs = [lerp(SRC_Q, TILT_Q, eo(k / 6))] * 5; ex = 0
    elif k <= 10: ex = sm((k - 6) / 4); qs = [lerp(TILT_Q, lq(j), ex) for j in range(5)]
    elif k <= 20: ex = 1; qs = [lq(j) + np.float32([12 * math.sin((k - 10) / 4), 0]) for j in range(5)]
    elif k <= 24: ex = 1 - sm((k - 20) / 4); qs = [lerp(TILT_Q, lq(j), ex) for j in range(5)]
    else: ex = 0; qs = [lerp(TILT_Q, SRC_Q, ei((k - 24) / 4))] * 5
    if k >= n - 1: return live, True
    canvas = Image.new('RGBA', (W, H), BLACK + (255,))
    for j, (name, lay) in enumerate(layers):
        Mp = cv2.getPerspectiveTransform(SRC_Q, np.float32(qs[j]))
        wp = cv2.warpPerspective(lay, Mp, (W, H))
        if ex > 0: wp[..., 3] = (wp[..., 3] * (0.95 if j == 0 else 0.92)).astype(np.uint8)
        canvas.alpha_composite(Image.fromarray(wp, 'RGBA'))
        if ex > 0.3:
            dd = ImageDraw.Draw(canvas); q = qs[j]; a_ = int(230 * ex)
            dd.line([tuple(p) for p in q] + [tuple(q[0])], fill=(RED if name == 'ME' else WHITE) + (a_,), width=2)
            dd.text((q[1][0], q[1][1] - 10), name[:int(len(name) * clip01((k - 8) / 3)) + 1], font=F(MONOB, 30), fill=(RED if name == 'ME' else WHITE) + (a_,), anchor='rs')
    return np.array(canvas.convert('RGB')), False

def _sketch_assets():
    pp = Image.fromarray(paper(PAPER, 4)).convert('RGBA'); d = ImageDraw.Draw(pp)
    for y in range(140, H, 70): d.line((0, y, W, y), fill=(120, 120, 120, 22), width=1)
    WM = Image.new('L', (W, H), 0); ImageDraw.Draw(WM).text((560, 1330), 'words', font=F(SERIFB, 310), fill=255, anchor='ms')
    wm = np.array(WM)
    SK = Image.new('L', (W, H), 0); ImageDraw.Draw(SK).text((360, 1010), 'sketch', font=F(PENCIL, 120), fill=255, anchor='ls', stroke_width=2, stroke_fill=255)
    hatch = []
    for jit in range(3):
        h = np.zeros((H, W), np.uint8)
        for q in range(-H, W, 6): cv2.line(h, (q + jit, 0), (q + H + jit, H), 255, 1)
        for q in range(0, W + H, 11): cv2.line(h, (q - jit, 0), (q - H - jit, H), 255, 1)
        hatch.append(h)
    edge = cv2.dilate(cv2.Canny(wm, 50, 150), np.ones((3, 3), np.uint8)); edge = np.maximum(edge, np.roll(np.roll(edge, 3, 0), -3, 1) // 2)
    xs = np.where(wm.any(0))[0]; sx = np.where(np.array(SK).any(0))[0]
    return np.array(pp.convert('RGB')), wm, np.array(SK), hatch, edge, (xs.min(), xs.max()), (sx.min(), sx.max())
SK_PAPER, SK_WM, SK_SK, SK_HATCH, SK_EDGE, SK_WX, SK_SX = _sketch_assets()
def fx12(k, n, i, live, A, f):    # Sketch words
    sh = cv2.GaussianBlur(shift(A, 0, 14), (0, 0), 15) * .35
    img = comp(comp(SK_PAPER, np.zeros_like(SK_PAPER), sh), live, np.clip((A - .35) / .3, 0, 1))
    rx = lambda u, rng: rng[0] + (rng[1] - rng[0] + 20) * clip01(u)
    lay = np.zeros((H, W, 4), np.uint8)
    xm = XX[0]
    halo = cv2.GaussianBlur(cv2.dilate(((SK_SK > 0) & (xm <= rx((k - 1) / 8, SK_SX))[None, :] | (SK_WM > 0) & (xm <= rx((k - 9) / 9, SK_WX))[None, :]).astype(np.uint8) * 255, np.ones((25, 25), np.uint8)), (0, 0), 8)
    lay[..., :3] = 255; lay[..., 3] = (halo * 0.85).astype(np.uint8)
    s_rev = xm <= rx((k - 1) / 8, SK_SX)
    skm = (SK_SK > 0) & s_rev[None, :]
    lay[skm] = (25, 25, 25, 255)
    o_rev = xm <= rx((k - 9) / 9, SK_WX); h_rev = xm <= rx((k - 11) / 9, SK_WX)
    hm = (SK_HATCH[(k // 3) % 3] > 0) & (SK_WM > 0) & h_rev[None, :]
    lay[hm] = RED + (225,)
    em = (SK_EDGE > 0) & o_rev[None, :]
    lay[em] = (45, 45, 45, 255)
    L = Image.fromarray(lay, 'RGBA'); d = ImageDraw.Draw(L)
    if k >= 18:
        m = int(53 * clip01((k - 18) / 4))
        if m > 1: d.line([(SK_WX[0] + q * (SK_WX[1] - SK_WX[0]) / 52, 1372 + 4 * math.sin(q / 3 + (k // 3))) for q in range(m)], fill=RED + (235,), width=10)
    return over(img, L), True

def fx13(k, n, i, live, A, f):    # Blade slice
    if k < 11 or k > 23: return live, True
    mx, my = f['cx'], f['y0'] + 0.72 * f['fh']                 # through the mouth (frontal)
    d_ = np.array([1080., -293.]); d_ /= np.linalg.norm(d_); nn = np.array([-d_[1], d_[0]])
    P0 = np.array([mx, my])
    if k == 11:
        img = live.copy(); a, b = P0 - 2000 * d_, P0 + 2000 * d_
        cv2.line(img, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), WHITE, 3, cv2.LINE_AA); return img, True
    j = k - 12
    sl, gap = (55 + 3 * j, 6 + 0.6 * j) if j <= 10 else (12, 1.5)
    side = (XX - P0[0]) * nn[0] + (YY - P0[1]) * nn[1]
    up = shift(live, *(-sl * d_ - gap * nn)); lo = shift(live, *(sl * d_ + gap * nn))
    img = np.zeros_like(live); img[side < -gap] = up[side < -gap]; img[side > gap] = lo[side > gap]
    seam = (np.abs(side) <= gap + 1.5) & (np.abs(side) > gap - 0.5); img[seam] = RED
    return img, True

def _tile(text, red=False):
    a, b = text.split(' ') if ' ' in text else (text, '')
    t = Image.new('RGBA', (240, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((5, 10, 233, 76), 7, fill=(0, 0, 0, 90))
    d.rounded_rectangle((0, 4, 228, 70), 7, fill=RED + (255,) if red else (250, 250, 250, 255), outline=BLACK + (255,), width=2)
    c = WHITE if red else BLACK
    d.text((14, 52), a, font=F(MONOB, 44), fill=c, anchor='ls')
    d.text((22 + d.textlength(a, font=F(MONOB, 44)), 52), b, font=F(MONO, 22), fill=c, anchor='ls')
    return t
TILES = [(_tile('Press front'), -66, -106, 1), (_tile('Blade slice'), -126, -122, -1.5), (_tile('Banknote', True), -186, -136, 2)]
SHOULDER = [_tile(t) for t in ('Day dial', 'Orbit ring', 'Letter dive', 'Dolly zoom', 'Live cursor')]
def fx14(k, n, i, live, A, f):    # Head stack
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fcx, crown = f['cx'], f['crown']
    def put(t, x, y, ang, blur=0):
        g = t.rotate(ang, expand=True, resample=Image.BICUBIC)
        if blur > 2: g = Image.fromarray(vblur(np.array(g), blur))
        L.alpha_composite(g, (int(x), int(y)))
    for j, (t, dy, dx, ang) in enumerate(TILES):
        t0 = 2.5 * j; ty = crown + dy
        if k < t0: continue
        u = (k - t0) / 4
        y = lerp(-220, ty, ei(u)) if u < 1 else ty + (-4 if u < 1.4 else 0)
        x = fcx + dx; a_ = ang; vb = (ty + 220) / 4 * 1.2 if u < 1 else 0
        if k >= 20:
            v = clip01((k - 20 - (2 - j) * 0.8) / 7)
            a_ = ang - 30 - 90 * v; x += 700 * v * v; y += 500 * v * v; vb = 0
        put(t, x, y, a_, vb)
    for j, t in enumerate(SHOULDER):
        t0 = 3 + 2 * j; ty = crown + 760 - 62 * j
        if k < t0: continue
        y = lerp(-220, ty, ei((k - t0) / 4)) if k - t0 < 4 else ty
        x = min(fcx - 200, W - 300) + 12 * j * (1 if j % 2 else -1); a_ = [-3, 2, -2, 3, -1][j]
        if k >= 21:
            v = clip01((k - 21 - (4 - j) * 0.6) / 6); x += 700 * v * v; y += 300 * v * v; a_ -= 30 + 90 * v
        put(t, x, y, a_)
    return over(live, L), True

def _disc(r):
    r = max(1, int(round(r))); y, x = np.mgrid[-r:r + 1, -r:r + 1]; k = ((x * x + y * y) <= r * r).astype(np.float32); return k / k.sum()
def fx15(k, n, i, live, A, f):    # Rack focus
    r = 28 * sm((k - 4) / 22)
    if r < 1: return live, True
    room = fill_behind(live, A, 41)
    small = cv2.resize(room, (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    lin = small ** 2.2; bl = cv2.filter2D(lin, -1, _disc(r / 2)) ** (1 / 2.2)
    bg = cv2.resize(np.clip(bl * 255, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    return comp(bg, live, A), True

def _note_plate():
    INK = BLACK
    note = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(note)
    for kk in range(14):
        ph = kk * 0.45
        for side in range(4):
            pts = []
            for q in range(0, 1001):
                u = q / 1000; w = 10 + 6 * math.sin(u * 2 * math.pi * 60 + ph)
                pts.append([(u * W, 8 + w), (u * W, H - 8 - w), (8 + w, u * H), (W - 8 - w, u * H)][side])
            d.line(pts, fill=RED if kk % 5 == 0 else INK, width=1)
    for (x, y) in [(40, 40), (W - 340, 40), (40, H - 110), (W - 340, H - 110)]:
        d.rounded_rectangle((x, y, x + 300, y + 70), 8, fill=PAPER, outline=INK, width=2)
    d.rounded_rectangle((W / 2 - 160, 45, W / 2 + 160, 105), 6, fill=PAPER, outline=INK, width=2)
    d.text((W / 2, 76), 'LC 8254 0698 FX', font=F(SERIFB, 30), fill=RED, anchor='mm')
    ocx, ocy, oa, ob = 540, 600, 380, 520
    for kk in range(40):
        pts = [(ocx + (oa - 10 + 10 * math.sin(14 * t + kk * .16)) * math.cos(t), ocy + (ob - 10 + 10 * math.sin(14 * t + kk * .16)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 900)]
        d.line(pts, fill=INK, width=1)
    micro = 'LUIZ CARVALHO · OITO MIL DUZENTOS E CINQUENTA E QUATRO QUADROS GRAVADOS · VINTE EFEITOS · ' * 2
    for q, ch in enumerate(micro[:150]):
        t = -math.pi / 2 + 2 * math.pi * q / 150; x, y = ocx + (oa - 38) * math.cos(t), ocy + (ob - 38) * math.sin(t)
        g = Image.new('RGBA', (30, 30), (0, 0, 0, 0)); ImageDraw.Draw(g).text((15, 15), ch, font=F(SERIF, 16), fill=INK, anchor='mm')
        g = g.rotate(-math.degrees(t) - 90, resample=Image.BICUBIC); note.paste(g, (int(x - 15), int(y - 15)), g)
    d.rounded_rectangle((90, 1150, 990, 1440), 10, fill=(0xFA, 0xFA, 0xF8), outline=INK, width=2)
    d.text((W / 2, 1395), 'QUADROS GRAVADOS PARA ESTE REEL', font=F(SERIF, 40), fill=INK, anchor='mm')
    scx, scy = W // 2, 1620
    for kk in range(36):
        r0 = 120 + 10 * math.sin(kk)
        pts = [(scx + (r0 + 12 * math.sin(18 * t + kk * .3)) * math.cos(t), scy + (r0 + 12 * math.sin(18 * t + kk * .3)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 600)]
        d.line(pts, fill=RED if kk % 6 == 0 else INK, width=1)
    d.ellipse((scx - 92, scy - 92, scx + 92, scy + 92), fill=PAPER, outline=INK, width=2)
    lg = LOGO.resize((150, int(150 * LOGO.height / LOGO.width)), Image.LANCZOS); note.paste(lg, (scx - 75, scy - 30 - lg.height // 2), lg)
    d.text((scx, scy + 38), 'EDITOR', font=F(SERIF, 16), fill=INK, anchor='mm')
    for x0 in (60, 700):
        for kk in range(10):
            d.line([(x0 + u, 1560 + kk * 12 + 6 * math.sin(u / 7 + kk)) for u in range(0, 320, 2)], fill=INK, width=1)
    d.rounded_rectangle((W / 2 - 170, 1745, W / 2 + 170, 1805), 4, fill=PAPER, outline=INK, width=1)
    d.text((W / 2, 1763), 'ESTA NOTA NÃO É DINHEIRO.', font=F(SERIF, 20), fill=INK, anchor='mm')
    d.text((W / 2, 1788), 'O NÚMERO É REAL.', font=F(SERIF, 20), fill=RED, anchor='mm')
    return note, (ocx, ocy, oa, ob)
NOTE, OVAL = _note_plate()
def engrave(live, A, f, OW, OH, frac):
    img, a = portrait_crop(live, A, f, OW * 2, OH * 2, frac, xbias=-0.15)
    c = cv2.createCLAHE(2.0, (8, 8)).apply(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY))
    c = np.clip(cv2.GaussianBlur(c, (0, 0), 2.0).astype(np.float32) / 255 * a + 0.30 * (1 - a), 0, 1) ** 0.75
    yy, xx = np.mgrid[0:OH * 2, 0:OW * 2].astype(np.float32)
    warp = cv2.GaussianBlur(c, (0, 0), 20) * 28
    l1 = 0.5 + 0.5 * np.sin(2 * np.pi * (yy + warp) / 10.0)
    l2 = 0.5 + 0.5 * np.sin(2 * np.pi * ((yy * 0.866 + xx * 0.5) + warp) / 9.0)
    dd = 1 - c
    ink = ((l1 < dd * 0.95) | ((l2 < (dd - 0.55) * 1.8) & (dd > 0.55))).astype(np.float32)
    ink = cv2.resize(ink, (OW, OH), interpolation=cv2.INTER_AREA)[..., None]
    return (np.array(PAPER, np.float32) * (1 - ink) + np.array(BLACK, np.float32) * ink).astype(np.uint8)
def fx16(k, n, i, live, A, f):    # Banknote
    ocx, ocy, oa, ob = OVAL; OW, OH = 2 * (oa - 55), 2 * (ob - 55)
    note = NOTE.copy(); d = ImageDraw.Draw(note)
    eng = engrave(live, A, f, OW, OH, 0.40)
    mask = Image.new('L', (OW, OH), 0); ImageDraw.Draw(mask).ellipse((0, 0, OW, OH), fill=255)
    note.paste(Image.fromarray(eng), (ocx - OW // 2, ocy - OH // 2), mask)
    d.ellipse((ocx - OW // 2, ocy - OH // 2, ocx + OW // 2, ocy + OH // 2), outline=BLACK, width=4)
    val = '8.254.'; m = 0 if k < 1 else min(len(val), math.ceil(k * len(val) / 12))
    d.text((W / 2, 1300), val[:m], font=F(SERIFC, 200), fill=BLACK, anchor='ms')
    for (x, y) in [(40, 40), (W - 340, 40), (40, H - 110), (W - 340, H - 110)]:
        d.text((x + 150, y + 36), val[:m], font=F(SERIF, 44), fill=BLACK, anchor='mm')
    img = np.array(note)
    if k > 12:
        s = 1 + 0.02 * (k - 12) / (n - 12)
        img = cv2.warpAffine(img, np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return img, False

PATTERN = 'LNNPPNNPPPPPPPPPNNPPPPPP'
def fx17(k, n, i, live, A, f):    # Impact frame (red negative)
    st = PATTERN[min(k, len(PATTERN) - 1)]
    if st == 'L': return live, False
    fh = f['fh']; s = 1.45; cx = f['cx'] - 0.2 * f['fw']; top = f['crown'] - 40
    M = np.float32([[s, 0, W * 0.55 - s * cx], [0, s, -s * top + 0.04 * H]])
    img = cv2.warpAffine(live, M, (W, H), borderMode=cv2.BORDER_REPLICATE); a = cv2.warpAffine(A, M, (W, H)); hard = a > 0.5
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    for _ in range(2): g = cv2.bilateralFilter(g, 9, 60, 60)
    edges = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 21, 9) == 0
    edges = cv2.morphologyEx(edges.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
    ink = edges | (g < 55)
    chin = M[1, 1] * f['y1'] + M[1, 2]
    body = hard & (YY > chin + 30)
    fcx, fcy = M[0, 0] * f['cx'] + M[0, 2], M[1, 1] * f['cy'] + M[1, 2]
    rng = np.random.default_rng(100 + k // 2); lines = np.zeros((H, W), np.uint8)
    for _ in range(240):
        an = rng.uniform(0, 2 * np.pi); w = rng.uniform(0.002, 0.011); r0 = rng.uniform(150, 260)
        pts = [(fcx + r0 * np.cos(an), fcy + r0 * np.sin(an)), (fcx + 3000 * np.cos(an - w), fcy + 3000 * np.sin(an - w)), (fcx + 3000 * np.cos(an + w), fcy + 3000 * np.sin(an + w))]
        cv2.fillPoly(lines, [np.int32(pts)], 255)
    halo = cv2.dilate(hard.astype(np.uint8), np.ones((41, 41), np.uint8)).astype(bool)
    dark = ((lines > 0) & ~halo) | (hard & ink) | body
    cnt = np.zeros((H, W), np.uint8)
    cv2.drawContours(cnt, cv2.findContours(hard.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, 255, 5)
    dark |= cnt > 0
    bgc, inkc = (WHITE, BLACK) if st == 'P' else (RED, BLACK)
    out = np.empty((H, W, 3), np.uint8); out[:] = bgc; out[dark] = inkc
    txt = Image.new('L', (W, H), 0); dt = ImageDraw.Draw(txt)
    fs = 230
    while dt.textlength('IMPACT', font=F(BLACKF, fs)) > 1000: fs -= 6
    dt.text((W / 2, 1400), 'IMPACT', font=F(BLACKF, fs), fill=255, anchor='ms'); tm = np.array(txt) > 0
    ring = cv2.dilate(tm.astype(np.uint8), np.ones((13, 13), np.uint8)).astype(bool)
    out[ring] = BLACK; out[tm] = RED if st == 'P' else WHITE
    if st == 'N': out = shift(out, int(rng.integers(-7, 8)), int(rng.integers(-7, 8)), cv2.BORDER_REPLICATE)
    return out, False

def fx18(k, n, i, live, A, f):    # Dolly zoom
    u = sm((k - 10) / 30); s = 1 + 0.9 * u
    if s <= 1.001: return live, True
    vx, vy = f['cx'] - 80, f['crown'] + 80
    bg = fill_behind(live, A, 41)
    M = np.float32([[s, 0, vx * (1 - s)], [0, s, vy * (1 - s)]])
    z = cv2.warpAffine(bg, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    ds = s - (1 + 0.9 * sm((k - 11) / 30))
    if abs(ds) > 0.005:   # radial zoom blur proportional to speed
        acc = z.astype(np.float32); m_ = 6
        for q in range(1, m_):
            sq = 1 + abs(ds) * q / m_ * 1.5
            acc += cv2.warpAffine(z, np.float32([[sq, 0, vx * (1 - sq)], [0, sq, vy * (1 - sq)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        z = (acc / m_).astype(np.uint8)
    vig = 1 - 0.35 * u * np.clip(((XX - W / 2) ** 2 / (W * W) + (YY - H / 2) ** 2 / (H * H)) * 2.2, 0, 1)
    z = (z * vig[..., None]).astype(np.uint8)
    return comp(z, live, A), True

def _press_plate():
    NINK, NEWS = BLACK, (0xF2, 0xF0, 0xEA)
    pg = Image.new('RGB', (W, H), NEWS); d = ImageDraw.Draw(pg)
    def box(x0, y0, x1, y1, lines, sizes):
        d.rectangle((x0, y0, x1, y1), outline=NINK, width=2); y = y0 + 12
        for ln, (fn, sz) in zip(lines, sizes): d.text(((x0 + x1) / 2, y), ln, font=F(fn, sz), fill=NINK, anchor='mt'); y += sz + 4
    box(30, 60, 200, 160, ['Edição Final', 'Esta página fica à', 'venda por 1,2 segundo'], [(SERIF, 22), (SERIF, 15), (SERIF, 15)])
    box(880, 60, 1050, 160, ['Última Hora', 'Comente EDIT e', 'receba a skill'], [(SERIF, 22), (SERIF, 15), (SERIF, 15)])
    d.text((W / 2, 112), 'O Diário do Reel', font=F(SERIFC, 112), fill=NINK, anchor='mm')
    d.line((30, 262, 1050, 262), fill=RED, width=3); d.line((30, 298, 1050, 298), fill=NINK, width=1)
    d.text((30, 281), 'LUIZCARVALHO.COM', font=F(SERIF, 18), fill=NINK, anchor='lm')
    d.text((W / 2, 281), 'TERÇA-FEIRA, 1º DE DEZEMBRO DE 2026', font=F(SERIF, 18), fill=NINK, anchor='mm')
    d.text((1050, 281), 'COMPOSTO PELO CLAUDE', font=F(SERIF, 18), fill=NINK, anchor='rm')
    d.text((W / 2, 400), '20 EFEITOS DE VÍDEO', font=F(SERIFC, 118), fill=NINK, anchor='mm')
    d.text((W / 2, 515), 'em 20 segundos, feitos pelo Claude.', font=F(SERIFI, 74), fill=NINK, anchor='mm')
    d.line((30, 580, 1050, 580), fill=NINK, width=2)
    d.rectangle((244, 592, 836, 1483), outline=NINK, width=3)
    for yb in range(596, 1480, 12): d.ellipse((238, yb, 246, yb + 8), fill=NINK)
    d.text((544, 1505), 'Luiz Carvalho, lendo a lista, na sua cadeira.', font=F(BOOKI, 20), fill=NINK, anchor='mm')
    def column(x0, x1, y, blocks):
        for kind, text in blocks:
            if kind == 'h': d.text(((x0 + x1) / 2, y), text, font=F(SERIFC, 36), fill=NINK, anchor='mt'); y += 46
            elif kind == 'b': d.text(((x0 + x1) / 2, y), text, font=F(SERIF, 15), fill=NINK, anchor='mt'); y += 22
            elif kind == 'r': d.line((x0, y, x1, y), fill=NINK, width=1); y += 10
            else:
                head, body = text; f_b, f_i = F(BOOK, 17), F(BOOKI, 17); cur = head + ' '; first = True
                for wd in body.split():
                    test = cur + wd + ' '
                    if d.textlength(test, font=f_b) > (x1 - x0):
                        if first: d.text((x0, y), head, font=f_i, fill=NINK); d.text((x0 + d.textlength(head + ' ', font=f_i), y), cur[len(head) + 1:], font=f_b, fill=NINK); first = False
                        else: d.text((x0, y), cur, font=f_b, fill=NINK)
                        y += 22; cur = wd + ' '
                    else: cur = test
                if first: d.text((x0, y), head, font=f_i, fill=NINK); d.text((x0 + d.textlength(head + ' ', font=f_i), y), cur[len(head) + 1:], font=f_b, fill=NINK)
                else: d.text((x0, y), cur, font=f_b, fill=NINK)
                y += 26
        return y
    first9 = [('Live cursor.', 'Um cursor chamado Claude move o homem.'), ('Clone row.', 'Mais três, todos falando.'),
              ('Day dial.', 'A cabeça é o eixo, a sala um mostrador impresso.'), ('Predict keys.', 'Um teclado digita o nome, três sugestões reais.'),
              ('Orbit ring.', 'O texto gira em volta da cabeça, atrás e na frente.'), ('Code body.', 'O código que fez este reel, no formato dele.'),
              ('Post wall.', 'Um quadrado por segundo gravado.'), ('Letter dive.', 'Pela haste de uma letra e de volta ao vivo.'),
              ('Comment drop.', 'Quatro letras caem numa caixa de comentário.')]
    rest = [('Layer explode.', 'O quadro em suas camadas reais.'), ('Sketch words.', 'Uma palavra desenhada a lápis.'),
            ('Blade slice.', 'Um fio branco, duas metades se separam, ainda falando.'), ('Head stack.', 'Blocos empilham na cabeça e desabam.'),
            ('Rack focus.', 'A sala desfoca, o homem fica nítido.'), ('Banknote.', 'Um retrato gravado ao vivo. O número é real.'),
            ('Impact frame.', 'Tinta pura, vermelho e branco, linhas de foco no rosto.'), ('Dolly zoom.', 'A parede avança, o homem mantém o tamanho.'),
            ('Press front.', 'Esta página, impressa a cada quadro, ao vivo na foto.'), ('Paper tear.', 'A página rasga em duas na palavra.')]
    column(30, 228, 596, [('h', 'A Lista'), ('b', 'POR LUIZ'), ('b', 'CARVALHO'), ('r', ''), ('h', 'Os primeiros')] + [('p', x) for x in first9])
    column(852, 1050, 596, [('h', 'O pedido'), ('p', ('', 'Comente EDIT e eu te envio a skill com todas essas edições.')), ('r', ''), ('h', 'O resto')] + [('p', x) for x in rest])
    d.line((236, 590, 236, 1500), fill=NINK, width=1); d.line((844, 590, 844, 1500), fill=NINK, width=1)
    d.line((30, 1530, 1050, 1530), fill=RED, width=3)
    for x in (262, 640, 820): d.line((x, 1540, x, 1900), fill=NINK, width=1)
    d.text((146, 1560), 'Neste Reel', font=F(SERIFC, 32), fill=NINK, anchor='mt')
    _t = {kk: f'0:{st_ // FPS:02d}' for kk, st_, _e in FX}
    idx = [('Live cursor', _t['02']), ('Day dial', _t['04']), ('Comente EDIT', f'0:{CTA_T[0] // FPS:02d}'), ('Layer explode', _t['11']), ('Sketch words', _t['12']),
           ('Blade slice', _t['13']), ('Head stack', _t['14']), ('Banknote', _t['16']), ('Impact frame', _t['17']), ('Dolly zoom', _t['18']), ('Press front', _t['19'])]
    for q, (nme, tm) in enumerate(idx):
        y = 1608 + q * 26; d.text((36, y), nme, font=F(BOOK, 16), fill=NINK); d.text((252, y), tm, font=F(BOOK, 16), fill=NINK, anchor='ra')
        d.line((40 + d.textlength(nme, font=F(BOOK, 16)) + 4, y + 13, 214, y + 13), fill=NINK, width=1)
    for q, ln in enumerate(['"Comente EDIT e eu', 'te envio a skill com', 'todas as edições."']):
        d.text((451, 1560 + 50 * q), ln, font=F(SERIFI, 44), fill=NINK, anchor='mt')
    d.line((272, 1720, 630, 1720), fill=NINK, width=1); d.text((451, 1730), 'Errata', font=F(SERIFC, 30), fill=NINK, anchor='mt')
    d.text((276, 1772), 'O Sr. Carvalho leu os nomes. O Claude fez os', font=F(BOOK, 15), fill=NINK)
    d.text((276, 1794), 'efeitos. Esta edição lamenta a confusão.', font=F(BOOK, 15), fill=NINK)
    box(652, 1550, 808, 1700, ['Skill de', 'Edição com IA', 'POR LUIZ', 'Comente EDIT', 'e receba.'], [(SERIFC, 26), (SERIFC, 26), (SERIF, 15), (BOOKI, 15), (BOOKI, 15)])
    d.text((730, 1730), 'Tempo', font=F(SERIFC, 30), fill=NINK, anchor='mt')
    d.text((656, 1772), 'Interno. Paredes em', font=F(BOOK, 15), fill=NINK); d.text((656, 1794), 'verde neon, uma cadeira.', font=F(BOOK, 15), fill=NINK)
    lg = LOGO.resize((200, int(200 * LOGO.height / LOGO.width)), Image.LANCZOS); pg.paste(lg, (836, 1548), lg)
    d.line((832, 1660, 1050, 1660), fill=NINK, width=1); d.text((935, 1672), 'Expediente', font=F(SERIFC, 30), fill=NINK, anchor='mt')
    for q, ln in enumerate(['Lido em voz alta por', 'Luiz Carvalho. Composto,', 'cortado e impresso pelo', 'Claude, quadro a quadro.']):
        d.text((832, 1714 + q * 22), ln, font=F(BOOK, 15), fill=NINK)
    arr = np.array(pg).astype(np.float32) + np.random.default_rng(1).normal(0, 4, (H, W, 1))
    return np.clip(arr, 0, 255).astype(np.uint8)
PRESS = _press_plate()
def halftone(live, A, f, PW=576, PH=875, p=9):
    img, _ = portrait_crop(live, A, f, PW, PH, 0.36, xbias=-0.2)
    gray = np.clip((cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY), (0, 0), p / 3).astype(np.float32) / 255 - 0.08) / 0.85, 0, 1)
    ht = Image.new('L', (PW, PH), 0); hd = ImageDraw.Draw(ht)
    u = np.array([1, 1]) / math.sqrt(2) * p; v = np.array([-1, 1]) / math.sqrt(2) * p; R = int(math.hypot(PW, PH) / p) + 2
    for a in range(-R, R):
        for b in range(-R, R):
            x, y = PW / 2 + a * u[0] + b * v[0], PH / 2 + a * u[1] + b * v[1]
            if -p < x < PW + p and -p < y < PH + p:
                m = gray[int(np.clip(y, 0, PH - 1)), int(np.clip(x, 0, PW - 1))]; r = p / 2 * math.sqrt(1 - m) * 1.2
                if r > 0.5: hd.ellipse((x - r, y - r, x + r, y + r), fill=255)
    a = np.array(ht, np.float32)[..., None] / 255
    return (np.array((0xF2, 0xF0, 0xEA), np.float32) * (1 - a) + np.array(BLACK, np.float32) * a).astype(np.uint8)
def press_page(live, A, f):
    pg = PRESS.copy(); pg[600:600 + 875, 252:252 + 576] = halftone(live, A, f); return pg
def fx19(k, n, i, live, A, f):    # Press front
    return press_page(live, A, f), False

def fx20(k, n, i, live, A, f):    # Paper tear
    base = over(live, panel(i)) if k >= 4 else live
    if k > 8: return base, k >= 4
    page = press_page(live, A, f)
    rng = np.random.default_rng(5); pts = [520.0]
    for _ in range(64): pts.append(pts[-1] + rng.normal(0, 9))
    xs_ = np.interp(np.arange(H), np.linspace(0, H, len(pts)), pts)
    xm = np.arange(W)[None, :]
    left = (xm < xs_[:, None]).astype(np.float32)
    fib = (np.abs(xm - xs_[:, None]) < 6 + 4 * rng.random((H, 1))).astype(np.float32)
    pw = page.copy(); pw[fib > 0] = (252, 252, 250)
    lx = [-3, -60, -140, -220, -420, -650, -900, -1150, -1400][k]
    rx = [3, 60, 170, 300, 520, 760, 1000, 1250, 1500][k]
    rot = [0, 3, 6, 10, 16, 22, 28, 34, 40][k]
    Ml = np.float32([[1, 0, lx], [0, 1, 0]])
    Mr = cv2.getRotationMatrix2D((W, 0), -rot, 1 + 0.01 * k); Mr[0, 2] += rx
    lmask = np.maximum(left, fib * (xm < xs_[:, None] + 6)); rmask = np.maximum(1 - left, fib * (xm > xs_[:, None] - 6))
    lp, la = cv2.warpAffine(pw, Ml, (W, H)), cv2.warpAffine(lmask, Ml, (W, H))
    rp, ra = cv2.warpAffine(pw, Mr, (W, H)), cv2.warpAffine(rmask, Mr, (W, H))
    if k >= 4: lp, la, rp, ra = hblur(lp, 30), hblur(la, 30), hblur(rp, 40), hblur(ra, 40)
    shadow = cv2.GaussianBlur(np.maximum(la, ra), (0, 0), 20) * .35
    img = comp(base, np.zeros_like(base), shadow); img = comp(img, lp, la); img = comp(img, rp, ra)
    return img, False

FXF = {k: globals()['fx' + k] for k, _, _ in FX}

def render_frame(i, live):
    A = matte(i); f = face(i); show = True; img = live
    for key, s, e in FX:
        if s <= i <= e:
            img, show = FXF[key](i - s, e - s + 1, i, live, A, f); break
    if show: img = over(img, panel(i))
    if i <= 58: img = over(img, HOOK)
    return img

def load(a, b):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', f'{B}/base.mp4', '-vf', f'select=between(n\\,{a}\\,{b - 1})',
                          '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)

def work(job):
    a, b, out = job
    frs = load(a, b)
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for j, fr in enumerate(frs):
        p.stdin.write(render_frame(a + j, fr).tobytes())
    p.stdin.close(); p.wait(); return out

if __name__ == '__main__':
    os.makedirs(f'{B}/out', exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':     # one still per frame index given
        idx = [int(x) for x in sys.argv[2:]]
        tiles = []
        for i in idx:
            fr = load(i, i + 1)[0]; im = render_frame(i, fr)
            t = cv2.resize(cv2.cvtColor(im, cv2.COLOR_RGB2BGR), (360, 640), interpolation=cv2.INTER_AREA)
            cv2.putText(t, str(i), (6, 28), cv2.FONT_HERSHEY_SIMPLEX, .9, (0, 255, 255), 2); tiles.append(t)
        rows = [np.hstack(tiles[r:r + 6] + [np.zeros_like(tiles[0])] * (6 - len(tiles[r:r + 6]))) for r in range(0, len(tiles), 6)]
        cv2.imwrite(f'{B}/out/stills.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85]); print('stills ok')
    else:
        a0, b0 = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, N)
        step = 24; jobs = [(a, min(a + step, b0), f'{B}/out/part_{a:04d}.mp4') for a in range(a0, b0, step)]
        with Pool(10) as pool:
            for o in pool.imap(work, jobs): print(o, flush=True)
        open(f'{B}/out/parts.txt', 'w').write(''.join(f"file '{os.path.basename(o)}'\n" for _, _, o in jobs))
        subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{B}/out/parts.txt', '-c', 'copy', f'{B}/out/fx.mp4'], check=True)
        print('ok')
