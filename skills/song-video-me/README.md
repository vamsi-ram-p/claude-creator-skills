# Song Video Me

Generate a lo-fi/anime video for a song starring the user's own animated avatar (saved in the song-video kit), in one of their styles: a looping visualizer or a beat-synced music video.

![Song Video Me example](../../images/song-video.jpg)

*Example look.*

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/song-video-me.skill`](../../dist/song-video-me.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/song-video-me` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/song-video-me ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\song-video-me $env:USERPROFILE\.claude\skills\`

## Related skills

[`song-style-setup`](../song-style-setup/README.md), [`song-video-random`](../song-video-random/README.md), [`song-video-duo`](../song-video-duo/README.md)

## How to use

Type `/song-video-me` followed by what you want, for example:

```
/song-video-me (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Step 0: Load the kit**: Read song-video-kit for the avatar card, the avatar reference element/media_ids, the style cards and the folder_id. If the avatar is missing, tell the user to run /song-style-setup
- **Step 1: Popup for inputs (always, before any work)**: ONE AskUserQuestion popup:
- **Step 2: Understand the song + sync the lyrics to the vocals**: Use the lyric-paint package on the user's PC (tools/lyric-paint (in this repo)). Run it in Claude Code opened there, or with Desktop Commander start_process from chat. The cloud wo
- **Step 3: Plan**: Loop: one scene of the avatar in the chosen style, with 2-3 subtle motions; a seamless 5-10s loop.
- **Step 4: Generate (Higgsfield)**: 1. Keyframes: for each distinct scene, generate_image with the avatar reference element / media_ids as the character reference + the avatar card text + the style suffix. Check the 
- **Step 5: Assemble**: The video-montage workflow, or local ffmpeg as a fallback, cutting on the phrase starts from Step 2, with the uploaded song as the soundtrack.
- **Output**: The final video, plus a title, description and tags.
- **Rules**: Use only the user's own likeness, from their kit or their uploads. Never put anyone else's real face in.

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
