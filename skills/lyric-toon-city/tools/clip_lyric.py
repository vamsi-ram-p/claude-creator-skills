#!/usr/bin/env python3
"""Lyric Clips renderer: AI-animated clips per scene + handwritten lyrics, in code.

Usage: python clip_lyric.py project/scenes.json [--preview]
Uses scenes.json from parallax_lyric.py; each scene also takes
  "clip": "clips/S01.mp4", "clip_start": 0.0, "clip_speed": 1.0
The clip is time-stretched by clip_speed (1.3 = 30% faster), cropped to cover the frame,
upscaled, and lyrics are drawn over a soft top scrim so they read on any shot.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from parallax_lyric import Lyric, lyric_overlay, make_grade, apply_grade, whip, ease


def clip_frames(path, start, speed, dur, W, H, fps):
    vf = (f"setpts=(PTS-STARTPTS)/{speed},fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={W}:{H},unsharp=5:5:0.6")
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", str(path), "-vf", vf,
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n, last = round(dur * fps), None
    for _ in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3:
            last = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
        yield last  # holds the last frame if the clip runs short
    p.kill()


def main():
    cfg_path = Path(sys.argv[1]).resolve(); proj = cfg_path.parent
    preview = "--preview" in sys.argv
    cfg = json.loads(cfg_path.read_text())
    W, H = cfg.get("size", [1080, 1920]); fps = cfg.get("fps", 30)
    if preview: W, H, fps = W // 2, H // 2, 15
    scenes = sorted(cfg["scenes"], key=lambda s: s["start"])
    t0 = scenes[0]["start"]; total = scenes[-1]["end"] - t0
    out = proj / cfg.get("out", "out/clips.mp4")
    if preview: out = out.with_name(out.stem + "_preview.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
           "-ss", str(cfg.get("audio_offset", 0) + t0), "-i", str(proj / cfg["audio"]), "-map", "0:v", "-map", "1:a",
           "-c:a", "aac", "-b:a", "192k", "-af", f"afade=in:d=0.3,afade=out:st={max(0, total - 1.2)}:d=1.2",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
           "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    grade = make_grade(W, H, cfg.get("grade", {})); rng = np.random.default_rng(7)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    font = proj / cfg["font"]
    fidx = round(t0 * fps); prev_last = None
    for si, sc in enumerate(scenes):
        end_f = round(sc["end"] * fps); n = end_f - fidx; dur = n / fps
        lyrics = [Lyric(l, font, W, H) for l in sc.get("lyrics", [])]
        top = max([l["pos"][1] for l in sc.get("lyrics", [])] or [0.15])
        scrim = 1 - sc.get("scrim", 0.38) * np.clip(1 - yy / (top + 0.16), 0, 1) ** 1.6
        trans = sc.get("transition", "cut"); tlen = int(sc.get("transition_len", 0.3) * fps)
        frames = clip_frames(proj / sc["clip"], sc.get("clip_start", 0), sc.get("clip_speed", 1.0), dur, W, H, fps)
        for i, fr in enumerate(frames):
            t = i / fps
            fr = fr.copy()
            if lyrics:
                fr *= scrim
                ov = lyric_overlay(lyrics, t, W, H, sc.get("text_glow", 7) * W / 1080)
                if ov is not None: fr = fr * (1 - ov[..., 3:4]) + ov[..., :3]
            if prev_last is not None and i < tlen and trans != "cut":
                q = i / max(1, tlen)
                if trans == "dissolve": fr = prev_last * (1 - ease(q)) + fr * ease(q)
                elif trans == "whip": fr = whip(np.roll(fr, int((1 - ease(q)) * W * 0.25), axis=1), (1 - q) * W * 0.18)
            if si + 1 < len(scenes) and scenes[si + 1].get("transition") == "whip" and i >= n - tlen:
                q = (i - (n - tlen)) / max(1, tlen)
                fr = whip(np.roll(fr, -int(ease(q) * W * 0.25), axis=1), q * W * 0.18)
            if si == len(scenes) - 1 and t > dur - 1.2:
                fr = fr * (1 - ease((t - (dur - 1.2)) / 1.2))
            fr = apply_grade(fr, grade, rng)
            enc.stdin.write((fr * 255).astype(np.uint8).tobytes())
            prev_last = fr
        fidx = end_f
        print(f"scene {si + 1}/{len(scenes)}", flush=True)
    enc.stdin.close(); enc.wait(); print("wrote", out)


if __name__ == "__main__":
    main()
