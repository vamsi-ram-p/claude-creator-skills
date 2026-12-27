# Shorts Studio Lite

Cheapest path to a short: one topic plus an optional viral reference link becomes one generated 9:16 video in a single Higgsfield call. Use for /shorts-studio-lite or when the user wants a quick, low-credit short.

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/shorts-studio-lite.skill`](../../dist/shorts-studio-lite.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/shorts-studio-lite` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/shorts-studio-lite ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\shorts-studio-lite $env:USERPROFILE\.claude\skills\`

## Related skills

[`shorts-studio-devotional`](../shorts-studio-devotional/README.md), [`shorts-studio-edit`](../shorts-studio-edit/README.md)

## How to use

Type `/shorts-studio-lite` followed by what you want, for example:

```
/shorts-studio-lite sunrise over a temple
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Inputs**: Topic (from the args).
- **Steps**: 1. Style (3 lines max). If there's a reference URL, describe its cut pace, transition feel and lighting from its title/thumbnail/transcript (one vidiq_video_transcript call at most
- **Output**: The video, plus a one-line title and caption.
- **Rules**: No multi-shot batches, no editing workflows, no research beyond step 1.

## What it needs

- Higgsfield connector (paid credits) for AI images, video, voice or music
- vidIQ connector, to look up what is trending

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
