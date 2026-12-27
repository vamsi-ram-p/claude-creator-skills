# One Word Lyric Video

Make a "One word at a time" lyric video - a moody painted city in one colour grade, one big tall serif word per beat in the empty sky, and window lights switching on and off to the beat. Use for /one-word-lyric-video, or when the user picks "One word at a time" from the catalogue.

![One Word Lyric Video example](../../images/one-word-lyric-video.jpg)

*The look: a moody painted city in one colour, one big serif word in the sky.*

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/one-word-lyric-video.skill`](../../dist/one-word-lyric-video.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/one-word-lyric-video` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/one-word-lyric-video ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\one-word-lyric-video $env:USERPROFILE\.claude\skills\`

## Related skills

[`lyric-parallax-video`](../lyric-parallax-video/README.md), [`lyric-portal-video`](../lyric-portal-video/README.md), [`lyric-building-lights-video`](../lyric-building-lights-video/README.md)

## How to use

Type `/one-word-lyric-video` followed by what you want, for example:

```
/one-word-lyric-video (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **What the user wants (learned)**: Match the catalogue example exactly. When the request comes from the catalogue, open the example clip (clips/s04.mp4) and copy its look. Don't invent a different look (the first Ma
- **Step 1: Inputs**: From the request (ask only for what's missing): the song, start and end times, the lyrics for that part, and the audio file. YouTube and YouTube Music links can't be downloaded fro
- **Step 2: Muse prompts (4 images)**: Two scenes, each as a dark version and a lit version. The lit version is made with Muse's edit on the dark image, so nothing moves. Adapt the place and the small figure to the song
- **Step 3: Timing**: pip install --break-system-packages librosa soundfile matplotlib opencv-python-headless pillow
- **Step 4: Config and render**: Copy examples/makeba.json next to the files and edit it:
- **Step 5: Deliver**: Copy to /mnt/user-data/outputs/<Song> - One word at a time.mp4 and send with SendUserFile. If the laptop is connected, also write it to ~/Downloads/<song>-lyric/ with device_commit
- **Files**: scripts/render.py: the renderer (lights, words, crossfades, audio).

## What it needs

- Pictures you make in Muse or Gemini from prompts the skill writes (free)
- Python with librosa for beat detection

## Files

- `SKILL.md`
- `examples/makeba.json`
- `fonts/BodoniModa-500.ttf`
- `fonts/OFL.txt`
- `scripts/analyze.py`
- `scripts/render.py`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
