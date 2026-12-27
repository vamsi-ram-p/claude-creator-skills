---
name: "song-style-setup"
description: "One-time setup for the song-video skills: studies the user's uploaded anime/lo-fi style videos and images, saves 5+ style cards and registers the user's animated avatar in Higgsfield. Use for /song-style-setup or when the song-video kit is missing."
---

# Song Style Setup (run once)

Builds the "kit" that /song-video-random, /song-video-me and /song-video-duo reuse, so there are no repeated uploads and the look stays consistent.

## Step 1: Popup for inputs
Open ONE AskUserQuestion popup before doing anything:
1. "Which uploads show YOUR animated self?" (multiSelect; list the uploaded image/video file names as options, max 4; "Other" to type names)
2. "Main aspect ratio for your videos?": 9:16 Shorts/Reels | 16:9 YouTube | Both
3. "Keep the default style presets, or rebuild them from the uploads?": Keep defaults + add from uploads (recommended) | Rebuild only from uploads
If no style files are attached, ask the user to attach them and stop.

## Step 2: Study the references
- Images: view them directly.
- Videos: get duration/aspect with ffprobe and extract 3-4 frames each (`ffmpeg -i in.mp4 -vf fps=1/3 -frames:v 4 f_%02d.jpg`); view the frames. Note the motion style (subtle loop vs cuts, camera drift, particle effects like rain, stars, leaves).

## Step 3: Style cards
Write one card per distinct style:
`Name | Line & render | Palette | Lighting | Setting elements | Motion | Mood/genre fit | Prompt suffix`
Default cards (from the user's first uploads; keep unless rebuilding):
- **Starry Night Forest**: fine ink line art, dense hand-drawn foliage, deep navy sky, Milky Way, crescent moon, glowing lantern accent; motion: twinkling stars, swaying leaves, gentle hammock sway; mood: calm, sleep, nostalgic.
- **Golden-Hour Riverside**: soft sketch-anime, pastel lavender-to-peach sky, flowing stream, birch and pine, lantern; motion: water flow, drifting leaves, hair in breeze; mood: chill, reflective.
- **Sunset Hill City**: painterly hand-drawn anime, dramatic orange-violet clouds, coastal city below a grassy hill, wind in hair and skirt; motion: clouds drifting, grass waving; mood: hopeful, romantic, longing.
- **Monsoon Ride**: detailed comic-ink realism, lush tropical Western Ghats road, mist, rain, wet asphalt reflections, red sports bike, milestone sign; motion: rainfall, mist rolling, puddle ripples; mood: travel, freedom, rain songs.
- **Alpine Lake**: clean cel-shaded comic style, bright blue sky, jagged grey peaks, mirror lake, wildflowers; motion: lake shimmer, grass sway, clouds; mood: peaceful, uplifting, daytime.
Prompt suffix example: "hand-drawn anime illustration, fine ink linework, painterly background, soft cinematic lighting, no text, no watermark". Never name or imitate a specific studio or copyrighted characters.

## Step 4: Register the avatar
- Upload the selected 'me' images to Higgsfield (`media_upload` → PUT → `media_confirm`).
- Create a reusable character reference with `manage_reference_elements` (name it "me-avatar"). If that isn't available, keep the media_ids.
- Write an **avatar card**: hair, facial hair, glasses/sunglasses, skin tone, build, usual outfits (e.g. pink cable-knit sweater with elbow patches, navy jacket and jeans), as a one-line prompt description.
- Call `get_preferences`; create a Higgsfield project "Song Videos" if the user wants projects, and save its folder_id.

## Step 5: Save the kit
Save everything as **song-video-kit**:
- Style cards, avatar card, avatar reference element ID / media_ids, folder_id, default aspect ratio.
- Where: the memory file `/areas/song-video-kit.md` if memory tools exist (running this setup is the user's request to save it); otherwise `song-video-kit.md` in the working folder, sent to the user so they can keep it.
Show a compact summary of the kit and tell the user that the /song-video-random, /song-video-me and /song-video-duo commands are ready.