---
name: "song-video-duo"
description: "Make a song video of two characters listening together (the user's avatar plus someone, or two random characters), as a still picture with lyrics on top or as an animated/music-video version. Use for /song-video-duo."
---

# Song Video: Duo Listening

Two characters sharing the song: one earbud each, headphones on a rooftop, a train window seat, a bike ride in the rain, a hammock under the stars.

## Step 0: Load the kit
Read `song-video-kit` (style cards, avatar card/reference, folder_id). If it's missing, suggest /song-style-setup, or continue with the default styles if the duo is two random characters.

## Step 1: Popup for inputs (always, before any work)
ONE AskUserQuestion popup:
1. **Format**:
   - Static picture + lyrics on top (cheapest: one image, lyrics appear in sync)
   - Living picture + lyrics (one scene with subtle motion, looped)
   - Music video (6-15 duo scenes cut to the beat)
2. **Who's the duo?**: Me + a random partner | Me + a friend (I'll describe them) | Two random characters
3. **Song source**: Upload audio | Lyrics + mood | Both
4. **Duo scene**: Sharing earbuds on a rooftop at night | Train window at sunset | Rainy bike stop under a tree | Pick for me from the lyrics
Then ask in text for: the audio/lyrics if they're missing, a style if it isn't obvious (offer the kit's style cards), and timestamped lyrics (.lrc or "mm:ss line") if the user has them, for the lyric formats.

## Step 2: Understand the song + sync the lyrics to the vocals
Use the lyric-paint package on the user's PC (`tools/lyric-paint` (in this repo)). Run it in Claude Code opened there, or with Desktop Commander `start_process` from chat. The cloud workspace can't run Demucs.
1. Make `projects/<slug>/` with `song.<ext>` (the user's audio) and `lyrics.json` = [{"a": "<script-1 line>", "b": "<script-2 line>"}, ...] in sung order, repeats included, from the lyrics the user pasted (never write song lyrics yourself). For 16:9 output also add `scene.json` {"size": [1920, 1080]}.
2. `python tools/vocals.py projects/<slug>`: Demucs separates the vocals and writes `phrases.json` (start/end of every sung phrase). The first phrase start is where the intro music ends; hold the picture without lyrics until then.
3. `python tools/timing.py projects/<slug>`. Add `--map 1,2,3+4,...` when phrases and lines don't match 1:1 (a long breath holding two lines, or two short bursts forming one line). Show the printed table and remove lines that aren't actually sung in the clip. If the user gave their own timestamps, use those instead and set `"lock": true` on those lines.
4. For the music-video format, cut scenes ~0.3 s before each line starts.
- Also note the duration (ffprobe) and the lyric imagery for the scene choice.
- No audio file (lyrics only)? Skip 2-3, spread lines evenly, and say the sync is approximate.

## Step 3: Plan
- **Static + lyrics**: one composition with room at the TOP for lyrics (the sky or a calm area takes the upper ~30%). Lyric style: a clean rounded font, white with a soft shadow, 1-2 lines at a time, fading in and out on each line's timing; the current line is highlighted.
- **Living + lyrics**: the same composition plus 2-3 subtle motions (stars, rain, hair, cloud drift), a seamless 5-10s loop under the lyrics.
- **Music video**: a shot list showing the duo's little story (meeting, sharing the song, the chorus moment, quiet ending):
| # | Start-End | Lyric/section | Duo action | Camera | Lighting | Transition |
Keep both characters' designs identical across shots.

## Step 4: Generate (Higgsfield)
1. Characters: the user's avatar from its reference element/media_ids + the avatar card; for a random or described partner, write a one-line design. For the music video, make one duo keyframe first and reuse its job_id as the reference.
2. **Cost quote** (`get_cost:true`) for everything → wait for the user's yes.
3. Static: `generate_image` (aspect from the kit; prompt includes "empty sky space at top for text, no text in image").
   Living: the static image, then one `generate_video` image-to-video loop with a motion-only prompt.
   Music video: keyframes, then one `generate_video_batch`.
4. `jobs_wait` → one `show_generation_by_ids`.

## Step 5: Assemble with the song + lyrics
- Upload the audio. Load `get_workflow_instructions` with `workflow:"video-montage"` for soundtrack, looping/cuts and burned lyric captions in the top area.
- Fallback (local ffmpeg): turn the image or loop into a video of song length (`-loop 1` / `-stream_loop`) with the audio (`-shortest`).
- **Lyrics:** `python tools/render_lyrics.py projects/<slug>` makes one transparent PNG per line with Chrome (correct Telugu/Hindi shaping; fonts and colours via `style.json`). Overlay them with ffmpeg: one `-loop 1 -i lyric_png/lineNNN.png` input per line, `format=rgba,fade=in:st=t0:d=0.4:alpha=1,fade=out:st=t1-0.4:d=0.4:alpha=1`, then `overlay=0:<band_y>:enable='between(t,t0,t1)'` with band_y in the empty sky area at the top (e.g. 6-12% of the height). Don't use drawtext or .ass subtitles for Telugu; the letters break on Windows.
- For the static picture format this is simplest with the lyric-paint package directly: put the picture at `projects/<slug>/stages/stage1.png`, a scene folder whose scene.json has `"stages": 1` plus `lyrics.y`, and run `python tools/make.py projects/<slug> --skip-stages`. Send the MP4 with SendUserFile.

## Output
The final video (and the still image as a thumbnail), plus a title, description and tags.

## Rules
- The only real likeness allowed is the user's own. A "friend" is drawn from the user's description as a stylised character, not from a photo of another real person unless the user confirms that person agreed.
- Lyrics: the user supplies them. Only use the lyrics of a song the user owns or has a license for. If it's a commercial song, remind them once about copyright claims.
- Never generate before cost approval.