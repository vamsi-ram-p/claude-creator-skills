"""Hidden stereo text: words made only of depth inside a random star-dust veil.
Each eye alone sees uniform sparkle; fused, the words float out (random-dot stereogram principle)."""
import math
import numpy as np, cv2

class HiddenText:
    def __init__(s, cfg, PW, PH, render_text, font, maxd):
        s.cfg, s.PW, s.PH = cfg, PW, PH
        s.lines = cfg["lines"]                    # [{"text", "t0", "t1"}]
        b0, b1 = cfg.get("band", [0.18, 0.52])    # vertical band of the panel holding the dust
        s.y0, s.y1 = int(PH * b0), int(PH * b1)
        s.bh = s.y1 - s.y0
        s.cell = cfg.get("dot", 4)                # dot size in px (phone needs >= 4)
        s.d_bg = cfg.get("depth_bg", 0.45) * maxd # disparity of the dust sheet
        s.d_tx = cfg.get("depth_text", 1.0) * maxd
        s.alpha = cfg.get("opacity", 0.55)
        s.col = np.array(cfg.get("color", [255, 214, 150]), np.float32)
        s.scroll = cfg.get("scroll", 14)          # px/s the dust drifts upward (through the fixed words)
        s.morph = cfg.get("morph", 0.6)           # s for words to rise / sink
        dens = cfg.get("density", 0.32)
        r = np.random.default_rng(cfg.get("seed", 11))
        gh, gw = (s.bh * 4) // s.cell + 2, PW // s.cell + 2
        f = (r.random((gh, gw)) < dens) * (0.35 + 0.65 * r.random((gh, gw)))
        s.field = cv2.resize(f.astype(np.float32), (gw * s.cell, gh * s.cell), interpolation=cv2.INTER_NEAREST)
        s.FH = s.field.shape[0]
        # band envelope: soft top/bottom so the veil edge carries no information
        y = np.linspace(0, 1, s.bh)
        s.env = np.clip(np.minimum(y, 1 - y) / 0.18, 0, 1)[:, None].astype(np.float32)
        # word masks, white = word, rendered big and bold, centred in the band
        s.masks = []
        for L in s.lines:
            rgba = render_text(L["text"], font, cfg.get("size", 92), (255, 255, 255), max_w=PW - 60, shadow=False)
            a = rgba[..., 3].astype(np.float32) / 255
            if a.shape[1] > PW - 20 or a.shape[0] > s.bh - 20:
                k = min((PW - 20) / a.shape[1], (s.bh - 20) / a.shape[0]); a = cv2.resize(a, None, fx=k, fy=k)
            m = np.zeros((s.bh, PW), np.float32); h, w = a.shape
            oy, ox = (s.bh - h) // 2, (PW - w) // 2
            m[oy:oy + h, ox:ox + w] = a
            m = (cv2.dilate(m, np.ones((5, 5), np.uint8)) > 0.4).astype(np.float32)  # thicker strokes, hard edge
            s.masks.append(m)
        s.xx = np.tile(np.arange(PW, dtype=np.float32), (s.bh, 1))
        s.yy = np.tile(np.arange(s.bh, dtype=np.float32)[:, None], (1, PW))

    def weight(s, L, t):
        """0..1 how far the line's words have risen out of the dust sheet."""
        if t < L["t0"] - s.morph or t > L["t1"] + s.morph: return 0.0
        return min(1.0, (t - L["t0"] + s.morph) / s.morph, (L["t1"] + s.morph - t) / s.morph)

    def layers(s, t):
        """Returns (left, right) float32 arrays (bh, PW) of dust intensity 0..1, plus band top y."""
        off = (t * s.scroll) % (s.FH - s.bh)
        base = s.field[int(off):int(off) + s.bh, :s.PW]
        if base.shape[0] < s.bh: base = np.vstack([base, s.field[:s.bh - base.shape[0], :s.PW]])
        lift = np.zeros((s.bh, s.PW), np.float32)
        for L, m in zip(s.lines, s.masks):
            w = s.weight(L, t)
            if w > 0: lift = np.maximum(lift, m * w)
        d = s.d_bg + (s.d_tx - s.d_bg) * lift          # disparity map in the right eye's coordinates
        # symmetric split: left samples x - d/2, right samples x + d/2 (nearest, so dots stay crisp)
        left = cv2.remap(base, s.xx - s.d_bg / 2, s.yy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_WRAP)
        right = cv2.remap(base, s.xx + d - s.d_bg / 2, s.yy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_WRAP)
        return left * s.env, right * s.env

    def composite(s, panel, dust):
        reg = panel[s.y0:s.y1].astype(np.float32)
        a = (dust * s.alpha)[..., None]
        reg = reg * (1 - a) + s.col * a  # light gold dots over the painting
        panel[s.y0:s.y1] = reg.clip(0, 255).astype(np.uint8)
        return panel
