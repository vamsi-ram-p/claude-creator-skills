"""Lyric Building Lights: lyric video renderer.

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
    # group windows into buildings / clusters for stutter chases
    cents = np.array([[st[i, 0] + st[i, 2] / 2, st[i, 1] + st[i, 3] / 2] for i in range(1, n)], np.float32)
    k = min(cfg.get('light_groups', 10), max(len(cents), 1))
    grp = np.zeros(n, np.int32)
    if len(cents) >= k > 1:
        _, lbl, _ = cv2.kmeans(cents * np.float32([1.0, 0.6]), k, None,
                               (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.5), 4, cv2.KMEANS_PP_CENTERS)
        grp[1:] = lbl.ravel()
    return dict(D=D.astype(np.float32), diff=L.astype(np.float32) - D.astype(np.float32), grp=grp, k=k, area=st[:, 4], stats=st,
                lab=labd, w=wgt[..., None], n=n, big=st[:, 4] > 1500 * (W / 1152) ** 2,
                cx=sc.get('text_x', 0.5), region=sc.get('light_region'), back_per_hit=sc.get('back_per_hit', 0), mla_back=sc.get('min_back_area', 60), base_frac=sc.get('base_frac', 0), strobe_frac=sc.get('strobe_frac'), order=sc.get('light_order'), mla=sc.get('min_light_area', cfg.get('min_light_area', 150)), tmw=sc.get('text_max_w', cfg.get('max_word_width', 0.58)), ty=sc.get('text_y', None))

SC = {s['name']: build(s) for s in cfg['scenes']}

# optional coloured lights: each window gets a colour from the palette (weights = share)
PAL = cfg.get('light_colors')  # [{"rgb":[255,180,80],"w":4}, ...]; "warm" keeps the painted colour
for sc in SC.values():
    sc['col'] = None
    if PAL:
        ws = np.array([p.get('w', 1) for p in PAL], float); ws /= ws.sum()
        sc['pick'] = rng.choice(len(PAL), size=sc['n'], p=ws)
        sc['diff0'] = sc['diff'].copy()

def apply_colors(sc):
    if not PAL: return
    pick = sc['pick']
    lum = np.clip(sc['diff0'], 0, None).mean(2, keepdims=True) * cfg.get('color_gain', 1.35)
    if True:
        tint = np.zeros((sc['n'], 3), np.float32)
        warm = np.zeros(sc['n'], np.float32)
        for i, k in enumerate(pick):
            if PAL[k].get('rgb') == 'warm': warm[i] = 1
            else: tint[i] = np.array(PAL[k]['rgb'][::-1], np.float32) / 255.0
        T = tint[sc['lab']]; Wm = warm[sc['lab']][..., None]
        sc['diff'] = sc['diff0'] * Wm + lum * T * 1.25 * (1 - Wm)

for sc in SC.values(): apply_colors(sc)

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

SPR = {m: [sprite(w, c, m) for _, w, c, _ in WORDS] for m in {sc['tmw'] for sc in SC.values()}}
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

MODE = cfg.get('lights_mode', 'beats')
if MODE == 'stutter':
    hj = json.load(open(cfg['hits_file']))
    HITS = np.array([h[0] for h in hj['hits']]); HSTR = np.array([h[1] for h in hj['hits']])
    RUNS = hj.get('runs', [])
    WSTART = np.array([w[0] for w in WORDS])
    def plan(sc):
        # for every hit: which groups fire and how hard
        fire = np.zeros((len(HITS), sc['k']), np.float32); chase = 0
        for i, (t, s) in enumerate(zip(HITS, HSTR)):
            inrun = any(a - 0.01 <= t <= b + 0.01 for a, b, _ in RUNS)
            near = np.abs(WSTART - t).min() < 0.09 if len(WSTART) else False
            if inrun:                       # chase: next 2 groups snap on
                for g in range(chase, chase + 3): fire[i, g % sc["k"]] = 0.75 + 0.25 * s
                chase += 3
            else:
                m = rng.random(sc['k']) < (0.25 + 0.5 * s)
                fire[i, m] = 0.6 + 0.4 * s
            if near:
                big = any(abs(w[0] - t) < 0.09 and w[1] in BIG for w in WORDS)
                fire[i, rng.random(sc['k']) < (0.85 if big else 0.5)] = 1.0
        sc['fire'] = fire
        sc['steady'] = (rng.random(sc['n']) < cfg.get('steady_frac', 0.12)).astype(np.float32) * 0.55
        sc['steady'][0] = 0
        sc['jit'] = (rng.random(sc['n']) < 0.82).astype(np.float32)   # a few windows skip each hit
    for sc in SC.values(): plan(sc)
else:
    for sc in SC.values(): sc['hist'] = schedule(sc)

if MODE == 'build':
    # like the reference reel: one window per musical hit switches on and STAYS on,
    # everything goes dark at each reset (line start); 'strobe' phases blink the whole city
    hj = json.load(open(cfg['hits_file']))
    HITS = np.array([h[0] for h in hj['hits']])
    RESETS = np.array(sorted(cfg.get('resets', [0])))
    PH = cfg['light_phases']
    def phase(t):
        for p in PH:
            if p['from'] <= t < p['to']: return p
        return PH[-1]
    for sc in SC.values():
        small = np.where(sc['area'] >= sc.get('mla', cfg.get('min_light_area', 150)) * (W / 1080) ** 2)[0]; small = small[small > 0]
        if cfg.get('big_first'): small = small[np.argsort(-sc['area'][small])]
        reg = sc.get('region')
        stt0 = sc['stats']; cxa = (stt0[:, 0] + stt0[:, 2] / 2) / W; cya = (stt0[:, 1] + stt0[:, 3] / 2) / H
        if reg:
            small = small[(cxa[small] >= reg[0]) & (cxa[small] <= reg[1]) & (cya[small] >= reg[2]) & (cya[small] <= reg[3])]
        # floors from the bottom up, left to right inside a floor
        rowh = max(np.median(stt0[small, 3]) if len(small) else 20, 12) / H
        fl = np.floor((1 - cya[small]) / rowh)
        sc['floor_order'] = small[np.lexsort((cxa[small], fl))]
        if reg and sc.get('back_per_hit'):
            allv = np.where(sc['area'] >= sc.get('mla_back', 60) * (W / 1080) ** 2)[0]; allv = allv[allv > 0]
            inreg = (cxa[allv] >= reg[0]) & (cxa[allv] <= reg[1]) & (cya[allv] >= reg[2]) & (cya[allv] <= reg[3])
            onfront = (cxa[allv] >= reg[0]) & (cxa[allv] <= reg[1])
            sc['back'] = rng.permutation(allv[~inreg & ~onfront])
        sc['small'] = small; sc['perm'] = {}
        # side-by-side partner: nearest visible window on the same floor
        stt = sc['stats']; cx_ = stt[:, 0] + stt[:, 2] / 2; cy_ = stt[:, 1] + stt[:, 3] / 2
        part = np.zeros(sc['n'], np.int32); nb = {}
        for i in small:
            dy = np.abs(cy_[small] - cy_[i]); dx = np.abs(cx_[small] - cx_[i])
            ok = (dy < np.maximum(stt[i, 3], 8) * 0.6) & (small != i) & (dx < stt[i, 2] * 4 + 40)
            part[i] = small[ok][np.argmin(dx[ok])] if ok.any() else 0
            nb[i] = list(small[ok][np.argsort(dx[ok])][:3]) if ok.any() else []
        sc['part'] = part; sc['nbrs'] = nb
        if PAL:                      # a pair shares one colour
            for i in small:
                if part[i] > 0:
                    for j in nb.get(i, [])[:2]: sc['pick'][j] = sc['pick'][i]
            apply_colors(sc)
    def perm(sc, r):
        if r not in sc['perm']:
            sc['perm'][r] = rng.permutation(sc['small'])
        return sc['perm'][r]
    WT = np.array([w[0] for w in WORDS])
    BEATS_ARR = np.array(beats)
    def build_state(sc, t):
        out = np.zeros(sc['n'], np.float32)
        p = phase(t)
        if p.get('mode') == 'dheema':
            # per word [t0 = 'Dhee', tm = 'Maa']: two quick flutters just before t0,
            # steady on through 'Dhee', off at 'Maa'
            fr = sc.get('strobe_frac') or cfg.get('strobe_frac', 1.0)
            fl = cfg.get('flutter_step', 0.06)
            d = cfg.get('flash_len', 0.1)
            for j, (t0, tm) in enumerate(cfg['dheema_pairs']):
                for q, ts in enumerate((t0, tm)):          # one quick on/off at 'Dhee', one at 'Maa'
                    if ts <= t < ts + d:
                        allw = perm(sc, ('d', j, q))
                        out[allw[:int(min(fr, 1.0) * len(allw))]] = 1.0
            return out
        if p.get('mode') == 'vocal':
            # lights follow the sung voice: share of windows lit = vocal loudness,
            # pattern reshuffles on every new sung note (the flutter)
            if 'VE' not in globals():
                ve = json.load(open(cfg['vocal_env_file'])); globals()['VE'] = (np.array(ve['t']), np.array(ve['v']))
            vt, vv = VE
            lvl = float(np.interp(t, vt, vv))
            notes = np.array(cfg.get('strobe_times', [0.0]))
            kk = int((notes <= t).sum())
            order = perm(sc, ('v', kk))
            out[order[:int(lvl * len(order) * p.get('max_frac', 0.9))]] = 1.0
            return out
        if p.get('mode') == 'strobe' and cfg.get('strobe_times'):
            st_ = np.array(cfg['strobe_times']); k = np.searchsorted(st_, t, side='right') - 1
            if k >= 0:
                nxt = st_[k + 1] if k + 1 < len(st_) else st_[k] + 0.35
                if t < st_[k] + min(cfg.get('strobe_ratio', 0.55) * (nxt - st_[k]), cfg.get('strobe_max_on', 0.2)):
                    fr = sc.get('strobe_frac') or cfg.get('strobe_frac', 1.0)
                    if fr >= 1: out[1:] = 1.0
                    else:
                        allw = perm(sc, ('s', k)); out[allw[:int(fr * len(allw))]] = 1.0
            return out
        if p.get('mode') == 'strobe':
            ws = [i for i, w in enumerate(WORDS) if p['from'] - 0.01 <= w[0] <= t]
            if ws:
                i = ws[-1]; t0 = WORDS[i][0]
                t1 = WORDS[i + 1][0] if i + 1 < len(WORDS) else word_end(i)
                if t < t0 + 0.6 * (t1 - t0): out[1:] = 1.0
            return out
        r = RESETS[RESETS <= t + 1e-6]; r0 = r[-1] if len(r) else 0.0
        src = BEATS_ARR if p.get('on') == 'beats' else HITS
        k = int(((src > r0 - 0.02) & (src <= t)).sum())
        order = perm(sc, round(float(r0), 3))
        if p.get('group', 0) >= 2 and p.get('order') == 'bottom_up' and sc.get('order') != 'random':
            fo = sc['floor_order']; n_ = min(k * p['group'], len(fo))
            out[fo[:n_]] = 1.0
            out[0] = 0
            return out
        if p.get('group', 0) >= 2:
            seeds = [i for i in order if sc['part'][i] > 0]
            for i in seeds[:k]:
                g = [i] + sc['nbrs'].get(i, [])[:p['group'] - 1]
                out[g] = 1.0
        elif p.get('pairs'):
            seeds = [i for i in order if sc['part'][i] > 0]
            lit = seeds[:k]
            out[lit] = 1.0; out[sc['part'][lit]] = 1.0
        else:
            n0 = int(sc.get('base_frac', 0) * len(order))
            out[order[:min(n0 + k * p.get('per_hit', 1), len(order))]] = 1.0
            if sc.get('back_per_hit') and 'back' in sc:
                out[sc['back'][:min(k * sc['back_per_hit'], len(sc['back']))]] = 1.0
        out[0] = 0
        return out

if MODE == 'eq':
    EQ = json.load(open(cfg['eq_file'])); EQF = EQ['fps']
    EQB = np.array(EQ['bands']); EQV = np.array(EQ['vocal']); EQK = np.array(EQ['kick'], float)
    nF = EQB.shape[1]
    kickenv = np.zeros(nF)                       # short boost after each kick
    for i in np.where(EQK > 0)[0]:
        for d in range(5): 
            if i + d < nF: kickenv[i + d] = max(kickenv[i + d], 0.22 * (1 - d / 5))
    for name, sc in SC.items():
        scfg = next(s_ for s_ in cfg['scenes'] if s_['name'] == name)
        stt = sc['stats']; cxa = (stt[:, 0] + stt[:, 2] / 2) / W; cya = (stt[:, 1] + stt[:, 3] / 2) / H
        okw = np.where(stt[:, 4] >= scfg.get('eq_min_area', 40) * (W / 1080) ** 2)[0]; okw = okw[okw > 0]
        hw = np.full(sc['n'], 9.0, np.float32); barid = np.full(sc['n'], -1)
        bars = scfg['bars']; levels = []; colors = np.zeros((sc['n'], 3), np.float32)
        for bi, b in enumerate(bars):
            x0, x1 = b['x']; y0, y1 = b.get('y', [0, 1])
            m = okw[(cxa[okw] >= x0) & (cxa[okw] < x1) & (cya[okw] >= y0) & (cya[okw] <= y1)]
            if len(m) == 0: levels.append(np.zeros(nF)); continue
            order = m[np.argsort(-cya[m])]          # bottom first
            hw[order] = np.linspace(0, 1, len(order)) if len(order) > 1 else 0
            barid[m] = bi
            if b.get('gradient'):
                gr = np.array(b['gradient'], np.float32)[:, ::-1] / 255.0; hh = hw[m]
                pos = hh * (len(gr) - 1); i0 = np.floor(pos).astype(int).clip(0, len(gr) - 2); fr_ = (pos - i0)[:, None]
                colors[m] = gr[i0] * (1 - fr_) + gr[i0 + 1] * fr_
            else:
                colors[m] = np.array(b['rgb'][::-1], np.float32) / 255.0
            if b['src'] == 'vocal': L = EQV.copy()
            elif b['src'] == 'mix':
                L = np.clip(EQB[b.get('bands', [0, 16])[0]:b.get('bands', [0, 16])[1]].mean(0) * b.get('mix_gain', 1.3) + kickenv * 1.3, 0, 1)
            else:
                bb = b['band']; L = EQB[int(bb)] if float(bb).is_integer() else EQB[int(bb)] * (1 - bb % 1) + EQB[min(int(bb) + 1, 15)] * (bb % 1)
                L = np.clip(L + kickenv, 0, 1)
            levels.append(L * b.get('gain', 1.0))
        levels = np.clip(np.array(levels), 0, 1)
        peaks = np.zeros_like(levels)               # peak window: hold 0.25 s then fall
        for bi in range(len(bars)):
            p = 0; hold = 0
            for i in range(nF):
                if levels[bi, i] >= p: p = levels[bi, i]; hold = int(0.25 * EQF)
                elif hold > 0: hold -= 1
                else: p = max(levels[bi, i], p - 0.9 / EQF)
                peaks[bi, i] = p
        sc['eq'] = dict(hw=hw, bar=barid, lev=levels, peak=peaks)
        lum = np.clip(sc['diff0'] if 'diff0' in sc else sc['diff'], 0, None).mean(2, keepdims=True) * cfg.get('color_gain', 1.5)
        sc['diffC'] = lum * colors[sc['lab']] * 1.25
        sc['diffW'] = lum * np.float32(1.15)
        if scfg.get('bg_flicker'):
            # background towers: tiny lit specks outside the front towers flash on every beat
            Dd = load(scfg['dark']); Ll = align(Dd, load(scfg['lit']))
            br = Ll.astype(np.int16).sum(2) - Dd.astype(np.int16).sum(2)
            nb, lb, sb, cb = cv2.connectedComponentsWithStats((br > 40).astype(np.uint8))
            front = np.isin(sc['lab'], np.where(barid >= 0)[0]).astype(np.uint8)
            front = cv2.dilate(front, np.ones((31, 31), np.uint8)) > 0
            yr = scfg.get('bg_y', [0.15, 0.62])
            keep = np.zeros(nb, bool)
            for i in range(1, nb):
                x, y = cb[i]
                if 3 <= sb[i, 4] < scfg.get('bg_max_area', 80) and yr[0] * H <= y <= yr[1] * H and not front[int(y), int(x)]: keep[i] = True
            lb = np.where(keep[lb], lb, 0)
            wb = np.clip((br.astype(np.float32) - 20) / 80, 0, 1) * (lb > 0)
            pal = np.array(scfg.get('bg_colors') or [b['rgb'] for b in bars if b['src'] != 'vocal' and 'rgb' in b], np.float32)[:, ::-1] / 255
            cols = pal[rng.integers(0, len(pal), nb)]
            lumb = np.clip(Ll.astype(np.float32) - Dd.astype(np.float32), 0, None).mean(2, keepdims=True) * 1.8
            wb = np.clip(wb * 2.0, 0, 1); wb = cv2.GaussianBlur(wb, (0, 0), 1.2)
            sc['bgf'] = dict(lab=lb, w=wb[..., None], diff=cols[lb] * np.float32(scfg.get('bg_gain', 210)), ids=np.where(keep)[0], n=nb,
                             frac=scfg.get('bg_frac', 0.45), tau=scfg.get('bg_decay', 0.14))
            print(f"{name}: {keep.sum()} background lights flicker on the beat")

def eq_alpha(sc, t):
    e = sc['eq']; i = min(int(t * EQF), e['lev'].shape[1] - 1)
    b = e['bar']; ok = b >= 0
    L = np.zeros(sc['n'], np.float32); P = np.zeros(sc['n'], np.float32)
    lv = e['lev'][b[ok], i]; pk = e['peak'][b[ok], i]; h = e['hw'][ok]
    L[ok] = (h <= lv - 0.02).astype(np.float32)
    P[ok] = ((h > lv - 0.02) & (h <= pk) & (h > pk - 0.07) & (pk > 0.08)).astype(np.float32)
    L[0] = P[0] = 0
    return L, P

TAU = cfg.get('stutter_decay', 0.075)
def stutter_state(sc, t):
    k = np.searchsorted(HITS, t, side='right')
    lv = np.zeros(sc['k'], np.float32)
    for i in range(max(0, k - 4), k):
        dt = t - HITS[i]
        lv = np.maximum(lv, sc['fire'][i] * np.exp(-dt / TAU) if dt > 0.035 else sc['fire'][i])  # hold 35ms, then gate off fast
    per = lv[sc['grp']] * sc['jit']
    out = np.maximum(per, sc['steady']); out[0] = 0
    return out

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
    if MODE == 'eq':
        Lw, Pw = eq_alpha(sc, t)
        add = sc['diffC'] * (Lw[sc['lab']][..., None] * sc['w']) + sc['diffW'] * (Pw[sc['lab']][..., None] * sc['w'])
        bf = sc.get('bgf')
        if bf is not None:
            ba = np.array(beats); k = int((ba <= t).sum()) - 1
            if k >= 0:
                amp = float(np.exp(-(t - ba[k]) / bf['tau']))
                a_ = np.zeros(bf['n'], np.float32)
                sub = np.random.default_rng(1000 + k).permutation(bf['ids'])[:int(bf['frac'] * len(bf['ids']))]
                a_[sub] = amp
                add = add + bf['diff'] * (a_[bf['lab']][..., None] * bf['w'])
    else:
        lv = build_state(sc, t) if MODE == 'build' else stutter_state(sc, t) if MODE == 'stutter' else light_state(sc, t)
        add = sc['diff'] * (lv[sc['lab']][..., None] * sc['w'])
    g = cfg.get('glow', 0)
    if g:
        sm = cv2.resize(add, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), cfg.get('glow_size', 5))
        add = add + cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR) * g
    return sc['D'] + add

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
    cx = int(W * SC[main]['cx']); spr = SPR[SC[main]['tmw']]; ty = SC[main]['ty'] or TEXT_Y
    for i in range(len(WORDS)):
        a = word_alpha(i, t)
        if a <= 0: continue
        s = spr[i]; h, w = s.shape
        x0 = int(np.clip(cx - w / 2, 20, W - w - 20)); y0 = int(H * ty) - h // 2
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
                          '-af', f"afade=t=in:d={cfg.get('fade_in', 0.25)},afade=t=out:st={DUR - cfg.get('fade_out', 0.6)}:d={cfg.get('fade_out', 0.6)}",
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out],
                         stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    print('wrote', out)
