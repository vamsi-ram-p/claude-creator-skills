# Lyric Toon City

Make a Lyric Toon City song video, with stylized 3D cartoon characters in photo-real places that fit the song, Muse images and Muse animation, and handwritten lyrics synced in code.

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/lyric-toon-city.skill`](../../dist/lyric-toon-city.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/lyric-toon-city` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/lyric-toon-city ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\lyric-toon-city $env:USERPROFILE\.claude\skills\`

## Related skills

[`lyric-parallax-video`](../lyric-parallax-video/README.md), [`lyric-portal-video`](../lyric-portal-video/README.md), [`one-word-lyric-video`](../one-word-lyric-video/README.md), [`lyric-building-lights-video`](../lyric-building-lights-video/README.md)

## How to use

Type `/lyric-toon-city` followed by what you want, for example:

```
/lyric-toon-city (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **What the user wants (keep to this)**: The story comes from one of three sources, chosen by the user: (a) the lyrics, (b) a video recording of the song (its music video or film scene), or (c) the user's own story. A sty
- **Step 1: Inputs**: 1. Song MP3 (uploaded). YouTube can't be downloaded here.
- **Step 2: Timing (do this carefully)**: Speech models can't be downloaded here (huggingface and other model hosts are blocked), so time the lines from the audio itself:
- **Step 3: Story and shot list**: Write a table with these columns: # | time | lyric | scene. Use 12-16 scenes. Build the story from the chosen source:
- **Step 4: Muse prompt page (an HTML artifact, published)**: Start from a prompts page you build (see the steps above). Replace the STYLE, CAST, RULES, SHOTS and ANIM arrays and the title text, and keep the layout and Copy buttons. It has tw
- **Step 5: Render the clips with lyrics**: Unzip each upload into its own new folder. Muse clips come as 704×1248 at 24 fps, 5 s or 10 s long.
- **Fallback: still images only (no Muse animation yet)**: Make a code-animated 2.5D version from the images:
- **Deliver**: Send the MP4 with a short caption line and 3-5 hashtags. Say which lines' timing is least certain. Offer the next song.

## What it needs

- Higgsfield connector (paid credits) for AI images, video, voice or music
- Runway connector (optional, paid credits)
- Pictures you make in Muse or Gemini from prompts the skill writes (free)
- ffmpeg on the computer running the skill
- A depth model (Depth Anything; the skill downloads it)

## Files

- `SKILL.md`
- `tools/build_layers.py`
- `tools/clip_lyric.py`
- `tools/cut.py`
- `tools/parallax_lyric.py`
- `tools/vocal_gaps.py`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
