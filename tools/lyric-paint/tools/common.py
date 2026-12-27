"""Shared helpers: find a Chrome/Edge binary and screenshot an HTML page headlessly."""
import os, shutil, subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def browser():
    cands = [os.environ.get("LP_BROWSER", "")]
    if sys.platform == "win32":
        cands += [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                  r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                  r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                  r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]
    elif sys.platform == "darwin":
        cands += ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    cands += [shutil.which(n) or "" for n in ("google-chrome", "chromium", "chromium-browser", "msedge")]
    for c in cands:
        if c and os.path.exists(c):
            return c
    sys.exit("No Chrome/Edge found. Install Chrome or set LP_BROWSER to its path.")


def screenshot(html_path, out_png, w, h, query="", transparent=False, budget=60000, timeout=240):
    url = pathlib.Path(html_path).resolve().as_uri() + (("?" + query) if query else "")
    args = [browser(), "--headless=new", "--no-sandbox", "--hide-scrollbars", "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader", "--allow-file-access-from-files", "--disable-gpu-sandbox",
            f"--virtual-time-budget={budget}", f"--window-size={w},{h}", f"--screenshot={pathlib.Path(out_png).resolve()}"]
    if transparent:
        args.append("--default-background-color=00000000")
    subprocess.run(args + [url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=timeout)
    if not os.path.exists(out_png):
        raise RuntimeError(f"screenshot failed: {url}")
