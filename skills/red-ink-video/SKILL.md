---
name: "red-ink-video"
description: "Make a Red Ink song video: red/black/off-white action-poster look, Muse-made clips cut to the song's beats with punches, ink flashes and grain, or one continuous dance over changing backgrounds. Use for /red-ink-video."
---

# Red Ink

A vertical (9:16) song video in the style of the animated parts of the user's reference (a Telugu rap lyric video): a vintage Japanese action poster brought to life. It uses only **blood red #B5121B, jet black #0B0B0D and off-white #EFE6D8**, halftone dots, ink lines and heavy film grain. Figures are black silhouettes with a thin off-white rim, and big symbols carry the story. First made for Shiva Tandava Stotram on your page.

Two kinds of video come out of it:
- **Shot cut**: 6 to 10 shots, each a moving background (P) plus a moving figure on green (C), cut on the song's beats. Built by Appendix A.
- **Continuous dance**: a run of dance clips (background painted in) trimmed so the dance never stops, then optionally cut out and laid over the P backgrounds. Built by Appendices B and C.

## What the user wants (learned)
- **Fresh Red Ink art only.** Don't convert old paper-cut or parallax images into this look; the user turned that down.
- **No lyrics by default.** The user said no lyrics for the Red Ink video. Only add them if asked, and then never guess timing (see "If lyrics are wanted").
- **Never guess lyric or line timing from the audio.** A structure-based guess failed badly on Pranamam ("not at all good"). Speech models can't be downloaded in this workspace.
- The user makes all pictures and clips in **Muse** (free) from copy-paste prompts, and sends zips back. Don't spend Higgsfield or Runway credits unless asked.
- When the user sends a replacement clip for a time range, apply it to the **whole shot** containing that range, so the old clip doesn't flash at either end. Keep everything else the same and render a new version (v2, v3 and so on).
- Each delivery is one video file plus 2 to 4 lines on what changed. Check frames with a contact sheet before sending, and be honest that you haven't heard it with sound.

## Step 1: Inputs (one AskUserQuestion popup)
1. **Song** (name), and whether the audio file is coming.
2. **Kind**: Shot cut (recommended for a first video) | Continuous dance | Both.
3. **Hero** to draw (e.g. Shiva, Hanuman, Durga, a warrior) and 6 to 10 symbols from the song's story.

## Step 2: Muse prompts page (artifact)
Publish one page titled "Red Ink · Muse prompts" with a **Copy all for Muse** button, plus a Copy button on every piece (the clipboard call inside a click handler, with "Copy failed" on refusal). Use a red poster header with a small SVG silhouette, a list of shots, and below it an **Animate in Muse** section with its own Copy all.

**Pictures**: two per shot, named `RI01-P`, `RI01-C`, and so on.
- STYLE block (word for word): "STYLE: Red Ink. Vintage Japanese action-poster and manga ink look, screen-printed. Strictly THREE colours only: deep blood red (#B5121B), jet black (#0B0B0D) and off-white (#EFE6D8). Flat hard-edged shapes, posterized, shading only with halftone dots, bold ink outlines, heavy film grain and rough screen-print texture, dramatic contrast. Figures are mostly solid black silhouettes with a thin off-white rim light. No other colours, no soft gradients, no realism. Vertical 9:16. No text, letters, numbers, logos or watermark anywhere."
- CAST block: describe the hero once, word for word in every prompt, with a recognisable outline (for Shiva: piled jata with crescent moon, cobra at the neck, tiger skin, trishul with damaru).
- P (plate): "Full-frame background. Leave a large empty area of flat colour for big lyrics. No <hero> in this image." Then the scene. Good plates: a huge moon or sun disc, shock-wave rings, a whirlpool, rows of repeated symbols (trishuls, torii-like gates), a fire ring, a city skyline under a red sun, lightning on red.
- C (cut-out): "Show ONLY <hero> (or the named element), alone, fully inside the frame with a wide margin on every side, nothing cut off, on a flat plain solid pure green background (#00FF00), with no floor, no sky, no scenery and no shadow on the background. Do not use green anywhere in the figure." Use **green, not magenta**: magenta is too close to the red.
- End of Copy all: show each image in the chat captioned with its ID, then zip as `<Song>_RedInk.zip` with files named `RI01-P.png`.

**Animate in Muse**: one 5-second clip per picture, zipped as `<Song>_RedInk_clips.zip` with files named `RI01-P.mp4`.
- MOTION block (word for word): "ANIMATION STYLE: Red Ink, like a hand-drawn anime action sequence in a vintage poster style. Keep the picture's exact look: only blood red, jet black and off-white, halftone dots, ink lines, film grain. Animate on twos (choppy, about 12 drawings per second) with snappy, punchy timing: quick anticipation, a hard hit, then a held pose. Use manga speed lines, ink smear frames and small halftone flickers on the big moves. Camera completely still and locked: no zoom, no pan, no camera shake. 5 seconds, vertical 9:16, keep the same framing as the picture. No new colours, no text."
- C clips also get: "Keep the flat pure green (#00FF00) background completely still and unchanged, with no shadows, particles or effects on it; only the figure moves."
- P clips loop a background motion (rings bursting, fire roaring, lightning cracking, sun pulsing). C clips do one action that lands on a hit and holds (spin, strike, drum three times, eye snaps open).
- The camera stays locked in the clips because all camera work is added in code.
- **For a continuous dance**: ask Muse for 8 dance clips (`TD01` to `TD08`), each starting and ending in the same home pose, all over the same plate. The scripts trim those holds away.

## Step 3: Check what came back
- Unzip into its own folder and use `ffprobe` for size, fps and duration (Muse gives about 704×1248, 24 fps, 5 s, with its own audio, which is ignored).
- Make a contact sheet per clip (`fps=1.5,scale=110:-1,tile=12x1`, all stacked) and read it. Look for:
  - a P clip whose first second is a different colour before the real look kicks in. Skip it with `poff` (e.g. `{5: 1.8}`).
  - a C clip whose green changes or which has camera drift. Ask for a regeneration of that one.
  - a picture that doesn't match its shot. Match clips by what they show, not by name.

## Step 4: Build
- Shot cut: Appendix A. The music decides the cuts: the planned shot lengths snap to the nearest detected beat, and the strongest hits get a camera punch, shake and white flash.
- Continuous dance: Appendix B (trim and stitch). If the user wants the shot backgrounds behind the dance, also run Appendix C (cut-out and composite).
- Render at 1080×1920, 24 fps, then re-encode with `-crf 26` (the grain makes files about 100 MB at crf 21, and about 70 MB at 26).
- Render in the foreground with `timeout` under 10 minutes. Background jobs get killed when a reply ends. Split long mask jobs across 2 to 3 processes, one clip set each, and check each output file exists.

## Step 5: Deliver and caption
Send the video with SendUserFile (`display: render`). Then offer an Instagram caption, and write it when asked:
- a hook question
- the story behind the song in 3 to 5 short lines, with emoji bullets
- a closing chant line
- about 12 hashtags, ending with #ExpressThroughSongs

For example, for Shiva Tandava: Ananda Tandava (cosmic joy), Rudra Tandava (grief for Sati), and Ravana singing the stotram under Kailash.

## If lyrics are wanted
- Ask for the lyric lines in the user's spelling. Don't reproduce lyrics of copyrighted songs yourself.
- Get timing from a **Tap the lyrics** artifact: a file input for the song (played locally from a blob URL), a big red tap pad naming the next line, Back 5 s, Undo, Start over, and Copy times. Wait for the pasted times.
- Lyric look: Permanent Marker (from github.com/google/fonts, apache/permanentmarker) with a dry-brush streak mask and a black outline.
  - Stack a small word over a big word, tilted about -4°.
  - The text slams in on the line, scaling from 1.7 to 1.0 in 0.18 s with a 14 px shake.
  - Place it between plate and figure, so the figure partly covers the words. Move the text block to the y position with the least overlap with the figure's union mask over the shot, and put it in front if the overlap is still over 38%.
  - An optional English meaning goes at the bottom centre in Kalam.

## Appendix A: `red_ink_cut.py` (shot cut)
```python
# usage: python red_ink_cut.py clips_dir song.mp3 out.mp4 "6.3,5,5,4,4.5,5,3.5,6.2" [poff json e.g. '{"5":1.8}']
import sys, json, numpy as np, cv2, subprocess, librosa
CL, SONG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
WANT = [float(x) for x in sys.argv[4].split(',')]; POFF = {int(k): v for k, v in json.loads(sys.argv[5] if len(sys.argv) > 5 else '{}').items()}
W, H, FPS = 1080, 1920, 24
RED = np.array([27, 18, 181], np.float32) / 255; WHT = np.array([216, 230, 239], np.float32) / 255
def green_key(fr):
    hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV).astype(np.float32); h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
    bg = np.clip(1 - (np.abs(h - 120) - 25) / 15, 0, 1) * np.clip((s - .30) / .2, 0, 1) * np.clip((v - .25) / .2, 0, 1)
    a = cv2.GaussianBlur(cv2.erode(1 - bg, np.ones((3, 3), np.uint8)), (0, 0), .8)
    f = fr.astype(np.float32) / 255; f[..., 1] = np.minimum(f[..., 1], np.maximum(f[..., 0], f[..., 2]))
    return np.dstack([f * a[..., None], a])
class Clip:
    def __init__(s, path, off, dur):
        cap = cv2.VideoCapture(path); s.fps = cap.get(cv2.CAP_PROP_FPS); s.fr = []; lim = int((off + dur) * s.fps) + 2
        while len(s.fr) < lim:
            ok, f = cap.read()
            if not ok: break
            s.fr.append(cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC))
        s.i0 = int(off * s.fps)
    def at(s, t): return s.fr[min(s.i0 + int(t * s.fps), len(s.fr) - 1)]
y, sr = librosa.load(SONG, sr=22050, duration=sum(WANT) + 5)
on = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256); _, b = librosa.beat.beat_track(onset_envelope=on, sr=sr, hop_length=256)
bt = librosa.frames_to_time(b, sr=sr, hop_length=256); ot = librosa.frames_to_time(np.arange(len(on)), sr=sr, hop_length=256); on /= on.max()
pk = librosa.util.peak_pick(on, pre_max=8, post_max=8, pre_avg=20, post_avg=20, delta=.25, wait=50); hits = [ot[i] for i in pk if on[i] > .45]
cuts = [0.0]; c = 0
for d in WANT[:-1]: c += d; cuts.append(float(bt[np.argmin(np.abs(bt - c))]))
TOTAL = cuts[-1] + WANT[-1]; cuts.append(TOTAL)
rng = np.random.default_rng(5); grain = [cv2.resize(rng.standard_normal((H // 2, W // 2)).astype(np.float32), (W, H)) * .035 for _ in range(6)]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-t', f'{TOTAL:.3f}', '-i', SONG,
    '-af', f'afade=t=out:st={TOTAL - 1.8:.2f}:d=1.8', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for si in range(len(WANT)):
    n = si + 1; d = cuts[si + 1] - cuts[si]
    P = Clip(f'{CL}/RI{n:02d}-P.mp4', POFF.get(n, 0), d); C = Clip(f'{CL}/RI{n:02d}-C.mp4', 0, d)
    for f in range(int(round(d * FPS))):
        t = f / FPS; T = cuts[si] + t; k = t / d; hp = [T - h for h in hits if 0 <= T - h < .3]
        punch = .05 * (1 - hp[0] / .3) ** 2 if hp else 0; sh = 12 * (1 - hp[0] / .3) if hp else 0
        dx, dy = rng.uniform(-1, 1) * sh, rng.uniform(-1, 1) * sh
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1.03 + .05 * k + punch); M[0, 2] += dx * .6; M[1, 2] += dy * .6
        img = cv2.warpAffine(P.at(t), M, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1.0 + .05 * k + punch * 1.4); M[0, 2] += dx; M[1, 2] += dy
        cw = cv2.warpAffine(green_key(C.at(t)), M, (W, H)); img = img * (1 - cw[..., 3:4]) + cw[..., :3]
        if si > 0 and f < 2: img = img * .25 + (WHT if f == 0 else RED) * .75          # ink flash on each cut
        elif hp and hp[0] < 1 / FPS: img = img * .6 + WHT * .4                           # white flash on a hit
        if si == len(WANT) - 1 and t > d - 1.2: img *= (d - t) / 1.2
        img += grain[f % 6][..., None]
        p.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
```
To replace one shot's figure with a new green clip, load it as `NEW = Clip(path, 0, 6)`. For frames where `cuts[i] <= T < cuts[i+1]`, use `NEW.at(T - cuts[i])` in place of `C.at(t)`.

## Appendix B: `dance_stitch.py` (trim the pose holds, one straight dance)
```python
# usage: python dance_stitch.py song.mp3 out.mp4 TD01.mp4 TD02.mp4 ...   (writes motion.json for Appendix C)
import sys, json, numpy as np, cv2, subprocess, librosa
SONG, OUT, CLIPS = sys.argv[1], sys.argv[2], sys.argv[3:]
W, H, FPS, XF, TH = 1080, 1920, 24, 4, 0.02
def read(p):
    cap = cv2.VideoCapture(p); fr = []
    while True:
        ok, x = cap.read()
        if not ok: break
        fr.append(x)
    return fr
out, motion = [], {}
for ci, pth in enumerate(CLIPS):
    fr = read(pth); m = []
    for a, b in zip(fr, fr[1:]):
        g = [cv2.GaussianBlur(cv2.cvtColor(cv2.resize(z, (176, 312)), cv2.COLOR_BGR2GRAY).astype(np.float32), (5, 5), 0) for z in (a, b)]
        m.append(float(np.mean(np.abs(g[1] - g[0]) > 18)))
    s = np.convolve(m, np.ones(3) / 3, 'same'); idx = np.where(s >= TH)[0]          # first and last frame with movement
    a, b = max(0, idx[0] - 1), min(len(s), idx[-1] + 2); motion[ci + 1] = [int(a), int(b)]
    seg = fr[a:b + 1]; print(f'{pth}: keep {a / FPS:.2f}-{b / FPS:.2f}s of {len(fr) / FPS:.1f}s')
    if out:
        for j in range(XF): w = (j + 1) / (XF + 1); out[-XF + j] = cv2.addWeighted(out[-XF + j], 1 - w, seg[j], w, 0)
        seg = seg[XF:]
    out += seg
json.dump(motion, open('motion.json', 'w'))
T = len(out) / FPS
y, sr = librosa.load(SONG, sr=22050, duration=T + 1)
on = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256); ot = librosa.frames_to_time(np.arange(len(on)), sr=sr, hop_length=256); on /= on.max()
pk = librosa.util.peak_pick(on, pre_max=8, post_max=8, pre_avg=20, post_avg=20, delta=.25, wait=50); hits = [ot[i] for i in pk if on[i] > .45]
rng = np.random.default_rng(5); grain = [cv2.resize(rng.standard_normal((H // 2, W // 2)).astype(np.float32), (W, H)) * 9 for _ in range(6)]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-t', f'{T:.3f}', '-i', SONG,
    '-af', f'afade=t=out:st={T - 1.5:.2f}:d=1.5', '-c:v', 'libx264', '-preset', 'medium', '-crf', '26', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for f, x in enumerate(out):
    t = f / FPS; hp = [t - h for h in hits if 0 <= t - h < .3]
    punch = .05 * (1 - hp[0] / .3) ** 2 if hp else 0; sh = 12 * (1 - hp[0] / .3) if hp else 0
    img = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1.03 + .05 * t / T + punch); M[0, 2] += rng.uniform(-1, 1) * sh; M[1, 2] += rng.uniform(-1, 1) * sh
    img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    if hp and hp[0] < 1 / FPS: img = img * .6 + np.array([216, 230, 239], np.float32) * .4
    if t > T - 1.2: img *= (T - t) / 1.2
    p.stdin.write(np.clip(img + grain[f % 6][..., None], 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
```

## Appendix C: dance over the shot backgrounds
The dance clips have their plate painted in, so cut the dancer out of every frame:
1. `pip install --break-system-packages "rembg[cpu]" librosa`. rembg's models download from GitHub, which this workspace can reach.
2. **Mask** each kept frame with both `u2net` and `isnet-general-use` (`remove(img, session=..., only_mask=True)`). Combine them as `clip((max(m1, m2) - .25) / .4, 0, 1)`. Each model alone loses parts: legs in a leap, the dhoti, Ganga water.
3. **Remove a painted moon or sun disc** if the plate has one:
   - Take the clip's median frame as a plate. Find the largest off-white region (HSV S < 80 and V > 150), and from it the circle with `minEnclosingCircle`.
   - Inside the circle, zero mask pixels that are off-white (S < 90 and V > 140).
   - Ring outline: zero the mask in the annulus r-14 to r+26, except where `close(big parts, 51 px ellipse) | dilate(big parts, 7)` covers it. "Big parts" are components over 600 px in the mask with the annulus removed. This keeps the body where it crosses the ring.
4. Drop specks under 120 px. Save one `mask_<n>.npy` (uint8 stack) per clip, one process per 2 to 3 clips.
5. **Composite** at 1080×1920:
   - Pick a background clip per dance clip, by meaning: damaru with shock rings, trishul with trishul rows, Ganga with the whirlpool, stomp with the fire ring, finale with the city under the red sun. Ping-pong background clips that are shorter than their section.
   - Background push: 1.03 + 0.04·k. The dancer pushes 1.0 + 0.06·k, plus punches.
   - Add a 3 to 4 px off-white rim around the dancer (dilated alpha minus alpha, at 0.9), so he reads on dark backgrounds.
   - Crossfade the dancer over 4 frames at joins, while the background hard-cuts with a 2-frame white-then-red ink flash.
   - Add hit flashes, grain and a fade-out as in Appendix B.
6. Check sample frames on green before compositing. Mention any spots that are still rough (water, leftover ring traces, busy backgrounds hiding the figure).