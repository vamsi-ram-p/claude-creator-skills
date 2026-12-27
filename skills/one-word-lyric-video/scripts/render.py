"""One word at a time: lyric video renderer.

Usage:
  python3 render.py config.json                 # full video
  python3 render.py config.json stills 9.6 15.4 # check frames only

Painted scenes come in dark/lit pairs. Every window that is bright in the lit
version becomes its own light, switched on and off on the song's beats and word
starts. One big word at a time sits in the empty sky. See SKILL.md for the
config format.
"""
import cv2, numpy as np, json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(sys.argv[1]))
os.chdir(os.path.dirname(os.path.abspath(sys.argv[1])))

W, H = cfg.get('size', [1080, 1920]); FPS = cfg.get('fps', 30)
START, DUR = cfg['audio_start'], cfg['duration']
FONT = cfg.get('font', os.path.join(HERE, '..', 'fonts', 'BodoniModa-500.ttf'))
rng = np.random.default_rng(cfg.get('seed', 7))

# ---------- scenes ----------
def load(p):
    im = cv2.imread(p)
    if im is None:  # webp etc. fallback
        im = cv2.cvtColor(np.array(Image.open(p).convert('RGB')), cv2.COLOR_RGB2BGR)
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)

def align(D, L):
    g1 = cv2.cvtColor(D, cv2.COLOR_BGR2GRAY).astype(np.float32)
    g2 = cv2.cvtColor(L, cv2.COLOR_BGR2GRAY).astype(np.float32)
    (dx, dy), _ = cv2.phaseCorrelate(g1, g2)
    if abs(dx) > 1.5 or abs(dy) > 1.5:
        print(f'aligning lit image by {dx:.1f},{dy:.1f}px')
        M = np.float32([[1, 0, -dx], [0, 1, -dy]])
        L = cv2.warpAffine(L, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    return L

def build(sc):
    D = load(sc['dark']); L = align(D, load(sc['lit']))
    bright = L.astype(np.int16).sum(2) - D.astype(np.int16).sum(2)
    warm = L[:, :, 2].astype(np.int16) - L[:, :, 0].astype(np.int16)
    core = ((bright > sc.get('bright_min', 90)) & (warm > sc.get('warm_min', 25))).astype(np.uint8)
    core = cv2.morphologyEx(core, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(core)
    labd = cv2.dilate(lab.astype(np.float32), np.ones((9, 9), np.uint8)).astype(np.int32)
    labd[lab > 0] = lab[lab > 0]
    wgt = np.clip((bright.astype(np.float32) - 15) / 110.0, 0, 1) * (labd > 0)
    wgt = cv2.GaussianBlur(wgt, (5, 5), 0)
    print(f"{sc['name']}: {n - 1} lights found")
    return dict(D=D.astype(np.float32), diff=L.astype(np.float32) - D.astype(np.float32),
                lab=labd, w=wgt[..., None], n=n, big=st[:, 4] > 1500 * (W / 1152) ** 2,
                cx=sc.get('text_x', 0.5))

SC = {s['name']: build(s) for s in cfg['scenes']}

# ---------- words ----------
WORDS = [(w['t'], w['word'].upper(), w.get('size', 'M'), w.get('end')) for w in cfg['words']]
BIG = {w.upper() for w in cfg.get('big_words', [])}
CUTS = [(c['t'], c['scene']) for c in cfg['cuts']]
XF = cfg.get('scene_fade', 0.35)
TEXT_Y = cfg.get('text_y', 0.215)

CAP = {'L': 330, 'M': 250, 'S': 175}
def sprite(word, cls, maxw_frac):
    f = ImageFont.truetype(FONT, int(CAP[cls] * 1.42))
    bb = f.getbbox(word)
    im = Image.new('L', (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), 0)
    ImageDraw.Draw(im).text((20 - bb[0], 20 - bb[1]), word, font=f, fill=255)
    a = np.array(im)
    a = cv2.resize(a, (max(1, int(a.shape[1] * 0.56)), a.shape[0]), interpolation=cv2.INTER_AREA)  # tall condensed
    maxw = int(W * maxw_frac)
    if a.shape[1] > maxw:
        a = cv2.resize(a, (maxw, int(a.shape[0] * maxw / a.shape[1])), interpolation=cv2.INTER_AREA)
    return a.astype(np.float32) / 255.0

SPR = [sprite(w, c, cfg.get('max_word_width', 0.58)) for _, w, c, _ in WORDS]
TXT = np.array(cfg.get('text_rgb', [218, 228, 229]), np.float32)[::-1]
SHD = np.array(cfg.get('shadow_rgb', [28, 52, 62]), np.float32)[::-1]

def word_end(i):
    if WORDS[i][3] is not None: return WORDS[i][3]
    return WORDS[i + 1][0] if i + 1 < len(WORDS) else DUR

def word_alpha(i, t):
    s, e = WORDS[i][0], word_end(i)
    if t < s or t > e: return 0.0
    gap = (WORDS[i + 1][0] - e) if i + 1 < len(WORDS) else 1
    a_in = np.clip((t - s) / 0.07, 0, 1)
    a_out = np.clip((e - t) / (0.18 if gap > 0.3 else 0.06), 0, 1)
    return float(min(a_in, a_out)) * 0.9

# ---------- lights ----------
beats = json.load(open(cfg['beats_file']))['beats']
ev = []
for t in sorted(set([round(b, 2) for b in beats] + [w[0] for w in WORDS])):
    if not ev or t - ev[-1] >= 0.12: ev.append(t)
ev = np.array(ev)
SECTIONS = cfg.get('light_levels', [])  # [{"from":0,"to":8.4,"start":0.25,"end":0.6}]

def target_frac(t):
    base = cfg.get('light_base', 0.42)
    for s in SECTIONS:
        if s['from'] <= t < s['to']:
            base = s['start'] + (s['end'] - s['start']) * (t - s['from']) / max(s['to'] - s['from'], 1e-3)
    hit = [w for w in WORDS if abs(w[0] - t) < 0.09]
    if hit: base += 0.35 if hit[0][1] in BIG else 0.15
    return min(base, 0.9)

def schedule(sc):
    n = sc['n']; on = np.zeros(n, bool); hist = []
    for t in ev:
        f = target_frac(t)
        on = np.where(rng.random(n) < 0.55, on, rng.random(n) < f)
        on[0] = False; on[sc['big']] = f > 0.45
        hist.append(on.copy())
    return np.array(hist)

for sc in SC.values(): sc['hist'] = schedule(sc)

def light_state(sc, t):
    k = np.searchsorted(ev, t, side='right') - 1
    if k < 0: return np.zeros(sc['n'], np.float32)
    cur = sc['hist'][k].astype(np.float32)
    prev = sc['hist'][k - 1].astype(np.float32) if k > 0 else np.zeros_like(cur)
    dt = t - ev[k]
    lv = np.where(cur > prev, min(dt / 0.04, 1.0), np.where(cur < prev, max(1 - dt / 0.16, 0.0), cur))
    lv[0] = 0
    return lv.astype(np.float32)

def scene_frame(name, t):
    sc = SC[name]
    return sc['D'] + sc['diff'] * (light_state(sc, t)[sc['lab']][..., None] * sc['w'])

def scene_at(t):
    cur, prev, tc = CUTS[0][1], None, 0
    for c, n in CUTS:
        if t >= c: prev, cur, tc = cur, n, c
    if prev and prev != cur and t - tc < XF:
        return [(prev, 1 - (t - tc) / XF), (cur, (t - tc) / XF)]
    return [(cur, 1.0)]

def frame(t):
    parts = scene_at(t)
    img = sum(scene_frame(n, t) * a for n, a in parts)
    main = parts[-1][0] if parts[-1][1] >= 0.5 else parts[0][0]
    cx = int(W * SC[main]['cx'])
    for i in range(len(WORDS)):
        a = word_alpha(i, t)
        if a <= 0: continue
        s = SPR[i]; h, w = s.shape
        x0 = int(np.clip(cx - w / 2, 20, W - w - 20)); y0 = int(H * TEXT_Y) - h // 2
        roi = img[y0:y0 + h, x0:x0 + w]
        sh = (cv2.GaussianBlur(s, (0, 0), 9) * 0.45 * a)[..., None]
        roi = roi * (1 - sh) + SHD * sh
        al = (s * a)[..., None]
        img[y0:y0 + h, x0:x0 + w] = roi * (1 - al) + TXT * al
    return np.clip(img, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'stills':
        for t in map(float, sys.argv[3:]):
            cv2.imwrite(f'still_{t:05.2f}.jpg', frame(t))
        sys.exit()
    out = cfg.get('output', 'video.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-ss', str(START), '-t', str(DUR), '-i', cfg['audio'],
                          '-af', f'afade=t=in:d=0.25,afade=t=out:st={DUR - 0.6}:d=0.6',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out],
                         stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    print('wrote', out)
