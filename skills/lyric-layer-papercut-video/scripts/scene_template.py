"""One paper-cut build-up scene. Copy this file next to the layers, edit CONFIG, then:
   python3 scene.py still            -> stills.jpg (5 moments) to check the layout
   python3 scene.py render [audio]   -> scene.mp4 (and scene_audio.mp4 with the sound)
The example below is Hanuman Chalisa chaupai 18 (child Hanuman leaps for the sun).
"""
import sys, os, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); SK = os.environ.get('PAPERCUT_SKILL', HERE)
sys.path.insert(0, SK)
import engine as E

# ================= CONFIG =================
W, H = 1080, 1920            # 1080x1920 for Reels, 1920x1080 for YouTube
LAYERS = 'L'                 # output folder of cutout.py
DUR = 11.0                   # seconds; match the sung lines
FONT_LYRIC = os.path.join(SK, '..', 'fonts', 'YatraOne.ttf')   # Devanagari + Latin
FONT_SUB = os.path.join(SK, '..', 'fonts', 'Cinzel.ttf')
BANDS = [  # (file, extra downward shift px, depth for camera parallax, start time)
    ('B1', 0, .6, 0.5), ('B2', 0, .8, 1.1), ('B3', 380, 1.1, 1.7)]
LYRICS = [  # (main line, small line, start time, bottom y, entry: 'drop' first line, 'rise' later lines)
    ('जुग सहस्र जोजन पर भानू', 'Yug sahastra jojan par bhanu', 3.2, 1640, 'drop'),
    ('लील्यो ताहि मधुर फल जानू', 'Leelyo tahi madhur phal janu', 6.4, 1830, 'rise')]
# ===========================================

E.W, E.H = W, H
yy, xx = np.mgrid[0:H, 0:W]
E.VIG = (1 - 0.30 * (((xx - W/2)/(W/2))**2 + ((yy - H/2)/(H/2))**2) / 2)[..., None].astype(np.float32)
from engine import Layer, Particles, glow, clamp, draw_frame, render_scene
EXT = 160
rng = np.random.default_rng(3)

def plate(path):
    im = Image.open(path).convert('RGB').resize((round(W * 1.08), round(H * 1.08)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.
    return np.concatenate([a, np.ones_like(a[..., :1])], -1)

def band(n, shift, depth, t):
    L = Layer(Image.open(f'{LAYERS}/{n}.png'), w=W, depth=depth); L.sho = (0, -12)  # soft shadow above the edge
    return dict(L=L, x=W/2, y=H + EXT + shift, t=t, d=0.9, mode='rise')

def hero(n, h, depth=1.2):
    im = Image.open(f'{LAYERS}/{n}.png'); im = im.crop(im.getbbox())
    return Layer(im, h=h, depth=depth)

def lyric_card(main, small):
    FD = ImageFont.truetype(FONT_LYRIC, 64)
    FL = ImageFont.truetype(FONT_SUB, 30); FL.set_variation_by_axes([600])
    t = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    w1 = t.textlength(main, font=FD); w2 = t.textlength(small, font=FL) if small else 0
    pw = int(max(w1, w2) + 90); ph = 160 if small else 115
    im = Image.new('RGBA', (pw + 40, ph + 40), (0, 0, 0, 0))
    pts = [(x, 20 + rng.uniform(-5, 5)) for x in np.linspace(20, 20 + pw, 40)] + \
          [(20 + pw + rng.uniform(-5, 5), y) for y in np.linspace(20, 20 + ph, 10)] + \
          [(x, 20 + ph + rng.uniform(-5, 5)) for x in np.linspace(20 + pw, 20, 40)] + \
          [(20 + rng.uniform(-5, 5), y) for y in np.linspace(20 + ph, 20, 10)]
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    base = np.full(im.size[::-1] + (3,), (244, 230, 200), np.float32)
    base += ((np.asarray(Image.effect_noise(im.size, 18)).astype(np.float32) - 128) / 6)[..., None]
    im.paste(Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)), (0, 0), m)
    d = ImageDraw.Draw(im)
    d.text((20 + (pw - w1) / 2, 28), main, font=FD, fill=(150, 40, 20))
    if small: d.text((20 + (pw - w2) / 2, 122), small, font=FL, fill=(90, 55, 30))
    return Layer(im, w=im.width, depth=0.0)

# ---- scene-specific pieces (edit freely) ----
from cutout import mirror_whole
_sun = Image.open(f'{LAYERS}/H1.png')
if True:  # Muse cropped the sun at the frame edge: rebuild it from its whole quarter
    _sun = Image.fromarray(mirror_whole(np.asarray(_sun).copy()), 'RGBA')
SUN = Layer(_sun.crop(_sun.getbbox()), w=720, depth=0.5)
HAN = hero('H2', h=600)
sparks = Particles('star', 40, (150, 60, 930, 760))
def sunfx(c, t):
    glow(c, W/2, 400, 330, (1., .62, .25), 0.35 * clamp((t - 3.0)) + 0.5 * clamp((t - 8.6) / 0.8) * (0.8 + 0.2 * math.sin(t * 6)))

layers = [dict(L=SUN, x=W/2, y=400 + SUN.h * SUN.base / 2, t=2.3, mode='path', d=1.6,
               **{'from': (W/2, 1150 + SUN.h * SUN.base / 2)}, fx=[sunfx])]   # rises from behind the mountains
layers += [band(*b) for b in BANDS]
layers += [dict(L=HAN, x=600, y=1060, t=3.7, mode='path', d=1.3, **{'from': (420, 1700)}, drift=(-6, -32))]
layers += [dict(L=lyric_card(a, b), x=W/2, y=y, t=t, mode=m, d=.8) for a, b, t, y, m in LYRICS]

sc = dict(name='scene', dur=DUR, plate=plate(f'{LAYERS}/SKY.png'), fade_out=True, layers=layers,
          fx_front=[lambda c, t: sparks.draw(c, t, 0.6 * clamp((t - 8.4) / 1.0))])

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        ts = [DUR * f for f in (.1, .25, .4, .65, .95)]
        ims = [Image.fromarray((np.clip(draw_frame(sc, t, int(t * 30), int(DUR * 30)), 0, 1) * 255).astype(np.uint8)) for t in ts]
        th = 640; tw = round(th * W / H); s = Image.new('RGB', (tw * 5, th))
        for i, im in enumerate(ims): s.paste(im.resize((tw, th)), (i * tw, 0))
        s.save('stills.jpg', quality=88)
    else:
        render_scene(sc, 'scene.mp4')
        if len(sys.argv) > 2:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'scene.mp4', '-i', sys.argv[2], '-map', '0:v', '-map', '1:a',
                            '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', 'scene_audio.mp4'], check=True)
