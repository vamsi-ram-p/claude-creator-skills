---
name: "song-video-me"
description: "Generate a lo-fi/anime video for a song starring the user's own animated avatar (saved in the song-video kit), in one of their styles: a looping visualizer or a beat-synced music video. Use for /song-video-me."
---

# Song Video: Me (animated avatar)

## Step 0: Load the kit
Read `song-video-kit` for the avatar card, the avatar reference element/media_ids, the style cards and the folder_id. If the avatar is missing, tell the user to run /song-style-setup, or offer to take one avatar image now and register it the same way.

## Step 1: Popup for inputs (always, before any work)
ONE AskUserQuestion popup:
1. **Song source**: Upload audio | Paste lyrics + mood | Both
2. **Style**: the kit's style cards (top 3 + "Other") | Pick for me from the mood
3. **Mode**: Loop visualizer (1 scene, cheapest) | Music video (6-15 scenes)
4. **Outfit / vibe**: My usual look from the kit | Match the song (e.g. rain jacket for a monsoon song) | Let me describe it
Then ask in text for the audio/lyrics if they weren't attached.

## Step 2: Understand the song + sync the lyrics to the vocals
Use the lyric-paint package on the user's PC (`tools/lyric-paint` (in this repo)). Run it in Claude Code opened there, or with Desktop Commander `start_process` from chat. The cloud workspace can't run Demucs.
1. Make `projects/<slug>/` with `song.<ext>` (the user's audio) and `lyrics.json` = [{"a": "<script-1 line>", "b": "<script-2 line>"}, ...] in sung order, repeats included, from the lyrics the user pasted (never write song lyrics yourself). For 16:9 output also add `scene.json` {"size": [1920, 1080]}.
2. `python tools/vocals.py projects/<slug>`: Demucs separates the vocals and writes `phrases.json` (start/end of every sung phrase). The first phrase start is where the intro music ends.
3. `python tools/timing.py projects/<slug>`. Add `--map 1,2,3+4,...` when phrases and lines don't match 1:1 (a long breath holding two lines, or two short bursts forming one line). Show the printed table and remove lines that aren't actually sung in the clip.
4. Use these timings for everything: shot cuts land ~0.3 s before each line starts, the intro (before the first phrase) gets an establishing wide shot of the avatar with no lyrics, and close-ups go on the most emotional lines.
- Also note the duration (ffprobe) and write a 3-line "song read": mood, tempo, key images from the lyrics.
- No audio file (lyrics only)? Skip 2-3, spread lines evenly, and say the sync is approximate.

## Step 3: Plan
- Loop: one scene of the avatar in the chosen style, with 2-3 subtle motions; a seamless 5-10s loop.
- Music video: a shot list timed to the sections. Mix wide shots (the avatar small in a big landscape, like the lake and bike references), mediums and a few close-ups on emotional lines. Include back-view and profile shots; they keep the likeness safer and match the user's style.
| # | Start-End | Lyric/section | Scene + avatar action | Camera | Lighting | Transition |

## Step 4: Generate (Higgsfield)
1. Keyframes: for each distinct scene, `generate_image` with the avatar reference element / media_ids as the character reference + the avatar card text + the style suffix. Check the likeness on the first keyframe; if it's off, regenerate once with a stronger avatar description before continuing.
2. **Cost quote** for keyframes + videos (`get_cost:true`) → wait for the user's yes.
3. Image-to-video with the keyframes as start images: `generate_video` (loop) or `generate_video_batch` (music video), `aspect_ratio` from the kit.
4. `jobs_wait` → one `show_generation_by_ids`.

## Step 5: Assemble
The `video-montage` workflow, or local ffmpeg as a fallback, cutting on the phrase starts from Step 2, with the uploaded song as the soundtrack.
**Lyrics on screen** (if the user wants them): `python tools/render_lyrics.py projects/<slug>` makes one transparent PNG per line with Chrome (correct Telugu/Hindi shaping; fonts and colours via `style.json`). Overlay them on the assembled video with ffmpeg: one `-loop 1 -i lyric_png/lineNNN.png` input per line, `format=rgba,fade=in:st=t0:d=0.4:alpha=1,fade=out:st=t1-0.4:d=0.4:alpha=1`, then `overlay=0:<band_y>:enable='between(t,t0,t1)'` (band_y about 79% of the height). Don't use drawtext or .ass subtitles for Telugu; the letters break on Windows.

## Output
The final video, plus a title, description and tags.

## Rules
- Use only the user's own likeness, from their kit or their uploads. Never put anyone else's real face in.
- Song must be own/licensed; one reminder about copyright claims if it's commercial.
- Never generate before cost approval.