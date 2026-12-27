#!/usr/bin/env python3
"""Lyric Parallax renderer: 2.5D layered camera + handwritten lyrics, in code.

Usage:  python parallax_lyric.py project/scenes.json [--preview] [--only N]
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
