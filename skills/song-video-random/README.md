# Song Video Random

Generate a lo-fi/anime video for a song featuring random (non-user) characters in one of the saved styles: a looping visualizer or a beat-synced music video.

![Song Video Random example](../../images/song-video.jpg)

*Example look.*

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/song-video-random.skill`](../../dist/song-video-random.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/song-video-random` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/song-video-random ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\song-video-random $env:USERPROFILE\.claude\skills\`

## Related skills

[`song-style-setup`](../song-style-setup/README.md), [`song-video-me`](../song-video-me/README.md), [`song-video-duo`](../song-video-duo/README.md)

## How to use

Type `/song-video-random` followed by what you want, for example:

```
/song-video-random (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Step 0: Load the kit**: Read song-video-kit (memory /areas/song-video-kit.md or song-video-kit.md). If it's missing, tell the user to run /song-style-setup first. If they'd rather skip setup, use the defa
- **Step 1: Popup for inputs (always, before any work)**: ONE AskUserQuestion popup with up to 4 questions:
- **Step 2: Understand the song + sync the lyrics to the vocals**: Use the lyric-paint package on the user's PC (tools/lyric-paint (in this repo)). Run it in Claude Code opened there, or with Desktop Commander start_process from chat. The cloud wo
- **Step 3: Plan**: Loop mode: one scene in the chosen style. Character design (one line), the setting, and 2-3 subtle motions (hair in wind, rain, stars, water, lantern flicker). Make the loop seamle
- **Step 4: Generate (Higgsfield)**: 1. Use the folder_id from the kit (or get_preferences).
- **Step 5: Assemble with the song**: Upload the audio (media_upload). Load get_workflow_instructions with workflow:"video-montage" and follow it: loop or cut the clips to the song length, cut on the phrase starts from
- **Output**: The final video, plus a suggested YouTube/Instagram title, a description and 5 tags.
- **Rules**: Random characters must be fictional: no real or famous people, no copyrighted characters.

## What it needs

- Higgsfield connector (paid credits) for AI images, video, voice or music
- ffmpeg on the computer running the skill
- The lyric-paint package from `tools/lyric-paint` in this repo
- Vocal separation (Demucs) for lyric timing
- Headless Chrome for rendering text in Telugu, Hindi and other scripts

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
