#!/usr/bin/env python3
"""Find where sung lines start: isolates the centre (lead vocal) in the vocal band,
prints a 0.1 s energy bar chart and a list of breath gaps between phrases.

Usage: python vocal_gaps.py song.mp3 [seconds] [--chart]
Line starts sit just after a gap. In pop songs phrases fall on bars (about 2.5 s at 96 bpm),
so a lyric line is usually 1 or 2 phrases. Chorus words that hit hard ("One love") show as
single 0.1 s peaks right after the gap.
"""
import subprocess, sys, numpy as np
src = sys.argv[1]; dur = float(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2][0].isdigit() else 90
raw = subprocess.run(["ffmpeg", "-v", "error", "-t", str(dur), "-i", src, "-ac", "2", "-ar", "16000",
                      "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32).reshape(-1, 2); sr = 16000
M, S = (a[:, 0] + a[:, 1]) / 2, (a[:, 0] - a[:, 1]) / 2
n, hop = 1024, 160
def mag(x):
    fr = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    return np.abs(np.fft.rfft(fr, axis=1))
f = np.fft.rfftfreq(n, 1 / sr); band = (f > 250) & (f < 3500)
C = np.clip(mag(M)[:, band] - 1.5 * mag(S)[:, band], 0, None)
e = np.convolve(C.sum(1), np.ones(5) / 5, "same"); e = 20 * np.log10(e + 1e-6); e -= np.percentile(e, 95)
t = np.arange(len(e)) * hop / sr
if "--chart" in sys.argv:
    for i in range(0, len(e), 10):
        v = e[i:i + 10].mean(); print(f"{t[i]:5.1f} {v:6.1f} " + "#" * int(max(0, v + 30)))
gaps = []
for i in range(2, len(e) - 2, 5):
    if e[i - 2:i + 3].mean() < -24 and (not gaps or t[i] - gaps[-1] > 0.4):
        gaps.append(round(float(t[i]), 1))
print("breath gaps (s):", gaps)
