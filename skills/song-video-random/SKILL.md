---
name: "song-video-random"
description: "Generate a lo-fi/anime video for a song featuring random (non-user) characters in one of the saved styles: a looping visualizer or a beat-synced music video. Use for /song-video-random."
---

# Song Video: Random Characters

## Step 0: Load the kit
Read `song-video-kit` (memory `/areas/song-video-kit.md` or `song-video-kit.md`). If it's missing, tell the user to run /song-style-setup first. If they'd rather skip setup, use the default style cards from that skill.

## Step 1: Popup for inputs (always, before any work)
ONE AskUserQuestion popup with up to 4 questions:
1. **Song source**: Upload audio file | Paste lyrics + describe the mood | Lyrics + audio both
2. **Style**: the style cards from the kit (top 3 as options + "Other" for the rest) | "Pick for me from the song's mood"
3. **Mode**: Loop visualizer (1 scene, cheapest) | Music video (6-15 scenes cut to the beat)
4. **Character**: Girl | Boy | Let you decide (a random character that suits the lyrics)
Then, in plain text, ask for the audio file and/or lyrics if they weren't attached. Also ask for the aspect ratio only if the kit has none (default 9:16).

## Step 2: Understand the song + sync the lyrics to the vocals
Use the lyric-paint package on the user's PC (`tools/lyric-paint` (in this repo)). Run it in Claude Code opened there, or with Desktop Commander `start_process` from chat. The cloud workspace can't run Demucs.
1. Make `projects/<slug>/` with `song.<ext>` (the user's audio) and `lyrics.json` = [{"a": "<script-1 line>", "b": "<script-2 line>"}, ...] in sung order, repeats included, from the lyrics the user pasted (never write song lyrics yourself). For 16:9 output also add `scene.json` {"size": [1920, 1080]}.
2. `python tools/vocals.py projects/<slug>`: Demucs separates the vocals and writes `phrases.json` (start/end of every sung phrase). The first phrase start is where the intro music ends.
3. `python tools/timing.py projects/<slug>`. Add `--map 1,2,3+4,...` when phrases and lines don't match 1:1 (a long breath holding two lines, or two short bursts forming one line). Show the printed table and remove lines that aren't actually sung in the clip.
4. Use these timings for everything: shot cuts land ~0.3 s before each line starts, the intro (before the first phrase) gets an establishing shot with no lyrics, and the chorus or longest phrases get the strongest shots.
- Also note the duration (ffprobe) and write a 3-line "song read": mood, tempo, key images from the lyrics.
- No audio file (lyrics only)? Skip 2-3, spread lines evenly, and say the sync is approximate.

## Step 3: Plan
- **Loop mode**: one scene in the chosen style. Character design (one line), the setting, and 2-3 subtle motions (hair in wind, rain, stars, water, lantern flicker). Make the loop seamless, 5-10s, repeated to the song length.
- **Music video mode**: shot list timed to the sections:
| # | Start-End | Lyric/section | Scene + action | Camera | Lighting | Transition |
The chorus gets the most striking visuals; transitions land on beats; keep the same character design in every shot.
Show the plan and continue unless the user changes it.

## Step 4: Generate (Higgsfield)
1. Use the folder_id from the kit (or `get_preferences`).
2. Make a character keyframe first with `generate_image` (style suffix + character line) so every shot reuses its job_id as the reference image. This keeps the character consistent.
3. Model: `seedance_2_5` for single shots or `kling3_0` for multi-shot; check with `models_explore(action:'recommend')` for image-to-video.
4. **Cost quote**: `get_cost:true` for the keyframe + all shots. Tell the user the total and wait for a yes.
5. Loop: one `generate_video` (the keyframe as start image, motion-only prompt, "seamless loop, static camera"). Music video: one `generate_video_batch`.
6. `jobs_wait` → one `show_generation_by_ids`.

## Step 5: Assemble with the song
Upload the audio (`media_upload`). Load `get_workflow_instructions` with `workflow:"video-montage"` and follow it: loop or cut the clips to the song length, cut on the phrase starts from Step 2, and put the song on as the soundtrack.
**Lyrics on screen** (if the user wants them): `python tools/render_lyrics.py projects/<slug>` makes one transparent PNG per line with Chrome (correct Telugu/Hindi shaping; fonts and colours via `style.json`). Overlay them on the assembled video with ffmpeg: one `-loop 1 -i lyric_png/lineNNN.png` input per line, `format=rgba,fade=in:st=t0:d=0.4:alpha=1,fade=out:st=t1-0.4:d=0.4:alpha=1`, then `overlay=0:<band_y>:enable='between(t,t0,t1)'` (band_y about 79% of the height). Don't use drawtext or .ass subtitles for Telugu; the letters break on Windows.
If assembly there isn't possible, do it locally with ffmpeg (`-stream_loop` for loops, concat + crossfades for cuts, `-shortest` with the audio) and send the MP4 with SendUserFile.

## Output
The final video, plus a suggested YouTube/Instagram title, a description and 5 tags.

## Rules
- Random characters must be fictional: no real or famous people, no copyrighted characters.
- The song must be the user's own or licensed. If it's a commercial track, remind them once about copyright claims on upload.
- Never generate before the cost is approved.