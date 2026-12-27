"""One command for the whole pipeline.
usage: python tools/make.py projects/<name> [--skip-vocals] [--skip-stages] [--preview] [--map 1,2,3+4,...]
Steps: 1) copy scene.json from scenes/<scene>/ (project.json: {"scene": "dark-room"})
       2) render paint stages   3) Demucs vocals -> phrases   4) time lyrics   5) render lyric PNGs   6) compose MP4"""
import json, shutil, subprocess, sys, pathlib
T = pathlib.Path(__file__).resolve().parent; ROOT = T.parent
proj = pathlib.Path(sys.argv[1]).resolve(); a = sys.argv[2:]
pj = json.load(open(proj / "project.json", encoding="utf-8"))
scene = ROOT / "scenes" / pj["scene"]
shutil.copy(scene / "scene.json", proj / "scene.json")
py = sys.executable
run = lambda *c: subprocess.run([py, *map(str, c)], check=True)
if "--skip-stages" not in a or not (proj / "stages").exists():
    run(T / "render_stages.py", scene, proj / "stages")
if not pj.get("lock_timing") and ("--skip-vocals" not in a or not (proj / "phrases.json").exists()):
    run(T / "vocals.py", proj)
tm = [T / "timing.py", proj] + (["--map", a[a.index("--map") + 1]] if "--map" in a else [])
if not pj.get("lock_timing"): run(*tm)
run(T / "render_lyrics.py", proj)
run(T / "compose.py", proj, *(["--preview"] if "--preview" in a else []))
