"""Separate the vocals with Demucs and detect sung phrases.
usage: python tools/vocals.py projects/<name>     (needs song.* in the project; writes vocals.wav + phrases.json)
needs: pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu ; pip install demucs soundfile"""
import json, sys, pathlib, subprocess
import numpy as np

proj = pathlib.Path(sys.argv[1]).resolve()
song = next(p for p in proj.iterdir() if p.stem == "song")
mixwav = proj / "_mix.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(song), "-ac", "2", "-ar", "44100", str(mixwav)], check=True)
import torch, soundfile as sf
from demucs.pretrained import get_model
from demucs.apply import apply_model
mix, sr = sf.read(str(mixwav), dtype="float32")
model = get_model("htdemucs"); model.eval()
x = torch.tensor(mix.T)[None]; ref = x.mean(1).mean(); std = x.mean(1).std()
with torch.no_grad():
    out = apply_model(model, (x - ref) / std, split=True, overlap=0.25, progress=False)[0] * std + ref
voc = out[model.sources.index("vocals")].numpy().T
sf.write(str(proj / "vocals.wav"), voc, sr)
mixwav.unlink()

v = voc.mean(1); hop = 441
env = np.sqrt(np.convolve((v[: len(v) // hop * hop].reshape(-1, hop) ** 2).mean(1), np.ones(8) / 8, mode="same"))
t = np.arange(len(env)) * hop / sr
thr = max(env.max() * 0.08, np.percentile(env, 40))
on = env > thr
ph, i = [], 0
while i < len(on):
    if on[i]:
        j = i
        while j < len(on) and on[j]: j += 1
        ph.append([round(float(t[i]), 2), round(float(t[j - 1]), 2)]); i = j
    else: i += 1
mg = []
for p in ph:
    if mg and p[0] - mg[-1][1] < 0.45: mg[-1][1] = p[1]
    else: mg.append(p)
mg = [p for p in mg if p[1] - p[0] > 0.3]
json.dump({"duration": round(len(v) / sr, 2), "phrases": mg}, open(proj / "phrases.json", "w"), indent=1)
for k, p in enumerate(mg, 1): print(f"{k:2d}  {p[0]:6.2f} - {p[1]:6.2f}  ({p[1]-p[0]:.1f}s)")
