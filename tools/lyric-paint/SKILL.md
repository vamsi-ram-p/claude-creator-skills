---
name: lyric-paint
description: Make a hand-painted lyric video for a song with the lyric-paint package (p5.brush scene that paints itself in, flickering lights, smoke and weather effects, lyrics in two scripts timed to the vocals with Demucs). Asks for the scene idea each time. Use for /lyric-paint or any request for a lyric video made in code.
---

# Lyric Paint

The package lives at `tools/lyric-paint` (in this repo) (Windows PC). Its README explains each tool.
Everything renders on the PC: no Higgsfield credits. The reference scene is `scenes/dark-room`.

**Where to run commands**
- In Claude Code opened in that folder: run them directly (PowerShell or bash).
- In Claude chat with the desktop app connected: use Desktop Commander `start_process` (Windows PowerShell) with
  `cd tools/lyric-paint. Long steps: poll with `read_process_output`.
- If neither is available: say so and stop. (The cloud workspace can't run Demucs.)

## Step 1: Popup (always first, ONE AskUserQuestion)
1. **Scene**: Describe my own idea (use Other) | Reuse a saved scene (list `scenes/`) | Use my own picture (picture mode) | Suggest 3 ideas from the song's mood
2. **Format**: 9:16 Reels/Shorts (1080x1920) | 16:9 YouTube (1920x1080) | 1:1 (1080x1080)
3. **Lyrics layout**: Telugu + English letters (Gurajada + Amatic SC) | One script only | Hindi + English | Other fonts (list `fonts/`)
4. **Atmosphere**: Dust in lamplight | Rain | Snow | Fireflies / petals / twinkling stars
Then ask in text for whatever is missing: the song file (or its path on the PC), the lyrics (the user pastes them;
never type song lyrics yourself), and how many seconds of intro music to hold before the painting starts (default 4).

## Step 2: Set up the project
- `projects/<slug>/` with: `song.<ext>` (copy the user's file), `project.json` {"scene": "<scene-slug>"},
  `render.json` {"hold": <intro seconds>, "paint": 6, "fps": 24},
  `lyrics.json` = [{"a": "<script-1 line>", "b": "<script-2 line>"}, ...] in sung order, repeats included.
- Optional `style.json` for fonts/colours: font_a, font_b (paths under fonts/), size_a, size_b, color_a, color_b,
  upper_b, spacing_b, glow. Missing Google fonts can be downloaded from
  `https://raw.githubusercontent.com/google/fonts/main/ofl/<family>/<File>.ttf` into `fonts/`.

## Step 3: Design the scene (skip if reusing a scene)
Create `scenes/<scene-slug>/scene.html` + `scene.json`, copying the structure of `scenes/dark-room`:
- `scene.html`: p5.js + p5.brush (`../../lib/p5.min.js`, `../../lib/p5.brush.js`), `createCanvas(W, H, WEBGL)`,
  `translate(-W/2, -H/2)`, a fixed `randomSeed`/`brush.seed`, and layers drawn in order inside
  `if (STAGE >= k) { ... }` blocks: background washes → sky/window → ground → main objects → characters
  (as silhouettes) → light sources → small details. 5-8 stages. The painting appears stage by stage in the video.
- p5.brush tips: fill opacity is 0-255. Repeat `brush.fill(c, 255)` + shape 2-3 times for solid silhouettes.
  Use `brush.fillBleed(0.03-0.3)` for watercolour edges, `brush.set("charcoal"|"2B"|"HB"|"marker"|"pen", color, weight)`
  for lines, `brush.polygon([[x,y],...])`, `brush.rect`, `brush.circle`, `brush.hatch(dist, angle)` for shading.
  Keep the bottom ~20% of the frame calm and dark (or plain) for the lyrics.
- Characters: silhouettes or simple shapes only (p5.brush can't paint faces). Keep real people, deities' faces
  and brand logos out; draw symbolic shapes instead.
- `scene.json`: size, stages, plus effects: `lamps` (flickering warm lights, `from_stage` = the stage that draws them),
  `glows` (moon/sky/neon), `smoke` (cigarette/incense/tea steam, `ember`), `particles`
  {type: dust|rain|snow|fireflies|petals|stars|none}, `push` (slow camera move towards x,y), `vignette`, `lyrics.y`
  (top of the lyric band, about 79% of the height).
- Render only the last stage first (`python tools/render_stages.py scenes/<slug>` then show `stages/stageN.png`)
  and get the user's OK on the look before the full render. Adjust and re-render if they want changes.
- **Picture mode** (the user's own image, e.g. the Instagram "still painting + lyrics" style): scene.json with
  `"stages": 1`, put the image (resized/cropped to the format) as `stages/stage1.png` in the project and run make.py
  with `--skip-stages`. Effects are optional (often just `vignette`, maybe `particles`).

## Step 4: Time the lyrics to the vocals
`python tools/make.py projects/<slug> --preview` runs: stages → Demucs vocals (`phrases.json`) → `timing.py` →
lyric images → a ~16 s preview. Then:
- Show the table that timing.py printed (line #, start → end, line). If there are more phrases than lines, or a long
  phrase holds two lines, fix it with `--map`, e.g. `--map 1,2,3+4,5,...` (phrases 3 and 4 form line 3), or edit
  lyrics.json by hand and set `"lock_timing": true` in project.json.
- Lines that aren't actually sung in the clip must be removed from lyrics.json (ask the user if unsure).
- The first vocal usually starts after the intro; check that `hold` matches the music before the singing.

## Step 5: Full render + deliver
`python tools/make.py projects/<slug> --skip-stages --skip-vocals` → `projects/<slug>/video.mp4`
(roughly 7-8 minutes for a 1-minute song on this Surface). Show 2-3 frames from it, give the path, and ask the user to
report any line that's off ("line 5 starts at 0:21"). Fix by editing lyrics.json t0/t1 + lock_timing, and re-run with
`--skip-stages --skip-vocals`.

## Rules
- The lyrics come from the user. Never write or transcribe song lyrics yourself.
- For commercial songs, remind the user once that platforms may flag the audio.
- Keep chat short: one line per step; the files hold the details.
