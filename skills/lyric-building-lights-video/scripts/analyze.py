"""Cut the song, find the beats, and draw a vocal chart for timing the words.

Usage: python3 analyze.py song.mp3 START DURATION outdir
Writes outdir/clip.wav, outdir/beats.json, outdir/vocal_chart.png (pitch dots
and loudness of the separated voice, 0.1 s grid) and prints vocal onsets.
Read the chart: each held pitch run is a sung syllable; a repeated chorus shows
the same pitch shape again, which pins its words.
"""
import sys, json, subprocess, numpy as np, librosa, soundfile as sf
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

src, start, dur, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(dur), '-i', src, '-ar', '22050', '-ac', '1',
                f'{out}/clip.wav'], check=True)
y, sr = librosa.load(f'{out}/clip.wav', sr=22050)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units='time')
json.dump({'tempo': float(np.atleast_1d(tempo)[0]), 'beats': [float(b) for b in beats]}, open(f'{out}/beats.json', 'w'))
print('tempo', np.atleast_1d(tempo)[0], 'beats', len(beats))

# simple vocal separation (no model download needed)
S, ph = librosa.magphase(librosa.stft(y, n_fft=2048, hop_length=512))
F = np.minimum(S, librosa.decompose.nn_filter(S, aggregate=np.median, metric='cosine',
                                              width=int(librosa.time_to_frames(2, sr=sr))))
V = librosa.util.softmask(S - F, 10 * F, power=2) * S
yv = librosa.istft(V * ph, hop_length=512); sf.write(f'{out}/vocals.wav', yv, sr)

f0, _, _ = librosa.pyin(yv, fmin=150, fmax=900, sr=sr, frame_length=2048, hop_length=256)
t = librosa.times_like(f0, sr=sr, hop_length=256)
rms = librosa.feature.rms(y=yv, hop_length=256)[0]; rms /= rms.max()
on = librosa.onset.onset_detect(y=yv, sr=sr, hop_length=256, units='time', delta=0.08)
print('vocal onsets', [round(float(x), 2) for x in on])

rows = int(np.ceil(dur / 6))
fig, ax = plt.subplots(rows, 1, figsize=(24, 3.5 * rows))
ax = np.atleast_1d(ax)
for i in range(rows):
    a, b = i * 6, min((i + 1) * 6, dur); m = (t >= a) & (t < b)
    ax[i].plot(t[m], librosa.hz_to_midi(f0[m]), 'r.', ms=4)
    a2 = ax[i].twinx(); a2.plot(t[m], rms[m], 'b'); a2.set_ylim(0, 1)
    for o in on:
        if a <= o < b: ax[i].axvline(o, color='g', alpha=.5)
    for bt in beats:
        if a <= bt < b: ax[i].axvline(bt, color='k', alpha=.15, ls='--')
    ax[i].set_xticks(np.arange(a, b + .01, 0.1)); ax[i].tick_params(axis='x', labelsize=7, rotation=90)
    ax[i].set_ylim(48, 84); ax[i].grid(axis='x', alpha=.2)
plt.tight_layout(); plt.savefig(f'{out}/vocal_chart.png', dpi=55)
print('wrote', f'{out}/vocal_chart.png')

# rhythmic hits for stutter-house lights (percussive onsets + fast runs)
Hh, Pp = librosa.effects.hpss(y)
envp = librosa.onset.onset_strength(y=Pp, sr=sr, hop_length=256)
hits = librosa.onset.onset_detect(onset_envelope=envp, sr=sr, hop_length=256, units='time', delta=0.12)
hs = np.array([envp[librosa.time_to_frames(t, sr=sr, hop_length=256)] for t in hits]); hs = hs / hs.max()
gaps = np.diff(hits); runs = []; i = 0
while i < len(gaps):
    j = i
    while j < len(gaps) and gaps[j] < 0.2: j += 1
    if j - i >= 3: runs.append([float(hits[i]), float(hits[j]), int(j - i + 1)])
    i = max(j, i + 1)
json.dump({'hits': [[float(t), float(s)] for t, s in zip(hits, hs)], 'runs': runs}, open(f'{out}/hits.json', 'w'))
print('hits', len(hits), 'stutter runs', len(runs))
