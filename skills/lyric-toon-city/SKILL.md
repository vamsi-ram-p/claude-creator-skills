---
name: "lyric-toon-city"
description: "Make a Lyric Toon City song video, with stylized 3D cartoon characters in photo-real places that fit the song, Muse images and Muse animation, and handwritten lyrics synced in code. Use for /lyric-toon-city."
---

# Lyric Toon City

A 9:16 lyric reel in a "Space Jam" hybrid look. The characters are stylized 3D animation (Pixar-like). Everything around them looks like a real photograph. One scene per lyric line or pair of lines. The user makes the images and the animated clips free in **Muse** (Meta AI app) from a copy-paste prompt page. Claude does the story, the timing, the prompts and the final render in code.

First made for "One Love" by Blue (for an Instagram lyric page). The user approved that version, so keep its look unless they ask otherwise.

## What the user wants (keep to this)
- **The story comes from one of three sources, chosen by the user:** (a) the lyrics, (b) a video recording of the song (its music video or film scene), or (c) the user's own story. A style reference video (like the kite reel) only sets the animation look; never take its setting or culture. For example, an English pop song about city streets is set in US cities (New York, Brooklyn, Chicago), not in South India.
- **Cast:** original characters only, never real people, actors or band members. Build the cast the user asks for. For One Love they wanted **4 friends** (two guys, a girl and the love interest), with **no parents**.
- Images and animation are made free in Muse by the user. Don't spend Higgsfield or Runway credits unless they say yes to the cost.
- Lyrics must be in sync. Check timing with `tools/vocal_gaps.py` before the first render, not after.

## Step 1: Inputs
1. **Song MP3** (uploaded). YouTube can't be downloaded here.
2. **Lyric lines**, pasted by the user exactly as they should appear. Never write, finish or fetch lyrics yourself.
3. **Section:** default to the start up to the end of the first chorus (about 75 s).
4. **Story source:** ask which one in a single AskUserQuestion: "From the lyrics", "From a video of the song" (they upload a screen recording) or "My own story" (they type it). Accept any mix, for example their story set in the video's places.
5. **Font** (optional): the user's uploaded font. Otherwise use Permanent Marker. Get it with `npm pack @fontsource/permanent-marker`, then convert the latin-400 woff2 to ttf with fontTools (`TTFont(...).flavor=None; save`).
6. Give one copyright reminder: a commercial song on a monetised page can get a claim.

## Step 2: Timing (do this carefully)
Speech models can't be downloaded here (huggingface and other model hosts are blocked), so time the lines from the audio itself:
- Run `python tools/vocal_gaps.py song.mp3 80`. It lists breath gaps in the lead vocal. Add `--chart` to see the energy bars.
- Phrases fall on bars, about every 2.5 s at 96 bpm. A lyric line is one or two phrases. Find the chorus where the arrangement gets bigger, and look for single hard peaks right after a gap (the first word of each chorus line).
- Map the lines in order: a line starts about 0.1 s after the gap before it, and a scene cut sits about 0.1 s before the line.
- One Love's verified pattern: verse lines every about 5 s (two phrases), chorus lines every about 2.5 s with two lines per scene, and layered build-up vocals as the least certain part.
- Tell the user which part is least certain, and ask them to name any line that's still off with the time they hear it. Fix it in one pass.

## Step 3: Story and shot list
Write a table with these columns: # | time | lyric | scene. Use 12-16 scenes. Build the story from the chosen source:
- **Lyrics:** a small story that follows the words (a meeting, a loss, a comeback, a celebration with friends), set in real places the words suggest.
- **Video of the song:** unzip or copy it into its own folder. Pull frames with `ffmpeg -vf fps=1,scale=360:-1,tile=4x3` and read the contact sheets. Follow its story beats, places, mood and colour, scene by scene against the lyric times. Redraw everything with original stylized 3D characters; never draw the actors, singers or any real person, and keep no logos or on-screen text.
- **The user's story:** keep their beats, characters and places in their order. Spread them over the lyric lines so the emotional turns land on the matching words (sad beats on the quiet lines, the big moment on the chorus). Ask only if a beat is missing for a section.
Show the table, then build the prompt page without waiting. Changes are cheap.

## Step 4: Muse prompt page (an HTML artifact, published)
Start from `a prompts page you build (see the steps above)`. Replace the `STYLE`, `CAST`, `RULES`, `SHOTS` and `ANIM` arrays and the title text, and keep the layout and Copy buttons. It has two parts:
1. **Images:** a "Copy all" master prompt ("You are the painter for a short music video ... paint every shot S01 to Snn as its own separate image") plus one card per shot.
   - STYLE says that every PERSON is a stylized 3D animated character and every ENVIRONMENT is a real photograph of <place>, with matching light, real contact shadows and film grain. It also says never to make the people realistic or the background cartoon.
   - CAST gives each character a word-for-word description (hair, skin, exact outfit colours) and says to keep them identical in every image.
   - RULES: 9:16, top third open for lyrics, characters fully in frame in the lower two-thirds, nothing in front of them, no text or readable signs.
2. **Animate each image in Muse:** one story-beat prompt per shot (what the characters do, the emotion, small environment motion), plus shared rules: keep the same characters and style, keep the top clear, no warping or text, 9:16, about 5 s, steady camera. The user saves the clips as S01.mp4 to Snn.mp4 and uploads a zip.

## Step 5: Render the clips with lyrics
Unzip each upload into its own new folder. Muse clips come as 704×1248 at 24 fps, 5 s or 10 s long.
- Write `scenes.json` in the `tools/parallax_lyric.py` format, with these keys on each scene: `clip`, `clip_start` (0), `clip_speed`.
  - Speed: for a 10 s clip on a scene of about 5 s use 1.3. For a 5 s clip on a scene of about 2.5 s use 1.5. To fill a long intro or the final shot, slow it down (0.9 / 0.72). The last frame holds if a clip runs short.
- Lyrics: white `#fffaf0`, shadow `#140a06`, shadow_alpha 0.8, text_glow 7, size about 110, `pos [0.5, 0.11-0.14]`. Commas become line breaks. Chorus scenes carry two lines, the second at +2.5 s. `clip_lyric.py` darkens the top a little so the text reads over any shot.
- Transitions: `whip` into big changes (night, rain, a new location, the chorus), `dissolve` into tender beats and the finale, otherwise `cut`.
- Grade: `{"warmth":0.02,"vignette":0.22,"grain":0.008}`.
- Preview: `python tools/clip_lyric.py scenes.json --preview` (about 1 min). Pull two frames per scene into a contact sheet. Check that no text is cut off at the top edge and no text sits over faces, and move `pos` where needed.
- Full render: `python tools/clip_lyric.py scenes.json` (about 6 min for 75 s). Then re-encode: `ffmpeg -i out/clips.mp4 -c:v libx264 -preset veryfast -b:v 8M -maxrate 11M -bufsize 16M -pix_fmt yuv420p -c:a copy -movflags +faststart <Song>_LyricToonCity.mp4`.

## Fallback: still images only (no Muse animation yet)
Make a code-animated 2.5D version from the images:
1. `pip install "rembg[cpu]" opencv-python-headless`, then run `python tools/cut.py isnet-general-use` inside the project to cut the characters out into `mattes/`.
2. Check the cut-outs over magenta, and zero out any stray parts (lamp posts, railings).
3. Run `python tools/build_layers.py .` to make the foreground and background layers.
4. Render with `python tools/parallax_lyric.py scenes.json`, using bg depth 2.4, fg depth 1.0, aperture 7 and gentle push/slide/rise camera moves.

Explain plainly that this moves the camera and the depth layers, not the characters' bodies, and that Muse animation is what makes them act.

## Deliver
Send the MP4 with a short caption line and 3-5 hashtags. Say which lines' timing is least certain. Offer the next song.