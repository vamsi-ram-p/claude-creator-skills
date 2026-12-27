"""Make a depth map (white = near) for one picture with Depth Anything V2 (runs on CPU, ~100 MB model, first run downloads it).
Usage: python depth.py picture.png depth.png [--model small|base]
Needs: pip install transformers torch pillow   (runs on the user's PC; Hugging Face must be reachable)."""
import sys
from PIL import Image
from transformers import pipeline
src, dst = sys.argv[1], sys.argv[2]
size = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "small"
pipe = pipeline("depth-estimation", model=f"depth-anything/Depth-Anything-V2-{size.capitalize()}-hf")
im = Image.open(src).convert("RGB")
d = pipe(im)["depth"].resize(im.size, Image.BICUBIC)
d.save(dst); print(dst)
