#!/usr/bin/env python3
"""Measure a song section, so the picture count comes from the music and not from the genre.

python song_map.py song.mp3 START END [--language te] [--out map.json]
Needs librosa and ffmpeg. Uses demucs (clean vocals) and faster-whisper (word times) when they are installed.
Prints tempo, bar length, sung phrases, word times and a suggested number of pictures.
"""
import argparse, json, os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, librosa
from scipy.ndimage import uniform_filter1d

def main():
    a = argparse.ArgumentParser(); a.add_argument("song"); a.add_argument("start", type=float); a.add_argument("end", type=float)
    a.add_argument("--language"); a.add_argument("--model", default="large-v3"); a.add_argument("--out"); a.add_argument("--no-words", action="store_true", help="skip the speech model"); a = a.parse_args()
    t = Path(tempfile.mkdtemp()); off = max(0, a.start - 5); dur = a.end + 5 - off; w = t / "sec.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(off), "-t", str(dur), "-i", a.song, "-ar", "44100", str(w)], check=True)
    voc, mus = t / "htdemucs/sec/vocals.wav", t / "htdemucs/sec/no_vocals.wav"; cmd = [sys.executable, "-m", "demucs", "--two-stems", "vocals", "-n", "htdemucs", "-o", str(t), str(w)]
    for offline in ("1", "0"):      # local model files first; downloads only when they are missing
        try: subprocess.run(cmd, check=True, capture_output=True, timeout=900, env={**os.environ, "HF_HUB_OFFLINE": offline}); break
        except Exception: pass
    if not voc.exists(): voc = mus = w; print("demucs not available: phrase times will be rough")
    m, sr = librosa.load(mus, sr=22050); v, _ = librosa.load(voc, sr=22050)
    tempo, beats = librosa.beat.beat_track(y=m, sr=sr, units="time"); beat = float(np.median(np.diff(beats)))
    while beat < .45: beat *= 2          # trackers often lock on half beats
    while beat > .95: beat /= 2
    bar = beat * 4; r = uniform_filter1d(librosa.feature.rms(y=v, hop_length=441)[0], 7); on = r > .09 * np.percentile(r, 97)
    ph = []; s = None
    for i, q in enumerate(list(on) + [False]):
        if q and s is None: s = i
        if not q and s is not None:
            x, y = s * .02 + off, i * .02 + off; s = None
            if ph and x - ph[-1][1] < .28: ph[-1][1] = y
            elif y - x > .12: ph.append([x, y])
    ph = [[round(x, 2), round(y, 2)] for x, y in ph if y > a.start and x < a.end]; words = []
    try:
        if a.no_words: raise RuntimeError("skipped")
        from faster_whisper import WhisperModel
        sg = None
        for dev, ct, local in (("cuda", "int8_float16", True), ("cpu", "int8", True), ("cuda", "int8_float16", False), ("cpu", "int8", False)):
            try: sg = list(WhisperModel(a.model, device=dev, compute_type=ct, local_files_only=local).transcribe(str(voc), language=a.language, word_timestamps=True, condition_on_previous_text=False)[0]); break
            except Exception as e: err = e
        if sg is None: raise err
        words = [[round(x.start + off, 2), round(x.end + off, 2), x.word.strip()] for q in sg for x in q.words if x.start + off < a.end and x.end + off > a.start]
    except Exception as e: print("no word times:", str(e)[:120])
    L = a.end - a.start; o = dict(start=a.start, end=a.end, bpm=round(60 / beat, 1), beat=round(beat, 3), bar=round(bar, 2), phrases=ph, words=words,
        pictures=dict(rapid_two_beats=round(L / (beat * 1.5)), lively_half_bar=round(L / (bar / 2)), flowing_one_bar=round(L / bar), soothing_two_bars=round(L / (bar * 1.6))))
    print(json.dumps({k: v for k, v in o.items() if k != "words"}, indent=1)); print(f"{len(words)} words timed")
    if a.out: Path(a.out).write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
if __name__ == "__main__": main()
