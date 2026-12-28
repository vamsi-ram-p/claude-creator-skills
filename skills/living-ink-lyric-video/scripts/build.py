#!/usr/bin/env python3
"""plan.json -> the picture prompts (.md) and a one-click Colab notebook (.ipynb) that makes every clip.

python build.py plan.json OUT_DIR
Plan format: references/plan-format.md. The video model is Wan 2.2 image-to-video 14B, first + last frame, 4 steps.
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).parent
STYLE = """STYLE: hand-drawn 1970s pen-and-ink comic poster. Bold black ink outlines, dense crosshatching, scratchy pen strokes and areas of solid black. It must look drawn, never like a photo, a 3D render or a smooth cartoon."""
FEEL = {
 "slow": "Slow, tender, flowing transformation, one gentle continuous movement like silk in the wind, the objects themselves bend and grow into the next ones, no explosion, no cut, no fade.",
 "fast": "One continuous explosive motion, very fast dynamic transformation, the objects themselves burst and grow into the next ones, no cut, no fade."}
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS = {"Kaushan Script": GF + "kaushanscript/KaushanScript-Regular.ttf", "Bad Script": GF + "badscript/BadScript-Regular.ttf", "Charm": GF + "charm/Charm-Bold.ttf", "Kalam": GF + "kalam/Kalam-Bold.ttf", "Amita": GF + "amita/Amita-Bold.ttf", "Yesteryear": GF + "yesteryear/Yesteryear-Regular.ttf"}
NEG = "photorealistic, 3d render, crossfade, dissolve, double exposure, ghosting, gradient background, dark background, text, letters, watermark, extra people, extra arms, extra legs, deformed hands, distorted face, blurry, static image"

def prompts(p):
    C = {c["id"]: c for c in p["characters"]}; two = len(C) > 1; own = [c for c in p["characters"] if c.get("make_sheet", True)]; S = p["sections"]; pics = p["pictures"]
    who = lambda w: " and ".join(c["name"].lower().replace("the ", "the ") for c in (C.values() if w == "both" else [C[w]])) if w in C or w == "both" else w
    o = f"""# {p['title']}: picture prompts

## Instructions for the image generator

{'First you make the character sheets, then' if own else 'You make'} {len(pics)} separate illustrations, one for each numbered picture below.

1. Generate **one image per reply**, as one single full image. Never make a collage, a grid or several pictures in one image.
2. {'Start with the character sheets. Stop after each one and wait. When I write **next**, continue with the following image.' if own else 'Start with picture 01, then stop and wait. When I write **next**, make the following picture.'} When I write a number, such as **{min(7, len(pics))}**, make that picture. When I write **again**, redo the last image.
3. Write the picture number in your reply text, never inside the image.
4. For every picture, look at the character sheet{'s' if two else ''} again and follow all shared rules together with that picture's own scene. Do not let the look drift.
5. Do not ask questions and do not change the scenes.

## Shared rules for every picture

### Characters

"""
    for c in p["characters"]: o += f"- **{c['name']}:** {c['look']}\n"
    if two: o += f"\n{p.get('heights', 'Both have the same height.')} Never swap or mix their faces, hair or clothes. Each appears exactly once in a picture that names them, unless the scene says otherwise.\n"
    o += f"\nEveryone has two arms, two legs and five fingers on each hand.\n\n### Style\n\n{STYLE}\n\n### Paper and colours\n\n"
    for i, s in enumerate(S, 1):
        r = [q["n"] for q in pics if s["start"] - .01 <= q["at"] < s["end"]]
        o += f"- **{s['name']}, pictures {r[0]:02d} to {r[-1]:02d}:** one flat, solid {s['paper']} background ({s['paper_hex']}) from edge to edge. Only black, cream, natural skin tones, soft brown and one accent, {s['accent']} ({s['accent_hex']}), used for the main object or cloth.\n"
    o += """
The background has no gradient, no texture, no border and no scenery beyond what the scene describes.

### Framing

- Always vertical 9:16, 1080 x 1920.
- Keep the **top quarter completely empty** in the plain background colour, because the lyrics go there. Heads, hands and objects stay below it. Everything else may run off the left, right and bottom edges.
- Make the sizes poetic: one thing in every picture is far bigger than in real life.

### Avoid

Any text, letters, numbers, logos, signature, watermark or speech bubbles; people who are not named in the scene; extra arms, legs or fingers; changed hair or clothes; photo look; blood or gore.
"""
    if own:
        o += "\n## Character sheets\n"
        for c in own:
            o += f"\n#### Sheet: {c['name']}\n\nHorizontal 16:9 character sheet on one flat {S[0]['paper']} background ({S[0]['paper_hex']}), in the shared style, of one original person who does not look like any real actor or celebrity: {c['look']} From left to right: full body from the front, full body walking in profile, full body from behind looking over the shoulder, then from the waist up with folded arms, then a large close-up of the face looking up and away. The same person, clothes and proportions five times. No text.\n"
    o += f"\n## The {len(pics)} pictures\n"; last = None
    for q in pics:
        s = next(s for s in S if s["start"] - .01 <= q["at"] < s["end"])
        if s is not last: o += f"\n### {s['name']} ({s['paper']} background)\n"; last = s
        o += f"\n#### Picture {q['n']:02d}: {q['title']}\n\n- **Who:** {who(q['who'])}\n- **Scene:** {q['scene']}\n"
    return o

def notebook(p):
    for s in p["sections"]: s.setdefault("feel", "slow" if s.get("live") else "fast"); s.setdefault("font", "Kaushan Script")
    slug, n = p["slug"], len(p["pictures"]); FOLDER = p.get("folder", p["title"].split()[0])
    looks = " ".join(f"{c['name'].capitalize()}: {c['look']}" for c in p["characters"])
    C = []
    C.append(f'''#@title 1. Settings: press Run, then allow Google Drive
FOLDER = "{FOLDER}"  #@param {{type:"string"}}
#@markdown Pictures go in **My Drive / {FOLDER} / pictures** (one zip is fine). Every file name must contain its picture number, for example `01.png`. Put the song's mp3 in **My Drive / {FOLDER}**.
import os, re, glob, zipfile, shutil, subprocess, time, json, urllib.request, urllib.error
from pathlib import Path
from google.colab import drive
class Stop(RuntimeError): pass
drive.mount("/content/drive")
BASE = Path("/content/drive/MyDrive") / FOLDER; PICS = BASE / "pictures"; CLIPS = BASE / "clips"
PICS.mkdir(parents=True, exist_ok=True); CLIPS.mkdir(parents=True, exist_ok=True)
gpu = subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits", shell=True, capture_output=True, text=True).stdout.strip()
ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9; disk = shutil.disk_usage("/content").free / 1e9
print("Graphics card:", gpu or "NONE", f"| memory {{ram:.0f}} GB | free disk {{disk:.0f}} GB")
if not gpu or int(gpu.split(",")[-1]) < 20000: raise Stop("Choose Runtime > Change runtime type > A100 GPU (or L4), then start again.")
if ram < 40: raise Stop("Choose Runtime > Change runtime type and turn on High-RAM, then start again.")
if disk < 60 and not Path("/content/ComfyUI/models/vae/wan_2.1_vae.safetensors").exists(): raise Stop("Not enough free disk. Choose Runtime > Disconnect and delete runtime, then start again.")
found = [f for f in PICS.iterdir() if f.suffix.lower() in (".zip", ".png", ".jpg", ".jpeg", ".webp")]
if not found: raise Stop(f"The folder is ready but empty. Put the pictures in My Drive/{{FOLDER}}/pictures and start again.")
print("Good to go:", len(found), "file(s) found.")''')
    C.append('''#@title 2. Install the engine and download the models (about 38 GB, once per session)
COMFY = Path("/content/ComfyUI")
if not COMFY.exists(): subprocess.run("git clone -q --branch v0.50.0 --depth 1 https://github.com/comfyanonymous/ComfyUI /content/ComfyUI", shell=True, check=True)
r = subprocess.run("pip install -q -r /content/ComfyUI/requirements.txt", shell=True, capture_output=True, text=True)
if r.returncode: raise Stop("Install failed:\\n" + r.stderr[-1500:])
B = "https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/"
FILES = {"diffusion_models/wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors": 14.29, "diffusion_models/wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors": 14.29,
         "loras/wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors": 1.22, "loras/wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors": 1.22,
         "text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors": 6.73, "vae/wan_2.1_vae.safetensors": 0.25}
for f, gb in FILES.items():
    p = COMFY / "models" / f; p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() and p.stat().st_size / 1e9 >= gb: print("ready  ", p.name); continue
    t = time.time(); print("getting", p.name, f"({gb} GB)...", flush=True)
    subprocess.run(["curl", "-L", "-s", "-f", "--retry", "5", "-C", "-", "-o", str(p), B + f], check=True)
    if p.stat().st_size / 1e9 < gb: raise Stop(f"{p.name} is incomplete. Run this step again.")
    print(f"         done in {time.time() - t:.0f} seconds")
print("All models ready.")''')
    C.append('%%writefile /content/living_ink.py\n' + (HERE / "living_ink.py").read_text())
    C.append('''#@title 3. Load the plan and the pictures
PLAN = json.loads(r"""__PLAN__"""); FEEL = json.loads(r"""__FEEL__"""); NEG = "__NEG__"
import sys, importlib, numpy as np
sys.path.insert(0, "/content"); import living_ink; importlib.reload(living_ink)
from PIL import Image, ImageOps
from IPython.display import display, Video
N = len(PLAN["pictures"]); PIC = {p["n"]: p for p in PLAN["pictures"]}; SEC = {p["n"]: s for p in PLAN["pictures"] for s in PLAN["sections"] if s["start"] - .01 <= p["at"] < s["end"]}
def number(name):
    m = [int(x) for x in re.findall(r"(?<!\\d)0?(\\d{1,2})(?!\\d)", Path(name).stem) if 1 <= int(x) <= N]; return m[0] if m else None
work = Path("/content/pics"); shutil.rmtree(work, ignore_errors=True); work.mkdir()
for z in PICS.glob("*.zip"):
    with zipfile.ZipFile(z) as f:
        for n in f.namelist():
            if n.lower().endswith((".png", ".jpg", ".jpeg", ".webp")) and "__MACOSX" not in n: (work / Path(n).name).write_bytes(f.read(n))
src = {}
for f in sorted(list(work.iterdir()) + [x for x in PICS.iterdir() if x.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")]):
    n = number(f.name)
    if n is None or "sheet" in f.name.lower(): print("Skipped:", f.name); continue
    if n in src: print(f"Two files for picture {n:02d}: using {f.name} instead of {src[n].name}")
    src[n] = f
INP = COMFY / "input"; INP.mkdir(exist_ok=True); [x.unlink() for x in INP.glob("p??.png")]
def clean(n, f):   # 9:16, 720x1280, and exactly the same flat paper in every picture of a part
    a = np.asarray(ImageOps.fit(ImageOps.exif_transpose(Image.open(f)).convert("RGB"), (720, 1280), Image.LANCZOS)).astype(np.float32)
    want = np.array(living_ink.rgb(SEC[n]["paper_hex"]), np.float32); bg = np.median(a[20:150, 40:-40].reshape(-1, 3), axis=0)
    if np.abs(bg - want).sum() < 150: a = a + (want - bg) * np.exp(-((a - bg) ** 2).sum(2) / (2 * 34 ** 2))[..., None]
    else: print(f"Picture {n:02d}: the background is not {SEC[n]['paper']}, please check it.")
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(INP / f"p{n:02d}.png")
for n, f in src.items(): clean(n, f)
HAVE = sorted(src)
JOBS = []
for i, n in enumerate(HAVE):
    if SEC[n].get("live"): JOBS.append(("live", n, n))
    if i + 1 < len(HAVE) and SEC[HAVE[i + 1]] is SEC[n]: JOBS.append(("change", n, HAVE[i + 1]))
def prompt_for(kind, a, b):
    s = SEC[a]; tail = f" Hand-drawn 1970s ink comic illustration, bold black ink lines, crosshatching, flat plain {s['paper']} background, the top of the picture stays plain {s['paper']}. No text."
    if kind == "live": return "Living picture, the camera does not move, everyone stays in place. " + PIC[a]["move"] + " Soft, small, natural movement." + tail
    c = PIC[a]["change"] if b == a + 1 and PIC[a]["change"] else "The things in the picture softly turn into this: " + PIC[b]["scene"].split(". ")[0] + "."
    return FEEL[s["feel"]] + " " + c + tail
name = lambda k, a, b: f"live_{a:02d}.mp4" if k == "live" else f"change_{a:02d}_{b:02d}.mp4"
print(len(HAVE), "pictures,", len(JOBS), "clips to make. Missing pictures:", [n for n in range(1, N + 1) if n not in src] or "none")
if len(HAVE) < 1: raise Stop("No numbered pictures found.")
LIVE_FRAMES = {}
for s in PLAN["sections"]:
    for p, t0, tc, nx, t1 in living_ink.timeline(s, PLAN["pictures"], set(HAVE)):
        hold = (tc if nx else t1) - t0; LIVE_FRAMES[p["n"]] = min(81, max(17, 4 * round(hold * 16 / 4) + 1))   # 16 pictures a second, natural speed
w = 150; sheet = Image.new("RGB", (10 * w, (len(HAVE) + 9) // 10 * 267), "white")
for i, n in enumerate(HAVE): sheet.paste(Image.open(INP / f"p{n:02d}.png").resize((w, 267)), ((i % 10) * w, (i // 10) * 267))
display(sheet)''')
    C.append('''#@title 4. Start the engine and make the first two clips
URL = "http://127.0.0.1:8188"
def alive():
    try: urllib.request.urlopen(URL + "/system_stats", timeout=5); return True
    except Exception: return False
def start():
    if alive(): return
    subprocess.Popen("cd /content/ComfyUI && nohup python main.py --port 8188 > /content/engine.txt 2>&1", shell=True)
    for _ in range(90):
        if alive(): return
        time.sleep(2)
    raise Stop("The engine did not start:\\n" + Path("/content/engine.txt").read_text()[-2000:])
def start_picture(kind, a):
    f = CLIPS / name("live", a, a)
    if kind == "live" or not SEC[a].get("live") or not f.exists(): return f"p{a:02d}.png"
    import cv2; fr = living_ink.frames(f); h = f"end_{a:02d}_{int(f.stat().st_mtime)}.png"; cv2.imwrite(str(INP / h), fr[-1]); return h
def graph(kind, a, b, seed, w=720, h=1280):
    X = lambda c, **i: {"class_type": c, "inputs": i}; g = {}; frames = LIVE_FRAMES[a] if kind == "live" else SEC[a]["change_frames"]
    for k in ("high", "low"):
        g[k] = X("UNETLoader", unet_name=f"wan2.2_i2v_{k}_noise_14B_fp8_scaled.safetensors", weight_dtype="default")
        g[k + "l"] = X("LoraLoaderModelOnly", model=[k, 0], lora_name=f"wan2.2_i2v_lightx2v_4steps_lora_v1_{k}_noise.safetensors", strength_model=1.0)
        g[k + "s"] = X("ModelSamplingSD3", model=[k + "l", 0], shift=5.0)
    g["clip"] = X("CLIPLoader", clip_name="umt5_xxl_fp8_e4m3fn_scaled.safetensors", type="wan"); g["vae"] = X("VAELoader", vae_name="wan_2.1_vae.safetensors")
    g["pos"] = X("CLIPTextEncode", clip=["clip", 0], text=prompt_for(kind, a, b)); g["neg"] = X("CLIPTextEncode", clip=["clip", 0], text=NEG)
    c = dict(positive=["pos", 0], negative=["neg", 0], vae=["vae", 0], start_image=["ia", 0], width=w, height=h, length=frames, batch_size=1)
    g["ia"] = X("LoadImage", image=start_picture(kind, a))
    if kind == "live": g["fl"] = X("WanImageToVideo", **c)      # moves freely; the change then starts from where the movement ends
    else: g["ib"] = X("LoadImage", image=f"p{b:02d}.png"); g["fl"] = X("WanFirstLastFrameToVideo", end_image=["ib", 0], **c)
    ks = lambda m, lat, s, e, add, left: X("KSamplerAdvanced", model=[m, 0], add_noise=add, noise_seed=seed, steps=4, cfg=1.0, sampler_name="euler", scheduler="simple", positive=["fl", 0], negative=["fl", 1], latent_image=lat, start_at_step=s, end_at_step=e, return_with_leftover_noise=left)
    g["k1"] = ks("highs", ["fl", 2], 0, 2, "enable", "enable"); g["k2"] = ks("lows", ["k1", 0], 2, 10000, "disable", "disable")
    g["dec"] = X("VAEDecode", samples=["k2", 0], vae=["vae", 0]); g["mk"] = X("CreateVideo", images=["dec", 0], fps=16)
    g["save"] = X("SaveVideo", video=["mk", 0], filename_prefix="morphs/m", format="auto", codec="auto"); return g
def make(kind, a, b, seed=11, redo=False):
    out = CLIPS / name(kind, a, b)
    if out.exists() and not redo: print("already made", out.name); return out
    start(); t = time.time(); OUT = COMFY / "output/morphs"; OUT.mkdir(parents=True, exist_ok=True); [x.unlink() for x in OUT.glob("*.mp4")]
    q = urllib.request.Request(URL + "/prompt", json.dumps({"prompt": graph(kind, a, b, seed)}).encode(), {"Content-Type": "application/json"})
    try: pid = json.load(urllib.request.urlopen(q))["prompt_id"]
    except urllib.error.HTTPError as e: raise Stop("The engine refused the job:\\n" + e.read().decode()[:1500])
    while True:
        time.sleep(2)
        if not alive() and not alive(): raise Stop("The engine stopped (probably out of memory):\\n" + Path("/content/engine.txt").read_text()[-1500:])
        h = json.load(urllib.request.urlopen(f"{URL}/history/{pid}")).get(pid)
        if h and h["status"].get("status_str") == "error": raise Stop("Clip failed:\\n" + json.dumps(h["status"]["messages"][-1])[:1500])
        if h and h["status"].get("completed"): break
    made = sorted(OUT.glob("*.mp4"))
    if not made: raise Stop("The engine finished but made no video.")
    if out.exists(): out.replace(out.with_name(out.stem + f"_old{int(time.time())}.mp4"))
    shutil.copy(made[-1], out); print(f"made {out.name} in {time.time() - t:.0f} seconds", flush=True); return out
for j in JOBS[:2]: display(Video(str(make(*j)), embed=True, width=300))''')
    C.append('''#@title 5. Make all the clips (finished ones are kept)
t0 = time.time(); failed = []
for i, j in enumerate(JOBS, 1):
    print(f"[{i}/{len(JOBS)}]", end=" ")
    try: make(*j)
    except Stop as e: print("FAILED", name(*j), str(e)[:400]); failed.append(name(*j))
print(f"Finished in {(time.time() - t0) / 60:.0f} minutes. Failed: {failed or 'none'}")''')
    C.append('''#@title 6. Redo clips you don't like (leave empty to skip)
REDO = ""  #@param {type:"string"}
NEW_SEED = 21  #@param {type:"integer"}
#@markdown Type clip names with commas, for example `live 3, change 7`. `change 7` is the change that starts at picture 07. Use another seed number each time.
for k, n in re.findall(r"(live|change)\\D*(\\d+)", REDO.lower()):
    p = [j for j in JOBS if j[0] == k and j[1] == int(n)]
    if p:
        display(Video(str(make(*p[0], seed=NEW_SEED, redo=True)), embed=True, width=280))
        nxt = [j for j in JOBS if j[0] == "change" and j[1] == int(n)]
        if k == "live" and nxt: make(*nxt[0], redo=True)   # the change starts where this movement ends
    else: print("There is no clip", k, n)''')
    C.append('''#@title 7. Join each part into one video with the song
#@markdown If there is a `lyrics.json` in the folder, the words are written on top too.
song = next(iter(sorted(BASE.glob("*.mp3"))), None); LY = BASE / "lyrics.json"; font = None
if LY.exists():
    font = {}
    for k, u in json.loads(r"""__FONTS__""").items():
        font[k] = f"/content/{k.replace(' ', '')}.ttf"; subprocess.run(["curl", "-L", "-s", "-f", "-o", font[k], u], check=True)
made = living_ink.build(PLAN, CLIPS, INP, song, BASE, json.loads(LY.read_text(encoding="utf-8")) if font else None, font)
if not song: print("No mp3 in the folder, so the videos are silent.")
for v in made:
    small = f"/content/{v.stem}_small.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(v), "-vf", "scale=540:-2", "-crf", "28", small], check=True); display(Video(small, embed=True, width=320))''')
    C.append('''#@title 8. Zip the clips and switch off the machine, so it stops using your units
SWITCH_OFF = True  #@param {type:"boolean"}
from google.colab import runtime
z = BASE / f"{FOLDER}_clips.zip"
with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as f:
    for j in JOBS:
        c = CLIPS / name(*j)
        if c.exists(): f.write(c, c.name)
    for x in sorted(INP.glob("p??.png")): f.write(x, "pictures/" + x.name)
    n = len(f.namelist())
print(n, "files saved in", str(z).replace("/content/drive/MyDrive", "My Drive")); drive.flush_and_unmount()
if SWITCH_OFF: runtime.unassign()''')
    slim = {k: p[k] for k in ("slug", "title", "sections", "pictures")}
    fonts = {s["font"]: FONTS[s["font"]] for s in p["sections"]}
    C = [c.replace("__PLAN__", json.dumps(slim)).replace("__FEEL__", json.dumps(FEEL)).replace("__NEG__", NEG).replace("__FONTS__", json.dumps(fonts)) for c in C]
    MD = f"""# {p['title']}: pictures to living video, in one go

**Once, before you start:** in Google Drive make a folder **{FOLDER}**. Put the {n} pictures (or one zip) in a folder **pictures** inside it, and the song's mp3 next to that folder.

**Then**
1. **Runtime > Change runtime type > A100 GPU** (L4 also works, but slower). Turn on **High-RAM** if you see it.
2. **Runtime > Run all**, and allow Google Drive when it asks.
3. Leave this tab open. It makes every picture move, turns each one into the next, joins each part with the song, saves everything in your Drive and switches the machine off.

**Test first:** put in only pictures 01 to 03. Add the others later and choose Run all again; finished clips are kept."""
    cell = lambda s, k="code": dict(cell_type=k, metadata={"cellView": "form"} if k == "code" and s.startswith("#@title") else {}, source=s.splitlines(True), **({"execution_count": None, "outputs": []} if k == "code" else {}))
    return dict(nbformat=4, nbformat_minor=0, metadata=dict(accelerator="GPU", colab=dict(name=f"{FOLDER}_colab.ipynb", provenance=[], gpuType="A100", machine_shape="hm"), kernelspec=dict(name="python3", display_name="Python 3")), cells=[cell(MD, "markdown")] + [cell(c) for c in C])

def check(p):
    E = []; ns = [q["n"] for q in p["pictures"]]
    if ns != list(range(1, len(ns) + 1)): E.append("picture numbers must run 1, 2, 3 ...")
    if len(ns) > 99: E.append("at most 99 pictures")
    for a, b in zip(p["pictures"], p["pictures"][1:]):
        if b["at"] <= a["at"]: E.append(f"picture {b['n']} starts before picture {a['n']}")
    for s in p["sections"]:
        if s.get("font", "Kaushan Script") not in FONTS: E.append(f"{s['name']}: unknown font {s['font']}, use one of {', '.join(FONTS)}")
        if s.get("change_frames", 33) % 4 != 1: E.append(f"{s['name']}: change_frames must be 4n+1, such as 17, 33, 49 or 81")
        q = [x for x in p["pictures"] if s["start"] - .01 <= x["at"] < s["end"]]
        if not q or abs(q[0]["at"] - s["start"]) > .3: E.append(f"{s['name']}: the first picture must start with the section")
        for x in q[:-1]:
            if not x.get("change"): E.append(f"picture {x['n']} has no change into the next one")
        if s.get("live") and any(not x.get("move") for x in q): E.append(f"{s['name']}: every picture needs a small movement")
    if any(not any(s["start"] - .01 <= x["at"] < s["end"] for s in p["sections"]) for x in p["pictures"]): E.append("a picture lies outside all sections")
    if E: raise SystemExit("Plan problems:\n- " + "\n- ".join(E))

if __name__ == "__main__":
    p = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")); check(p); o = Path(sys.argv[2]); o.mkdir(parents=True, exist_ok=True); F = p["title"].split()[0]
    (o / f"{F}_picture_prompts.md").write_text(prompts(p), encoding="utf-8"); (o / f"{F}_colab.ipynb").write_text(json.dumps(notebook(p), indent=1), encoding="utf-8"); print("made", F, len(p["pictures"]), "pictures")
