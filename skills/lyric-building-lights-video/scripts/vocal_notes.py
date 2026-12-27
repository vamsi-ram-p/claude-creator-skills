"""Find where each sung note / syllable starts in an isolated vocal (Demucs vocals.wav).

Usage: python3 vocal_notes.py vocals.wav OFFSET DURATION notes.json [vox_env.json]
  OFFSET: where the video part starts inside vocals.wav (seconds).
Writes notes.json (list of note-start times, relative to the part) and, if asked,
vox_env.json (vocal loudness at 100 Hz) for the 'vocal' light phase.
Use the note starts for hooks like "Dheema": the word goes on the first note,
one flash on 'Dhee' and one on 'Maa' (the next note start).
"""
import sys, json, numpy as np, librosa
from scipy.ndimage import median_filter

voc, off, dur, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
y, sr = librosa.load(voc, sr=22050, offset=off, duration=dur)
hop = 256
f0, _, _ = librosa.pyin(y, fmin=120, fmax=900, sr=sr, frame_length=2048, hop_length=hop)
t = librosa.times_like(f0, sr=sr, hop_length=hop)
m = librosa.hz_to_midi(f0)
rms = librosa.feature.rms(y=y, hop_length=hop)[0]; rms = rms / rms.max()
ms = np.where(np.isnan(m), np.nan, median_filter(np.nan_to_num(m), 5))
starts, cur = [], None
for i in range(len(t)):
    if np.isnan(ms[i]) or rms[i] <= 0.12:
        cur = None; continue
    if cur is None:
        starts.append(t[i]); cur = ms[i]; continue
    if abs(ms[i] - cur) > 0.8 and i + 3 < len(t) and np.all(np.abs(np.nan_to_num(ms[i:i + 3]) - ms[i]) < 0.6):
        if t[i] - starts[-1] >= 0.12: starts.append(t[i])
        cur = ms[i]
    else:
        cur = 0.9 * cur + 0.1 * ms[i]
env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
for o in librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units='time', delta=0.25):
    i = np.searchsorted(t, o)
    if i < len(t) and rms[min(i + 2, len(t) - 1)] > 0.2 and (not starts or np.min(np.abs(np.array(starts) - o)) >= 0.15):
        starts.append(o)
starts = sorted(round(float(s), 3) for s in starts)
json.dump(starts, open(out, 'w'))
print(len(starts), 'note starts:', starts)
if len(sys.argv) > 5:
    h2 = 220
    r = librosa.feature.rms(y=y, frame_length=1024, hop_length=h2)[0]
    r = np.convolve(r, np.ones(3) / 3, 'same'); v = np.clip(r / np.percentile(r, 95), 0, 1)
    v = np.clip((v - 0.08) / 0.8, 0, 1) ** 0.7
    json.dump({'t': (np.arange(len(v)) * h2 / 22050).round(3).tolist(), 'v': v.round(3).tolist()}, open(sys.argv[5], 'w'))
