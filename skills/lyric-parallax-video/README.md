# Lyric Parallax Video

Make a Lyric Parallax song video: painted scenes split into character and background layers, a gentle 2.5D camera push, handwritten lyrics timed to the vocals.

![Lyric Parallax Video example](../../images/lyric-parallax-video.jpg)

*Our render: a painted scene with a slow 2.5D push (before the first lyric line appears).*

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/lyric-parallax-video.skill`](../../dist/lyric-parallax-video.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/lyric-parallax-video` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/lyric-parallax-video ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\lyric-parallax-video $env:USERPROFILE\.claude\skills\`

## Related skills

[`lyric-portal-video`](../lyric-portal-video/README.md), [`one-word-lyric-video`](../one-word-lyric-video/README.md), [`lyric-building-lights-video`](../lyric-building-lights-video/README.md)

## How to use

Type `/lyric-parallax-video` followed by what you want, for example:

```
/lyric-parallax-video (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **What the user liked and disliked (keep to this)**: Liked: gentle camera moves (slides 50-80 px, dolly at most 0.18), light background blur (aperture 7), faces always sharp, lyrics in the open top third, maroon text on light skies a
- **Step 1: Inputs**: Ask in text for anything missing:
- **Step 2: Timing**: Run tools/vocal_map.py song.mp3 60 (appendix). It prints the level and the mid/side ratio every 0.5 s. Vocals sit in the centre, so a high mid/side ratio means singing. Gaps in it 
- **Step 3: Shot list (show it before making anything)**: Write a table with these columns: # | time | lyric on screen | scene. Use 10-14 scenes of 2.5-5.5 s, one per line or line pair. Follow the reference video's world and story beats, 
- **Step 4: Character sheet, then the Muse prompts page**: 1. Character sheet (only when the user wants Runway, or asks for one): generate_image with model muse-image, 16:9, count 2. Full-body front view of each character plus a head close
- **Step 5: Layers**: Unzip into its own folder. Convert to src/NN.png (webp is fine) and look at a contact sheet. Then:
- **Step 6: scenes.json**: Use the format in tools/parallax_lyric.py's docstring. Proven values:
- **Step 7: Render and check**: 1. python tools/parallax_lyric.py project/scenes.json --preview (half size, about 1 min). Pull one frame per scene into a contact sheet. Check text contrast, text over faces, smear
- **Appendix A: tools/vocal_map.py**: import sys, subprocess, numpy as np
- **Appendix B: tools/cut.py (run inside the project folder)**: import sys, glob
- **Appendix C: tools/build_layers.py**: import sys, glob, numpy as np, cv2
- **Appendix D: tools/parallax_lyric.py**: Write this verbatim if it's missing (Python 3, numpy, opencv-python, Pillow, ffmpeg on PATH).

## What it needs

- Runway connector (optional, paid credits)
- Pictures you make in Muse or Gemini from prompts the skill writes (free)
- ffmpeg on the computer running the skill
- A depth model (Depth Anything; the skill downloads it)

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
