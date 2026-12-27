# Ink Saga Red

Make a seamless red-ink silhouette story reel (cream paper, black silhouettes, blood-red sun) from a story, song or reference video.

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/ink-saga-red.skill`](../../dist/ink-saga-red.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/ink-saga-red` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/ink-saga-red ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\ink-saga-red $env:USERPROFILE\.claude\skills\`

## Related skills

[`avatara-ink-video`](../avatara-ink-video/README.md), [`ink-saga-pen`](../ink-saga-pen/README.md), [`red-ink-video`](../red-ink-video/README.md)

## How to use

Type `/ink-saga-red` followed by what you want, for example:

```
/ink-saga-red (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **The look (never break it)**: Exactly 3 colours: warm cream paper (#F2E9D8), solid matte black (#0B0B0B), blood red (#C8102E). No gradients, no shading, no other colours.
- **Why it feels seamless (the rules every shot follows)**: 1. One continuous camera move per shot: crash-zoom in, pull back, whip down, top-down crane, orbit. No static shots.
- **Workflow**: 1. Input. A story beat list, a song, or a reference video. For a reference video: watch it (/video-grab for a link, or ffmpeg frames for an upload), list every shot with time, came
- **Output**: MP4 sent to the user, plus the shot list and prompts saved to the project so a new story only needs a new shot list.

## What it needs

- Higgsfield connector (paid credits) for AI images, video, voice or music
- Runway connector (optional, paid credits)
- vidIQ connector, to look up what is trending
- Pictures you make in Muse or Gemini from prompts the skill writes (free)
- ffmpeg on the computer running the skill

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
