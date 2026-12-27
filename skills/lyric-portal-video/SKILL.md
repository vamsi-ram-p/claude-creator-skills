---
name: "lyric-portal-video"
description: "Make a Lyric Portal song video: Lyric Parallax scenes that flow into each other through windows, mirrors, sky, leaves or mist, ending on an album-cover pull-back. Use for /lyric-portal-video."
---

# Lyric Portal

The same look as **lyric-parallax-video** (painted scenes, character and background layers, gentle camera, handwritten lyrics). The difference is that the video never hard-cuts. Each scene grows out of something already on screen, like the After Effects "Indrajaalam" edit the user studied:
- **Push into a doorway**: the camera flies into a window, mirror, bus window, photo or moon that already shows the next scene (`portal_in`).
- **Pull back out of a frame**: the old scene shrinks into a frame inside the new one, e.g. a window of a house or the photo on an album cover (`portal_out`).
- **Sky tilt**: the camera tilts up into open sky and comes down into the next place (`sky`). Good for day to night.
- **Leaves**: out-of-focus foliage sweeps across the lens (`leaves`).
- **Mist**: white fog drifts in and clears onto the next scene (`mist`).

## Before starting
- Follow every step and rule of **lyric-parallax-video** for inputs, timing, the Muse prompts page, cut-outs, layers, lyrics, colours, rendering and re-encoding. Its user preferences apply here too: gentle moves, light blur, sharp faces, no depth-map warp.
- Tools: this skill needs `tools/parallax_lyric.py`, `tools/vocal_map.py`, `tools/cut.py` and `tools/build_layers.py` from the lyric-parallax-video appendices. Write any that are missing from there, then add `tools/portal_lyric.py` from the appendix below.

## Planning the chain (the part that differs)
Plan the transitions together with the shot list. Each scene needs an exit into the next, so write the Muse prompts with that exit painted in.

Add a **Transition** column to the shot-list table and pick one per join:
- `portal_in`: scene A must contain a clear, fairly large doorway, ideally portrait-shaped and at least 25% of the frame wide: a lit window, mirror, bus or car window, door, archway, photo frame, TV, or a big moon. In the Muse prompt for A, name it ("a large lit window on the right showing warm light") and keep it free of the main character's face. Whatever is in the doorway gets covered by the next scene.
- `portal_out`: scene B must contain a frame for A to shrink into (a window of a house, a photo on a wall, a picture on an album cover).
- `sky`: both scenes have open sky at the top. Best for day to night or one place to another.
- `leaves`: works anywhere outdoors. Set the colour to match (day `#3d6b2a`, night `#1f3a22`).
- `mist`: good for a dreamy close-up into the next memory, or the move into the ending.
- Use at most 3 `cut` or `whip` joins, only where the story jumps on purpose.
- Spread the types out (e.g. 3 portals, 3 sky, 3 leaves, 2 mist). Never use the same type three joins in a row.
- **Album-cover ending** (recommended): add one more Muse prompt: "a retro cassette or vinyl album cover lying on a sunlit wooden table, the cover has a large blank cream photo panel in the middle, flowers and a brass lamp around it, vertical 9:16, no text". Make it the last scene (about 3 s) with `portal_out` and `rect` = the photo panel, so the final shot shrinks into the cover. Put the song title there with the lyric engine.

## Building portal.json
1. Build `scenes.json` exactly as in lyric-parallax-video, then copy it to `portal.json`.
2. Find the doorways. For each `portal_in`, grab the outgoing scene's last frame with a 10% grid: `python tools/portal_lyric.py project/portal.json --grab <A> <A duration>`. For `portal_out`, grab the incoming scene at time 0. Read the image and write the doorway as `rect [x, y, w, h]` (fractions of the frame). Pick a shape: `rect`, `round`, `ellipse` (moon, round mirror) or `arch` (doorway with a round top).
3. Put a `transition` object on each INCOMING scene, using these tested values:
   - `{"type":"portal_in","dur":1.3,"rect":[0.53,0.18,0.42,0.31],"shape":"rect"}` (a lit window)
   - `{"type":"portal_in","dur":1.3,"rect":[0.60,0.26,0.38,0.28],"shape":"round"}` (a bus window)
   - `{"type":"portal_out","dur":1.4,"rect":[...],"shape":"rect"}`
   - `{"type":"sky","dur":1.4-1.6}`, `{"type":"leaves","dur":0.9,"color":"#3d6b2a"}`, `{"type":"mist","dur":1.1-1.2}`, `{"type":"dissolve","dur":0.6}`, `{"type":"whip","dur":0.6}`
   - `portal_in` runs in the last `dur` seconds of the outgoing scene, `portal_out` in the first `dur` seconds of the incoming one, and the others are centred on the join. Keep `dur` shorter than both scenes' lyric gaps where you can.
   - `reveal` (default 0.3) is how much of the push it takes for the next scene to fade into the doorway.
4. Keep each scene's own camera gentle (as in lyric-parallax-video). The transitions supply the big moves.

## Render and check
1. Test only the joins first: `python tools/portal_lyric.py project/portal.json --preview --from 4 --to 7` (half size, about 20 s per 4 scenes).
2. Pull frames through each transition window and check:
   - the doorway lines up with the real window or frame, with no black edges;
   - nothing pops in suddenly;
   - a sky tilt doesn't sit too long on a flat grey sky (shorten `dur` if it does);
   - leaves fully hide the swap;
   - faces stay sharp.
3. Before the full render, run one full-length `--preview` so a crash in any transition shows up in about a minute, not after several minutes of full render.
4. Full render: `python tools/portal_lyric.py project/portal.json` (about 6-7 min for 60 s, already at 9 Mbps). Send it with a caption and hashtags, as in lyric-parallax-video.

Reference build (Monna Kanipinchavu, 14 scenes): sky 1→2, leaves 2→3, cut 3→4, sky 4→5 (day to night), leaves 5→6, portal_in through her lit window 6→7, mist 7→8, sky 8→9, dissolve 9→10, leaves 10→11, portal_in through the bus window 11→12, whip 12→13, mist 13→14.

## Appendix: tools/portal_lyric.py
Write this verbatim if it's missing. It imports `tools/parallax_lyric.py` from the same folder.
```python
#!/usr/bin/env python3
"""Lyric Portal renderer: Lyric Parallax scenes joined by in-world transitions.

Usage:
  python portal_lyric.py project/portal.json [--preview] [--from S] [--to S]
  python portal_lyric.py project/portal.json --grab N T   # PNG of scene N at local time T with a 10% grid

portal.json = Lyric Parallax scenes.json + a transition object on the INCOMING scene:
  {"type": "portal_in",  "dur": 1.3, "rect": [x, y, w, h], "shape": "rect"}   rect = doorway in OUTGOING last frame
  {"type": "portal_out", "dur": 1.4, "rect": [x, y, w, h], "shape": "rect"}   rect = frame in THIS scene's first frame
  {"type": "sky", "dur": 1.4} | {"type": "leaves", "dur": 0.9, "color": "#2f5a26"} | {"type": "mist", "dur": 1.2}
  {"type": "dissolve" | "whip" | "cut", "dur": 0.6}
shape: rect | round | ellipse | arch.  Optional: "reveal" (0.3), mist "tint" [r, g, b].
"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageColor, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
from parallax_lyric import Layer, composite, Lyric, lyric_overlay, make_grade, apply_grade, whip, ease


def ease_in(x):
    x = min(1.0, max(0.0, x)); return x * x * x


def ease_out(x):
    x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3


class SceneR:
    def __init__(self, sc, cfg, proj, W, H):
        self.sc, self.W, self.H = sc, W, H
        self.dur = sc["end"] - sc["start"]
        ov = 1.0 + float(sc.get("oversize", 0.22))
        self.layers = [Layer(l, proj, W, H, sc.get("focus", 1.0), sc.get("aperture", 7), ov)
                       for l in sorted(sc["layers"], key=lambda l: -l.get("depth", 1))]
        fd = cfg.get("font", "fonts/BethlehemKudumbaUnit-Regular.otf")
        self.lyrics = [Lyric(l, proj / l.get("font", fd), W, H) for l in sc.get("lyrics", [])]
        cam = sc.get("camera", {})
        self.c0 = np.array(cam.get("from", [0, 0, 0]), np.float32); self.c1 = np.array(cam.get("to", [0, 0, 0.12]), np.float32)
        self.c0[:2] *= W / 1080; self.c1[:2] *= W / 1080
        self.bg = np.array(ImageColor.getrgb(sc.get("bg", "#000000")), np.float32) / 255
        self.glow = sc.get("text_glow", 6 * W / 1080)
        self._cache = {}

    def render(self, t, text=True):
        key = (round(t, 4), text)
        if key in self._cache: return self._cache[key]
        p = ease(t / self.dur)
        cam = self.c0 + (self.c1 - self.c0) * p
        fr = np.empty((self.H, self.W, 3), np.float32); fr[:] = self.bg
        for L in self.layers:
            composite(fr, L, cam, max(0.0, t), self.W, self.H)
        if text:
            ov = lyric_overlay(self.lyrics, t, self.W, self.H, self.glow)
            if ov is not None: fr = fr * (1 - ov[..., 3:4]) + ov[..., :3]
        if len(self._cache) > 4: self._cache.clear()
        self._cache[key] = fr
        return fr

    def top_color(self):
        f = self.render(0.0, text=False)
        return f[: self.H // 20].reshape(-1, 3).mean(0)


def shape_mask(W, H, box, shape, feather):
    x0, y0, x1, y1 = box
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    bb = [x0, y0, x1, y1]
    if shape == "ellipse":
        d.ellipse(bb, fill=255)
    elif shape == "round":
        d.rounded_rectangle(bb, radius=int(min(x1 - x0, y1 - y0) * 0.12), fill=255)
    elif shape == "arch":
        r = (x1 - x0) / 2
        d.rectangle([x0, y0 + r, x1, y1], fill=255); d.ellipse([x0, y0, x1, y0 + 2 * r], fill=255)
    else:
        d.rectangle(bb, fill=255)
    a = np.asarray(m).astype(np.float32) / 255
    if feather > 0.5: a = cv2.GaussianBlur(a, (0, 0), feather)
    return a[..., None]


def place(img, box, W, H):
    x0, y0, x1, y1 = box
    s = (x1 - x0) / W
    M = np.array([[s, 0, x0], [0, (y1 - y0) / H, y0]], np.float32)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def portal(outer, inner, rect, shape, k, kmax, W, H, grow, reveal=1.0):
    x, y, w, h = rect
    cxr, cyr = (x + w / 2) * W, (y + h / 2) * H
    s = (k - 1) / max(1e-6, kmax - 1)
    tx = cxr + (W / 2 - cxr) * s; ty = cyr + (H / 2 - cyr) * s
    M = np.array([[k, 0, tx - cxr * k], [0, k, ty - cyr * k]], np.float32)
    o = cv2.warpAffine(outer, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    bn = max(w, h)
    bw, bh = bn * W * k, bn * H * k
    box = (tx - bw / 2, ty - bh / 2, tx + bw / 2, ty + bh / 2)
    inn = place(inner, box, W, H)
    dw, dh = w * W * k, h * H * k
    dw += (bw - dw) * grow; dh += (bh - dh) * grow
    m = shape_mask(W, H, (tx - dw / 2, ty - dh / 2, tx + dw / 2, ty + dh / 2), shape if grow < 0.98 else "rect",
                   feather=max(1.5, 0.006 * W * k ** 0.5))
    m = m * reveal
    return o * (1 - m) + inn * m


_leaf_cache = {}
def leaves_layer(W, H, col, seed=3):
    key = (W, H, col)
    if key in _leaf_cache: return _leaf_cache[key]
    r = np.random.default_rng(seed)
    LW = int(W * 2.6)
    base = np.array(ImageColor.getrgb(col), np.float32) / 255
    img = Image.new("RGBA", (LW, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i in range(260):
        cx = r.normal(LW / 2, LW * 0.16); cy = r.uniform(-0.1, 1.1) * H
        L = r.uniform(0.12, 0.32) * W; Wd = L * r.uniform(0.35, 0.55)
        ang = r.uniform(0, math.pi)
        shade = base * r.uniform(0.55, 1.35) + np.array([0.05, 0.08, 0.0]) * r.uniform(0, 1)
        c = tuple(int(min(1, v) * 255) for v in shade) + (255,)
        pts = []
        for tt in np.linspace(0, 2 * math.pi, 18):
            ex, ey = math.cos(tt) * L / 2, math.sin(tt) * Wd / 2 * (1 - 0.35 * math.cos(tt))
            pts.append((cx + ex * math.cos(ang) - ey * math.sin(ang), cy + ex * math.sin(ang) + ey * math.cos(ang)))
        d.polygon(pts, fill=c)
    arr = np.asarray(img).astype(np.float32) / 255
    rgb, a = arr[..., :3], arr[..., 3]
    core = np.zeros_like(a); core[:, int(LW * 0.42):int(LW * 0.58)] = 1
    a = np.maximum(a, cv2.GaussianBlur(core, (0, 0), W * 0.04))
    rgb = np.where(arr[..., 3:4] > 0, rgb, base * 0.7)
    blur = W * 0.035
    rgb = cv2.GaussianBlur(rgb * a[..., None], (0, 0), blur); a = cv2.GaussianBlur(a, (0, 0), blur)
    rgb = rgb / np.maximum(a[..., None], 1e-4)
    _leaf_cache[key] = (rgb, np.clip(a * 1.15, 0, 1)[..., None])
    return _leaf_cache[key]


_noise_cache = {}
def fog(W, H, t, seed=5):
    if (W, H) not in _noise_cache:
        r = np.random.default_rng(seed)
        n = sum(cv2.resize(r.random((max(2, H // s), max(2, W // s))).astype(np.float32), (W * 2, H), interpolation=cv2.INTER_CUBIC) / i
                for i, s in ((1, 240), (2, 90), (4, 36)))
        n = (n - n.min()) / (n.max() - n.min())
        _noise_cache[(W, H)] = n
    n = _noise_cache[(W, H)]
    off = int((t * 0.08 * W) % W)
    return n[:, off:off + W][..., None]


def window(spec, b_start):
    typ, dur = spec.get("type", "cut"), spec.get("dur", 1.0)
    if typ == "portal_in": return b_start - dur, b_start
    if typ == "portal_out": return b_start, b_start + dur
    if typ == "cut": return b_start, b_start
    return b_start - dur / 2, b_start + dur / 2


def blend(spec, A, tA, B, tB, q, W, H, T):
    typ = spec.get("type")
    if typ == "portal_in":
        x, y, w, h = spec["rect"]; kmax = 1.04 / min(w, h)
        e = ease_in(q)
        k = math.exp(math.log(kmax) * e)
        fa = A.render(tA); fb = B.render(max(0, tB), text=False)
        return portal(fa, fb, spec["rect"], spec.get("shape", "rect"), k, kmax, W, H,
                      grow=max(0, (e - 0.55) / 0.45), reveal=ease(q / spec.get("reveal", 0.3)))
    if typ == "portal_out":
        x, y, w, h = spec["rect"]; kmax = 1.04 / min(w, h)
        e = ease_out(q)
        k = math.exp(math.log(kmax) * (1 - e))
        fa = A.render(min(A.dur, tA), text=False); fb = B.render(tB)
        return portal(fb, fa, spec["rect"], spec.get("shape", "rect"), k, kmax, W, H,
                      grow=max(0, ((1 - e) - 0.55) / 0.45), reveal=ease((1 - q) / spec.get("reveal", 0.3)))
    if typ == "sky":
        # tilt up from A into its sky, crossfade sky-to-sky, tilt down into B (never a flat grey frame)
        def tilt(f, u, c):
            dy = int(u * H * 0.8)
            out = np.empty((H, W, 3), np.float32)
            if dy > 0:
                top = f[0:6].mean((0, 1))
                g = np.linspace(0, 1, dy, dtype=np.float32)[:, None, None]
                out[:dy] = (c * 1.04) * (1 - g) + top * g
            out[dy:] = f[:H - dy]
            j0, j1 = max(0, dy - 3), min(H, dy + int(H * 0.03))
            out[j0:j1] = cv2.GaussianBlur(out[j0:j1], (0, 0), H * 0.008)
            return out
        w = ease((q - 0.4) / 0.2)
        out = 0
        if w < 1: out = tilt(A.render(tA), ease_in(min(1, q / 0.5)), A.top_color()) * (1 - w)
        if w > 0: out = out + tilt(B.render(max(0, tB)), 1 - ease_out(max(0, (q - 0.5) / 0.5)), B.top_color()) * w
        k = int(abs(math.sin(q * math.pi)) * H * 0.05) | 1
        if k > 2: out = cv2.blur(out, (1, k))
        return out
    if typ == "leaves":
        rgb, a = leaves_layer(W, H, spec.get("color", "#2f5a26"))
        LW = rgb.shape[1]
        x = int(W / 2 - LW / 2 - (q - 0.5) * (LW + W) * 0.5)
        base = A.render(tA) if q < 0.5 else B.render(max(0, tB))
        xs, xe = max(0, x), min(W, x + LW)
        out = base.copy()
        if xe > xs:
            sl = slice(xs - x, xe - x)
            out[:, xs:xe] = base[:, xs:xe] * (1 - a[:, sl]) + rgb[:, sl] * a[:, sl]
        return out
    if typ == "mist":
        n = fog(W, H, T)
        lvl = 1 - abs(q - 0.5) * 2
        a = np.clip((lvl * 1.6 - (1 - n) * 0.9), 0, 1)
        base = A.render(tA) if q < 0.5 else B.render(max(0, tB))
        white = np.array(spec.get("tint", [0.97, 0.96, 0.95]), np.float32)
        return base * (1 - a) + white * a
    if typ == "dissolve":
        return A.render(tA) * (1 - ease(q)) + B.render(max(0, tB)) * ease(q)
    if typ == "whip":
        if q < 0.5:
            u = q / 0.5; f = A.render(tA); return whip(np.roll(f, -int(ease(u) * W * 0.25), axis=1), u * W * 0.18)
        u = (q - 0.5) / 0.5; f = B.render(max(0, tB))
        return whip(np.roll(f, int((1 - ease(u)) * W * 0.25), axis=1), (1 - u) * W * 0.18)
    return B.render(max(0, tB)) if q >= 0.5 else A.render(tA)


def grid(img):
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    W, H = im.size
    for i in range(1, 10):
        d.line([(W * i / 10, 0), (W * i / 10, H)], fill=(255, 0, 255), width=1)
        d.line([(0, H * i / 10), (W, H * i / 10)], fill=(255, 0, 255), width=1)
        d.text((W * i / 10 + 2, 2), f"{i/10:.1f}", fill=(255, 0, 255)); d.text((2, H * i / 10 + 2), f"{i/10:.1f}", fill=(255, 0, 255))
    return im


def main():
    cfg_path = Path(sys.argv[1]).resolve(); proj = cfg_path.parent
    cfg = json.loads(cfg_path.read_text())
    W, H = cfg.get("size", [1080, 1920]); fps = cfg.get("fps", 30)
    scenes = sorted(cfg["scenes"], key=lambda s: s["start"])
    if "--grab" in sys.argv:
        i = sys.argv.index("--grab"); n, t = int(sys.argv[i + 1]), float(sys.argv[i + 2])
        S = SceneR(scenes[n - 1], cfg, proj, W // 2, H // 2)
        out = proj / f"grab_{n:02d}_{t:.1f}.png"; grid(S.render(t, text=False)).save(out); print(out); return
    preview = "--preview" in sys.argv
    if preview: W, H, fps = W // 2, H // 2, 15
    a = int(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else 1
    b = int(sys.argv[sys.argv.index("--to") + 1]) if "--to" in sys.argv else len(scenes)
    T0, T1 = scenes[a - 1]["start"], scenes[b - 1]["end"]
    out = proj / cfg.get("out", "out/final.mp4")
    if preview: out = out.with_name(out.stem + "_preview.mp4")
    if (a, b) != (1, len(scenes)): out = out.with_name(out.stem + f"_s{a}-{b}.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    total = T1 - T0
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if cfg.get("audio"):
        cmd += ["-ss", str(cfg.get("audio_offset", 0) + T0), "-i", str(proj / cfg["audio"]), "-map", "0:v", "-map", "1:a",
                "-c:a", "aac", "-b:a", "192k", "-af", f"afade=in:d=0.2,afade=out:st={max(0, total - 1.0)}:d=1.0"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-b:v", "9M", "-maxrate", "12M", "-bufsize", "18M",
            "-pix_fmt", "yuv420p", "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    grade = make_grade(W, H, cfg.get("grade", {})); rng = np.random.default_rng(7)
    built = {}
    def get(i):
        if i not in built:
            for k in [k for k in built if abs(k - i) > 1]: del built[k]
            built[i] = SceneR(scenes[i], cfg, proj, W, H)
        return built[i]
    wins = {}
    for i in range(1, len(scenes)):
        spec = scenes[i].get("transition", {"type": "cut"})
        if isinstance(spec, str): spec = {"type": spec, "dur": scenes[i].get("transition_len", 0.35) * 2}
        wins[i] = (spec, *window(spec, scenes[i]["start"]))
    nf = round(total * fps); last = -1
    for f in range(nf):
        T = T0 + f / fps
        i = max(j for j in range(len(scenes)) if scenes[j]["start"] <= T + 1e-6) if T >= scenes[0]["start"] else 0
        fr = None
        for j in (i, i + 1):
            if j in wins:
                spec, w0, w1 = wins[j]
                if w0 <= T < w1 and w1 > w0:
                    q = (T - w0) / (w1 - w0)
                    A, B = get(j - 1), get(j)
                    fr = blend(spec, A, T - scenes[j - 1]["start"], B, T - scenes[j]["start"], q, W, H, T)
                    break
        if fr is None:
            fr = get(i).render(T - scenes[i]["start"])
        fr = apply_grade(fr, grade, rng)
        enc.stdin.write((fr * 255).astype(np.uint8).tobytes())
        if i != last: print(f"scene {i + 1}", flush=True); last = i
    enc.stdin.close(); enc.wait()
    print(f"wrote {out} ({total:.1f}s)")


if __name__ == "__main__":
    main()
```