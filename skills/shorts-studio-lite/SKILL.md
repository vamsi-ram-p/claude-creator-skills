---
name: "shorts-studio-lite"
description: "Cheapest path to a short: one topic plus an optional viral reference link becomes one generated 9:16 video in a single Higgsfield call. Use for /shorts-studio-lite or when the user wants a quick, low-credit short."
---

# Shorts Studio Lite

One prompt in, one short out. Minimal tokens and credits.

## Inputs
- Topic (from the args).
- Optional: a reference viral video URL, used for style only.
Don't ask other questions; use the defaults (9:16, 10-15s, cinematic).

## Steps
1. **Style (3 lines max).** If there's a reference URL, describe its cut pace, transition feel and lighting from its title/thumbnail/transcript (one `vidiq_video_transcript` call at most, YouTube only). With no reference, pick a style that fits the topic.
2. **One prompt.** Write a single video prompt: hook moment first, then 2-3 beats in sequence ("then...", "cut to..."), camera move, lighting, mood, "vertical 9:16". A multi-shot model handles the cuts inside one generation.
3. **Cost check.** `generate_video` with `model:"kling3_0"` (multi-shot, native audio), `aspect_ratio:"9:16"`, `duration` 10-15, `get_cost:true`. Tell the user the credits in one line and wait for a yes.
4. **Generate.** The same call without `get_cost`. One generation only (`count:1`).
5. **Optional music.** Only if the user asks: one `generate_audio` call.

## Output
- The video, plus a one-line title and caption.

## Rules
- No multi-shot batches, no editing workflows, no research beyond step 1.
- Style reference only; never reuse others' footage or audio.
- Never generate before credit approval.