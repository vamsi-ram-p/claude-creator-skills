"""Turn a Muse paper-cut zip into animation-ready layers.

Usage: python3 cutout.py <muse_folder> <out_folder> <W>x<H> [--sky-paint-out X,Y,RX,RY]

Files are recognised by suffix (any prefix, e.g. HC18-):
  -SKY  full-frame sky plate          -> SKY.png  (RGB)
  -B1.. full-width bands on magenta   -> B1.png.. (RGBA, extended EXT px below the frame)
  -H1.. hero cut-outs on magenta      -> H1.png.. (RGBA, full frame, cropped later)
  -FULL reference only                -> FULL.png
Also writes layers_sheet.jpg to check the cut-outs on green.
"""
import sys, os, glob, re, numpy as np, cv2
from PIL import Image

EXT = 160  # extra rows under each band so a bouncy rise never shows a gap

def load(path, W, H):
    im = Image.open(path).convert('RGB')
    h = round(im.height * W / im.width); im = im.resize((W, h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    if h < H: a = np.concatenate([a, np.repeat(a[-1:], H - h, 0)], 0)
    return a[:H]

def band(a):
    """Keep everything below the band's top edge: the background is whatever
    connects to the top of the image and matches the top rows' colour."""
    H, W = a.shape[:2]
    bg = np.median(a[:20].reshape(-1, 3), 0)
    d = np.linalg.norm(a - bg, axis=2)
    nl, lab = cv2.connectedComponents((d < 70).astype(np.uint8), connectivity=4)
    top = set(np.unique(lab[0])) - {0}
    alpha = np.where(np.isin(lab, list(top)), 0, 1).astype(np.float32)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.2)
    a = np.concatenate([a, np.repeat(a[-1:], EXT, 0)], 0)
    alpha = np.concatenate([alpha, np.ones((EXT, W), np.float32)], 0)
    k = (alpha > 0.02) & (alpha < 0.98)
    a[k] = np.clip((a[k] - bg * (1 - alpha[k, None])) / np.maximum(alpha[k, None], .3), 0, 255)
    return np.dstack([a, alpha * 255]).astype(np.uint8)

def hero(a):
    """Remove only magenta that connects to the image border (plus Muse's purple
    drop shadow and enclosed pure-magenta pockets). Every colour inside the
    figure is kept, so red cloth and dark shadows survive."""
    bgcol = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)], 0)
    d = np.linalg.norm(a - bgcol, axis=2)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = np.maximum(R, B), np.minimum(R, B)
    maghue = (G < 0.4 * mn + 6) & (np.abs(R - B) < 0.4 * mx) & (mn > 25)
    nl, lab = cv2.connectedComponents(((d < 110) | maghue).astype(np.uint8), connectivity=4)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    isbg = np.isin(lab, list(border)) | (d < 60) | (maghue & (G < 0.25 * mn + 4))
    alpha = (~isbg).astype(np.float32)
    n2, l2, st, _ = cv2.connectedComponentsWithStats((alpha > 0).astype(np.uint8), connectivity=8)
    big = st[1:, 4].max() if n2 > 1 else 0   # drop torn paper edges and specks Muse leaves around the frame
    alpha *= np.isin(l2, [i for i in range(1, n2) if st[i, 4] > max(800, 0.12 * big)])
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.8)
    k = (alpha > 0.01) & (alpha < 0.99)
    a[k] = np.clip((a[k] - bgcol * (1 - alpha[k, None])) / np.maximum(alpha[k, None], .35), 0, 255)
    sp = np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1] - 40, 0, None) * (d < 150)
    a[..., 0] -= sp * 0.5; a[..., 2] -= sp
    return np.dstack([np.clip(a, 0, 255), alpha * 255]).astype(np.uint8)

def paint_out(sky, x, y, rx, ry):
    """Cover something baked into the sky (e.g. a sun) with sky texture from lower down."""
    H, W = sky.shape[:2]
    src = np.roll(sky, -int(H * 0.36), 0)
    yy, xx = np.mgrid[0:H, 0:W]
    m = np.clip(1 - (((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 - 0.55) / 0.45, 0, 1)
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 25)[..., None]
    return sky * (1 - m) + src * m

def mirror_whole(rgba):
    """Rebuild a round object (sun, moon, wheel) that Muse cropped, from its
    uncut bottom-left quarter. The centre becomes symmetrical."""
    a = rgba[..., 3] > 128
    core = a & (rgba[..., 0] > 150) & (rgba[..., 1] < 110)   # the red/orange disc
    ys, xs = np.nonzero(core if core.sum() > 500 else a)
    cy, cx = int(ys.mean()), int(xs.mean())
    r = min(cx, rgba.shape[0] - cy)
    q = rgba[cy:cy + r, cx - r:cx]
    return np.concatenate([np.concatenate([q[::-1], q[::-1, ::-1]], 1), np.concatenate([q, q[:, ::-1]], 1)], 0)

if __name__ == '__main__':
    src, out, size = sys.argv[1], sys.argv[2], sys.argv[3]
    W, H = map(int, size.lower().split('x'))
    os.makedirs(out, exist_ok=True)
    files = [f for f in glob.glob(os.path.join(src, '**', '*.*'), recursive=True) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
    made = []
    for f in sorted(files):
        m = re.search(r'-(FULL|SKY|B\d+|H\d+)\.', os.path.basename(f), re.I)
        if not m: continue
        key = m.group(1).upper(); a = load(f, W, H)
        if key in ('FULL', 'SKY'):
            if key == 'SKY' and '--sky-paint-out' in sys.argv:
                x, y, rx, ry = map(float, sys.argv[sys.argv.index('--sky-paint-out') + 1].split(','))
                a = paint_out(a, x, y, rx, ry)
            Image.fromarray(a.astype(np.uint8)).save(f'{out}/{key}.png')
        elif key.startswith('B'):
            Image.fromarray(band(a), 'RGBA').save(f'{out}/{key}.png')
        else:
            Image.fromarray(hero(a), 'RGBA').save(f'{out}/{key}.png')
        made.append(key); print(key, 'from', os.path.basename(f))
    # check sheet on green
    th = 520; tw = round(th * W / H)
    sheet = Image.new('RGB', (tw * len(made), th), (40, 90, 70))
    for i, k in enumerate(made):
        im = Image.open(f'{out}/{k}.png').convert('RGBA'); im = im.crop((0, 0, W, H)).resize((tw, th))
        sheet.paste(im, (i * tw, 0), im)
    sheet.save(f'{out}/layers_sheet.jpg', quality=85)
