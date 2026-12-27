"""Animate a painted scene + lights + particles + lyric images -> MP4 with the song.
usage: python tools/compose.py projects/<name> [--preview]
The project folder holds: scene.json (copied from the scene), stages/stageN.png, lyric_png/, lyrics.json,
song.<ext>, and optional render.json {"hold": 4, "paint": 6, "fps": 24}.

scene.json effects (all optional):
  lamps:     [{x,y,r,color[3],core,from_stage,flicker(0-1),fade_end(0-1)}]   warm flickering light sources
  glows:     [{x,y,r,color[3],strength,pulse}]                              steady/pulsing light (moon, sky, neon)
  smoke:     [{x,y,from_stage,ember}]                                       cigarette / incense / chai steam
  particles: {type: dust|rain|snow|fireflies|petals|stars|none, count}
  push:      {x,y,amount}                                                   slow camera push-in towards x,y
  vignette:  0-1;  lyrics: {y}  top pixel of the lyric band
"""
import json, math, subprocess, sys, pathlib
import numpy as np, cv2

proj = pathlib.Path(sys.argv[1]).resolve(); preview = "--preview" in sys.argv
S = json.load(open(proj / "scene.json", encoding="utf-8"))
R = {"hold": 0, "paint": 6, "fps": 24}
if (proj / "render.json").exists(): R.update(json.load(open(proj / "render.json")))
W, H = S["size"]; FPS = R["fps"]; n = S["stages"]
song = next(p for p in proj.iterdir() if p.stem == "song")
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(song)]).decode())
if preview: dur = min(dur, R["hold"] + R["paint"] + 6)

def load(p): return cv2.resize(cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB), (W, H)).astype(np.float32) / 255
stages = [None] + [load(proj / "stages" / f"stage{k}.png") for k in range(1, n + 1)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def radial(cx, cy, r, pw=2.0): return np.clip(1 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r, 0, 1) ** pw
C = lambda c: np.array(c, np.float32)
smooth = lambda x: float(x) * float(x) * (3 - 2 * float(x))
step = R["paint"] / max(1, n - 1)
appear = lambda stage, tp, ramp=1.3: smooth(np.clip((tp - (stage - 2) * step) / ramp, 0, 1)) if stage > 1 else 1.0

lamps = [(l, radial(l["x"], l["y"], l.get("r", 700), 1.8)[..., None] * C(l.get("color", [1, .62, .25])),
          radial(l["x"], l["y"], l.get("core", 110), 1.5)[..., None] * C([1, .85, .55])) for l in S.get("lamps", [])]
glows = [(g, radial(g["x"], g["y"], g.get("r", 500), 2.0)[..., None] * C(g.get("color", [.35, .5, .9]))) for g in S.get("glows", [])]
smokes = [(s, radial(s["x"], s["y"], 26, 1.6)[..., None] * C([1, .42, .12])) for s in S.get("smoke", [])]
vg = S.get("vignette", 0.6)
vign = (1 - vg * np.clip(np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .55) / (H * .7)) ** 2), 0, 1) ** 2)[..., None]
pt = S.get("particles", {"type": "dust", "count": 60}); ptype = pt.get("type", "none")
rng = np.random.default_rng(3); NP = pt.get("count", 60)
parts = np.c_[rng.uniform(0, W, NP), rng.uniform(0, H, NP), rng.uniform(0.6, 1.4, NP), rng.uniform(0, 6.283, NP)]

lyr = json.load(open(proj / "lyrics.json", encoding="utf-8"))
limgs = []
for i in range(len(lyr)):
    im = cv2.imread(str(proj / "lyric_png" / f"line{i:03d}.png"), cv2.IMREAD_UNCHANGED)
    im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255
    limgs.append(im)
LY = S.get("lyrics", {}).get("y", int(H * 0.79))

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-i", str(song), "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                       str(proj / ("preview.mp4" if preview else "video.mp4"))], stdin=subprocess.PIPE)

def particles(t, light):
    d = np.zeros((H, W), np.float32)
    for x0, y0, sc, ph in parts:
        if ptype == "dust":
            x = (x0 + 18 * math.sin(t * .3 + ph) + t * 4) % W; y = (y0 - t * 9 + 25 * math.sin(t * .2 + ph * 2)) % H
            cv2.circle(d, (int(x), int(y)), int(1 + 2 * sc), min(1, .35 * (0.25 + light(x, y))), -1, cv2.LINE_AA)
        elif ptype == "rain":
            x = (x0 - t * 120 * sc) % W; y = (y0 + t * 1400 * sc) % H
            cv2.line(d, (int(x), int(y)), (int(x - 6), int(y + 46 * sc)), .22, 1, cv2.LINE_AA)
        elif ptype == "snow":
            x = (x0 + 30 * math.sin(t * .8 + ph)) % W; y = (y0 + t * 70 * sc) % H
            cv2.circle(d, (int(x), int(y)), int(2 + 3 * sc), .55, -1, cv2.LINE_AA)
        elif ptype == "fireflies":
            x = (x0 + 40 * math.sin(t * .4 + ph)) % W; y = (y0 + 30 * math.sin(t * .33 + ph * 1.7)) % H
            b = max(0, math.sin(t * 1.6 * sc + ph)) ** 3
            cv2.circle(d, (int(x), int(y)), 4, 1.2 * b, -1, cv2.LINE_AA)
        elif ptype == "petals":
            x = (x0 + 60 * math.sin(t * .5 + ph) + t * 20) % W; y = (y0 + t * 90 * sc) % H
            cv2.ellipse(d, (int(x), int(y)), (int(7 * sc), int(4 * sc)), (t * 60 + ph * 57) % 360, 0, 360, .6, -1, cv2.LINE_AA)
        elif ptype == "stars":
            if y0 < H * .45:
                cv2.circle(d, (int(x0), int(y0)), 1 + int(sc), .5 + .5 * math.sin(t * 2 * sc + ph), -1, cv2.LINE_AA)
    blur = 1.6 if ptype in ("dust", "fireflies") else 0.8
    d = cv2.GaussianBlur(d, (0, 0), blur)
    tint = {"fireflies": [.85, 1, .45], "petals": [1, .72, .8], "dust": [1, .85, .65]}.get(ptype, [.85, .9, 1])
    return d[..., None] * C(tint)

for fi in range(int(dur * FPS)):
    t = fi / FPS; tp = t - R["hold"]
    if tp < 0: img = stages[1].copy()
    elif tp < R["paint"] and n > 1:
        k = min(1 + int(tp / step), n - 1); u = smooth(min(1, (tp - (k - 1) * step) / step))
        img = stages[k] * (1 - u) + stages[k + 1] * u
    else: img = stages[n].copy()
    Ls = []
    for l, glow, core in lamps:
        f = l.get("flicker", 1.0)
        fl = 1 - f * (0.22 - 0.1 * math.sin(t * 7.3) - 0.07 * math.sin(t * 13.1 + 1) - 0.05 * math.sin(t * 23.7 + 2))
        end = 1 - l.get("fade_end", 0) * smooth(np.clip((t - (dur - 6)) / 5, 0, 1))
        L = appear(l.get("from_stage", 1), tp) * fl * end; Ls.append((l, L))
        img = img * (1 + 1.25 * L * glow) + 0.5 * L * glow + 0.9 * L * core
    for g, gl in glows:
        img = img + g.get("strength", .06) * (1 + g.get("pulse", 0) * math.sin(t * .6)) * gl
    for s, em in smokes:
        a = appear(s.get("from_stage", 1), tp)
        if a <= 0: continue
        sm = np.zeros((H, W), np.float32)
        for k in range(26):
            age = (t * .55 + k / 26) % 1.0
            sx = s["x"] - 4 + 34 * age * math.sin(t * .7 + k) + 18 * math.sin(age * 6 + k); sy = s["y"] - 8 - 420 * age
            cv2.circle(sm, (int(sx), int(sy)), int(4 + 26 * age), .07 * (1 - age) * (age > .02), -1, cv2.LINE_AA)
        img = img + cv2.GaussianBlur(sm, (0, 0), 7)[..., None] * a * C([.75, .78, .85]) * 2.2
        if s.get("ember", False): img = img + a * .9 * (.55 + .45 * abs(math.sin(t * .9))) * em
    if ptype != "none":
        light = lambda x, y: sum(L * 1.6 * max(0, 1 - math.hypot(x - l["x"], y - l["y"]) / l.get("r", 700)) for l, L in Ls)
        img = img + particles(t, light) * 0.9
    img = img * vign
    pu = S.get("push", {})
    if pu:
        sc = 1 + pu.get("amount", .06) * (t / max(dur, 1)); cx, cy = pu.get("x", W / 2), pu.get("y", H / 2)
        img = cv2.warpAffine(img, np.float32([[sc, 0, cx - sc * cx], [0, sc, cy - sc * cy]]), (W, H),
                             flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    for l, li in zip(lyr, limgs):
        if l.get("t0", -1) <= t <= l.get("t1", -1):
            fd = l.get("fade", .5); al = min(1, (t - l["t0"]) / fd, (l["t1"] - t) / fd)
            h = min(li.shape[0], H - LY); a = li[:h, :, 3:] * al
            img[LY:LY + h] = img[LY:LY + h] * (1 - a) + li[:h, :, :3] * a
    img = img * min(1, t / .8, max(0, (dur - t) / 1.5))
    ff.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
print("done", proj / ("preview.mp4" if preview else "video.mp4"), round(dur, 1), "s")
