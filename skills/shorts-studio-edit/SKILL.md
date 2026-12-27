---
name: "shorts-studio-edit"
description: "Turn the user's own long video or clips into viral-style vertical shorts: find the best moments, then add cuts, transitions, reframing, relighting/upscale and captions with Higgsfield. Use for /shorts-studio-edit."
---

# Shorts Studio Edit: Your footage → viral-style shorts

## Inputs
- The source: an uploaded file, a file on the user's computer, or a YouTube link to the user's OWN video. If none is given, ask for it.
- How many shorts (default 3), target length (default 30-45s), platform.

## Step 1: Get the media into Higgsfield
- Uploaded/local file: `media_upload` → curl PUT → `media_confirm`. If the file isn't readable from here, call `media_upload_widget` as the only tool in that turn.
- Web link: `media_import_url`.
- Keep the returned media_id.

## Step 2: Pick the moments
- YouTube link: `vidiq_video_transcript`. Otherwise use a transcript the user provides, or describe the footage after inspecting it.
- Pick 3-5 self-contained 15-60s moments. Each needs a hook in the first 2s, one clear idea, and a payoff. Present them as:
| # | In-Out timecode | Hook line | Why it works | Planned cuts/transitions | Lighting/look fix |
- Let the user tick which ones to make (AskUserQuestion, multiSelect).

## Step 3: Edit plan per short
- Cut list: remove dead air and filler, add jump cuts every 2-4s, punch-in zooms on key lines.
- Transitions: whip pan, match cut or zoom punch only where the topic changes.
- Look: reframe to 9:16 keeping the speaker centred; upscale if the source is below 1080p; colour/lighting fix (warmer, brighter face, contrast) where needed.
- Captions: burned-in, 2-4 words per line, keyword highlighted.

## Step 4: Execute with Higgsfield
1. `get_preferences` once; reuse any folder_id.
2. Load `get_workflow_instructions` with `workflow:"video-montage"` for cuts, clip assembly, soundtrack and burned captions, and follow it. For edits that go further than that (new scenes or restyling of the footage), load `workflow:"katana"` instead.
3. Use `reframe` for 9:16 and `upscale_video` for low-res sources. For lighting, apply it through the workflow's grading/restyle step. If the only option is a regenerating restyle that changes the footage, say so and ask first.
4. Preflight the cost (`get_cost:true` where available), tell the user, and get a yes before spending credits.
5. Wait with `jobs_wait`; show results once with `show_generation_by_ids`.

## Output
- Each finished short, with a title, a caption and 3 hashtags
- Timecodes of the source moments used

## Rules
- Only edit footage the user owns or has rights to. If it looks like someone else's content, ask before proceeding.
- No generation before credit approval.