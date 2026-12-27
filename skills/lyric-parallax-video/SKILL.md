---
name: "lyric-parallax-video"
description: "Make a Lyric Parallax song video: painted scenes split into character and background layers, a gentle 2.5D camera push, handwritten lyrics timed to the vocals. Use for /lyric-parallax-video."
---

# Lyric Parallax

A 9:16 lyric reel built like an After Effects 2.5D comp, rendered in code. Each scene is one painted image split into a background plate and a character cut-out. A slow virtual camera pushes or slides, so the character moves against the background. Handwritten lyrics write on letter by letter as they are sung. Scenes join with cuts, whip-blur or dissolves.

First made for "Monna Kanipinchavu" (Telugu, painterly 2D anime, original couple). The user approved that look. Keep it unless they ask otherwise.

For scenes that flow into each other through windows, sky, leaves or mist, use **lyric-portal-video** instead.

## What the user liked and disliked (keep to this)
- Liked: gentle camera moves (slides 50-80 px, dolly at most 0.18), light background blur (aperture 7), faces always sharp, lyrics in the open top third, maroon text on light skies and warm-white text on dark or busy tops.
- Disliked: a depth-map warp with strong blur and big moves. The faces faded and it looked wrong. Never use heavy depth-of-field, per-pixel depth warps or big camera swings in this style.
- Images: the user prefers running prompts free in **Muse** (Meta AI app) from a Copy-all prompt page, then uploading the zip. Use Runway (`muse-image`, 1 credit each) only after they say yes to the cost. There is no Muse connector.

## Step 1: Inputs
Ask in text for anything missing:
1. **Song audio**: the user uploads the MP3. YouTube can't be downloaded here.
2. **Section**: e.g. the first 55 s. Extend the end so it finishes when the last sung line finishes, and say so.
3. **Lyrics**: pasted by the user, in the script and spelling they want on screen, one line per row. Never write, complete or fetch lyrics yourself.
4. **Reference video** (optional): a screen recording of the film's song. Pull frames from it for scene ideas.
5. **Font**: the user's uploaded font (they used `BethlehemKudumbaUnit-Regular.otf`; its lowercase p looks like a capital P by design). Otherwise a Google handwriting font.
6. **Intro text** (optional): e.g. a line over the guitar intro, at the top of the frame.

Then one AskUserQuestion: look (painterly 2D anime is the default), characters (original couple / avatar / solo), format (9:16 default; 16:9 only for YouTube full songs).

Characters are always original. Never draw the film's actors or any real person. Give one copyright reminder: a film song on a monetised channel can get a claim.

## Step 2: Timing
- Run `tools/vocal_map.py song.mp3 60` (appendix). It prints the level and the mid/side ratio every 0.5 s. Vocals sit in the centre, so a high mid/side ratio means singing. Gaps in it mark line ends.
- Map the lines in order onto the vocal phrases. Cut about 0.1-0.2 s before each line starts. Short instrumental gaps become no-text scenes.
- Tell the user the timing is estimated to within about half a second, and fix any line they flag after the preview.

## Step 3: Shot list (show it before making anything)
Write a table with these columns: # | time | lyric on screen | scene. Use 10-14 scenes of 2.5-5.5 s, one per line or line pair. Follow the reference video's world and story beats, redrawn with the original characters.

Rules for each scene:
- The top third is open sky, wall or soft light, for the lyrics.
- The characters are fully in frame, in the lower two-thirds, clearly separated from the background.
- No text in the image.

Then quote the cost (Muse is free in the app, or about 37 Runway credits with Muse, or about 95 with Nano Banana) and wait for the user's go-ahead.

## Step 4: Character sheet, then the Muse prompts page
1. Character sheet (only when the user wants Runway, or asks for one): `generate_image` with model `muse-image`, 16:9, count 2. Full-body front view of each character plus a head close-up, on a plain background, with an exact outfit description. Let the user pick one.
2. Build a **Muse prompts page** as an HTML artifact (publish it):
   - A **Copy all** master prompt in this shape: "You are the painter for a short animated music video (<song>, first N seconds). Read the whole shot list first, then paint every shot, S01 to S14, as its own separate image, in order..." + STYLE + CAST (word-for-word character descriptions) + RULES (9:16, top third open, characters fully inside the frame and separated, no text) + SHOTS (S01..Snn).
   - Plus a card per shot with its own Copy button, carrying the style, cast and rules.
   - Steps: copy all, paste into Muse (attach the character sheet if possible), download the zip, upload it to the chat.

## Step 5: Layers
Unzip into its own folder. Convert to `src/NN.png` (webp is fine) and look at a contact sheet. Then:
- **Cut-outs**: `pip install "rembg[cpu]"`, then `tools/cut.py isnet-anime` gives `mattes/NN.png`. Check them over magenta. If one fails (e.g. a night scene), retry that one with `isnet-general-use`. Zero out parts the matte grabbed that belong to the background (e.g. a clock tower above the crowd).
- **Layers**: `tools/build_layers.py <project>` (appendix) writes `scenes/NN_fg.png` (RGBA cut-out) and `scenes/NN_bg.png` (the character area filled by inpainting plus blur).
- Fix image seams by hand. If Muse leaves a strip along the top edge, stretch the rows just below it upward and blur them.
- If a cut-out is partial (e.g. half a motorbike), render that scene as one layer: `{"src": "src/NN.png", "depth": 1.2}` with a gentle pan. Otherwise the inpaint smear shows.

## Step 6: scenes.json
Use the format in `tools/parallax_lyric.py`'s docstring. Proven values:
- Layers: bg `depth 2.4`, fg `depth 1.0`. `focus 1.0`, `aperture 7`, `oversize 0.22` (default).
- Camera per scene, mixed across the video: push `[0,0,0]→[0,0,0.14-0.18]`, slide `[-60,0,0.04]→[60,0,0.10]`, rise `[0,50,0.04]→[0,-50,0.10]`, pull back on the last shot `[0,0,0.2]→[0,0,0]`.
- Lyrics: `pos [0.5,0.16]`, `size 130` (auto-shrinks to fit), commas become line breaks, `start 0.1`, `reveal` = 55% of the scene, `end` = scene length - 0.2.
- Colours: light sky gives MAROON `{"color":"#6b1222","shadow":"#fff4e0","shadow_alpha":0.55}` with `text_glow 3`. Dark or busy top gives WHITE `{"color":"#fffaf0","shadow":"#1a0d08","shadow_alpha":0.6}` with `text_glow 6`. Avoid maroon over red brick.
- Intro text: size 92-104, same font, slower reveal.
- Closing title: small (size about 66) in the sky (`pos [0.5,0.30]`) for the last 2-3 s, never over the characters.
- Transitions: mostly `cut`. Use `whip` into a big change (day to night, a new location) and `dissolve` for soft beats.
- Grade: `{"warmth":0.04,"vignette":0.28,"grain":0.018}`.

## Step 7: Render and check
1. `python tools/parallax_lyric.py project/scenes.json --preview` (half size, about 1 min). Pull one frame per scene into a contact sheet. Check text contrast, text over faces, smears at layer edges at the end of slides, and cuts against the vocals.
2. Full render: `python tools/parallax_lyric.py project/scenes.json` (about 5 min for 60 s).
3. Re-encode to a postable size (the grain makes CRF files huge): `ffmpeg -i final.mp4 -c:v libx264 -preset medium -b:v 9M -maxrate 12M -bufsize 18M -pix_fmt yuv420p -c:a copy -movflags +faststart <Song>_LyricParallax.mp4` (about 70 MB per minute).
4. Send the MP4 with a caption line (a comment-bait question) and 3-5 hashtags.

## Appendix A: tools/vocal_map.py
```python
import sys, subprocess, numpy as np
src, dur = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 60
raw = subprocess.run(["ffmpeg", "-v", "error", "-t", str(dur), "-i", src, "-af", "highpass=f=250,lowpass=f=3500",
                      "-ac", "2", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32).reshape(-1, 2); sr = 8000; hop = sr // 10
mid, side = (a[:, 0] + a[:, 1]) / 2, (a[:, 0] - a[:, 1]) / 2
rms = lambda x: np.sqrt((x[:len(x)//hop*hop].reshape(-1, hop) ** 2).mean(1))
m, s = rms(mid), rms(side)
ratio = 20 * np.log10((m + 1e-6) / (s + 1e-6)); lvl = 20 * np.log10(m + 1e-6)
for i in range(0, len(m), 5):
    r = ratio[i:i+5].mean()
    print(f"{i/10:5.1f}s lvl {lvl[i:i+5].mean():6.1f} mid/side {r:5.1f} " + "#" * int(max(0, r)))
```

## Appendix B: tools/cut.py (run inside the project folder)
```python
import sys, glob
from PIL import Image
from rembg import remove, new_session
s = new_session(sys.argv[1])          # isnet-anime, or isnet-general-use as fallback
files = sys.argv[2:] or sorted(glob.glob('src/*.png'))
for f in files:
    n = f.split('/')[-1]
    remove(Image.open(f), session=s, only_mask=True, post_process_mask=True).save(f'mattes/{n}')
    print(n, flush=True)
```

## Appendix C: tools/build_layers.py
```python
import sys, glob, numpy as np, cv2
from PIL import Image
P = sys.argv[1].rstrip('/') + '/'
for f in sorted(glob.glob(P + 'src/*.png')):
    n = f.split('/')[-1][:-4]
    img = np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    H, W = img.shape[:2]
    m = np.asarray(Image.open(P + f'mattes/{n}.png').convert('L').resize((W, H))).astype(np.float32) / 255
    m = cv2.GaussianBlur(m, (0, 0), 1.0)
    Image.fromarray(np.dstack([img, m * 255]).clip(0, 255).astype(np.uint8), 'RGBA').save(P + f'scenes/{n}_fg.png')
    hole = cv2.dilate((m > 0.25).astype(np.uint8), np.ones((31, 31), np.uint8))
    small = cv2.resize(img.astype(np.uint8), (W // 2, H // 2))
    hs = cv2.resize(hole, (W // 2, H // 2), interpolation=cv2.INTER_NEAREST)
    fill = cv2.resize(cv2.GaussianBlur(cv2.inpaint(small, hs, 9, cv2.INPAINT_TELEA), (0, 0), 6), (W, H)).astype(np.float32)
    hb = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 8)[..., None]
    Image.fromarray((img * (1 - hb) + fill * hb).clip(0, 255).astype(np.uint8)).save(P + f'scenes/{n}_bg.png')
    print(n, flush=True)
```

## Appendix D: tools/parallax_lyric.py
Write this verbatim if it's missing (Python 3, numpy, opencv-python, Pillow, ffmpeg on PATH).
```python
#!/usr/bin/env python3
"""Lyric Parallax renderer: 2.5D layered camera + handwritten lyrics, in code.

Usage:  python parallax_lyric.py project/scenes.json [--preview] [--only N]

scenes.json
{"size": [1080, 1920], "fps": 30, "font": "fonts/X.otf", "audio": "song.mp3", "audio_offset": 0.0,
 "out": "out/final.mp4", "grade": {"warmth": 0.04, "vignette": 0.28, "grain": 0.018},
 "scenes": [{"start": 0.0, "end": 3.2, "transition": "cut|whip|dissolve", "transition_len": 0.3,
   "camera": {"from": [x, y, dolly], "to": [x, y, dolly]}, "focus": 1.0, "aperture": 7, "text_glow": 6,
   "layers": [{"src": "scenes/01_bg.png", "depth": 2.4}, {"src": "scenes/01_fg.png", "depth": 1.0}],
   "lyrics": [{"text": "line one,\\nline two", "start": 0.1, "reveal": 1.5, "end": 3.0, "pos": [0.5, 0.16],
               "size": 130, "color": "#FFFFFF", "shadow": "#000000", "shadow_alpha": 0.55, "align": "center"}]}]}
Layer keys: src, depth (1 = subject plane; bigger = farther), scale, anchor [x,y], offset [x,y] px,
opacity, blur (extra px), sway [amp px, period s]. Lyric times are local to the scene.
"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageColor


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def load_rgba(path):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im).astype(np.float32) / 255.0
    a[..., :3] *= a[..., 3:4]
    return a


def cover_scale(h, w, H, W):
    return max(W / w, H / h)


class Layer:
    def __init__(self, cfg, proj, W, H, focus, aperture, oversize):
        self.cfg = cfg
        self.depth = float(cfg.get("depth", 1.0))
        img = load_rgba(proj / cfg["src"])
        h, w = img.shape[:2]
        s = cover_scale(h, w, H, W) * oversize * float(cfg.get("scale", 1.0))
        img = cv2.resize(img, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
        coc = aperture * abs(1.0 / self.depth - 1.0 / focus) * W / 1080 + float(cfg.get("blur", 0))
        if coc > 0.6:
            k = int(coc * 2) | 1
            img = cv2.GaussianBlur(img, (k, k), coc / 2)
        self.img = img
        self.opacity = float(cfg.get("opacity", 1.0))
        ax, ay = cfg.get("anchor", [0.5, 0.5])
        ox, oy = cfg.get("offset", [0, 0])
        ih, iw = img.shape[:2]
        self.x0 = ax * W - ax * iw + ox * W / 1080
        self.y0 = ay * H - ay * ih + oy * W / 1080
        self.sway = cfg.get("sway")


def composite(frame, layer, cam, t, W, H):
    cx, cy, dolly = cam
    d = layer.depth
    s = d / max(0.05, d - dolly)
    par = 1.0 / d
    tx, ty = -cx * par, -cy * par
    if layer.sway:
        amp, per = layer.sway
        tx += amp * math.sin(2 * math.pi * t / per)
    M = np.array([[s, 0, (layer.x0 - W / 2) * s + W / 2 + tx],
                  [0, s, (layer.y0 - H / 2) * s + H / 2 + ty]], np.float32)
    warped = cv2.warpAffine(layer.img, M, (W, H), flags=cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = warped[..., 3:4] * layer.opacity
    frame *= (1 - a)
    frame += warped[..., :3] * layer.opacity


class Lyric:
    def __init__(self, cfg, font_path, W, H):
        self.cfg = cfg
        self.text = cfg["text"]
        size = int(cfg.get("size", 110) * W / 1080)
        lines = self.text.split("\n")
        maxw = cfg.get("max_width", 0.88) * W
        while True:
            self.font = ImageFont.truetype(str(font_path), size)
            if max(self.font.getlength(l) for l in lines) <= maxw or size < 24: break
            size -= 2
        self.color = ImageColor.getrgb(cfg.get("color", "#FFFFFF"))
        sh = cfg.get("shadow", "#000000")
        self.shadow = ImageColor.getrgb(sh) if sh else None
        self.shadow_alpha = cfg.get("shadow_alpha", 0.45)
        lh = size * 1.05
        px, py = cfg.get("pos", [0.5, 0.2])
        align = cfg.get("align", "center")
        self.glyphs = []
        k = 0
        for li, line in enumerate(lines):
            lw = self.font.getlength(line)
            x0 = {"center": px * W - lw / 2, "left": px * W, "right": px * W - lw}[align]
            y = py * H + (li - (len(lines) - 1) / 2) * lh
            for ci, ch in enumerate(line):
                if ch != " ":
                    self.glyphs.append((ch, x0 + self.font.getlength(line[:ci]), y, k))
                k += 1
            k += 1
        self.n = max(1, k)
        self.start = cfg["start"]; self.reveal = cfg.get("reveal", 1.0); self.end = cfg.get("end", 1e9)

    def draw(self, layer_img, t):
        if t < self.start or t > self.end + 0.4:
            return
        out_a = 1.0 - ease((t - self.end) / 0.4) if t > self.end else 1.0
        d = ImageDraw.Draw(layer_img)
        per = self.reveal / self.n
        for ch, x, y, k in self.glyphs:
            p = ease((t - self.start - k * per) / 0.35)
            if p <= 0:
                continue
            a = int(255 * p * out_a)
            yy = y + (1 - p) * self.font.size * 0.25
            if self.shadow:
                o = max(1, self.font.size // 30)
                d.text((x + o, yy + o * 1.3), ch, font=self.font, fill=self.shadow + (int(a * self.shadow_alpha),), anchor="ls")
            d.text((x, yy), ch, font=self.font, fill=self.color + (a,), anchor="ls")


def lyric_overlay(lyrics, t, W, H, shadow_blur):
    if not any(l.start - 0.1 <= t <= l.end + 0.5 for l in lyrics):
        return None
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for l in lyrics:
        l.draw(im, t)
    if shadow_blur:
        glow = im.filter(ImageFilter.GaussianBlur(shadow_blur))
        glow.alpha_composite(im)
        im = glow
    a = np.asarray(im).astype(np.float32) / 255.0
    a[..., :3] *= a[..., 3:4]
    return a


def make_grade(W, H, g):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
    vig = 1 - g.get("vignette", 0.3) * np.clip(r, 0, 1) ** 2.2
    warm = g.get("warmth", 0.05)
    tint = np.array([1 + warm, 1 + warm * 0.3, 1 - warm], np.float32)
    return vig[..., None] * tint, g.get("grain", 0.02)


def apply_grade(fr, grade, rng):
    gm, grain = grade
    fr = fr * gm
    if grain:
        fr += rng.normal(0, grain, fr.shape[:2]).astype(np.float32)[..., None]
    return np.clip(fr, 0, 1)


def whip(fr, amount):
    k = int(amount) | 1
    if k < 3:
        return fr
    ker = np.zeros((1, k), np.float32); ker[0, :] = 1.0 / k
    return cv2.filter2D(fr, -1, ker)


def main():
    cfg_path = Path(sys.argv[1]).resolve()
    proj = cfg_path.parent
    preview = "--preview" in sys.argv
    only = int(sys.argv[sys.argv.index("--only") + 1]) if "--only" in sys.argv else None
    cfg = json.loads(cfg_path.read_text())
    W, H = cfg.get("size", [1080, 1920]); fps = cfg.get("fps", 30)
    if preview:
        W, H, fps = W // 2, H // 2, 15
    scenes = sorted(cfg["scenes"], key=lambda s: s["start"])
    if only is not None:
        scenes = [scenes[only]]
    t0 = scenes[0]["start"]; total = scenes[-1]["end"] - t0
    out = proj / cfg.get("out", "out/final.mp4")
    if preview: out = out.with_name(out.stem + "_preview.mp4")
    if only is not None: out = out.with_name(out.stem + f"_scene{only:02d}.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(fps), "-i", "-"]
    if cfg.get("audio"):
        cmd += ["-ss", str(cfg.get("audio_offset", 0) + t0), "-i", str(proj / cfg["audio"]),
                "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k",
                "-af", f"afade=in:d=0.3,afade=out:st={max(0, total - 1.0)}:d=1.0"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    grade = make_grade(W, H, cfg.get("grade", {}))
    rng = np.random.default_rng(7)
    font_default = proj / cfg.get("font", "fonts/BethlehemKudumbaUnit-Regular.otf")
    fidx = round(t0 * fps)
    prev_last = None
    for si, sc in enumerate(scenes):
        oversize = 1.0 + float(sc.get("oversize", 0.22))
        layers = [Layer(l, proj, W, H, sc.get("focus", 1.0), sc.get("aperture", 8), oversize)
                  for l in sorted(sc["layers"], key=lambda l: -l.get("depth", 1))]
        lyrics = [Lyric(l, proj / l.get("font", str(font_default.relative_to(proj))), W, H)
                  for l in sc.get("lyrics", [])]
        cam = sc.get("camera", {})
        c_from = np.array(cam.get("from", [0, 0, 0]), np.float32)
        c_to = np.array(cam.get("to", [0, 0, 0.12]), np.float32)
        c_from[:2] *= W / 1080; c_to[:2] *= W / 1080
        bg = np.array(ImageColor.getrgb(sc.get("bg", "#000000")), np.float32) / 255
        end_f = round(sc["end"] * fps)
        n = end_f - fidx
        dur = sc["end"] - sc["start"]
        trans = sc.get("transition", "cut"); tlen = int(sc.get("transition_len", 0.35) * fps)
        for i in range(n):
            t = i / fps
            p = ease(t / dur) if cam.get("ease", True) else t / dur
            camv = c_from + (c_to - c_from) * p
            fr = np.empty((H, W, 3), np.float32); fr[:] = bg
            for L in layers:
                composite(fr, L, camv, t, W, H)
            ov = lyric_overlay(lyrics, t, W, H, sc.get("text_glow", 6 * W / 1080))
            if ov is not None:
                fr = fr * (1 - ov[..., 3:4]) + ov[..., :3]
            if prev_last is not None and i < tlen and trans != "cut":
                q = i / max(1, tlen)
                if trans == "dissolve":
                    fr = prev_last * (1 - ease(q)) + fr * ease(q)
                elif trans == "whip":
                    fr = whip(np.roll(fr, int((1 - ease(q)) * W * 0.25), axis=1), (1 - q) * W * 0.18)
            if si + 1 < len(scenes) and scenes[si + 1].get("transition") == "whip" and i >= n - tlen:
                q = (i - (n - tlen)) / max(1, tlen)
                fr = whip(np.roll(fr, -int(ease(q) * W * 0.25), axis=1), q * W * 0.18)
            fr = apply_grade(fr, grade, rng)
            enc.stdin.write((fr * 255).astype(np.uint8).tobytes())
            if i == n - 1:
                prev_last = fr
        fidx = end_f
        print(f"scene {si + 1}/{len(scenes)} done", flush=True)
    enc.stdin.close(); enc.wait()
    print(f"wrote {out} ({total:.1f}s)")


if __name__ == "__main__":
    main()
```