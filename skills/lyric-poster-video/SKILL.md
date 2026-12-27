---
name: "lyric-poster-video"
description: "Make a lyric-poster music short like the yellow ink-comic reel: one illustrated scene per lyric line, solid poster background, big brush lyrics flying in, face close-up and creator card. Use for /lyric-poster-video."
---

# Lyric Poster Video

Recreates the reel format the user studied: a 9:16 short where every sung line gets its own illustrated poster. Each poster has a solid background colour, pen-and-ink art, one accent colour, and the line's words stamped huge at the top in brush lettering. It ends on an extreme close-up of the character (eyes slowly close), then a "CREATOR / <name>" card.

## Reference breakdown (what makes the format work)
- **Length and pacing:** 15-25 s, one hard cut per sung line, roughly every 0.8-1.5 s. No transitions; the cut itself is the beat.
- **Palette:** a flat, saturated background (the reference uses signal yellow #F5C400), black ink, white, and one accent used only on the character's outfit and one hero prop (red jacket, red boot).
- **Art:** detailed pen-and-ink crosshatching, comic/editorial-illustration look, grotesque or surreal visual metaphors.
- **Composition:** the top ~30% is empty background reserved for the lyrics. The character sits in the lower two-thirds, often small against something huge (a wave of faces, a giant hand, a gravestone, a giant mouth).
- **Literal metaphor per line:** the key verb or noun of each line is shown literally ("kick me" → a giant boot; "break me" → standing on a heap of bodies; "throw me" → a giant hand tossing him).
- **Lettering:** black grunge brush font, all caps, 1-3 lines, as wide as the frame. Letters scatter in and land with a slight hand-made wobble.
- **Motion:** every shot moves: an image-to-video animation (wave crashes, character falls) or at least a slow push-in or shake.
- **Climax:** 2-3 s extreme close-up portrait filling the frame, eyes slowly closing.
- **Outro:** a bust of the character over a crowd sketched in background-tinted ink, "CREATOR" kicker and the creator's name in the same font.
- **Hook:** the caption asks a question that brings comments ("Which <artist> song should I turn into art next?").

## Step 0: Load
1. Read `song-video-kit` (avatar card, avatar reference element/media_ids, Higgsfield folder_id) if it exists. Without it, the avatar option is unavailable; offer /song-style-setup.
2. Renderer: if `tools/poster_video.py` isn't in the lyric-paint package (PC: `tools/lyric-paint` (in this repo)) or the working folder, write it from the appendix at the end of this skill.
3. Fonts: put the chosen font in `projects/<slug>/fonts/`. Download from `https://raw.githubusercontent.com/google/fonts/main/<path>`:
   - Rubik Dirt (grunge brush, closest to the reference): `ofl/rubikdirt/RubikDirt-Regular.ttf`
   - Permanent Marker: `apache/permanentmarker/PermanentMarker-Regular.ttf`
   - Bangers (comic): `ofl/bangers/Bangers-Regular.ttf`
   - Rubik Wet Paint (drippy): `ofl/rubikwetpaint/RubikWetPaint-Regular.ttf`

## Step 1: Options (two AskUserQuestion popups, before any work)
Popup 1:
1. **Background colour:** Signal yellow #F5C400 (Recommended) | Blood red #C8102E | Bone white #F2EDE4 | Electric cyan #00C2D1. "Other" accepts any colour or hex.
2. **Character:** My avatar from the kit | An original character I describe | Random original character | Faceless figure (silhouette or back view only)
3. **Art style:** Pen-and-ink crosshatch comic (Recommended) | Manga screentone | Woodcut / linocut | Risograph two-tone
4. **Motion:** Mix: animate 4-5 hero shots, camera moves on the rest (Recommended) | Animate every shot (most credits) | Stills with camera moves only (cheapest)

Popup 2:
5. **Accent colour:** Red #D7261E | Cobalt blue #1F4FD8 | None (pure black ink) | Pick a complement to the background
6. **Lyric font:** Rubik Dirt | Permanent Marker | Bangers | Rubik Wet Paint
7. **Text animation:** Scatter (letters fly in, like the reference) | Slam (words punch in) | Type (letter by letter) | Fade
8. **Ending:** Eye close-up + creator card (Recommended) | Creator card only | No ending, loop back to the first shot

Then ask in text for whatever is still missing: the audio clip (15-30 s section), the lyric lines for that section **pasted by the user**, and the creator name for the card. Never write or look up song lyrics yourself.

## Step 2: Timing
- With the lyric-paint package (PC): write `lyrics.json` from the pasted lines, then run `python tools/vocals.py projects/<slug>` and `python tools/timing.py projects/<slug>` exactly as in song-video-me. Each line's start becomes its shot start; cut about 0.1 s before the vocal so the letters land on the word.
- Without it: ask the user for rough timestamps, or spread the lines evenly across the clip and say the sync is approximate.
- Lines longer than ~5 words: split into two shots. Very short lines (1-2 words) are the strongest posters; keep them as single shots.
- Reserve the last 2.5-3 s for the close-up, and 2.5-3 s for the creator card.

## Step 3: Shot list
Write a table and show it to the user before generating:
| # | Start-End | Lyric words on screen | Visual metaphor | Character scale/pose | Accent prop | Motion |

Rules:
- One literal visual metaphor per line, from its strongest verb or noun. Lean surreal and oversized: giant hands, crowds of faces, oversized objects, cracked ground.
- Vary scale shot to shot: tiny in a huge scene → medium full body → small again. Mix front, back and profile views; back and profile views keep a likeness consistent.
- The accent colour appears only on the character's outfit and at most one hero prop.
- Keep the top 30% of every frame empty, so the lyrics never cover the character.
- Last two shots: an extreme close-up portrait (face fills the frame, slightly off-centre, bleeding off the edge), then the outro bust over a crowd.

## Step 4: Prompts
Write a **style block** once and reuse it in every prompt:
"Vertical 9:16 poster illustration. Flat solid {bg name} ({hex}) background. {art style}: highly detailed black ink linework with dense crosshatching, editorial comic-art look. Strictly limited palette: black, white, {bg name} and {accent} only on {accent item}. Top third of the frame is clean empty {bg name} background. No text, no letters, no logos, no watermark."

**Character block:**
- Avatar: the kit's avatar card text, plus the avatar reference element/media_ids as the character reference.
- Described or random: write one fixed description (hair, build, outfit with the accent item) and reuse it word for word in every shot.
- Faceless: "seen from behind / in silhouette, face not visible".

Shot prompt = scene + character block + pose + style block. For the close-up: "extreme close-up portrait, face fills the frame, fine stipple and hatch shading, mostly white and black with the {bg} background visible at one edge." For the outro: "chest-up portrait at the bottom of the frame, a dense crowd of people sketched in {bg}-tinted ink behind, top 40% empty background."

## Step 5: Generate (Higgsfield)
1. Generate shot 1 alone first (`generate_image`, 9:16) and show it. Fix the style or character before batching.
2. Quote the cost of the remaining stills plus the animations (`estimate_image_cost` / `estimate_video_cost`) and wait for the user's yes.
3. `generate_image_batch` for the rest of the stills, then `jobs_wait`, then show them all with `show_generation_by_ids`. Regenerate any shot with stray text, a busy top third, or the wrong colours.
4. Animate per the Motion option with `generate_video_batch` (image-to-video, 9:16, 3-5 s). Motion prompts should describe one strong physical action plus a slow camera move ("the wave of faces crashes over him, slow push-in"). For the close-up: "eyes slowly close, very subtle head tilt, static camera".
5. Download every result into `projects/<slug>/shots/NN.png|mp4`.

## Step 6: Assemble
Write `projects/<slug>/poster.json` and render. Run `--preview` first (half size, fast) and check the stills; then do the full render.
```json
{"size":[1080,1920],"fps":30,"bg":"#F5C400","ink":"#111111",
 "font":"fonts/RubikDirt-Regular.ttf","text_anim":"scatter","text_pos":"top",
 "audio":"song.mp3","audio_offset":0.0,"out":"out/final.mp4",
 "shots":[
  {"media":"shots/01.mp4","start":0.0,"end":1.1,"text":"<words from line 1>"},
  {"media":"shots/02.png","start":1.1,"end":2.3,"text":"<line 2>","move":"push"},
  {"media":"shots/12.mp4","start":13.0,"end":15.5,"text":""},
  {"media":"shots/13.png","start":15.5,"end":18.5,"kicker":"CREATOR","text":"<creator name>","move":"pull"}]}
```
- `move` (used for stills): push, pull, pan_left, pan_right, rise, shake, none. Use shake on violent lines and pull on the outro.
- The close-up shot has no text.
- On a dark background (black or blood red), set `"ink": "#F2EDE4"` so the lyrics stay readable.
- Telugu or Hindi lyrics: leave `text` empty and overlay the PNGs from lyric-paint's `render_lyrics.py` instead (as song-video-me does), because PIL breaks those scripts.
- Check the result: pull 4 frames per second into a contact sheet and look for text covering faces, cuts that land off the vocal, and colour drift between shots.

## Output
The final MP4. Also write a caption with a comment-bait question in the reference's style ("Which <artist> song should I turn into art next?"), 3-5 hashtags, and a title.

## Rules
- Lyrics come only from the user's paste. Never write, complete or fetch song lyrics.
- Never draw a real person's likeness (singers included). Use the user's own avatar, an original character, or a faceless figure. If the user asks for the singer, explain this in one line and offer a faceless figure in the singer's signature outfit colours instead.
- Song audio must be the user's own or licensed; give one reminder about copyright claims if the post is monetised.
- Never generate before the cost is approved.

## Appendix: tools/poster_video.py
Write this file verbatim if it's missing. It needs Python 3 with Pillow, plus ffmpeg on PATH.
```python
#!/usr/bin/env python3
"""Lyric-poster video renderer.

One illustrated shot per lyric line, solid poster background colour, big brush
lettering that flies in letter by letter, a slow camera move on every shot, and
an optional "CREATOR <name>" end card.

Usage:  python poster_video.py <project_dir>        (reads <project_dir>/poster.json)
        python poster_video.py <project_dir> --preview   (half size, 15 fps, fast)

Media can be a still (png/jpg/webp) or a clip (mp4/mov/webm). Paths are relative
to the project dir. Any key at the top level can be overridden per shot.
"""
import json, math, random, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageColor

VIDEO_EXT = {".mp4", ".mov", ".webm", ".mkv"}


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    img = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    l, t = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((l, t, l + w, t + h))


def camera(img, move, p, W, H, seed):
    """Crop a moving window out of a 1.18x cover image. p = 0..1 through the shot."""
    z0, z1, dx, dy = 1.0, 1.0, 0.0, 0.0
    if move == "push": z0, z1 = 1.0, 1.12
    elif move == "pull": z0, z1 = 1.12, 1.0
    elif move == "pan_left": z0 = z1 = 1.1; dx = 1
    elif move == "pan_right": z0 = z1 = 1.1; dx = -1
    elif move == "rise": z0 = z1 = 1.1; dy = 1
    elif move == "shake": z0 = z1 = 1.06
    e = ease_out(p) if move in ("push", "pull") else p
    z = z0 + (z1 - z0) * e
    cw, ch = W / z, H / z
    cx = img.width / 2 + dx * (img.width - cw) / 2 * (e * 2 - 1)
    cy = img.height / 2 + dy * (img.height - ch) / 2 * (1 - e * 2)
    if move == "shake":
        r = random.Random(seed + int(p * 60))
        cx += r.uniform(-1, 1) * W * 0.006; cy += r.uniform(-1, 1) * H * 0.004
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return img.resize((W, H), Image.BILINEAR, box=box)


def clip_frames(path, W, H, fps, n):
    vf = f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-vf", vf, "-frames:v", str(n),
                             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        buf = proc.stdout.read(W * H * 3)
        if len(buf) == W * H * 3:
            last = Image.frombytes("RGB", (W, H), buf)
        yield last if last else Image.new("RGB", (W, H))
    proc.stdout.close(); proc.wait()


def wrap(words, font, maxw):
    lines, cur = [], []
    for w in words:
        t = " ".join(cur + [w])
        if cur and font.getlength(t) > maxw:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    if cur: lines.append(cur)
    return lines


def layout(text, font_path, W, H, pos, max_lines=3):
    """Pick the biggest size where the line fits in <= max_lines, return glyph placements."""
    words = text.split()
    maxw = W * 0.86
    for size in range(int(W * 0.30), 20, -4):
        font = ImageFont.truetype(font_path, size)
        lines = wrap(words, font, maxw)
        if len(lines) <= max_lines and all(font.getlength(" ".join(l)) <= maxw for l in lines):
            break
    lh = size * 1.02
    block_h = lh * len(lines)
    y0 = {"top": H * 0.07, "middle": (H - block_h) / 2, "bottom": H * 0.93 - block_h}[pos]
    glyphs, k, wi = [], 0, 0
    for li, line in enumerate(lines):
        s = " ".join(line)
        x0 = (W - font.getlength(s)) / 2
        for ci, ch in enumerate(s):
            if ch == " ":
                wi += 1
                continue
            glyphs.append((ch, x0 + font.getlength(s[:ci]), y0 + li * lh, k, wi))
            k += 1
        wi += 1
    return font, glyphs, size


def glyph_img(ch, font, ink, cache):
    key = (ch, font.size)
    if key not in cache:
        l, t, r, b = font.getbbox(ch)
        im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4 - l, 4 - t), ch, font=font, fill=ink)
        cache[key] = (im, l - 4, t - 4)
    return cache[key]


def draw_text(frame, font, glyphs, t, anim, ink, seed, cache):
    n = max(1, len(glyphs))
    stagger = min(0.045, 0.55 / n)
    for ch, x, y, k, wi in glyphs:
        r = random.Random(seed * 1000 + k)
        im, ox, oy = glyph_img(ch, font, ink, cache)
        jx, jy = r.uniform(-2, 2), r.uniform(-2, 2)      # hand-lettered wobble
        rot = r.uniform(-4, 4)
        if anim == "scatter":
            p = ease_out((t - k * stagger) / 0.28)
            if p <= 0: continue
            jx += (1 - p) * r.uniform(-1, 1) * font.size * 2.2
            jy += (1 - p) * r.uniform(-1, 1) * font.size * 1.6
            rot += (1 - p) * r.uniform(-90, 90)
            alpha = p
        elif anim == "type":
            if t < k * stagger: continue
            alpha = 1
        elif anim == "slam":
            p = ease_out((t - wi * 0.16) / 0.18)
            if p <= 0: continue
            sc = 1 + (1 - p) * 0.9
            if sc != 1:
                im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
                jx -= (im.width - im.width / sc) / 2; jy -= (im.height - im.height / sc) / 2
            alpha = p
        else:  # fade
            alpha = ease_out(t / 0.3)
        g = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        if alpha < 1:
            a = g.getchannel("A").point(lambda v: int(v * alpha)); g.putalpha(a)
        frame.paste(g, (int(x + ox + jx - (g.width - im.width) / 2), int(y + oy + jy - (g.height - im.height) / 2)), g)


def main():
    proj = Path(sys.argv[1]).resolve()
    preview = "--preview" in sys.argv
    cfg = json.loads((proj / "poster.json").read_text())
    W, H = cfg.get("size", [1080, 1920]); fps = cfg.get("fps", 30)
    if preview:
        W, H, fps = W // 2, H // 2, 15
    out = proj / cfg.get("out", "out/final.mp4")
    if preview: out = out.with_name(out.stem + "_preview.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)

    shots = sorted(cfg["shots"], key=lambda s: s["start"])
    total = shots[-1]["end"]
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(fps), "-i", "-"]
    audio = cfg.get("audio")
    if audio:
        cmd += ["-ss", str(cfg.get("audio_offset", 0)), "-i", str(proj / audio), "-map", "0:v", "-map", "1:a",
                "-c:a", "aac", "-b:a", "192k", "-af", f"afade=out:st={max(0, total - 1.2)}:d=1.2"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    cache, fidx = {}, 0
    for si, shot in enumerate(shots):
        s = {**cfg, **shot}
        bg = ImageColor.getrgb(s.get("bg", "#F5C400")); ink = ImageColor.getrgb(s.get("ink", "#111111"))
        nxt = shots[si + 1]["start"] if si + 1 < len(shots) else total
        n = round(nxt * fps) - fidx
        if n <= 0: continue
        media = proj / s["media"] if s.get("media") else None
        text = s.get("text", "")
        if s.get("text_case", "upper") == "upper": text = text.upper()
        font_path = str(proj / s.get("font", "fonts/RubikDirt-Regular.ttf"))
        font, glyphs, size = layout(text, font_path, W, H, s.get("text_pos", "top")) if text else (None, [], 0)
        kfont, kglyphs = None, []
        if s.get("kicker"):
            kfont = ImageFont.truetype(font_path, max(20, size // 3))
            kw = kfont.getlength(s["kicker"].upper())
            ky = H * 0.07 - kfont.size * 1.1 if s.get("text_pos", "top") == "top" else H * 0.05
            kglyphs = [(c, (W - kw) / 2 + kfont.getlength(s["kicker"].upper()[:i]), ky, i, 0)
                       for i, c in enumerate(s["kicker"].upper()) if c != " "]
        is_clip = media and media.suffix.lower() in VIDEO_EXT
        frames = clip_frames(media, W, H, fps, n) if is_clip else None
        base = None
        if media and not is_clip:
            src = Image.open(media).convert("RGB")
            base = cover(src, int(W * 1.18), int(H * 1.18))
        move = s.get("move", "push")
        for i in range(n):
            t = i / fps
            if is_clip:
                fr = next(frames).copy()
            elif base is not None:
                fr = camera(base, move, i / max(1, n - 1), W, H, si)
            else:
                fr = Image.new("RGB", (W, H), bg)
            if kglyphs:
                draw_text(fr, kfont, kglyphs, t, "fade", ink, si + 500, cache)
            if glyphs:
                draw_text(fr, font, glyphs, t - (0.15 if kglyphs else 0), s.get("text_anim", "scatter"), ink, si, cache)
            enc.stdin.write(fr.tobytes())
        fidx += n
    enc.stdin.close(); enc.wait()
    print(f"wrote {out}  ({total:.1f}s, {len(shots)} shots)")


if __name__ == "__main__":
    main()
```