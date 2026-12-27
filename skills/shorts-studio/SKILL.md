---
name: "shorts-studio"
description: "Find viral Shorts/Reels/TikToks in a niche, extract their formula (hook, pacing, cuts, transitions, lighting) and generate an original 9:16 short with Higgsfield. Use for /shorts-studio followed by a niche."
---

# Shorts Studio: Remix viral → original

Turn what's working right now into a brand-new short. Copy the *formula*, never the footage.

## Inputs
- Niche/topic (from the command args). If missing, ask once.
- Platform: YouTube Shorts, Instagram Reels, or TikTok (default: all vertical, 9:16).
- Optional: target length (default 30s), language, voiceover yes/no.
Ask anything missing in ONE AskUserQuestion call, then proceed.

## Step 1: Find 3-5 viral references
- YouTube Shorts: `vidiq_outliers` with `keyword=<niche>`, `contentType="short"`, `limit=10`, `minEngagementRate=0.02`. Keep the top 3-5 by breakout score.
- IG/TikTok: `vidiq_instagram_tiktok_outlier_search` with `query=<niche>`, `embeddingType="format"`, a fitting `audienceQuery`, `resultsPerPlatform=3`.
- Optional: `vidiq_video_transcript` on the top 1-2 YouTube results for hook wording.

## Step 2: Extract the formula (compact table)
For each reference: hook (first 3s), length, cut rhythm (cuts per 10s), transition types (whip pan, match cut, zoom punch, jump cut), camera moves, lighting mood (golden hour, neon, high-key, moody low-key, rim light), text-on-screen style, audio (trend sound, VO, beat drops).
Then write a 3-line "Winning formula" that names the shared pattern.

## Step 3: Original shot list
Write a 15-45s shot list (4-8 shots) applying the formula to a NEW idea:
| # | Duration | Visual + action | Camera move | Lighting | Transition out | On-screen text | VO line |
The first shot must land the hook within 2 seconds. Show it to the user with the hook and 1-line concept, and continue unless they object.

## Step 4: Generate with Higgsfield
1. Call `get_preferences` once (project/folder rules). Reuse any folder_id on every call.
2. Pick a model: `seedance_2_5` for general shots, `kling3_0` for multi-shot or native audio. If unsure, call `models_explore(action:'recommend')`.
3. Preflight: `generate_video` with `get_cost:true` for one shot × number of shots. Tell the user the total credits and wait for a yes.
4. Submit all shots in ONE `generate_video_batch` (index = shot #, `aspect_ratio:"9:16"`, `duration` per shot). Write each prompt as: subject + action, camera move, lighting, lens/mood, "vertical 9:16, cinematic".
5. Audio: VO with `generate_audio` (model `seed_audio`), music with `suno_music` if it's in the catalog.
6. Wait with `jobs_wait` (groups of ≤12), then show everything with ONE `show_generation_by_ids`.
7. Stitch: load `get_workflow_instructions` with `workflow:"video-montage"` and follow it to join the shots with the planned cuts/transitions, music and burned captions. If the user prefers to edit themselves, skip this and hand over the edit plan.

## Output
- The final short (or the clips plus an edit plan with timecodes, transitions and the text overlays)
- A suggested title, a caption, and 3 hashtags
- Reference links used for the formula

## Rules
- Never download, re-upload or reuse other creators' footage, audio or likeness. Recreate style only.
- Never generate before the user approves the credit quote.
- Keep narration minimal; tables over prose.