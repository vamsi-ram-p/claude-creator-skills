# Song Video Duo

Make a song video of two characters listening together (the user's avatar plus someone, or two random characters), as a still picture with lyrics on top or as an animated/music-video version.

![Song Video Duo example](../../images/song-video.jpg)

*Example look.*

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/song-video-duo.skill`](../../dist/song-video-duo.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/song-video-duo` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/song-video-duo ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\song-video-duo $env:USERPROFILE\.claude\skills\`

## Related skills

[`song-style-setup`](../song-style-setup/README.md), [`song-video-me`](../song-video-me/README.md), [`song-video-random`](../song-video-random/README.md)

## How to use

Type `/song-video-duo` followed by what you want, for example:

```
/song-video-duo (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Step 0: Load the kit**: Read song-video-kit (style cards, avatar card/reference, folder_id). If it's missing, suggest /song-style-setup, or continue with the default styles if the duo is two random charac
- **Step 1: Popup for inputs (always, before any work)**: ONE AskUserQuestion popup:
- **Step 2: Understand the song + sync the lyrics to the vocals**: Use the lyric-paint package on the user's PC (tools/lyric-paint (in this repo)). Run it in Claude Code opened there, or with Desktop Commander start_process from chat. The cloud wo
- **Step 3: Plan**: Static + lyrics: one composition with room at the TOP for lyrics (the sky or a calm area takes the upper ~30%). Lyric style: a clean rounded font, white with a soft shadow, 1-2 lin
- **Step 4: Generate (Higgsfield)**: 1. Characters: the user's avatar from its reference element/media_ids + the avatar card; for a random or described partner, write a one-line design. For the music video, make one d
- **Step 5: Assemble with the song + lyrics**: Upload the audio. Load get_workflow_instructions with workflow:"video-montage" for soundtrack, looping/cuts and burned lyric captions in the top area.
- **Output**: The final video (and the still image as a thumbnail), plus a title, description and tags.
- **Rules**: The only real likeness allowed is the user's own. A "friend" is drawn from the user's description as a stylised character, not from a photo of another real person unless the user c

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
