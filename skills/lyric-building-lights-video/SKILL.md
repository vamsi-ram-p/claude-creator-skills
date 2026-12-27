---
name: lyric-building-lights-video
description: Make a Lyric Building Lights video - painted city towers whose window lights move with the song (Beat lights or Equalizer), one big serif word at a time in the sky. Use for /lyric-building-lights-video, or when the user picks "One word at a time" from the catalogue.
---

# Lyric Building Lights

A vertical (9:16) lyric reel for your page. It's listed in the catalogue as "One word at a time" and was cloned from the user's reference reel (catalogue example L034, the blue "Take Me To The Moon" city reel). The look is a moody painted city in one teal grade. One big word at a time sits in the empty sky: tall, narrow serif caps (Bodoni Moda squeezed to 56% width), pale grey-teal with a soft dark halo. The windows light up in time with the song.

The first videos were Makeba (Jain), then Dheema (Beat lights v13 and Equalizer v4, both approved).

## Two light options: ask which one (or both)
1. **Beat lights.** Lights switch on with the beat and **stay on**, building the city up. A vocal hook flashes with the singing.
2. **Equalizer.** The towers become equalizer bars driven by the music (each tower is a frequency band), the singing drives a gold bar, and the background towers flicker on every beat.

Both use the same two scenes: **1st image** (close tower) and **2nd image** (wide city). **Always use both images.** When an effect doesn't suit one of them, give that image a different effect instead of dropping it.

## What the user wants (learned)
- **Sync to the singing when there's a vocal hook, not to the music.** For a hook like "Dheema", put **one quick flash (about 0.1 s) at the start of each syllable**: one on "Dhee", one on "Maa". Don't flash before the word, and don't keep the lights on through the syllable. The hook word on screen and its flashes share the same note times.
- Find the note starts on the **Demucs vocal track** (`vocal_notes.py`). Beats and percussive hits are for the music-driven parts only.
- **Lights stay on** in Beat lights. Use the prominent windows, in **mixed colours** (warm amber plus pink, cyan, violet, red, lime). Place them **at random in the middle of the tower**, not in rows and not from the very bottom, with a **glow** so each new light is easy to see.
- **Background towers follow the same rule** as the front ones; they should never stay dark.
- In the wide city, a full flash must **not light the front towers completely**: light a random half (`strobe_frac` 0.5) so they match the background density.
- **Reels stay at about 30 s or less.** Build them from song sections (for example, a hook section first, then a verse part), cut on beats, and joined with ffmpeg concat.
- The user makes images in **Muse** (free) and wants all the prompts **in one .txt file**. Dense apartment towers (hundreds of windows) work much better than old houses. Use buildings, not village or temple scenes.
- **Measure the sync before sending:** read the light-on frames of the rendered video and compare them with the hit or note times (aim for over 90% within one frame). When a fix is asked for, change only that.

## Step 1: Inputs
From the request, ask only for what's missing: the song, the sections (start and end times), the lyrics for each section, the **audio file**, and the light option. YouTube links can't be downloaded (they're blocked), so ask for an mp3 or m4a.

## Step 2: Muse prompts (one .txt file, 4 images)
Two scenes, each as a dark version and a lit version. Make the lit version with **Muse's edit on the dark image**, so nothing moves between them. Proven prompts (the Dheema towers):
- **Close, dark:** "Moody digital painting, vertical 9:16. A huge, tall old apartment tower filling the right half of the frame, seen close and slightly from below, its facade a dense grid of hundreds of small square windows with tiny balconies, air-conditioner boxes, hanging laundry and plant pots. Behind it on the left, more tall packed apartment towers with rows and rows of small windows, fading into haze. The whole image is graded in one deep teal-blue tone, night, all windows dark. The top 35% is empty, soft overcast teal sky. Painterly brush texture, film grain, no text, no signs."
- **Close, lit (edit):** "Same image, nothing else changed: almost every window glowing, each a clear separate rectangle of warm yellow light. Keep the teal-blue grade, the sky, the buildings and the composition exactly the same."
- **Wide, dark:** a rooftop view over a dense city of tall packed apartment towers. A figure on the rooftop (the user added a boy sitting on the ledge) is welcome. The top third is empty sky, everything else as above.
- **Wide, lit (edit):** same as the close lit prompt.
- Add "each window lit separately, dark frames between windows" if Muse blends neighbouring windows together.

## Step 3: Audio analysis (per section)
```
pip install --break-system-packages librosa soundfile matplotlib opencv-python-headless pillow demucs scipy
pip install --break-system-packages torch torchaudio --index-url https://download.pytorch.org/whl/cpu
python3 scripts/analyze.py song.mp3 START DUR dir        # beats.json, hits.json, vocal_chart.png
ffmpeg -ss START-1 -t DUR+2 -i song.mp3 -ar 44100 dir/seg.wav
python3 -m demucs --two-stems=vocals -n htdemucs -o dir/sep dir/seg.wav   # ~4 min per 50 s on CPU
python3 scripts/align.py song.mp3 START DUR lyrics.txt dir                # words.json (word timing)
python3 scripts/vocal_notes.py dir/sep/htdemucs/seg/vocals.wav 1 DUR dir/notes.json   # sung note starts
python3 scripts/eq_features.py dir/sep/htdemucs/seg/no_vocals.wav dir/sep/htdemucs/seg/vocals.wav 1 DUR dir/eq.json   # Equalizer only
```
- The user has allowed the hosts these need: `download.pytorch.org`, `download-r2.pytorch.org`, `dl.fbaipublicfiles.com`. If one is refused, name it and ask the user to allow it in Settings → Capabilities.
- `align.py` (Meta MMS forced aligner) times words from romanized lyrics. **Check low-confidence words** (score < 0.3) and snap them to the vocal onsets. When you correct words by index, check that each fix landed on the right word.
- Stretched or melodic hooks (like the Dheema section at 3:19) don't align. For those, put the hook word on the phrase-start notes from `notes.json`, and set `dheema_pairs` = [word start, next note start] for each word.
- For a section starting at S inside a longer analysis, shift the beats, hits and words by −S (see `dheema_beat_2_main.json`).

## Step 4: Config (copy an example and edit)
Common keys: `audio`, `audio_start`, `duration`, `beats_file`, `hits_file`, `output`, `words` (`{t, word, size L|M|S, end?}`), `cuts` (`{t, scene}`), `big_words`, `glow` (0.8), `fade_in` and `fade_out` (0.03 at a join), and `scenes` (`name`, `dark`, `lit`, `text_x`, `text_y`, `text_max_w`: in the close tower the text sits left at x 0.225, max width 0.40).

**Beat lights** (`lights_mode: "build"`, examples `dheema_beat_*.json`):
- `light_phases` are time ranges, each with one rule:
  - `{"on": "beats", "per_hit": 3}`: lights per beat, staying on.
  - `{"per_hit": 1, "pairs": true}`: side-by-side pairs per musical hit.
  - `{"group": 3, "order": "bottom_up"}`: floors filling from the bottom.
  - `{"mode": "dheema"}`: one quick flash at each time in `dheema_pairs`.
  - `{"mode": "vocal"}`: lights follow the vocal loudness (`vocal_env_file`). This was rejected as a hook sync; don't use it for a hook.
- `resets`: times when all lights go dark. Use `[0]` to keep the lights on through a whole section.
- `light_colors`: the palette (`"warm"` keeps the painted colour).
- `min_light_area`: which windows count as prominent.
- Scene keys:
  - `light_region` `[x0, x1, y0, y1]`: the middle of the main tower.
  - `back_per_hit`: how many background-tower windows light per beat.
  - `base_frac`: the share of windows lit at the start (wide 0.33).
  - `strobe_frac`: the share lit by a flash (wide 0.5).
  - `light_order: "random"`.

**Equalizer** (`lights_mode: "eq"`, `eq_file`, examples `dheema_eq_*.json`):
- Wide city: `python3 scripts/towers.py dark.png lit.png > bars.json` suggests one bar per tower (bass on the left, treble on the right, with the nearest tall tower as the gold `vocal` bar). Check `towers_check.jpg` and fix any ranges by hand. Each bar fills from the bottom up to its band level, with fast attack and slow release, a white peak window, and a boost on each kick.
- Close tower: a single `{"src": "mix", "gradient": [...colours bottom→top]}` bar over the main tower works as **one big level meter**. The user found thin column bars on one tower weak.
- `bg_flicker: true` on both scenes: the small background-tower lights outside the bars flash in colour on every beat (`bg_frac` 0.45, `bg_decay` 0.2, `bg_max_area` 600 in the close scene).

## Step 5: Render, check, stitch
```
python3 scripts/render.py part.json stills 1.0 5.0 9.0    # look at frames first
python3 scripts/render.py part.json                       # about 1 minute per 15 s
ffmpeg -i part1.mp4 -i part2.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart out.mp4
```
Measure the sync (light-on frames against `notes.json`, hits or beats), and look at a contact sheet. Deliver `/mnt/user-data/outputs/<Song> - Lyric Building Lights vN.mp4` (or `- Equalizer Lights vN`) with SendUserFile. Number the versions, and say in a few lines what changed and what was measured.

## Files
- `scripts/render.py`: the renderer (all light modes, words, crossfades, glow, audio).
- `scripts/analyze.py`: beats, rhythmic hits and the vocal chart.
- `scripts/align.py`: automatic word timing (Demucs + MMS forced aligner).
- `scripts/vocal_notes.py`: sung note starts and the vocal loudness curve.
- `scripts/eq_features.py`: 16 band levels, vocal level and kicks for the Equalizer.
- `scripts/towers.py`: suggests equalizer bars from a painting pair.
- `examples/`: `makeba.json` (simple beat lights), `dheema_beat_1_intro.json` + `dheema_beat_2_main.json` (Beat lights, approved v13), `dheema_eq_1_intro.json` + `dheema_eq_2_main.json` (Equalizer, approved v4).
- `fonts/BodoniModa-500.ttf` (SIL Open Font License).
