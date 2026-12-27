#!/usr/bin/env python3
"""Avatara Ink renderer: painted pictures + chant -> 9:16 video with black/gold ensō brush transitions
and Amita lyrics. Usage:
  python3 render.py config.json            # full video
  python3 render.py config.json --stills 0.5,8.3,8.6   # check frames only (JPGs next to the output)
Config (JSON):
{
  "audio": "chant section.mp3",          # already cut to the section used (e.g. 1:23-2:08)
  "speed": 1.0,                          # 1.0 = normal; tap times are always at 1x and are divided by this
  "out": "/path/Video.mp4",
  "workdir": "/path/work",               # lyric PNGs go here
  "segments": [                          # in order; first one starts at 0
    {"image": "AV00.png", "at": 0,     "dev": "",        "name": "Sri Maha Vishnu"},
    {"image": "AV01.png", "at": 2.63,  "dev": "हंसः",    "name": "Hamsa Avatar"},
    {"image": "AV03.png", "at": 6.02,  "dev": "मत्स्यश्च", "name": "Matsya Avatar",
       "dev2": "प्रादुर्भावा द्विजोत्तम", "at2": 10.6},      # optional second lyric inside a segment
    {"image": "AV00.png", "at": 43.0,  "dev": "",        "name": "Sri Maha Vishnu"}
  ]
}
"at" = the moment (1x seconds from the start of the audio file) the name is sung; the brush ring
finishes exactly then.
"""
import sys, os, json, math, subprocess, numpy as np, cv2, cairocffi as cairo

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', 'assets', 'fonts')
cfg = json.load(open(sys.argv[1]))
STILLS = sys.argv[sys.argv.index('--stills') + 1] if '--stills' in sys.argv else ''
W, H, FPS = 1080, 1920, 30
SPEED = float(cfg.get('speed', 1.0))
SEG = cfg['segments']
AUDIO, OUT = cfg['audio'], cfg['out']
WORK = os.path.abspath(cfg.get('workdir', os.path.dirname(os.path.abspath(OUT))))
os.makedirs(WORK, exist_ok=True)
T = [s['at'] / SPEED for s in SEG]; T[0] = 0.0
N = len(SEG)
DUR = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', AUDIO],
                           capture_output=True, text=True).stdout) / SPEED
D = [0] + [min(0.75, 0.75 * (T[k] - T[k - 1])) for k in range(1, N)]
CX, CY = 540, 1110
LY_Y = 244          # lyric band centre: clear of Instagram's top bar, above the figures

def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)

# ---------- lyric PNGs (browser renders Devanagari shaping correctly) ----------
def make_lyrics():
    from playwright.sync_api import sync_playwright
    for f in ('Amita-Bold.ttf', 'Cormorant-Italic.ttf'):
        dst = os.path.join(WORK, f)
        if not os.path.exists(dst):
            open(dst, 'wb').write(open(os.path.join(FONTS, f), 'rb').read())
    html = '''<html><head><style>@font-face{font-family:A;src:url(Amita-Bold.ttf)}@font-face{font-family:C;src:url(Cormorant-Italic.ttf)}
html,body{margin:0;background:transparent}#b{display:inline-block;padding:18px 40px;text-align:center}
.d{font:%dpx/1.3 A;color:#141210;white-space:nowrap}.t{font:500 %dpx C;font-style:italic;color:#9a6f1f;white-space:nowrap;margin-top:-4px}</style></head>
<body><div id="b">%s<div class="t">%s</div></div></body></html>'''
    items = []
    for k, s in enumerate(SEG):
        items.append((f'L{k:02d}a', s.get('dev', ''), s.get('name', '')))
        if s.get('dev2'): items.append((f'L{k:02d}b', s['dev2'], s.get('name', '')))
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 400})
        for key, d, t in items:
            if not d and not t: continue
            big = 124 if len(d) < 12 else 96
            dv = f'<div class="d">{d}</div>' if d else ''
            open(os.path.join(WORK, 'x.html'), 'w').write(html % (big, 54 if d else 70, dv, t))
            pg.goto('file://' + os.path.join(WORK, 'x.html')); pg.wait_for_timeout(250)
            pg.locator('#b').screenshot(path=os.path.join(WORK, key + '.png'), omit_background=True)
        b.close()

# ---------- plates: paper + picture scaled 0.9, lower in frame, feathered ----------
def plate(path):
    src = cv2.imread(path)
    src = cv2.resize(src, (1152, 2048), interpolation=cv2.INTER_AREA) if src.shape[:2] != (2048, 1152) else src
    b = 24
    edge = np.concatenate([src[:b].reshape(-1, 3), src[-b:].reshape(-1, 3), src[:, :b].reshape(-1, 3), src[:, -b:].reshape(-1, 3)])
    col = np.median(edge, 0).astype(np.float32)
    g = np.random.default_rng(len(path)).normal(0, 3.0, (H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 1.2), (W, H))[..., None]
    paper = np.ones((H, W, 3), np.float32) * col + g
    s = 0.9; w, h = int(W * s), int(H * s)
    img = cv2.resize(src, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
    x0, y0 = (W - w) // 2, H - h
    f = 70
    m = np.zeros((h, w), np.float32); m[f:, f:-f] = 1
    m = cv2.GaussianBlur(m, (0, 0), f / 2.2)
    m[h - f:, :] = np.maximum(m[h - f:, :], m[h - f - 1:h - f, :])
    m = m[..., None]
    out = paper.copy()
    out[y0:, x0:x0 + w] = paper[y0:, x0:x0 + w] * (1 - m) + img * m
    return out.clip(0, 255).astype(np.uint8)

PL = {}
for s in SEG:
    if s['image'] not in PL: PL[s['image']] = plate(s['image'])

def zoomed(k, t):
    t0 = T[k] - D[k]; t1 = (T[k + 1] if k + 1 < N else DUR)
    u = min(max((t - t0) / max(t1 - t0, 0.1), 0), 1)
    z = 1.0 + 0.035 * u
    M = np.float32([[z, 0, CX - z * CX], [0, z, CY - z * CY]])
    return cv2.warpAffine(PL[SEG[k]['image']], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------- ensō brush rings ----------
def ring(R, th0, th1, cols, nb, seed, span=330.0, a0=-90.0, drops=12):
    rng = np.random.default_rng(seed)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    steps = int(span * 2)
    th = np.linspace(0, span, steps)
    thick = th0 + (th1 - th0) * (th / span) ** 1.1
    thick = thick * np.clip(0.55 + th / 18, 0, 1)
    p1, p2 = rng.uniform(0, 6.28, 2)
    DR = 26 * np.sin(np.radians(th) + p1) + 12 * np.sin(np.radians(th) * 2.3 + p2)
    for _ in range(nb):
        u = float(np.clip(rng.normal(0, 0.45), -1, 1))
        col = cols[rng.integers(len(cols))]
        a = rng.uniform(0.45, 1.0) * (1 - 0.35 * abs(u))
        c.set_source_rgba(col[0], col[1], col[2], a); c.set_line_width(rng.uniform(1.2, 4.8))
        ph = rng.uniform(0, 6.28); wob = rng.uniform(1, 4)
        r = R + DR + u * thick / 2 + wob * np.sin(th / 17 + ph)
        dry = 0.002 + 0.03 * (th / span) ** 2 + 0.02 * abs(u) ** 3
        pen = False
        for j in range(int(rng.uniform(0, 0.06) * steps * abs(u)), steps):
            ang = math.radians(a0 + th[j])
            x, y = CX + r[j] * math.cos(ang), CY + r[j] * math.sin(ang)
            if rng.random() < dry[j]:
                if pen: c.stroke(); pen = False
                continue
            if not pen: c.move_to(x, y); pen = True
            else: c.line_to(x, y)
        if pen: c.stroke()
    for _ in range(drops):
        t = rng.uniform(0.55, 1.0) * span; ang = math.radians(a0 + t)
        rr = R + rng.uniform(20, 90) * rng.choice([-1, 1])
        col = cols[0]; c.set_source_rgba(col[0], col[1], col[2], rng.uniform(.6, 1))
        c.arc(CX + rr * math.cos(ang), CY + rr * math.sin(ang), rng.uniform(1.5, 6), 0, 6.283); c.fill()
    buf = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
    alpha = buf[..., 3].astype(np.float32) / 255
    rgb = buf[..., :3].astype(np.float32) / np.maximum(alpha[..., None], 1e-3)
    yy, xx = np.mgrid[0:H, 0:W]
    param = (((np.degrees(np.arctan2(yy - CY, xx - CX)) - a0) % 360) / span).astype(np.float32)
    return rgb.clip(0, 255), alpha, param

BLACK = [(0.08, 0.07, 0.063), (0.13, 0.12, 0.11), (0.2, 0.18, 0.17)]
GOLD = [(0.72, 0.53, 0.17), (0.85, 0.68, 0.33), (0.55, 0.39, 0.12), (0.93, 0.79, 0.45)]
_rings = {}
def rings_for(k):
    if k not in _rings:
        a0 = [-90, -30, 200, 40, -150, 120, 10, -60, 170, 80, -110, -90][k % 12]
        blk = ring(440, 118, 30, BLACK, 190, 100 + k, a0=a0)
        gld = ring(372, 40, 10, GOLD, 80, 200 + k, a0=a0 + 28, span=290, drops=8)
        if k % 2:
            blk = tuple(np.ascontiguousarray(x[:, ::-1]) for x in blk)
            gld = tuple(np.ascontiguousarray(x[:, ::-1]) for x in gld)
        _rings[k] = (blk, gld)
    return _rings[k]

def put_ring(frame, rg, p, fade):
    rgb, alpha, param = rg
    if p <= 0 or fade <= 0: return frame
    a = (np.clip((p - param) / 0.02, 0, 1) * alpha * fade * 0.92)[..., None]
    return frame * (1 - a) + rgb * a

# ---------- ink-bleed dissolve ----------
rng0 = np.random.default_rng(7)
qh, qw = H // 4, W // 4
noise = np.zeros((qh, qw), np.float32)
for octv, amp in [(6, 1), (12, .5), (24, .25), (48, .12)]:
    noise += amp * cv2.resize(rng0.random((octv * 2, octv), dtype=np.float32), (qw, qh), interpolation=cv2.INTER_CUBIC)
noise = (noise - noise.min()) / (noise.max() - noise.min())
yy, xx = np.mgrid[0:qh, 0:qw]
KEY = (0.5 * noise + 0.5 * np.clip(np.hypot(xx - CX / 4, yy - CY / 4) / 300, 0, 1)).astype(np.float32)

def dissolve(old, new, v):
    if v <= 0: return old.astype(np.float32)
    if v >= 1: return new.astype(np.float32)
    m = cv2.resize(np.clip((v * 1.3 - KEY) / 0.12, 0, 1), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return old * (1 - m) + new.astype(np.float32) * m

# ---------- lyric schedule ----------
LYR = []
for k, s in enumerate(SEG):
    t_in = 0.25 if k == 0 else T[k] - 0.12
    t_out = (T[k + 1] - 0.32) if k + 1 < N else 999
    if s.get('dev2'):
        mid = s['at2'] / SPEED
        LYR += [(f'L{k:02d}a', t_in, mid - 0.05), (f'L{k:02d}b', mid, t_out)]
    elif s.get('dev') or s.get('name'):
        LYR.append((f'L{k:02d}a', t_in, t_out))

def put_lyric(frame, t):
    for key, a, b in LYR:
        if not (a <= t <= b + 0.2): continue
        im = LP[key]; h, w = im.shape[:2]
        x0 = (W - w) // 2; y0 = LY_Y - h // 2
        reveal = ease((t - a) / 0.38) * (w + 60)
        wipe = np.clip((reveal - np.arange(w, dtype=np.float32)) / 60, 0, 1)[None, :]
        out = 1 - ease((t - b) / 0.2) if t > b else 1
        al = (im[..., 3] / 255 * wipe * out)[..., None]
        frame[y0:y0 + h, x0:x0 + w] = frame[y0:y0 + h, x0:x0 + w] * (1 - al) + im[..., :3] * al
    return frame

def frame_at(t):
    k = max([i for i in range(N) if T[i] - D[i] <= t] + [0])
    if k > 0 and t < T[k]:
        u = (t - (T[k] - D[k])) / D[k]
        f = dissolve(zoomed(k - 1, t), zoomed(k, t), ease((u - 0.3) / 0.7))
        blk, gld = rings_for(k)
        f = put_ring(f, blk, ease(u / 0.62), 1)
        f = put_ring(f, gld, ease((u - 0.12) / 0.62), 1)
    else:
        f = zoomed(k, t).astype(np.float32)
        if k > 0:
            nxt = (T[k + 1] - D[k + 1]) if k + 1 < N else DUR
            fade = 1 - ease((t - T[k]) / max(0.15, min(0.4, nxt - T[k])))
            if fade > 0:
                blk, gld = rings_for(k)
                f = put_ring(f, blk, 1, fade); f = put_ring(f, gld, 1, fade)
    return put_lyric(f, t).clip(0, 255).astype(np.uint8)

make_lyrics()
LP = {key: cv2.imread(os.path.join(WORK, key + '.png'), cv2.IMREAD_UNCHANGED).astype(np.float32) for key, _, _ in LYR}

if STILLS:
    for s in STILLS.split(','):
        cv2.imwrite(os.path.join(WORK, f'still_{s}.jpg'), cv2.resize(frame_at(float(s)), (540, 960)), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print('stills in', WORK); sys.exit()

af = ['-af', f'atempo={SPEED}'] if SPEED != 1.0 else []
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', AUDIO, *af, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)):
    ff.stdin.write(frame_at(n / FPS).tobytes())
ff.stdin.close(); ff.wait()
print('done', OUT, round(DUR, 2), 's')
