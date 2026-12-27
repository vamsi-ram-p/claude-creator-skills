"""Automatic word timing: line up known lyrics against the sung vocals.

Usage: python3 align.py song.mp3 START DURATION lyrics.txt outdir
  lyrics.txt: the sung words in order, romanized (Latin letters), one line per lyric line.
Steps: cut START-1 .. START+DURATION+1 s, isolate vocals with Demucs, run Meta's MMS
forced aligner (torchaudio MMS_FA, works for 1100+ languages from romanized text),
then write outdir/words.json: [{"t": start, "end": end, "word": ..., "line": n, "score": 0-1}],
times relative to START.
Needs: pip install torch torchaudio demucs (CPU) and the hosts download.pytorch.org,
download-r2.pytorch.org and dl.fbaipublicfiles.com allowed.
"""
import sys, os, re, json, subprocess, unicodedata
import torch, torchaudio, soundfile as sf, numpy as np

src, start, dur, lyr, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]
os.makedirs(out, exist_ok=True)
PAD = min(1.0, start)
seg = os.path.join(out, 'seg.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start - PAD), '-t', str(dur + PAD + 1), '-i', src,
                '-ar', '44100', '-ac', '2', seg], check=True)
voc = os.path.join(out, 'sep', 'htdemucs', 'seg', 'vocals.wav')
if not os.path.exists(voc):
    subprocess.run([sys.executable, '-m', 'demucs', '--two-stems=vocals', '-n', 'htdemucs', '-o',
                    os.path.join(out, 'sep'), seg], check=True)

lines = [l.split() for l in open(lyr, encoding='utf-8').read().splitlines() if l.strip()]
words = [(w, li) for li, l in enumerate(lines) for w in l]
def norm(w):
    w = unicodedata.normalize('NFKD', w).encode('ascii', 'ignore').decode().lower()
    return re.sub(r"[^a-z']", '', w) or 'a'
toks_txt = [norm(w) for w, _ in words]

b = torchaudio.pipelines.MMS_FA
model = b.get_model(with_star=False).eval()
tok, aligner = b.get_tokenizer(), b.get_aligner()
y, sr = sf.read(voc, dtype='float32')
y = torch.from_numpy(y.T if y.ndim > 1 else y[None]).mean(0, keepdim=True)
y = torchaudio.functional.resample(y, sr, b.sample_rate)
with torch.inference_mode():
    em, _ = model(y)
    spans = aligner(em[0], tok(toks_txt))
ratio = y.shape[1] / em.shape[1] / b.sample_rate   # seconds per emission frame
res = []
for (w, li), sp in zip(words, spans):
    t0 = sp[0].start * ratio - PAD; t1 = sp[-1].end * ratio - PAD
    sc = float(np.mean([s.score for s in sp]))
    res.append({'t': round(t0, 3), 'end': round(t1, 3), 'word': w, 'line': li, 'score': round(sc, 3)})
json.dump(res, open(os.path.join(out, 'words.json'), 'w'), indent=0)
low = [r for r in res if r['score'] < 0.3]
print(f'aligned {len(res)} words; {len(low)} with low confidence')
for r in res: print(f"{r['t']:6.2f}-{r['end']:6.2f} {r['score']:.2f} {r['word']}")
