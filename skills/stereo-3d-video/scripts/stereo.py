"""Parallel-view (cross-free) stereo 3D video engine.
Usage: python stereo.py project/scene.json   [--still SECONDS] [--preview]
Writes project/out/<name>.mp4 (or a PNG still). See SKILL.md for scene.json fields."""
import json, math, os, sys, subprocess, shutil, tempfile, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, features

W, H = 1080, 1920

# ---------------------------------------------------------------- text
def _chrome():
    for c in ["chrome", "google-chrome", "chromium", "chromium-browser", "msedge"]:
        p = shutil.which(c)
        if p: return p
    for p in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]:
        if os.path.exists(p): return p
    return None

def _complex(t): return any(ord(ch) > 0x24F and not 0x2000 <= ord(ch) <= 0x206F for ch in t)
_cache = {}
def render_text(txt, font, size, color=(255, 255, 255), max_w=980, weight=700, shadow=True):
    """Returns RGBA uint8 array of the text block, centred lines. Telugu/Hindi shaped correctly."""
    key = (txt, font, size, tuple(color), max_w)
    if key in _cache: return _cache[key]
    use_pil = (not _complex(txt)) or features.check("raqm")
    if use_pil:
        f = ImageFont.truetype(font, size, layout_engine=ImageFont.Layout.RAQM if features.check("raqm") else ImageFont.Layout.BASIC)
        lines = []
        for para in txt.split("\n"):
            cur = ""
            for w in para.split(" "):
                t = (cur + " " + w).strip()
                if f.getlength(t) > max_w and cur: lines.append(cur); cur = w
                else: cur = t
            lines.append(cur)
        lh = int(size * 1.45); h = lh * len(lines) + 20
        im = Image.new("RGBA", (max_w + 40, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, ln in enumerate(lines):
            y = 10 + i * lh + lh // 2
            if shadow: d.text(((max_w + 40) / 2 + 3, y + 3), ln, font=f, fill=(0, 0, 0, 170), anchor="mm")
            d.text(((max_w + 40) / 2, y), ln, font=f, fill=tuple(color) + (255,), anchor="mm")
        arr = np.array(im)
    else:
        ch = _chrome()
        if not ch: sys.exit("Complex script text needs Pillow with RAQM or Chrome/Edge installed")
        tmp = tempfile.mkdtemp(); html = os.path.join(tmp, "t.html"); png = os.path.join(tmp, "t.png")
        furl = "file:///" + os.path.abspath(font).replace("\\", "/")
        sh = "text-shadow:3px 3px 4px rgba(0,0,0,.7);" if shadow else ""
        body = txt.replace("&", "&amp;").replace("<", "&lt;").replace("\n", "<br>")
        open(html, "w", encoding="utf-8").write(f"""<html><head><style>@font-face{{font-family:F;src:url('{furl}')}}
html,body{{margin:0;background:transparent}}div{{font-family:F;font-size:{size}px;font-weight:{weight};color:rgb{tuple(color)};
width:{max_w}px;padding:10px 20px;text-align:center;line-height:1.45;{sh}}}</style></head><body><div>{body}</div></body></html>""")
        subprocess.run([ch, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
                        f"--window-size={max_w + 40},{int(size * 1.6 * (txt.count(chr(10)) + 3)) + 40}",
                        f"--screenshot={png}", "file:///" + html.replace("\\", "/")], capture_output=True, timeout=60)
        arr = np.array(Image.open(png).convert("RGBA"))
    ys = np.where(arr[..., 3].max(1) > 0)[0]
    arr = arr[max(0, ys[0] - 6): ys[-1] + 7] if len(ys) else arr[:2]
    _cache[key] = arr
    return arr

def paste(dst, rgba, cx, cy, alpha=1.0):
    h, w = rgba.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if xb <= xa or yb <= ya: return
    src = rgba[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32)
    a = src[..., 3:] / 255 * alpha
    reg = dst[ya:yb, xa:xb].astype(np.float32)
    dst[ya:yb, xa:xb] = (reg * (1 - a) + src[..., :3] * a).astype(np.uint8)

# ---------------------------------------------------------------- scene
def ease(p, kind="inout"):
    p = min(1, max(0, p))
    return 0.5 - 0.5 * math.cos(math.pi * p) if kind == "inout" else p

def load_rgba(path, size, focus=(0.5, 0.5)):
    im = Image.open(path).convert("RGBA")
    # cover-fit into size
    sw, sh = size; r = max(sw / im.width, sh / im.height)
    im = im.resize((math.ceil(im.width * r), math.ceil(im.height * r)), Image.LANCZOS)
    l, t = int((im.width - sw) * focus[0]), int((im.height - sh) * focus[1])
    return np.array(im.crop((l, t, l + sw, t + sh))).astype(np.float32)

class Scene:
    """Renders one eye's panel. depth: 0 = far (screen plane / infinity), 1 = nearest."""
    def __init__(s, cfg, base, PW, PH):
        s.cfg, s.PW, s.PH = cfg, PW, PH
        s.pad = int(PW * cfg.get("pad", 0.18 if "layers" in cfg else 0.06)); s.LW, s.LH = PW + 2 * s.pad, PH + 2 * s.pad
        s.maxd = cfg.get("max_disparity", round(PW * 0.045))  # px between eyes for depth 1
        cam = cfg.get("camera", {})
        s.loop = cfg.get("loop", False); s.push = cam.get("push", 0.10); s.drift = cam.get("drift", [0, 0]); s.sway = cam.get("sway", 0.0)
        s.mode = "depth" if "image" in cfg else "layers"
        if s.mode == "layers":
            s.layers = [(load_rgba(os.path.join(base, L["file"]), (s.LW, s.LH)), L.get("depth", 0.0), L) for L in cfg["layers"]]
        else:
            s.focus = cfg.get("focus", [0.5, 0.5])
            s.img = load_rgba(os.path.join(base, cfg["image"]), (s.LW, s.LH), s.focus)[..., :3]
            d = Image.open(os.path.join(base, cfg["depth"])).convert("L")
            d = load_rgba_gray(d, (s.LW, s.LH), s.focus)
            if cfg.get("depth_invert"): d = 1 - d
            lo, hi = np.percentile(d, 2), np.percentile(d, 98)
            d = np.clip((d - lo) / max(1e-3, hi - lo), 0, 1) ** cfg.get("depth_gamma", 1.0)
            d = cv2.GaussianBlur(d, (0, 0), cfg.get("depth_blur", 3))
            s.depth = d.astype(np.float32)
            yy, xx = np.mgrid[0:s.LH, 0:s.LW].astype(np.float32)
            s.xx, s.yy = xx, yy
        s.particles = None
        if cfg.get("particles"): s.init_particles(cfg["particles"])

    def init_particles(s, P):
        r = np.random.default_rng(P.get("seed", 3)); n = P.get("count", 60)
        s.particles = dict(kind=P.get("kind", "petals"), x=r.random(n) * s.LW, y=r.random(n) * s.LH,
                           z=P.get("depth_min", 0.4) + r.random(n) * (P.get("depth_max", 1.0) - P.get("depth_min", 0.4)),
                           ph=r.random(n) * 6.28, sp=0.6 + r.random(n) * 0.8,
                           color=P.get("color"), size=P.get("size", 1.0))

    def cam(s, t, T):
        e = (0.5 - 0.5 * math.cos(2 * math.pi * t / T)) if s.loop else ease(t / T); sw = math.sin(t / T * math.pi * 2) * s.sway
        return e, s.drift[0] * e + sw, s.drift[1] * e

    def render(s, t, T, eye):
        e, dx, dy = s.cam(t, T)
        cx, cy = s.LW / 2, s.LH / 2
        if s.mode == "layers":
            out = None
            for img, z, L in s.layers:
                sc = 1 + s.push * (0.3 + z) * e
                ox = eye * s.maxd * z / 2 + dx * (0.2 + z) + L.get("move", [0, 0])[0] * e
                oy = dy * (0.2 + z) + L.get("move", [0, 0])[1] * e
                M = np.float32([[sc, 0, (1 - sc) * cx + ox], [0, sc, (1 - sc) * cy + oy]])
                w = cv2.warpAffine(img, M, (s.LW, s.LH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if out is None else cv2.BORDER_CONSTANT)
                if out is None: out = w[..., :3].copy()
                else:
                    a = w[..., 3:] / 255; out = out * (1 - a) + w[..., :3] * a
        else:
            d = s.depth
            sc = 1 + s.push * (0.3 + d) * e
            mx = cx + (s.xx - cx - dx * (0.2 + d) - eye * s.maxd * d / 2) / sc
            my = cy + (s.yy - cy - dy * (0.2 + d)) / sc
            out = cv2.remap(s.img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if s.particles: out = s.draw_particles(out, t, eye)
        p = s.pad
        return out[p:p + s.PH, p:p + s.PW].clip(0, 255).astype(np.uint8)

    def draw_particles(s, out, t, eye):
        P = s.particles; k = P["kind"]; out = out.astype(np.float32)
        glow = np.zeros_like(out)
        T = s.T
        for i in range(len(P["x"])):
            z = P["z"][i]; sp = P["sp"][i]; alpha = 1.0
            if s.loop:
                m = max(1, round(T / 5))                      # lifetimes per loop
                ph = (t / T * m + P["ph"][i] / 6.283) % 1      # 0..1 through this life
                life = int(t / T * m + P["ph"][i] / 6.283) % m
                jx = (P["x"][i] + life * 211.7) % s.LW; jy = (P["y"][i] + life * 337.3) % s.LH
                alpha = math.sin(math.pi * ph); j = max(1, round(sp * 2))
                dirn = 1 if k in ("petals", "snow") else -1
                y = jy + dirn * ph * 160 * (0.5 + z); x = jx + 18 * math.sin(2 * math.pi * j * t / T + P["ph"][i])
            elif k in ("petals", "snow"):
                y = (P["y"][i] + t * 40 * sp * (0.5 + z)) % s.LH; x = P["x"][i] + 25 * math.sin(t * sp + P["ph"][i])
            elif k in ("embers", "fireflies", "diyas"):
                y = (P["y"][i] - t * 25 * sp * (0.5 + z)) % s.LH; x = P["x"][i] + 18 * math.sin(t * 0.8 * sp + P["ph"][i])
            else:  # stars / dust drifting toward camera
                y = P["y"][i]; x = P["x"][i]
            x += eye * s.maxd * z / 2
            if alpha < 0.05: continue
            r = max(1, int((2 + 5 * z) * P["size"] * (alpha ** 0.5 if k in ("petals", "snow") else 1)))
            if k == "petals":
                col = P["color"] or (255, 150, 40)  # RGB marigold orange
                ang = (t * 60 * sp + P["ph"][i] * 57) % 180
                cv2.ellipse(out, (int(x), int(y)), (r * 2, r), ang, 0, 360, col, -1, cv2.LINE_AA)
            elif k == "snow":
                cv2.circle(out, (int(x), int(y)), r, P["color"] or (240, 240, 255), -1, cv2.LINE_AA)
            else:
                col = P["color"] or ((255, 190, 90) if k != "stars" else (255, 255, 255))
                w_ = (2 * math.pi * max(1, round(sp * 3)) * t / s.T) if s.loop else t * 3 * sp
                fl = (0.6 + 0.4 * math.sin(w_ + P["ph"][i])) * alpha
                cv2.circle(glow, (int(x), int(y)), r * 3, [c * fl for c in col], -1, cv2.LINE_AA)
                if alpha > 0.35: cv2.circle(out, (int(x), int(y)), max(1, r // 2), (255, 250, 230), -1, cv2.LINE_AA)
        if glow.any():
            g = cv2.resize(cv2.GaussianBlur(cv2.resize(glow, None, fx=0.25, fy=0.25), (0, 0), 3), (out.shape[1], out.shape[0]))
            out = out + g * 0.9
        return out

def load_rgba_gray(im, size, focus=(0.5, 0.5)):
    sw, sh = size; r = max(sw / im.width, sh / im.height)
    im = im.resize((math.ceil(im.width * r), math.ceil(im.height * r)), Image.LANCZOS)
    l, t = int((im.width - sw) * focus[0]), int((im.height - sh) * focus[1])
    return np.array(im.crop((l, t, l + sw, t + sh))).astype(np.float32) / 255

# ---------------------------------------------------------------- page layout
DEFAULT_STEPS = [
    {"text": "This video is in 3D.\nNo glasses needed", "dur": 3},
    {"text": "Hold the phone a forearm away", "dur": 3},
    {"text": "Look through the screen, far behind it", "dur": 3.5},
    {"text": "The two pictures slide together.\nThe middle one is 3D", "dur": 3.5},
]

def main():
    args = sys.argv[1:]
    cfgp = args[0]; base = os.path.dirname(os.path.abspath(cfgp))
    cfg = json.load(open(cfgp, encoding="utf-8"))
    still = float(args[args.index("--still") + 1]) if "--still" in args else None
    preview = "--preview" in args
    fps = cfg.get("fps", 30)
    audio = cfg.get("audio"); a_start = cfg.get("audio_start", 0)
    T = cfg.get("duration")
    if T is None and audio:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(base, audio)], capture_output=True, text=True).stdout
        T = float(out) - a_start
    T = T or 15
    fonts = cfg.get("fonts", {})
    def fpath(k, d):
        p = fonts.get(k, d); return p if os.path.isabs(p) or not os.path.exists(os.path.join(base, p)) else os.path.join(base, p)
    deff = r"C:\Windows\Fonts\arialbd.ttf" if os.name == "nt" else "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    F_ui, F_lyr = fpath("ui", deff), fpath("lyrics", deff)

    # panels
    gap = cfg.get("gap", 20); PW = (W - 2 * cfg.get("margin", 25) - gap) // 2; PH = cfg.get("panel_height", 860); Y0 = cfg.get("panel_top", 240)
    X0 = (W - 2 * PW - gap) // 2
    sc = Scene(cfg, base, PW, PH); sc.T = T
    ht = None
    if cfg.get("hidden_text"):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from hidden import HiddenText
        hc = cfg["hidden_text"]; ht = HiddenText(hc, PW, PH, render_text, fpath("hidden", fonts.get("lyrics", deff)), sc.maxd)
    loops = cfg.get("loops", 1); TT = T * loops
    line_mode = cfg.get("text_style") == "line"
    steps = cfg.get("tutorial", DEFAULT_STEPS)
    if steps is False: steps = []
    title = cfg.get("tutorial_title", "3D without glasses: here's how")
    lyrics = cfg.get("lyrics", [])   # [{"a": line1, "b": line2 (optional), "t0", "t1"}]
    cards = cfg.get("cards", [])     # [{"text","t0","t1","y"}] free text anywhere below panels
    end_card = cfg.get("end_card")   # {"text":..., "dur":2}
    colors = cfg.get("colors", {}); accent = tuple(colors.get("accent", [120, 220, 220])); txtc = tuple(colors.get("text", [255, 255, 255]))
    lyrc = tuple(colors.get("lyrics", [255, 214, 140]))
    tut_T = sum(s["dur"] for s in steps)
    ytxt = Y0 + PH + 70

    def frame(t):
        fr = np.zeros((H, W, 3), np.uint8)
        ts = t % T
        pl, pr = sc.render(ts, T, +1), sc.render(ts, T, -1)
        if ht:
            dl, dr = ht.layers(t); pl = ht.composite(pl, dl); pr = ht.composite(pr, dr)
        fr[Y0:Y0 + PH, X0:X0 + PW] = pl
        fr[Y0:Y0 + PH, X0 + PW + gap:X0 + 2 * PW + gap] = pr
        if line_mode:
            items = list(steps) + ([{"text": end_card["text"], "dur": end_card.get("dur", 2.5)}] if end_card else [])
            cyc = sum(i["dur"] for i in items)
            if cyc:
                tc = t % cyc; acc = 0
                for it in items:
                    if acc <= tc < acc + it["dur"]:
                        f2 = min(1, (tc - acc) / 0.4, (acc + it["dur"] - tc) / 0.4)
                        paste(fr, render_text(it["text"].replace("\n", " "), F_ui, it.get("size", cfg.get("line_size", 44)), txtc, max_w=1040), W / 2, cfg.get("line_y", Y0 + PH + (H - Y0 - PH) // 2), f2)
                    acc += it["dur"]
            for L in lyrics:
                if L["t0"] - 0.3 <= t <= L["t1"] + 0.3:
                    f2 = min(1, (t - L["t0"] + 0.3) / 0.3, (L["t1"] + 0.3 - t) / 0.3)
                    paste(fr, render_text(L["a"], F_lyr, cfg.get("lyrics_size", 54), lyrc, max_w=1040), W / 2, cfg.get("lyrics_y", Y0 - 70), f2)
            return fr
        if steps and t < tut_T + 0.5:
            fa = min(1, (tut_T + 0.5 - t) / 0.5)
            paste(fr, render_text(title, F_ui, 38, (200, 205, 225), shadow=False), W / 2, ytxt, fa)
            n = len(steps); bw = (W - 140 - (n - 1) * 16) / n; acc = 0
            for i, s_ in enumerate(steps):
                x = 70 + i * (bw + 16); frac = min(1, max(0, (t - acc) / s_["dur"]))
                cv2.rectangle(fr, (int(x), ytxt + 40), (int(x + bw), ytxt + 47), [int(c * fa * 0.3) for c in (200, 200, 220)], -1)
                if frac > 0: cv2.rectangle(fr, (int(x), ytxt + 40), (int(x + bw * frac), ytxt + 47), [int(c * fa) for c in accent], -1)
                if acc <= t < acc + s_["dur"]:
                    f2 = min(1, (t - acc) / 0.4, (acc + s_["dur"] - t) / 0.4)
                    paste(fr, render_text(s_["text"], F_ui, s_.get("size", 54), txtc), W / 2, ytxt + 190, f2)
                acc += s_["dur"]
        for L in lyrics:
            if L["t0"] - 0.3 <= t <= L["t1"] + 0.3:
                f2 = min(1, (t - L["t0"] + 0.3) / 0.3, (L["t1"] + 0.3 - t) / 0.3)
                yb = cfg.get("lyrics_y", ytxt + (420 if steps and L["t0"] < tut_T + 0.5 else 230))
                paste(fr, render_text(L["a"], F_lyr, cfg.get("lyrics_size", 62), lyrc), W / 2, yb, f2)
                if L.get("b"): paste(fr, render_text(L["b"], F_ui, cfg.get("lyrics_size_b", 40), (235, 235, 235)), W / 2, yb + 110, f2)
        for c in cards:
            if c["t0"] <= t <= c["t1"]:
                f2 = min(1, (t - c["t0"]) / 0.4, (c["t1"] - t) / 0.4)
                paste(fr, render_text(c["text"], F_ui, c.get("size", 52), tuple(c.get("color", txtc))), W / 2, c.get("y", ytxt + 200), f2)
        if end_card and t > T - end_card.get("dur", 2.5):
            f2 = min(1, (t - (T - end_card.get("dur", 2.5))) / 0.5)
            paste(fr, render_text(end_card["text"], F_ui, end_card.get("size", 52), accent), W / 2, end_card.get("y", ytxt + 560), f2)
        return fr

    out_dir = os.path.join(base, "out"); os.makedirs(out_dir, exist_ok=True)
    name = cfg.get("name", "stereo")
    if still is not None:
        p = os.path.join(out_dir, f"{name}_{still:.1f}s.png"); Image.fromarray(frame(still)).save(p); print(p); return
    if preview: fps = 12
    mp4 = os.path.join(out_dir, name + ("_preview" if preview else "") + ".mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if audio: cmd += ["-ss", str(a_start), "-t", str(TT), "-i", os.path.join(base, audio)]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18" if not preview else "28", "-pix_fmt", "yuv420p"]
    if audio: cmd += ["-c:a", "aac", "-b:a", "192k", "-af", f"afade=t=out:st={max(0, TT - 1.5)}:d=1.5", "-shortest"]
    ff = subprocess.Popen(cmd + [mp4], stdin=subprocess.PIPE)
    N = int(round(TT * fps))
    for k in range(N):
        ff.stdin.write(frame(k / fps).tobytes())
        if k % (fps * 5) == 0: print(f"{k / fps:.0f}/{TT:.0f}s", flush=True)
    ff.stdin.close(); ff.wait(); print(mp4)

if __name__ == "__main__":
    main()
