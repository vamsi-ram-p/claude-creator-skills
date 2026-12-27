"""Give each lyric line a start/end time from phrases.json.
usage: python tools/timing.py projects/<name> [--map 1,2,3+4,5,...]
Without --map: if phrase count == line count, map 1:1; otherwise merge the shortest neighbouring phrases
(too many) or split the longest phrase (too few) until counts match. Always review the printed table.
--map lets you say exactly which phrases make each line, e.g. "1,2,3+4,5" (line 3 = phrases 3 and 4).
A line with "t0"/"t1" already set and "lock": true is left untouched."""
import json, sys, pathlib

proj = pathlib.Path(sys.argv[1]).resolve()
ph = json.load(open(proj / "phrases.json"))
P, dur = [list(p) for p in ph["phrases"]], ph["duration"]
lines = json.load(open(proj / "lyrics.json", encoding="utf-8"))
free = [i for i, l in enumerate(lines) if not l.get("lock")]

if "--map" in sys.argv:
    spec = sys.argv[sys.argv.index("--map") + 1].split(",")
    groups = [[int(x) - 1 for x in s.split("+")] for s in spec]
    segs = [[P[g[0]][0], P[g[-1]][1]] for g in groups]
else:
    segs = [p[:] for p in P]
    while len(segs) > len(free):          # merge the shortest phrase into its nearer neighbour
        k = min(range(len(segs)), key=lambda i: segs[i][1] - segs[i][0])
        if k == 0: j = 1
        elif k == len(segs) - 1: j = k - 1
        else: j = k - 1 if segs[k][0] - segs[k - 1][1] < segs[k + 1][0] - segs[k][1] else k + 1
        a, b = sorted((k, j)); segs[a] = [segs[a][0], segs[b][1]]; del segs[b]
    while len(segs) < len(free):          # split the longest phrase in half
        k = max(range(len(segs)), key=lambda i: segs[i][1] - segs[i][0])
        m = round((segs[k][0] + segs[k][1]) / 2, 2); segs[k:k + 1] = [[segs[k][0], m], [m, segs[k][1]]]
if len(segs) != len(free):
    sys.exit(f"--map gives {len(segs)} segments but there are {len(free)} lines")

starts = [s[0] for s in segs]
for n, (i, s) in enumerate(zip(free, segs)):
    nxt = starts[n + 1] - 0.2 if n + 1 < len(starts) else dur
    lines[i].update(t0=round(max(0, s[0] - 0.35), 2), t1=round(nxt, 2), fade=0.4)
json.dump(lines, open(proj / "lyrics.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, l in enumerate(lines, 1):
    print(f"{k:2d}  {l['t0']:6.2f} -> {l['t1']:6.2f}   {l.get('b', l.get('en', ''))[:50]}")
