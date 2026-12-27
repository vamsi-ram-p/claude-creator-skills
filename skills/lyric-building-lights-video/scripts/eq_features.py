"""Equalizer features for the building-lights EQ mode.

Usage: python3 eq_features.py music.wav vocals.wav OFFSET DURATION out.json [fps]
  music.wav / vocals.wav: Demucs stems (no_vocals / vocals) of a segment; OFFSET is
  where the video part starts inside them (seconds).
Writes per video frame: 16 log-spaced band levels of the music (0-1, fast attack,
slow release like a real EQ), the vocal level, and kick-drum hits.
"""
import sys, json, numpy as np, librosa

mus, voc, off, dur, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
fps = float(sys.argv[6]) if len(sys.argv) > 6 else 30
sr = 22050; hop = int(sr / fps)
ym, _ = librosa.load(mus, sr=sr, offset=off, duration=dur)
yv, _ = librosa.load(voc, sr=sr, offset=off, duration=dur)
n = int(dur * fps)

S = np.abs(librosa.stft(ym, n_fft=2048, hop_length=hop)) ** 2
f = librosa.fft_frequencies(sr=sr, n_fft=2048)
edges = np.geomspace(40, 11000, 17)
bands = np.stack([S[(f >= edges[i]) & (f < edges[i + 1])].sum(0) for i in range(16)])
db = 10 * np.log10(bands + 1e-10)
lo = np.percentile(db, 15, axis=1, keepdims=True); hi = np.percentile(db, 99, axis=1, keepdims=True)
lv = np.clip((db - lo) / (hi - lo + 1e-6), 0, 1) ** 1.3

def ballistics(x, fall=0.82):
    y = np.zeros_like(x); cur = 0
    for i, v in enumerate(x):
        cur = v if v > cur else cur * fall + v * (1 - fall)
        y[i] = cur
    return y

lv = np.stack([ballistics(b) for b in lv])[:, :n]
rv = librosa.feature.rms(y=yv, frame_length=2048, hop_length=hop)[0]
rv = np.clip(rv / (np.percentile(rv, 97) + 1e-9), 0, 1)
rv = ballistics(np.clip((rv - 0.06) / 0.94, 0, 1) ** 0.8, 0.8)[:n]

# kicks: onsets in the low band
low = librosa.onset.onset_strength(y=ym, sr=sr, hop_length=hop, fmax=150, n_mels=32)
kk = librosa.onset.onset_detect(onset_envelope=low, sr=sr, hop_length=hop, units='frames', delta=0.3)
kick = np.zeros(n); kick[kk[kk < n]] = 1

pad = lambda a: np.pad(a, (0, max(0, n - len(a))))[:n]
json.dump({'fps': fps, 'bands': [[round(float(v), 3) for v in pad(b)] for b in lv],
           'vocal': [round(float(v), 3) for v in pad(rv)], 'kick': kick.astype(int).tolist()}, open(out, 'w'))
print('frames', n, 'kicks', int(kick.sum()))
