---
name: one-word-lyric-video
description: Make a "One word at a time" lyric video - a moody painted city in one colour grade, one big tall serif word per beat in the empty sky, and window lights switching on and off to the beat. Use for /one-word-lyric-video, or when the user picks "One word at a time" from the catalogue.
---

# One word at a time

A vertical (9:16) lyric video for your page, cloned from the user's reference reel (catalogue example L034, the blue "Take Me To The Moon" city reel). First made for Makeba (Jain), 0:33–0:58.

What's on screen:
- **One painted, moody scene**, graded in a single colour (deep teal-blue by default), with warm windows. The top 35–40% is empty sky.
- **One word at a time** in that sky: tall, narrow serif caps (Bodoni Moda squeezed to 56% width), pale grey-teal with a soft dark halo. Hook words are big, short words are small.
- **Lights to the beat**: every window that is lit in the "lit" painting is its own light. The lights blink on and off on the beats, more come on with each sung word, and most of the city lights up on the hook words.
- **Two scenes** (close and wide) take turns with a 0.35 s crossfade every line or two. That is the catalogue's "Simple crossfade".

## What the user wants (learned)
- **Match the catalogue example exactly.** When the request comes from the catalogue, open the example clip (clips/s04.mp4) and copy its look. Don't invent a different look (the first Makeba prompt drifted to an African-poster look and was rejected).
- The user makes images in **Muse** (free) from copy-paste prompts. Give each prompt in its own code block so it can be copied on the phone. Don't spend credits.
- The lights going on and off to the beat are part of the style, done in code.
- Deliver the video in chat **and** to a `~/Downloads/<song>-lyric/` folder on the computer when the laptop is connected.

## Step 1: Inputs
From the request (ask only for what's missing): the song, start and end times, the lyrics for that part, and the **audio file**. YouTube and YouTube Music links can't be downloaded from the workspace or the laptop's Claude shell (both are blocked), so ask for an mp3/m4a, attached in chat or dropped in `~/Downloads/<song>-lyric/`.

## Step 2: Muse prompts (4 images)
Two scenes, each as a dark version and a lit version. The lit version is made with **Muse's edit on the dark image**, so nothing moves. Adapt the place and the small figure to the song (Makeba: a tiny woman dancing on a balcony). Keep the grade, the empty sky and "no text".

1. Close, dark:
```
Moody digital painting, vertical 9:16. A tall, narrow, old balconied apartment block on the right edge of the frame, <tiny figure doing something from the song> on one balcony. Misty rooftops and rows of old apartment buildings fade into haze below and behind. The whole image is graded in one deep teal-blue tone, all windows dark except two or three faint ones. The top 40% is empty, soft overcast teal sky. Painterly brush texture, film grain, no text.
```
2. Close, lit (edit of 1):
```
Same image, nothing else changed: many windows glowing warm yellow and amber, a few glowing red, street lights on in the haze below. Keep the teal-blue grade, the sky and the composition exactly the same.
```
3. Wide, dark:
```
Moody digital painting, vertical 9:16, same style and deep teal-blue grade. A wider view from a rooftop over a cluster of old apartment blocks, one building tinted green, endless hazy city stretching behind. All windows dark except two or three faint ones. The top third is empty, soft overcast teal sky. Painterly brush texture, film grain, no text.
```
4. Wide, lit (edit of 3):
```
Same image, nothing else changed: many windows glowing warm yellow and amber, a few glowing red. Keep the teal-blue grade, the sky and the composition exactly the same.
```
For a different mood, change only the grade (e.g. deep crimson-red) in all four, and set `text_rgb`/`shadow_rgb` to match.

## Step 3: Timing
```
pip install --break-system-packages librosa soundfile matplotlib opencv-python-headless pillow
python3 scripts/analyze.py song.mp3 <start_s> <duration_s> <workdir>
```
This writes `clip.wav`, `beats.json` (the lights use it) and `vocal_chart.png`. Speech-to-text models can't be downloaded here (Hugging Face is blocked), so the words are timed from the chart:
- Red dots are the sung pitch, the blue line is voice loudness, green lines are vocal onsets, dashed lines are beats. Each held pitch run is a syllable.
- A repeated chorus repeats its pitch shape. Find the repeat offset (Makeba: +8.25 s) and use it to place the second chorus, then check each word against its own onset.
- When the given lyrics are shorter than the cut (the chorus is sung twice), repeat them, and say so.
- Very fast words go together ("CAN I GET A"). Aim for words that stay up for 0.25 s or more.
- **This timing is a best guess. Say so in the delivery message and ask the user to name any word that lands early or late**, then shift it and render again. (A guessed timing was rejected once on another style, so be honest about it.)

## Step 4: Config and render
Copy `examples/makeba.json` next to the files and edit it:
- `audio`, `audio_start`, `duration`, `beats_file`, `output`
- `scenes`: `name`, `dark`, `lit`, `text_x` (0.355 when a building fills the right side, 0.5 for open sky)
- `cuts`: `{t, scene}`. Switch scenes on line starts, every 2–4 s.
- `words`: `{t, word, size: L|M|S, end?}`. L for hooks and long held words, S for short ones. Give `end` before an instrumental gap.
- `big_words`: the words where most of the city lights up.
- `light_levels`: optional ramps, e.g. the lights build up through an instrumental part.

Check a few frames first, then render once:
```
python3 scripts/render.py config.json stills 9.6 12.0 15.4
python3 scripts/render.py config.json
```
Look at the stills, and at a contact sheet of the finished video (`fps=1.2,tile=10x3`). Words must not cover the building, and must read over a pale sky. A 25 s video renders in about 40 s.

## Step 5: Deliver
Copy to `/mnt/user-data/outputs/<Song> - One word at a time.mp4` and send with SendUserFile. If the laptop is connected, also write it to `~/Downloads/<song>-lyric/` with device_commit_files. Reply in a few lines: what's in it, the honest note on timing, and any gaps (like a long instrumental with no words, where you can offer to add the title).

## Files
- `scripts/render.py`: the renderer (lights, words, crossfades, audio).
- `scripts/analyze.py`: cuts the audio, finds the beats, draws the vocal chart.
- `fonts/BodoniModa-500.ttf`: the word font (SIL Open Font License, `fonts/OFL.txt`).
- `examples/makeba.json`: the Makeba config, with real word times.
