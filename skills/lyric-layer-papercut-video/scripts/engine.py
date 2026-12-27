import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
RAW, CUT = 'raw', 'cut'
FONT = _os.path.join(_HERE, '..', 'fonts', 'Cinzel.ttf')
rng = np.random.default_rng(7)

# ---------- easing ----------
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_back(x, s=1.5):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def ease_inout(x): x = clamp(x); return x * x * (3 - 2 * x)

# ---------- assets ----------
def premul(rgba):
    a = rgba[..., 3:4] / 255.
    return np.concatenate([rgba[..., :3] / 255. * a, a], -1).astype(np.float32)

def load_plate(n):
    im = Image.open(f'{RAW}/{n}.webp').convert('RGB')
    s = max(W * 1.08 / im.width, H * 1.08 / im.height)       # margin for push-in
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0, y0 = (im.width - round(W * 1.08)) // 2, (im.height - round(H * 1.08)) // 2
    im = im.crop((x0, y0, x0 + round(W * 1.08), y0 + round(H * 1.08)))
    a = np.asarray(im).astype(np.float32) / 255.
    return np.concatenate([a, np.ones_like(a[..., :1])], -1)

class Layer:
    """A cut-out sized to w (or h) px; anchor = bottom-centre."""
    def __init__(self, img, w=None, h=None, depth=1.0, shadow=True):
        if isinstance(img, str): img = Image.open(f'{CUT}/{img}.png').convert('RGBA')
        sc = (w / img.width) if w else (h / img.height)
        sc *= 1.06  # headroom for camera push
        img = img.resize((max(1, round(img.width * sc)), max(1, round(img.height * sc))), Image.LANCZOS)
        self.px = premul(np.asarray(img).astype(np.float32))
        self.base = 1 / 1.06
        self.depth = depth
        if shadow:
            a = self.px[..., 3]
            pad = 40
            sa = np.pad(a, pad)
            sa = cv2.GaussianBlur(sa, (0, 0), 9) * 0.55
            self.sh = np.zeros(sa.shape + (4,), np.float32); self.sh[..., 3] = sa
            self.shpad = pad
        else:
            self.sh = None
        self.h, self.w = self.px.shape[:2]

def blit(canvas, px, cx, by, s, alpha=1.0, add=False):
    """Draw premultiplied px with bottom-centre at (cx,by), scale s."""
    h, w = px.shape[:2]
    dw, dh = w * s, h * s
    x0, y0 = cx - dw / 2, by - dh
    X0, Y0 = max(0, int(math.floor(x0))), max(0, int(math.floor(y0)))
    X1, Y1 = min(W, int(math.ceil(x0 + dw))), min(H, int(math.ceil(y0 + dh)))
    if X1 <= X0 or Y1 <= Y0 or alpha <= 0: return
    M = np.float32([[s, 0, x0 - X0], [0, s, y0 - Y0]])
    out = cv2.warpAffine(px, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    if alpha != 1: out = out * alpha
    reg = canvas[Y0:Y1, X0:X1]
    if add: reg[..., :3] += out[..., :3]
    else: reg[...] = out + reg * (1 - out[..., 3:4])

# ---------- title card (paper label) ----------
def make_card(title, sub=None, big=False):
    f1 = ImageFont.truetype(FONT, 130 if big else 54); f1.set_variation_by_axes([700])
    f2 = ImageFont.truetype(FONT, 38 if big else 30); f2.set_variation_by_axes([600])
    tmp = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    tw = tmp.textlength(title, font=f1); sw = tmp.textlength(sub, font=f2) if sub else 0
    pw = int(max(tw, sw) + 120); ph = 150 if (sub and not big) else (110 if not big else 190)
    if big and sub: ph = 290
    im = Image.new('RGBA', (pw + 60, ph + 60), (0, 0, 0, 0))
    # torn paper edge
    pts = []
    for x in np.linspace(30, 30 + pw, 40): pts.append((x, 30 + rng.uniform(-4, 4)))
    for y in np.linspace(30, 30 + ph, 12): pts.append((30 + pw + rng.uniform(-4, 4), y))
    for x in np.linspace(30 + pw, 30, 40): pts.append((x, 30 + ph + rng.uniform(-4, 4)))
    for y in np.linspace(30 + ph, 30, 12): pts.append((30 + rng.uniform(-4, 4), y))
    paper = Image.new('L', im.size, 0); ImageDraw.Draw(paper).polygon(pts, fill=255)
    col = (241, 228, 200) if not big else (30, 26, 22)
    base = Image.new('RGBA', im.size, col + (255,))
    noise = (np.asarray(Image.effect_noise(im.size, 18)).astype(np.float32) - 128) / 6
    arr = np.asarray(base).astype(np.float32); arr[..., :3] += noise[..., None]
    base = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    im.paste(base, (0, 0), paper)
    d = ImageDraw.Draw(im)
    ink = (70, 38, 18) if not big else (226, 186, 112)
    ty = 30 + (24 if sub else (ph - 70) // 2) if not big else 60
    d.text((30 + (pw - tw) / 2, ty), title, font=f1, fill=ink)
    if sub:
        d.text((30 + (pw - sw) / 2, ty + (72 if not big else 165)), sub, font=f2, fill=(150, 80, 30) if not big else (180, 170, 150))
    return Layer(im, w=im.width, shadow=True, depth=0.0)

# ---------- particles ----------
class Particles:
    def __init__(self, kind, n, box):
        self.kind, self.n = kind, n
        x0, y0, x1, y1 = box
        self.p = np.c_[rng.uniform(x0, x1, n), rng.uniform(y0, y1, n)]
        self.v = {'ember': np.c_[rng.normal(0, 15, n), rng.uniform(-140, -60, n)],
                  'snow': np.c_[rng.normal(-60, 20, n), rng.uniform(80, 180, n)],
                  'dust': np.c_[rng.normal(0, 120, n), rng.normal(-20, 30, n)],
                  'star': np.zeros((n, 2))}[kind]
        self.r = rng.uniform(1.5, 4.5, n); self.ph = rng.uniform(0, 6.28, n); self.box = box
    def draw(self, canvas, t, amt=1.0):
        if amt <= 0: return
        layer = np.zeros((H, W, 4), np.float32)
        p = self.p + self.v * t
        x0, y0, x1, y1 = self.box
        p[:, 0] = x0 + np.mod(p[:, 0] - x0, x1 - x0); p[:, 1] = y0 + np.mod(p[:, 1] - y0, y1 - y0)
        col = {'ember': (1.0, .55, .15), 'snow': (.95, .97, 1.), 'dust': (.85, .7, .45), 'star': (1, .95, .8)}[self.kind]
        for (x, y), r, ph in zip(p, self.r, self.ph):
            a = amt * (0.5 + 0.5 * math.sin(t * 5 + ph)) if self.kind in ('ember', 'star') else amt * 0.8
            cv2.circle(layer, (int(x), int(y)), int(r), (col[0] * a, col[1] * a, col[2] * a, a), -1, cv2.LINE_AA)
        layer = cv2.GaussianBlur(layer, (0, 0), 1.2)
        if self.kind == 'ember': canvas[..., :3] += layer[..., :3] * 1.2
        else: canvas[...] = layer + canvas * (1 - layer[..., 3:4])

def beam(canvas, x_top, x_bot, y_bot, width, col, amt, glow_r=0):
    if amt <= 0: return
    lay = np.zeros((H, W, 3), np.float32)
    pts = np.int32([[x_top - width * .35, -10], [x_top + width * .35, -10], [x_bot + width / 2, y_bot], [x_bot - width / 2, y_bot]])
    cv2.fillPoly(lay, [pts], col)
    lay = cv2.GaussianBlur(lay, (0, 0), width * .35)
    core = np.zeros_like(lay)
    cv2.fillPoly(core, [np.int32([[x_top - width * .08, -10], [x_top + width * .08, -10], [x_bot + width * .12, y_bot], [x_bot - width * .12, y_bot]])], (1, 1, 1))
    lay += cv2.GaussianBlur(core, (0, 0), 6) * .8
    if glow_r:
        g = np.zeros_like(lay); cv2.circle(g, (int(x_bot), int(y_bot)), glow_r, col, -1)
        lay += cv2.GaussianBlur(g, (0, 0), glow_r * .6) * 1.2
    canvas[..., :3] += lay * amt

_GC = {}
def glow(canvas, x, y, r, col, amt):
    if amt <= 0: return
    k = (int(x), int(y), int(r), tuple(col), W, H)
    if k not in _GC:
        g = np.zeros((H, W, 3), np.float32); cv2.circle(g, (int(x), int(y)), int(r), col, -1)
        _GC[k] = cv2.GaussianBlur(g, (0, 0), r * .7)
    canvas[..., :3] += _GC[k] * amt

# ---------- scene engine ----------
# a layer item: dict(L=Layer, x=cx, y=bottom, t=start, d=dur, mode, extra)
def place(item, t):
    L = item['L']; x, y, s, a = item['x'], item['y'], L.base, 1.0
    t0, d, mode = item['t'], item.get('d', .75), item.get('mode', 'rise')
    p = (t - t0) / d
    if p < 0: return None
    if mode == 'rise': y += 420 * (1 - ease_back(p, 1.2)); a = clamp(p * 3)
    elif mode == 'drop': y -= 500 * (1 - ease_back(p, 1.3)); a = clamp(p * 3)
    elif mode == 'left': x -= 1300 * (1 - ease_out(p))
    elif mode == 'right': x += 1300 * (1 - ease_out(p))
    elif mode == 'pop': s *= 0.55 + 0.45 * ease_back(p, 1.8); a = clamp(p * 2.5)
    elif mode == 'fade': a = ease_inout(p)
    elif mode == 'path':
        (sx, sy), e = item['from'], ease_out(p)
        x, y = sx + (x - sx) * e, sy + (y - sy) * e; a = clamp(p * 4)
    elif mode == 'charge':
        e = ease_out(p); s *= 0.32 + 0.68 * e; a = clamp(p * 4); fy = item.get('from_y', y - 280); y = fy + (y - fy) * e
    if 'drift' in item and p >= 1:
        k = t - (t0 + d); x += item['drift'][0] * k; y += item['drift'][1] * k
    if 'flicker' in item: s *= 1 + 0.025 * math.sin(t * 13) + 0.015 * math.sin(t * 29)
    return x, y, s, a

def draw_frame(sc, t, f, N):
    dur = sc['dur']; plate = sc['plate']
    cam = 1 + 0.045 * ease_inout(t / dur)
    canvas = np.zeros((H, W, 4), np.float32)
    # plate with mild push
    ps = (1 / 1.08) * (1 + 0.03 * ease_inout(t / dur))
    blit(canvas, plate, W / 2, H / 2 + plate.shape[0] * ps / 2, ps)
    for fx in sc.get('fx_back', []): fx(canvas, t)
    for it in sc['layers']:
        r = place(it, t)
        if r is None: continue
        x, y, s, a = r
        L = it['L']; c = 1 + (cam - 1) * L.depth * 1.6
        x, y = W / 2 + (x - W / 2) * c, H / 2 + (y - H / 2) * c; s *= c
        if L.sh is not None:
            dx, dy = getattr(L, 'sho', (10, 16))
            blit(canvas, L.sh, x + dx, y + dy + L.shpad * s, s, a)
        blit(canvas, L.px, x, y, s, a)
        for fx in it.get('fx', []): fx(canvas, t)
    for fx in sc.get('fx_front', []): fx(canvas, t)
    if 'card' in sc:
        C = sc['card']; p = (t - .35) / .7
        if p >= 0:
            y = 70 + C.h * C.base - 300 * (1 - ease_back(p, 1.4))
            blit(canvas, C.sh, W / 2 + 8, y + 12 + C.shpad * C.base, C.base, clamp(p * 3))
            blit(canvas, C.px, W / 2, y, C.base, clamp(p * 3))
    # vignette + fade in from black for first 4 frames
    img = canvas[..., :3]
    img *= VIG
    if f < 4: img *= f / 4
    if f > N - 3 and sc.get('fade_out'): img *= (N - f) / 3
    return img

def render_scene(sc, out):
    dur = sc['dur']; N = int(round(dur * FPS))
    plate = sc['plate']
    tmp = out[:-4] + '.part.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for f in range(N):
        img = draw_frame(sc, f / FPS, f, N)
        ff.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, out)

yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.35 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2)[..., None].astype(np.float32)
