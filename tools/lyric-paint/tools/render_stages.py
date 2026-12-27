"""Render every paint stage of a scene to PNG.  usage: python tools/render_stages.py scenes/<name> [out_dir]"""
import json, sys, pathlib, concurrent.futures as cf
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import screenshot

scene = pathlib.Path(sys.argv[1]).resolve()
out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else scene / "stages").resolve(); out.mkdir(parents=True, exist_ok=True)
cfg = json.load(open(scene / "scene.json", encoding="utf-8"))
W, H = cfg["size"]; n = cfg["stages"]


def one(k):
    p = out / f"stage{k}.png"
    if p.exists(): p.unlink()
    screenshot(scene / "scene.html", p, W, H, query=f"stage={k}")
    return k

with cf.ThreadPoolExecutor(max_workers=4) as ex:
    for k in ex.map(one, range(1, n + 1)):
        print("stage", k, "ok")
