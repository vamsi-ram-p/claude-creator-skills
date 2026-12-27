---
name: "ink-saga-red"
description: "Make a seamless red-ink silhouette story reel (cream paper, black silhouettes, blood-red sun) from a story, song or reference video. Use for /ink-saga-red."
---

# Ink Saga — Red (silhouette)

A 30–60 s vertical (9:16) story reel that plays like one unbroken camera move: flat black silhouettes on cream paper with one blood-red accent. Reference: the codex_401 "Kaali ma" Magnific reel. Full breakdown in the project doc `claude/ink-saga-style.md`.

## The look (never break it)
- Exactly 3 colours: warm cream paper (#F2E9D8), solid matte black (#0B0B0B), blood red (#C8102E). No gradients, no shading, no other colours.
- Heroes are black silhouettes with thin cream line-cuts for eyes, jewellery, skulls, cloth folds. Eyes are white almond shapes.
- Signature props: huge red sun disc behind the hero, cracked dry earth, ink splatter, red blood drops/pools, armies as black spiky crowds on the horizon.
- Light paper grain over everything.

Style lock (put at the end of every image prompt):
> flat graphic ink illustration, only three colours: warm cream paper background, solid matte black silhouettes, one blood-red accent; bold brush-ink edges, thin cream line cuts for eyes, jewellery and cloth folds, cracked dry earth, ink splatter, high contrast, no gradients, no shading, no other colours, vertical 9:16, cinematic composition

## Why it feels seamless (the rules every shot follows)
1. One continuous camera move per shot: crash-zoom in, pull back, whip down, top-down crane, orbit. No static shots.
2. Shot N's LAST frame is shot N+1's FIRST frame. Animate every shot from a start still to an end still.
3. Bridges are close-ups or shapes: eye → black fill → new scene; red sun ↔ red bowl ↔ blood pool; a body filling the frame wipes to the next place; a falling drop lands as a splash.
4. Any unavoidable hard cut hides under an ink burst, dust cloud or red flash, on a music hit.
5. Same character sheet in every keyframe.

## Workflow
1. **Input.** A story beat list, a song, or a reference video. For a reference video: watch it (`/video-grab` for a link, or ffmpeg frames for an upload), list every shot with time, camera move and how it joins the next. Recreate the story and the technique with our own compositions; don't trace another creator's frames.
2. **Shot list.** 15–30 shots, 1–2.5 s each, timed to the music's beats. For each shot write: what we see, camera move, start frame, end frame, and the bridge to the next shot. Show it to the user before making images.
3. **Character sheet first.** Hero (and main villain) front, side, back, and close-up face, in the style lock. Reuse as the reference image for every keyframe.
4. **Keyframes.** One still per join (shots + 1). Tools, in order of preference:
   - Gemini image model via Claude Code with the user's API key: pass the character sheet and the previous keyframe as references; best consistency, scriptable.
   - Muse (free): give the user copy-paste prompts, numbered K01, K02…; they paste results back.
   - Higgsfield / Runway image tools only if the user approves credits.
   Check every keyframe: only 3 colours (quantize to the palette with a script if a stray colour appears), hero matches the sheet, end/start frames line up.
5. **Motion.** For each shot, animate start keyframe → end keyframe with a first+last-frame video model (Kling, Seedance, Veo, MiniMax; via vidIQ `vidiq_generate_video` startFrameUrl/endFrameUrl, Higgsfield or Runway). Prompt only the camera move and the action, plus "keep flat three-colour ink style, no new colours". Quote total credits and wait for a yes before generating. Make one shot as a test first.
6. **Assembly (ffmpeg).** Trim each clip to its beat, speed-ramp into hits, join end-to-start with no crossfade, add ink-burst/red-flash overlays on hard cuts, paper grain, light camera shake on impacts, music. Re-quantize colours if a model drifted. Export 1080×1920, 30 fps, H.264.
7. **Check.** Pull stills around every join; any visible jump gets a new bridge keyframe or an ink wipe.

## Output
MP4 sent to the user, plus the shot list and prompts saved to the project so a new story only needs a new shot list.