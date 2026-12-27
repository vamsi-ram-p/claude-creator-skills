# Song Style Setup

One-time setup for the song-video skills: studies the user's uploaded anime/lo-fi style videos and images, saves 5+ style cards and registers the user's animated avatar in Higgsfield. Use for /song-style-setup or when the song-video kit is missing.

![Song Style Setup example](../../images/song-video.jpg)

*Example look.*

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/song-style-setup.skill`](../../dist/song-style-setup.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/song-style-setup` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/song-style-setup ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\song-style-setup $env:USERPROFILE\.claude\skills\`

## Related skills

[`song-video-me`](../song-video-me/README.md), [`song-video-random`](../song-video-random/README.md), [`song-video-duo`](../song-video-duo/README.md)

## How to use

Type `/song-style-setup` followed by what you want, for example:

```
/song-style-setup (attach 3-5 reference videos or images)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Step 1: Popup for inputs**: Open ONE AskUserQuestion popup before doing anything:
- **Step 2: Study the references**: Images: view them directly.
- **Step 3: Style cards**: Write one card per distinct style:
- **Step 4: Register the avatar**: Upload the selected 'me' images to Higgsfield (media_upload → PUT → media_confirm).
- **Step 5: Save the kit**: Save everything as song-video-kit:

## What it needs

- Higgsfield connector (paid credits) for AI images, video, voice or music
- ffmpeg on the computer running the skill

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
