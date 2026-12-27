---
name: lyric-layer-papercut-video
description: Make a paper-cut build-up song or verse video, where each scene assembles itself from full-width torn-paper bands (sky, far, middle, front, hero) with lyrics on paper strips. Use for /lyric-layer-papercut-video.
---

# Lyric Layer Papercut video

A scene builds itself like a theatre shadow-box: sky first, then full-width paper bands rise from the bottom one after another (far hills, middle, front ground), then the hero piece (god, character, sun, meteor) arrives last, while the lyric line drops in on a torn-paper strip. Reference: the Kyoto "Just 1 Prompt" reel. First approved video: Hanuman Chalisa chaupai 18 (child Hanuman leaps for the sun), 9:16.

The user makes the pictures in **Muse** by copy-pasting prompts (no paid generation credits: do not use Higgsfield, Runway or similar unless the user asks). Everything else runs here in code at no cost.

## The rule that makes it work

Every band runs **edge to edge** and is **solid all the way to the bottom of the frame**. Separate objects stuck on a background look like stickers. The user rejected that version. So:

- Each scene starts as ONE complete picture (`-FULL`).
- Every layer is an **edit of that same FULL picture**, so the layers line up.
- Bands keep only their layer, extended down to the bottom, with flat magenta above.
- Heroes keep only the figure on flat magenta.

## Workflow

### 1. Plan the scenes
One scene per verse or lyric line pair. Each scene: SKY, 2–3 bands (far, middle, front), 1–2 heroes. Ask the format once: 9:16 (Reels, default) or 16:9 (YouTube).

### 2. Write the Muse prompts
Use `references/muse_prompts.md`. Publish them as a page with a Copy button per prompt and a Copy all per song (the user likes this). The Copy all prompt must end by telling Muse to:
1. show every image in the chat as soon as it's made, labelled with its ID, and
2. zip all images of that song as `<Song>_paper.zip`, each named by ID (`HC18-FULL.png`, `HC18-SKY.png`, `HC18-B1.png`, `HC18-H1.png`…).

Never quote copyrighted lyrics in prompts; describe the picture. Old scriptures (Chalisa, stotrams) can be quoted.

### 3. Cut the layers
```
python3 scripts/cutout.py <unzipped folder> L 1080x1920 [--sky-paint-out X,Y,RX,RY]
```
Then Read `L/layers_sheet.jpg`. Typical Muse problems and fixes:
- **Sky still has the sun/moon painted in** → `--sky-paint-out` with its centre and radii (e.g. `540,384,670,384`) so the hero sun can rise separately.
- **Round hero cropped by the frame** → `mirror_whole()` in cutout.py (used in the template for the sun).
- **Muse rescaled a band** (its top edge sits higher or lower than in FULL) → give that band a downward shift in `BANDS` so the bands behind still show.
- **Hero has holes / missing cloth / purple shadow** → `hero()` already removes only edge-connected magenta plus Muse's purple drop shadow; do not go back to colour-keying the whole image (that cut Hanuman's red dhoti apart).
- **Background of a band is not pure magenta** (e.g. dull rose) → `band()` reads the colour from the top rows, so it still works.

### 4. Lay out and time it
Copy `scripts/scene_template.py` next to the layers as `scene.py`, set `PAPERCUT_SKILL` to this skill's `scripts` folder, edit CONFIG (size, duration, BANDS, LYRICS) and the scene-specific pieces. With audio, time each lyric card to its sung line (listen for the line starts with `ffmpeg -af silencedetect` or by ear from the user's notes) and finish the band build-up before the first line.

Timing that was approved (11 s, no audio yet): sky 0 s → bands 0.5 / 1.1 / 1.7 s → sun rises from behind the mountains 2.3 s → line 1 drops 3.2 s → hero leaps 3.7 s → line 2 rises from below 6.4 s → sun flare 8.6 s → fade out.

Rules for lyrics: the first line drops in from above, later lines **rise from below** so a card never slides across another. Devanagari needs Pillow with raqm (check `features.check('raqm')`) and `fonts/YatraOne.ttf`; the small transliteration line uses `fonts/Cinzel.ttf`.

### 5. Check, render, add sound
```
python3 scene.py still            # Read stills.jpg before rendering
python3 scene.py render song.mp3  # scene.mp4 and scene_audio.mp4
```
About 0.2 s a frame. Glows are cached in `engine.glow`; never blur a full frame with a large radius inside the frame loop (that made a render take 20+ minutes). For several scenes, render each to its own file and join them with the concat demuxer (`-c copy`), then add audio with `-c:v copy`.

Send the video with SendUserFile and say what happens when; ask for the audio if it's missing.

## Files
- `scripts/cutout.py`: Muse zip → SKY / bands / heroes (+ `paint_out`, `mirror_whole`), check sheet.
- `scripts/engine.py`: layer compositing, entries (`rise`, `drop`, `left`, `right`, `pop`, `fade`, `path`, `charge`), drift, flicker, particles (ember, snow, dust, star), light beams, cached glow, paper title cards, camera push with depth parallax.
- `scripts/scene_template.py`: the approved Hanuman Chalisa 18 scene as a template.
- `references/muse_prompts.md`: prompt wording for FULL, SKY, band and hero pieces.
- `fonts/`: Yatra One (Devanagari + Latin), Cinzel.
