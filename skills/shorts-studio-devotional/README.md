# Shorts Studio Devotional

Make devotional, Indian mythology, history or kids' education shorts: viral-pattern research, a script in Telugu/Hindi/English, a cinematic shot list, then Higgsfield scenes, voiceover and music. Use for /shorts-studio-devotional followed by a story.

![Shorts Studio Devotional example](../../images/shorts-studio-devotional.jpg)

*An example devotional scene of the kind this skill plans and generates.*

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/shorts-studio-devotional.skill`](../../dist/shorts-studio-devotional.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/shorts-studio-devotional` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/shorts-studio-devotional ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\shorts-studio-devotional $env:USERPROFILE\.claude\skills\`

## Related skills

[`shorts-studio-edit`](../shorts-studio-edit/README.md), [`shorts-studio-lite`](../shorts-studio-lite/README.md)

## How to use

Type `/shorts-studio-devotional` followed by what you want, for example:

```
/shorts-studio-devotional the story of Prahlada
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Inputs (ask missing ones in ONE AskUserQuestion)**: Story/topic (e.g. "Prahlada and Narasimha", "why we light a diya")
- **Step 1: Quick pattern check (one call)**: vidiq_outliers with contentType:"short", keyword = topic in the target language, and language set (hi/en; for Telugu use en + the keyword). Note the top 3 hooks, video length and p
- **Step 2: Script**: Hook (≤2s): a question or striking moment ("A child who could not be burned...").
- **Step 3: Shot list (cinematic)**: Lighting palette: diya/oil-lamp glow, temple-dusk golden hour, soft divine rim light and god-rays, deep blue night with moonlight for tension, saffron/gold tones for the divine rev
- **Step 4: Generate (Higgsfield)**: 1. get_preferences once; reuse any folder_id.
- **Output**: The final short, plus a title, a caption and hashtags in the chosen language, and a thumbnail text idea
- **Rules**: Depict deities, saints and scriptures respectfully. No mockery, no gore, no altered iconography (weapons, mudras, vahanas stay true to tradition).

## What it needs

- Higgsfield connector (paid credits) for AI images, video, voice or music
- vidIQ connector, to look up what is trending

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
