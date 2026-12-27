# Red Ink Video

Make a Red Ink song video: red/black/off-white action-poster look, Muse-made clips cut to the song's beats with punches, ink flashes and grain, or one continuous dance over changing backgrounds.

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/red-ink-video.skill`](../../dist/red-ink-video.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/red-ink-video` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/red-ink-video ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\red-ink-video $env:USERPROFILE\.claude\skills\`

## Related skills

[`avatara-ink-video`](../avatara-ink-video/README.md), [`ink-saga-pen`](../ink-saga-pen/README.md), [`ink-saga-red`](../ink-saga-red/README.md)

## How to use

Type `/red-ink-video` followed by what you want, for example:

```
/red-ink-video (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **What the user wants (learned)**: Fresh Red Ink art only. Don't convert old paper-cut or parallax images into this look; the user turned that down.
- **Step 1: Inputs (one AskUserQuestion popup)**: 1. Song (name), and whether the audio file is coming.
- **Step 2: Muse prompts page (artifact)**: Publish one page titled "Red Ink · Muse prompts" with a Copy all for Muse button, plus a Copy button on every piece (the clipboard call inside a click handler, with "Copy failed" o
- **Step 3: Check what came back**: Unzip into its own folder and use ffprobe for size, fps and duration (Muse gives about 704×1248, 24 fps, 5 s, with its own audio, which is ignored).
- **Step 4: Build**: Shot cut: Appendix A. The music decides the cuts: the planned shot lengths snap to the nearest detected beat, and the strongest hits get a camera punch, shake and white flash.
- **Step 5: Deliver and caption**: Send the video with SendUserFile (display: render). Then offer an Instagram caption, and write it when asked:
- **If lyrics are wanted**: Ask for the lyric lines in the user's spelling. Don't reproduce lyrics of copyrighted songs yourself.
- **Appendix A: `red_ink_cut.py` (shot cut)**: import sys, json, numpy as np, cv2, subprocess, librosa
- **Appendix B: `dance_stitch.py` (trim the pose holds, one straight dance)**: import sys, json, numpy as np, cv2, subprocess, librosa
- **Appendix C: dance over the shot backgrounds**: The dance clips have their plate painted in, so cut the dancer out of every frame:

## What it needs

- Higgsfield connector (paid credits) for AI images, video, voice or music
- Runway connector (optional, paid credits)
- Pictures you make in Muse or Gemini from prompts the skill writes (free)
- ffmpeg on the computer running the skill
- Python with librosa for beat detection

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
