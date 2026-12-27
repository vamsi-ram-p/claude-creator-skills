# Lyric Layer Papercut Video

Make a paper-cut build-up song or verse video, where each scene assembles itself from full-width torn-paper bands (sky, far, middle, front, hero) with lyrics on paper strips.

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/lyric-layer-papercut-video.skill`](../../dist/lyric-layer-papercut-video.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/lyric-layer-papercut-video` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/lyric-layer-papercut-video ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\lyric-layer-papercut-video $env:USERPROFILE\.claude\skills\`

## Related skills

[`lyric-parallax-video`](../lyric-parallax-video/README.md), [`lyric-portal-video`](../lyric-portal-video/README.md), [`one-word-lyric-video`](../one-word-lyric-video/README.md), [`lyric-building-lights-video`](../lyric-building-lights-video/README.md)

## How to use

Type `/lyric-layer-papercut-video` followed by what you want, for example:

```
/lyric-layer-papercut-video (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **The rule that makes it work**: Every band runs edge to edge and is solid all the way to the bottom of the frame. Separate objects stuck on a background look like stickers. The user rejected that version. So:
- **Workflow**
- **1. Plan the scenes**: One scene per verse or lyric line pair. Each scene: SKY, 2–3 bands (far, middle, front), 1–2 heroes. Ask the format once: 9:16 (Reels, default) or 16:9 (YouTube).
- **2. Write the Muse prompts**: Use references/muse_prompts.md. Publish them as a page with a Copy button per prompt and a Copy all per song (the user likes this). The Copy all prompt must end by telling Muse to:
- **3. Cut the layers**: python3 scripts/cutout.py <unzipped folder> L 1080x1920 [--sky-paint-out X,Y,RX,RY]
- **4. Lay out and time it**: Copy scripts/scene_template.py next to the layers as scene.py, set PAPERCUT_SKILL to this skill's scripts folder, edit CONFIG (size, duration, BANDS, LYRICS) and the scene-specific
- **5. Check, render, add sound**: python3 scene.py still            # Read stills.jpg before rendering
- **Files**: scripts/cutout.py: Muse zip → SKY / bands / heroes (+ paint_out, mirror_whole), check sheet.

## What it needs

- Higgsfield connector (paid credits) for AI images, video, voice or music
- Runway connector (optional, paid credits)
- Pictures you make in Muse or Gemini from prompts the skill writes (free)
- ffmpeg on the computer running the skill
- A depth model (Depth Anything; the skill downloads it)

## Files

- `SKILL.md`
- `fonts/Cinzel.ttf`
- `fonts/OFL.txt`
- `fonts/YatraOne.ttf`
- `references/muse_prompts.md`
- `scripts/cutout.py`
- `scripts/engine.py`
- `scripts/scene_template.py`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
