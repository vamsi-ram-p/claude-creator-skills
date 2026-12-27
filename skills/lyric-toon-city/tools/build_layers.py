import sys, glob, numpy as np, cv2
from PIL import Image
P = sys.argv[1].rstrip('/') + '/'
for f in sorted(glob.glob(P + 'src/*.png')):
    n = f.split('/')[-1][:-4]
    img = np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    H, W = img.shape[:2]
    m = np.asarray(Image.open(P + f'mattes/{n}.png').convert('L').resize((W, H))).astype(np.float32) / 255
    m = cv2.GaussianBlur(m, (0, 0), 1.0)
    Image.fromarray(np.dstack([img, m * 255]).clip(0, 255).astype(np.uint8), 'RGBA').save(P + f'scenes/{n}_fg.png')
    hole = cv2.dilate((m > 0.25).astype(np.uint8), np.ones((31, 31), np.uint8))
    small = cv2.resize(img.astype(np.uint8), (W // 2, H // 2))
    hs = cv2.resize(hole, (W // 2, H // 2), interpolation=cv2.INTER_NEAREST)
    fill = cv2.resize(cv2.GaussianBlur(cv2.inpaint(small, hs, 9, cv2.INPAINT_TELEA), (0, 0), 6), (W, H)).astype(np.float32)
    hb = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 8)[..., None]
    Image.fromarray((img * (1 - hb) + fill * hb).clip(0, 255).astype(np.uint8)).save(P + f'scenes/{n}_bg.png')
    print(n, flush=True)
