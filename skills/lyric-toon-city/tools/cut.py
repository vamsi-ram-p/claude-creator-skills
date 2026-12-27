import sys, glob
from PIL import Image
from rembg import remove, new_session
s = new_session(sys.argv[1])
files = sys.argv[2:] or sorted(glob.glob('src/*.png'))
for f in files:
    n = f.split('/')[-1]
    remove(Image.open(f), session=s, only_mask=True, post_process_mask=True).save(f'mattes/{n}')
    print(n, flush=True)
