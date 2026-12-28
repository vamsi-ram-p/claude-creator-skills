#!/usr/bin/env python3
"""Joins the clips of a Living Ink plan to the song, and writes the lyrics on top.

python living_ink.py plan.json CLIPS_DIR PICTURES_DIR song.mp3 OUT_DIR [--lyrics lyrics.json] [--font Font.ttf]
clips:    live_07.mp4 (picture 07 moving in place) and change_07_08.mp4 (07 turning into 08); a missing clip is replaced by the still picture
pictures: p07.png
lyrics:   [{"start": 25.0, "end": 29.6, "text": "...", "accent": [1]}]   accent = numbers of the words in the accent colour, from 0
"""
import argparse, json, random, subprocess
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30

def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def frames(f):
    v = cv2.VideoCapture(str(f)); r = []
    while True:
        ok, x = v.read()
        if not ok: return r
        r.append(x)

def timeline(sec, pics, have=None):
    """(picture, start, change start, next picture or None, end) for every picture of a section; have = numbers that exist already"""
    A = [p for p in pics if sec["start"] - .01 <= p["at"] < sec["end"]]; P = [p for p in A if have is None or p["n"] in have]; o = []
    for i, p in enumerate(P):
        n = P[i + 1] if i + 1 < len(P) else None; later = [q["at"] for q in A if q["at"] > p["at"]]
        end = n["at"] if n else later[0] if later else sec["end"]; gap = end - p["at"]
        c = min(sec["change_seconds"], gap * (.62 if sec.get("live") else 1.0)) if n else 0
        o.append((p, p["at"], end - c, n, end))
    return o

class Letters:
    """Soft brush handwriting: the line is painted from left to right, rests, and fades."""
    def __init__(s, font, ink, accent): s.font, s.ink, s.accent, s.memo = font, ink, accent, {}; s.bold = 2 if "bad" in str(font).lower() else 0   # thin fonts get a little weight
    def picture(s, text, accent):
        k = (text, tuple(accent))
        if k in s.memo: return s.memo[k]
        words = text.split(); size = 168
        while size > 60:
            f = ImageFont.truetype(s.font, size); rows = [[]]
            for i, w in enumerate(words):
                if rows[-1] and f.getlength(" ".join(words[j] for j in rows[-1] + [i])) > 930: rows.append([])
                rows[-1].append(i)
            if len(rows) <= 2 and (len(rows) == 1 or size <= 138) and max(f.getlength(" ".join(words[j] for j in r)) for r in rows) <= 930: break
            size -= 6
        lh = int(size * 1.16); R = []; pad = int(size * .3)
        for r in rows:   # every row is its own layer, so long letters are never cut
            im = Image.new("RGBA", (W, int(size * 1.9) + pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x0 = x = (W - f.getlength(" ".join(words[j] for j in r))) / 2
            for j in r: c = (s.accent if j in accent else s.ink) + (255,); d.text((x, pad), words[j], font=f, fill=c, stroke_width=s.bold, stroke_fill=c); x += f.getlength(words[j] + " ")
            a = np.asarray(im).astype(np.float32); R.append((a[..., 2::-1], a[..., 3] / 255, x0, x))
        s.memo[k] = (R, lh, pad); return s.memo[k]
    def draw(s, fr, t, ln, y=95, paint=.85, fade=.4):
        if not ln["start"] - .1 <= t <= ln["end"] + fade: return fr
        R, lh, pad = s.picture(ln["text"], ln.get("accent", [])); tot = sum(b - a for _, _, a, b in R) + 160; go = (t - ln["start"] + .1) / paint * tot; xx = np.arange(W, dtype=np.float32)
        top = int(y - pad - 10 * ease((t - ln["start"]) / 2)); out = 1 - max(0, (t - ln["end"]) / fade)
        for q, (col, al, a, b) in enumerate(R):
            m = np.clip((a + go - xx) / 130, 0, 1)[None]; go -= b - a; Y = top + q * lh; k = (al * m * out)[..., None]; z = fr[Y:Y + al.shape[0]]
            fr[Y:Y + al.shape[0]] = (z * (1 - k) + col * k).astype(np.uint8)
        return fr

def build(plan, clips, pictures, song, out, lyrics=None, font=None, only=None):
    clips, pictures, out = Path(clips), Path(pictures), Path(out); out.mkdir(parents=True, exist_ok=True); made = []
    for k, sec in enumerate(plan["sections"], 1):
        if only and k != only: continue
        TL = timeline(sec, plan["pictures"], {p["n"] for p in plan["pictures"] if (pictures / f"p{p['n']:02d}.png").exists()})
        if not TL: continue
        paper = np.array(rgb(sec["paper_hex"])[::-1], np.float32); ft = font.get(sec.get("font")) or next(iter(font.values())) if isinstance(font, dict) else font
        LT = Letters(ft, (24, 18, 20), rgb(sec["accent_hex"])) if lyrics and ft else None
        def fit(x):   # same flat paper in every frame, then full size
            b = np.median(x[12:70, 30:-30].reshape(-1, 3), axis=0).astype(np.float32)
            if np.abs(b - paper).sum() < 90:
                g = np.exp(-((x.astype(np.float32) - b) ** 2).sum(2) / (2 * 30 ** 2))[..., None]; x = np.clip(x + (paper - b) * g, 0, 255).astype(np.uint8)
            return cv2.resize(x, (W, H), interpolation=cv2.INTER_CUBIC)
        end = TL[-1][4]; dst = out / f"{plan['slug']}_part{k}.mp4"
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
        if song: cmd += ["-ss", str(sec["start"]), "-t", f"{end - sec['start']:.3f}", "-i", str(song), "-af", f"afade=in:d=0.15,afade=out:st={end - sec['start'] - .8:.2f}:d=0.8", "-c:a", "aac", "-b:a", "192k"]
        enc = subprocess.Popen(cmd + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dst)], stdin=subprocess.PIPE); cur = None; j = 0
        for p, a, c, n, e in TL:
            still = cv2.imread(str(pictures / f"p{p['n']:02d}.png")); lf, cf = clips / f"live_{p['n']:02d}.mp4", clips / f"change_{p['n']:02d}_{n['n']:02d}.mp4" if n else None
            L = frames(lf) if lf.exists() else []; C = frames(cf) if cf and cf.exists() else []; last = (None, None)
            while sec["start"] + j / FPS < e - 1e-6:
                t = sec["start"] + j / FPS
                if t < c or not n:      # the picture lives
                    u = (t - a) / max(.1, c - a if n else e - a); q = ("L", int(round(u * (len(L) - 1)))) if L else ("C", int(u * min(6, len(C) - 1))) if C else ("S", 0)
                else:                    # it turns into the next one
                    u = (t - c) / (e - c); u = ease(u) if sec.get("live") else u; h = 0 if L or not C or c <= a + .01 else min(6, len(C) - 1); q = ("C", int(round(h + u * (len(C) - 1 - h)))) if C else ("S", 0)
                if q != last[0]: last = (q, fit({"L": L, "C": C, "S": [still]}[q[0]][max(0, q[1])]))
                fr = last[1].copy()
                if LT:
                    for ln in lyrics: fr = LT.draw(fr, t, ln)
                enc.stdin.write(fr.tobytes()); j += 1
        enc.stdin.close(); enc.wait(); made.append(dst); print("made", dst.name, f"{end - sec['start']:.1f} seconds")
    return made

if __name__ == "__main__":
    a = argparse.ArgumentParser(); [a.add_argument(x) for x in ("plan", "clips", "pictures", "song", "out")]; a.add_argument("--lyrics"); a.add_argument("--font"); a = a.parse_args()
    build(json.loads(Path(a.plan).read_text(encoding="utf-8")), a.clips, a.pictures, a.song, a.out, json.loads(Path(a.lyrics).read_text(encoding="utf-8")) if a.lyrics else None, json.loads(a.font) if a.font and a.font.startswith("{") else a.font)
