"""Multi-scene parallel-view 3D reel: several depth-mapped pictures in a row, joined by a
light flash or a fade, with a 3D title that slides in, a pulsing radiance and a one-line text track.
Usage: python sequence.py project/sequence.json [--still SECONDS] [--preview]
See SKILL.md ("Multi-scene stories") for the fields."""
import json, math, os, sys, subprocess
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stereo import Scene, render_text, paste, W, H

def smooth(p):
    p = min(1.0, max(0.0, p)); return p * p * (3 - 2 * p)

def ease_out(p):
    p = min(1.0, max(0.0, p)); return 1 - (1 - p) ** 3

class Radiance:
    """Pulsing halo + slowly turning light rays around a point of the picture (e.g. a deity's head)."""
    def __init__(s, cfg, sc):
        s.sc = sc
        fx, fy = cfg["center"]                      # position in the cropped panel, 0..1
        s.cx, s.cy = fx * sc.PW, fy * sc.PH
        s.r = cfg.get("radius", 0.35) * sc.PW
        s.depth = cfg.get("depth", 0.3)
        s.strength = cfg.get("strength", 0.55)
        s.rays = cfg.get("rays", 18)
        s.col = np.array(cfg.get("color", [255, 214, 140]), np.float32)
        s.period = cfg.get("period", 4.0)
        h, w = sc.PH, sc.PW
        s.yy, s.xx = np.mgrid[0:h, 0:w].astype(np.float32)

    def apply(s, panel, t, eye):
        cx = s.cx + eye * s.sc.maxd * s.depth / 2
        dx, dy = s.xx - cx, s.yy - s.cy
        r = np.sqrt(dx * dx + dy * dy) + 1e-3
        pulse = 0.75 + 0.25 * math.sin(2 * math.pi * t / s.period)
        halo = np.exp(-(r / (s.r * (0.9 + 0.1 * pulse))) ** 2)
        ang = np.arctan2(dy, dx) + t * 0.08
        rays = (0.5 + 0.5 * np.cos(ang * s.rays)) ** 6 * np.exp(-r / (s.r * 2.2))
        a = (halo * 0.8 + rays * 0.6) * s.strength * pulse
        out = panel.astype(np.float32)
        out = out + (255 - out) * (a[..., None] * (s.col / 255))     # screen-like brighten
        return out.clip(0, 255).astype(np.uint8)

class Title:
    """Text that slides up from the bottom of the panel into a spot, floating at its own depth."""
    def __init__(s, cfg, sc, base):
        s.sc = sc; s.cfg = cfg
        font = cfg["font"]; font = font if os.path.isabs(font) else os.path.join(base, font)
        rgba = render_text(cfg["text"], font, cfg.get("size", 60), tuple(cfg.get("color", [255, 222, 150])),
                           max_w=sc.PW - 40, shadow=False).astype(np.float32)
        # soft golden glow behind the letters
        a = rgba[..., 3]
        pad = 30
        big = np.zeros((a.shape[0] + 2 * pad, a.shape[1] + 2 * pad, 4), np.float32)
        big[pad:-pad, pad:-pad] = rgba
        glow = cv2.GaussianBlur(big[..., 3], (0, 0), 9) * cfg.get("glow", 0.9)
        gcol = np.array(cfg.get("glow_color", [255, 170, 60]), np.float32)
        comp = np.zeros_like(big)
        ga = np.clip(glow, 0, 255) / 255; la = big[..., 3] / 255
        comp[..., :3] = gcol * ga[..., None] * (1 - la[..., None]) + big[..., :3] * la[..., None]
        comp[..., 3] = np.clip(ga + la - ga * la, 0, 1) * 255
        s.img = comp
        s.t0 = cfg.get("t0", 1.0); s.dur = cfg.get("slide", 1.6)
        s.to_y = cfg.get("y", 0.62) * sc.PH; s.x = cfg.get("x", 0.5) * sc.PW
        s.from_y = sc.PH + s.img.shape[0]
        s.depth = cfg.get("depth", 0.85)

    def apply(s, panel, t, eye, fade=1.0):
        if t < s.t0: return panel
        p = ease_out((t - s.t0) / s.dur)
        y = s.from_y + (s.to_y - s.from_y) * p
        x = s.x + eye * s.sc.maxd * s.depth / 2
        alpha = min(1.0, (t - s.t0) / (s.dur * 0.6)) * fade
        paste(panel, s.img.astype(np.uint8), x, y, alpha)
        return panel

def main():
    args = sys.argv[1:]
    cfgp = args[0]; base = os.path.dirname(os.path.abspath(cfgp))
    cfg = json.load(open(cfgp, encoding="utf-8"))
    still = float(args[args.index("--still") + 1]) if "--still" in args else None
    fps = 12 if "--preview" in args else cfg.get("fps", 30)
    margin, gap = cfg.get("margin", 15), cfg.get("gap", 16)
    PW = (W - 2 * margin - gap) // 2; PH = cfg.get("panel_height", 1340); Y0 = cfg.get("panel_top", 140)
    X0 = (W - 2 * PW - gap) // 2
    shared = {k: cfg[k] for k in ("max_disparity", "pad") if k in cfg}
    scenes = []
    for sc_cfg in cfg["scenes"]:
        c = dict(shared); c.update(sc_cfg)
        sc = Scene(c, base, PW, PH); sc.T = sc_cfg["dur"]
        sc.radiance = Radiance(sc_cfg["radiance"], sc) if sc_cfg.get("radiance") else None
        sc.title = Title(sc_cfg["title"], sc, base) if sc_cfg.get("title") else None
        sc.cfg_ = sc_cfg
        scenes.append(sc)
    starts = np.cumsum([0] + [s.T for s in scenes])
    TT = float(starts[-1]); loop = cfg.get("loop", True)
    tr = cfg.get("transition", 1.0)

    def scene_panel(i, tl, eye):
        sc = scenes[i]
        p = sc.render(tl, sc.T, eye)
        if sc.radiance: p = sc.radiance.apply(p, tl, eye)
        if sc.title:
            fade = 1.0 - smooth((tl - (sc.T - tr / 2)) / (tr / 2))
            p = sc.title.apply(p, tl, eye, fade)
        return p

    def panels(t, eye):
        t = t % TT if loop else min(t, TT - 1e-3)
        i = int(np.searchsorted(starts, t, side="right") - 1); tl = t - starts[i]
        p = scene_panel(i, tl, eye).astype(np.float32)
        kind = scenes[i].cfg_.get("in", "fade")
        # crossfade with the previous scene around the boundary (wraps for the loop)
        if tl < tr / 2 and (loop or i > 0):
            j = (i - 1) % len(scenes); prev = scene_panel(j, scenes[j].T + tl, eye).astype(np.float32)
            w = 0.5 + tl / tr
            p = prev * (1 - smooth(w)) + p * smooth(w)
            edge = 1 - tl / (tr / 2)
        elif tl > scenes[i].T - tr / 2 and (loop or i < len(scenes) - 1):
            j = (i + 1) % len(scenes); nxt = scene_panel(j, tl - scenes[i].T, eye).astype(np.float32)
            w = 0.5 - (scenes[i].T - tl) / tr
            p = p * (1 - smooth(w)) + nxt * smooth(w)
            kind = scenes[j].cfg_.get("in", "fade"); edge = 1 - (scenes[i].T - tl) / (tr / 2)
        else:
            edge = 0
        if edge > 0 and kind == "flash":          # bloom of golden-white light peaking at the cut
            a = math.sin(math.pi / 2 * edge) ** 2 * cfg.get("flash_strength", 0.92)
            col = np.array(cfg.get("flash_color", [255, 240, 205]), np.float32)
            p = p * (1 - a) + col * a
        return p.clip(0, 255).astype(np.uint8)

    fonts = cfg.get("fonts", {})
    def fpath(k):
        f = fonts.get(k); return f if f is None or os.path.isabs(f) else os.path.join(base, f)
    track = cfg.get("text_track", [])       # [{"text","t0","t1","font":"key","size"}] one line under panels
    hint = cfg.get("hint")                  # {"text","size"} small line above the panels, always on
    txtc = tuple(cfg.get("text_color", [255, 236, 200]))
    line_y = cfg.get("line_y", Y0 + PH + (H - Y0 - PH) // 2 - 40)

    def frame(t):
        fr = np.zeros((H, W, 3), np.uint8)
        fr[Y0:Y0 + PH, X0:X0 + PW] = panels(t, +1)
        fr[Y0:Y0 + PH, X0 + PW + gap:X0 + 2 * PW + gap] = panels(t, -1)
        tt = t % TT if loop else t
        for it in track:
            if it["t0"] - 0.3 <= tt <= it["t1"] + 0.3:
                f2 = min(1, (tt - it["t0"] + 0.3) / 0.4, (it["t1"] + 0.3 - tt) / 0.4)
                paste(fr, render_text(it["text"], fpath(it.get("font", "line")), it.get("size", 44),
                                      tuple(it.get("color", txtc)), max_w=1040), W / 2, it.get("y", line_y), f2)
        if hint:
            paste(fr, render_text(hint["text"], fpath(hint.get("font", "line")), hint.get("size", 30),
                                  tuple(hint.get("color", [190, 190, 200])), max_w=1040, shadow=False), W / 2, Y0 / 2)
        return fr

    out_dir = os.path.join(base, "out"); os.makedirs(out_dir, exist_ok=True)
    name = cfg.get("name", "sequence")
    if still is not None:
        p = os.path.join(out_dir, f"{name}_{still:.1f}s.png"); Image.fromarray(frame(still)).save(p); print(p); return
    loops = cfg.get("loops", 1); total = TT * loops
    audio = cfg.get("audio")
    mp4 = os.path.join(out_dir, name + ("_preview" if "--preview" in args else "") + ".mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if audio: cmd += ["-ss", str(cfg.get("audio_start", 0)), "-t", str(total), "-i", os.path.join(base, audio)]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]
    if audio: cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    ff = subprocess.Popen(cmd + [mp4], stdin=subprocess.PIPE)
    N = int(round(total * fps))
    for k in range(N):
        ff.stdin.write(frame(k / fps).tobytes())
        if k % (fps * 5) == 0: print(f"{k / fps:.0f}/{total:.0f}s", flush=True)
    ff.stdin.close(); ff.wait(); print(mp4)

if __name__ == "__main__":
    main()
