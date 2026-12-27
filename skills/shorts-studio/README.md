# Shorts Studio

Find viral Shorts/Reels/TikToks in a niche, extract their formula (hook, pacing, cuts, transitions, lighting) and generate an original 9:16 short with Higgsfield. Use for /shorts-studio followed by a niche.

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/shorts-studio.skill`](../../dist/shorts-studio.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/shorts-studio` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/shorts-studio ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\shorts-studio $env:USERPROFILE\.claude\skills\`

## Related skills

[`shorts-studio-devotional`](../shorts-studio-devotional/README.md), [`shorts-studio-edit`](../shorts-studio-edit/README.md), [`shorts-studio-lite`](../shorts-studio-lite/README.md)

## How to use

Type `/shorts-studio` followed by what you want, for example:

```
/shorts-studio home workouts
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Inputs**: Niche/topic (from the command args). If missing, ask once.
- **Step 1: Find 3-5 viral references**: YouTube Shorts: vidiq_outliers with keyword=<niche>, contentType="short", limit=10, minEngagementRate=0.02. Keep the top 3-5 by breakout score.
- **Step 2: Extract the formula (compact table)**: For each reference: hook (first 3s), length, cut rhythm (cuts per 10s), transition types (whip pan, match cut, zoom punch, jump cut), camera moves, lighting mood (golden hour, neon
- **Step 3: Original shot list**: Write a 15-45s shot list (4-8 shots) applying the formula to a NEW idea:
- **Step 4: Generate with Higgsfield**: 1. Call get_preferences once (project/folder rules). Reuse any folder_id on every call.
- **Output**: The final short (or the clips plus an edit plan with timecodes, transitions and the text overlays)
- **Rules**: Never download, re-upload or reuse other creators' footage, audio or likeness. Recreate style only.

## What it needs

- Higgsfield connector (paid credits) for AI images, video, voice or music
- vidIQ connector, to look up what is trending

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
