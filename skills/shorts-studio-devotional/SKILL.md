---
name: "shorts-studio-devotional"
description: "Make devotional, Indian mythology, history or kids' education shorts: viral-pattern research, a script in Telugu/Hindi/English, a cinematic shot list, then Higgsfield scenes, voiceover and music. Use for /shorts-studio-devotional followed by a story."
---

# Shorts Studio Devotional

For devotional content, Indian mythology and itihasa stories, history and kids' learning shorts.

## Inputs (ask missing ones in ONE AskUserQuestion)
- Story/topic (e.g. "Prahlada and Narasimha", "why we light a diya")
- Audience: general devotional, or kids (3-10)
- Language: Telugu, Hindi, English, or a bilingual mix
- Length: 30s or 60s (default 45s)
- Visual style: cinematic realistic, 3D animated (Pixar-like look without copying any studio's characters), or painted/Tanjore/Pattachitra-inspired

## Step 1: Quick pattern check (one call)
`vidiq_outliers` with `contentType:"short"`, `keyword` = topic in the target language, and `language` set (`hi`/`en`; for Telugu use `en` + the keyword). Note the top 3 hooks, video length and pacing in 3 lines. Skip this step if the user says "skip research".

## Step 2: Script
- Hook (≤2s): a question or striking moment ("A child who could not be burned...").
- 3-5 story beats, then the moral or takeaway, then a soft CTA ("Follow for a story every day").
- Kids: simple words, a warm tone, and one learning point.
- Present the script plus an English gloss if it's in another language, and continue unless the user edits it.

## Step 3: Shot list (cinematic)
| # | Sec | Scene | Camera | Lighting | Transition | Text |
Lighting palette: diya/oil-lamp glow, temple-dusk golden hour, soft divine rim light and god-rays, deep blue night with moonlight for tension, saffron/gold tones for the divine reveal.
Transitions: smoke or light-burst for divine moments, slow dissolves for time passing, match cuts between eras.

## Step 4: Generate (Higgsfield)
1. `get_preferences` once; reuse any folder_id.
2. Character consistency: generate one hero reference image of the main character with `generate_image` and pass its job_id as a reference in every shot with that character. If the user explicitly asks for a character sheet, load `get_workflow_instructions` with `workflow:"character-sheet"`.
3. Model: `seedance_2_5` (general) or `kling3_0` (multi-shot or native audio). Check with `models_explore(action:'recommend')` if unsure.
4. Preflight the total cost (`get_cost:true`), tell the user, and wait for a yes.
5. `generate_video_batch` for all shots with `aspect_ratio:"9:16"`.
6. Voiceover: `generate_audio` with `seed_audio` (pick a voice via `list_voices`: calm narrator for devotional, warm and lively for kids). Music: `suno_music` if available, e.g. soft bansuri/tanpura/veena, or mridangam for build-ups.
7. `jobs_wait`, then ONE `show_generation_by_ids`.
8. Assemble with `get_workflow_instructions` `workflow:"video-montage"`: cuts, VO, music and burned captions in the chosen language.

## Output
- The final short, plus a title, a caption and hashtags in the chosen language, and a thumbnail text idea

## Rules
- Depict deities, saints and scriptures respectfully. No mockery, no gore, no altered iconography (weapons, mudras, vahanas stay true to tradition).
- Stick to the commonly accepted version of the story. If versions differ, say so in the caption.
- Kids' content must be gentle (no frightening imagery even in demon-slaying scenes; imply rather than show).
- Original visuals only; no copyrighted characters or film stills.
- No generation before credit approval.