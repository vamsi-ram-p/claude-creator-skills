"""Render each lyric pair to a transparent PNG with Chrome (correct Telugu/Hindi/any-script shaping).
usage: python tools/render_lyrics.py projects/<name>      (reads lyrics.json + style.json, writes lyric_png/)
style.json keys (all optional): font_a, font_b, size_a, size_b, color_a, color_b, spacing_a, spacing_b,
                                upper_a, upper_b, glow, band_h
lyrics.json: [{"t0": 5.6, "t1": 9.1, "a": "line in script 1", "b": "line in script 2"}, ...]
(the older keys "te"/"en" are accepted as a/b)"""
import json, sys, pathlib, urllib.parse, concurrent.futures as cf
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import screenshot, ROOT

proj = pathlib.Path(sys.argv[1]).resolve()
size = json.load(open(proj / "scene.json", encoding="utf-8"))["size"] if (proj / "scene.json").exists() else [1080, 1920]
st = {"font_a": "fonts/Gurajada-Regular.ttf", "font_b": "fonts/AmaticSC-Regular.ttf", "size_a": 78, "size_b": 62,
      "color_a": "#ffecc8", "color_b": "#e1e8fa", "spacing_a": 0, "spacing_b": 6, "upper_a": False, "upper_b": True,
      "glow": "rgba(0,0,0,0.85)", "band_h": 330}
if (proj / "style.json").exists():
    st.update(json.load(open(proj / "style.json", encoding="utf-8")))
for k in ("font_a", "font_b"):
    st[k] = (ROOT / st[k]).resolve().as_uri()
lines = json.load(open(proj / "lyrics.json", encoding="utf-8"))
out = proj / "lyric_png"; out.mkdir(exist_ok=True)
W, BH = size[0], st["band_h"]


def one(i):
    l = lines[i]
    p = dict(st, w=W, a=l.get("a", l.get("te", "")), b=l.get("b", l.get("en", "")))
    q = "p=" + urllib.parse.quote(json.dumps(p, ensure_ascii=False))
    screenshot(ROOT / "tools" / "text.html", out / f"line{i:03d}.png", W, BH, query=q, transparent=True, budget=4000, timeout=90)
    return i

with cf.ThreadPoolExecutor(max_workers=4) as ex:
    for i in ex.map(one, range(len(lines))):
        pass
print(len(lines), "lyric images ->", out)
