---
name: stereo-3d-video
description: Make a "3D without glasses" vertical video - two side-by-side views of a scene, one per eye, that pop into real depth when viewed the parallel way, with an animated how-to-see-it tutorial, optional song or sloka audio and synced Telugu/English lyrics. Use for /stereo-3d-video, or when the user wants a 3D illusion, stereogram or no-glasses 3D reel.
---

# stereo-3d-video

Builds a 1080x1920 parallel-view stereo reel: the top half shows the same scene twice (left eye on the left, right eye on the right), the bottom half carries a step-by-step "how to see it" tutorial with progress bars, then lyrics, captions and an end card. Everything is rendered in code by `scripts/stereo.py`; it costs no generation credits unless a picture is generated with Higgsfield.

How the illusion works: each eye's view moves near things sideways by a different amount (disparity). When the viewer holds the phone a forearm away and looks "through" the screen, the two pictures slide together into a middle picture with depth. Nearer = more disparity.

## 1. Ask for the inputs first (one popup)

Before any work, ask with AskUserQuestion (or in plain text if it is unavailable):

1. **Scene idea**: what the 3D world shows (e.g. Shiva meditating on Kailash, Hanuman flying over the ocean, Krishna under a kadamba tree, a temple gopuram at dawn, space). Offer 3-4 ideas fitting the channel, the user can type their own.
2. **Picture source**: (a) generate a painting with Higgsfield (costs credits; quote with the cost tool first), (b) the user's own picture, (c) separate layer PNGs they already have (e.g. from the lyric-parallax skill), (d) drawn in code (abstract/space scenes only).
3. **Audio**: a song, sloka or music file plus start/end time, or none.
4. **Text**: tutorial language (English, Telugu or both), lyrics (only text the user supplies; never type song lyrics yourself), end-card line (e.g. "Follow for a new 3D world every day").
5. **Length** if there is no audio (default 15 s).

## 2. Get the picture and its depth

The engine has two modes; pick by what the user has.

**Depth-map mode (best for a single painting)** - `image` + `depth` in scene.json.
- Picture: portrait, at least 1100x1800, one clear subject, strong foreground/midground/background separation (a framing branch, rocks or petals in front help the pop). Higgsfield prompt hint: "vertical painting, deep layered composition, clear foreground elements, distant background, soft atmosphere, no text".
- Depth map (white = near): run `python scripts/depth.py picture.png depth.png` on the user's PC (Depth Anything V2 Small; `pip install transformers torch pillow` once, the model downloads from Hugging Face on first run). The cloud workspace usually cannot reach Hugging Face, so do this step on the PC through its native shell. If the map looks inverted (sky white), set `"depth_invert": true`.

**Layers mode (cleanest edges)** - `layers` in scene.json, back to front, each a full-frame PNG with transparency and a `depth` from 0 (far) to 1 (nearest). Layers made by the lyric-parallax skill work directly. A layer may carry `"move": [dx, dy]` (pixels over the clip) for its own drift.

## 3. Write scene.json

Put the pictures, audio and fonts in a project folder, e.g. `claude/stereo/<name>/`.

```json
{
  "name": "kailash_3d",
  "image": "kailash.png", "depth": "kailash_depth.png",
  "audio": "om_namah_shivaya.mp3", "audio_start": 12.0, "duration": 30,
  "camera": {"push": 0.10, "sway": 6, "drift": [0, 0]},
  "max_disparity": 23,
  "particles": {"kind": "petals", "count": 40, "depth_min": 0.5, "depth_max": 1.0},
  "tutorial": [
    {"text": "This video is in 3D.\nNo glasses needed", "dur": 3},
    {"text": "Hold the phone a forearm away", "dur": 3},
    {"text": "Look through the screen, far behind it", "dur": 3.5},
    {"text": "The two pictures slide together.\nThe middle one is 3D", "dur": 3.5}
  ],
  "lyrics": [{"a": "<Telugu line from the user>", "b": "<transliteration>", "t0": 14.2, "t1": 18.0}],
  "cards": [{"text": "Still not working? Don't cross your eyes", "t0": 13.5, "t1": 16, "y": 1250}],
  "end_card": {"text": "Follow for a new 3D world every day", "dur": 3},
  "fonts": {"ui": "fonts/Mallanna-Regular.ttf", "lyrics": "fonts/Gurajada-Regular.ttf"},
  "colors": {"accent": [120, 220, 220], "lyrics": [255, 214, 140]}
}
```

Fields: `duration` (defaults to the audio length after `audio_start`), `fps` (30), `camera.push` (zoom amount; near things grow more), `camera.sway` (gentle side-to-side px), `camera.drift` ([x, y] px over the clip), `max_disparity` (px for depth 1; default 4.5% of panel width), `depth_gamma`, `depth_blur`, `particles.kind` = petals | snow | embers | fireflies | diyas | stars, optional `color` [R,G,B]; `tutorial` (list, or false to hide), `tutorial_title`, `lyrics` with `a` (main line), optional `b` (second line), `t0`/`t1` seconds; `lyrics_y`, `lyrics_size`; `cards` free captions; `panel_top`, `panel_height`, `gap`.

### Big-panel, one-line, looping layout (recommended for reels)

```json
"duration": 10, "loop": true, "loops": 3,
"margin": 15, "gap": 16, "panel_top": 120, "panel_height": 1420,
"text_style": "line", "line_y": 1625, "line_size": 44,
"tutorial": [{"text": "This video is in 3D. No glasses needed", "dur": 2.5},
             {"text": "Hold the phone a forearm away", "dur": 2.5},
             {"text": "Relax your eyes, look through the screen", "dur": 3}],
"end_card": {"text": "Follow for a new 3D world every day", "dur": 2}
```

`loop: true` makes the camera ease in and back out and the particles fade through whole lifetimes, so the last frame matches the first and Instagram/YouTube replays it with no jump. `duration` is one loop; `loops` repeats it in the file. `text_style: "line"` shows one single-line caption at a time under the panels, cycling through the tutorial lines and the end card (make their durations add up to `duration` so the text loops too); lyrics in this mode sit above the panels (`lyrics_y`). `pad` (share of panel width kept as margin for camera moves, default 0.06 for depth mode, 0.18 for layers).

Why not 16:9: for the parallel method the two picture centres must be closer than the viewer's eyes (about 6 cm). On a phone held upright each panel is about 3.5 cm wide, which works. A 16:9 landscape frame puts them about 7 cm apart on a phone and much more on a TV or laptop, so most people can no longer merge them. Keep reels vertical; make panels taller, not wider.

Fonts: for Telugu use a Telugu font file (Gurajada, Mallanna, Ramabhadra, NTR from Google Fonts, or `C:\Windows\Fonts\Nirmala.ttf`). Telugu and Hindi are shaped correctly: the script uses Pillow's RAQM layout when available and otherwise renders the text in headless Chrome/Edge.

Lyric timing: for a song, separate the vocals and find the sung phrases first (the lyric-paint package's `vocals.py` + `timing.py` with Demucs, if installed), then map the user's lines onto those phrases. Whisper does not work on songs. Never add a line the song does not sing.

## 4. Render and check

```
python scripts/stereo.py <project>/scene.json --still 6      # PNG of one frame
python scripts/stereo.py <project>/scene.json --preview      # quick 12 fps low-quality video
python scripts/stereo.py <project>/scene.json                # final <project>/out/<name>.mp4
```

Needs Python 3 with numpy, opencv-python and pillow, and ffmpeg on PATH. Look at 2-3 stills before the final render (start, middle, end) and check: the two panels differ only by small sideways shifts; nothing important is cut by a panel's left or right edge; text is inside the bottom area and not overlapping; Telugu letters are joined correctly.

## Multi-scene stories (`scripts/sequence.py`)

For a story told across several pictures (e.g. Krishna teaching → Maha Vishnu → Arjuna in awe), write `sequence.json` and run `python scripts/sequence.py <project>/sequence.json [--still S]`. Each scene is a picture + depth map with its own camera, particles and extras; scenes join with a crossfade (`"in": "fade"`) or a golden light bloom (`"in": "flash"`), and the whole reel loops back to the first scene.

```json
{"name": "maha_vishnu_3d", "loop": true, "transition": 1.2, "flash_strength": 0.85,
 "panel_top": 140, "panel_height": 1340, "margin": 15, "gap": 16,
 "fonts": {"line": "fonts/TiroDevanagariSanskrit-Regular.ttf"},
 "hint": {"text": "3D  ·  relax your eyes and look through the screen", "size": 30},
 "scenes": [
  {"image": "a.png", "depth": "a-depth.png", "focus": [1.0, 0.5], "dur": 6, "in": "fade",
   "camera": {"push": 0.06, "sway": 4},
   "particles": {"kind": "embers", "count": 30, "color": [255, 200, 120]}},
  {"image": "b.png", "depth": "b-depth.png", "focus": [0.0, 0.5], "dur": 9, "in": "flash",
   "radiance": {"center": [0.44, 0.10], "radius": 0.45, "strength": 0.6, "depth": 0.55, "rays": 20},
   "title": {"text": "SRI MAHA\nVISHNU", "font": "fonts/CinzelDecorative-Bold.ttf", "size": 54,
             "t0": 1.6, "slide": 1.8, "x": 0.64, "y": 0.625, "depth": 0.9,
             "color": [255, 226, 150], "glow_color": [120, 60, 10], "glow": 1.4}}
 ],
 "text_track": [{"text": "<line>", "t0": 0.3, "t1": 2.9, "size": 46}]}
```

- `focus` [x, y] (0..1) picks which part of a wider picture the tall panel keeps; check that the main figures stay inside.
- `radiance` is a pulsing halo with slowly turning rays around a point of the panel (a deity's head).
- `title` slides up from the bottom of the panel into (`x`, `y`) and floats at `depth`; put it in an empty, calm area (mist, sky) and away from faces and hands. Use a bold font: thin fonts vanish on busy paintings.
- `text_track` is the one-line caption under the panels, with times on the whole reel (`t0`/`t1`); sloka lines in Devanagari need a Devanagari font (e.g. Tiro Devanagari Sanskrit), and transliteration with diacritics needs a font that has them (Tiro Devanagari Sanskrit does).
- `audio` / `audio_start` add a chant or song; `loops` repeats the reel inside the file.

Depth maps without the PC: `scripts/depth_onnx.py` runs Depth Anything V2 Small as ONNX (pip install onnxruntime; model file depth_anything_v2_vits.onnx from the fabio-sim/Depth-Anything-ONNX GitHub release v2.0.0, ~100 MB, input fixed at 518x518).

## Comfort rules (break these and the 3D fails or hurts)

- Keep `max_disparity` at or below about 5% of the panel width (about 25 px). More looks deeper but splits into double images.
- Slow camera only: push 0.05-0.15, sway under 10 px. No cuts inside the 3D part; change scenes with a fade to black.
- The nearest things should sit low or in the middle of the frame, not sliced by the side edges.
- Keep both panels the same size, same brightness, and the gap small (20 px), so the centres stay closer than the viewer's eyes.
- Show the tutorial in the first 10-15 seconds; most viewers need it the first time.

## Deliver

Send the MP4, and say in one line which parts came from code and which used credits. Offer one next step, such as a Telugu tutorial version or a series of 3D scenes for the channel.
