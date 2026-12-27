---
name: "ink-saga-pen"
description: "Make a seamless pen-ink engraving story reel (detailed black-and-white linework, one fire-red accent) from a story, song or reference video. Use for /ink-saga-pen."
---

# Ink Saga — Pen (engraving)

A 30–60 s vertical (9:16) story reel in dense black-and-white pen-and-ink linework, like a detailed comic or engraving, with one fire-red accent, that plays like one unbroken camera move. Reference: the codex_401 "Lankadahan" (Hanuman) Magnific reel. Full breakdown in the project doc `claude/ink-saga-style.md`.

## The look (never break it)
- Pure black and white: fine hatching and cross-hatching, heavy outlines, white paper or solid black night sky, big white moon.
- One accent: fire red-orange (#FF4A12 to #E0201B) only for fire, tilak, blood or the hero's power. Everything else stays B&W.
- Very detailed: ornaments, fur, muscles, temple architecture, huge crowds drawn as texture.

Style lock (put at the end of every image prompt):
> intricate black and white pen and ink illustration, fine hatching and cross-hatching, bold outlines, detailed comic engraving style, white paper or solid black night sky, only colour is vivid red-orange used for fire and the tilak, no grey wash, no other colours, high contrast, vertical 9:16, cinematic composition

## Why it feels seamless (the rules every shot follows)
1. One continuous camera move per shot: crash-zoom in to an eye or hand, pull back to a wide, top-down crane over a ring of crowd, orbit, whip pan.
2. Shot N's LAST frame is shot N+1's FIRST frame. Animate every shot from a start still to an end still.
3. Bridges: extreme close-ups (eye, fist, fur, stone texture) that read as abstract linework and resolve into the next scene; the fire trail sweeping across the frame; a white moon matching a white circle.
4. Unavoidable hard cuts hide under a fire swipe, debris burst or white flash, on a music hit.
5. Same character sheet in every keyframe.

## Workflow
1. **Input.** A story beat list, a song, or a reference video. For a reference video: watch it (`/video-grab` for a link, or ffmpeg frames for an upload), list every shot with time, camera move and how it joins the next. Recreate the story and the technique with our own compositions; don't trace another creator's frames.
2. **Shot list.** 15–30 shots, 1–2.5 s each, timed to the music's beats. For each shot write: what we see, camera move, start frame, end frame, and the bridge to the next shot. Show it to the user before making images.
3. **Character sheet first.** Hero (and main villain) front, side, back, and close-up face, in the style lock. Reuse as the reference image for every keyframe.
4. **Keyframes.** One still per join (shots + 1). Tools, in order of preference:
   - Gemini image model via Claude Code with the user's API key: pass the character sheet and the previous keyframe as references; best consistency, scriptable.
   - Muse (free): give the user copy-paste prompts, numbered K01, K02…; they paste results back.
   - Higgsfield / Runway image tools only if the user approves credits.
   Check every keyframe: no grey wash or extra colours (desaturate everything outside the red-orange hue range with a script), hero matches the sheet, end/start frames line up.
5. **Motion.** For each shot, animate start keyframe → end keyframe with a first+last-frame video model (Kling, Seedance, Veo, MiniMax; via vidIQ `vidiq_generate_video` startFrameUrl/endFrameUrl, Higgsfield or Runway). Prompt only the camera move and the action, plus "keep black and white pen-ink linework, red-orange only for fire". Quote total credits and wait for a yes before generating. Make one shot as a test first.
6. **Assembly (ffmpeg).** Trim each clip to its beat, speed-ramp into hits, join end-to-start with no crossfade, add fire-swipe/debris overlays on hard cuts, light camera shake on impacts, music. Re-apply the B&W + red mask if a model drifted. Export 1080×1920, 30 fps, H.264.
7. **Check.** Pull stills around every join; any visible jump gets a new bridge keyframe or a fire wipe.

## Output
MP4 sent to the user, plus the shot list and prompts saved to the project so a new story only needs a new shot list.