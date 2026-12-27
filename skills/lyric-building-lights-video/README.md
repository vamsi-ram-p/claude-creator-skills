# Lyric Building Lights Video

Make a Lyric Building Lights video - painted city towers whose window lights move with the song (Beat lights or Equalizer), one big serif word at a time in the sky. Use for /lyric-building-lights-video, or when the user picks "One word at a time" from the catalogue.

![Lyric Building Lights Video example](../../images/one-word-lyric-video.jpg)

*Same look as One Word at a Time; here the window lights move with the beat.*

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/lyric-building-lights-video.skill`](../../dist/lyric-building-lights-video.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/lyric-building-lights-video` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/lyric-building-lights-video ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\lyric-building-lights-video $env:USERPROFILE\.claude\skills\`

## Related skills

[`lyric-parallax-video`](../lyric-parallax-video/README.md), [`lyric-portal-video`](../lyric-portal-video/README.md), [`one-word-lyric-video`](../one-word-lyric-video/README.md)

## How to use

Type `/lyric-building-lights-video` followed by what you want, for example:

```
/lyric-building-lights-video (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Two light options: ask which one (or both)**: 1. Beat lights. Lights switch on with the beat and stay on, building the city up. A vocal hook flashes with the singing.
- **What the user wants (learned)**: Sync to the singing when there's a vocal hook, not to the music. For a hook like "Dheema", put one quick flash (about 0.1 s) at the start of each syllable: one on "Dhee", one on "M
- **Step 1: Inputs**: From the request, ask only for what's missing: the song, the sections (start and end times), the lyrics for each section, the audio file, and the light option. YouTube links can't 
- **Step 2: Muse prompts (one .txt file, 4 images)**: Two scenes, each as a dark version and a lit version. Make the lit version with Muse's edit on the dark image, so nothing moves between them. Proven prompts (the Dheema towers):
- **Step 3: Audio analysis (per section)**: pip install --break-system-packages librosa soundfile matplotlib opencv-python-headless pillow demucs scipy
- **Step 4: Config (copy an example and edit)**: Common keys: audio, audio_start, duration, beats_file, hits_file, output, words ({t, word, size L|M|S, end?}), cuts ({t, scene}), big_words, glow (0.8), fade_in and fade_out (0.03 
- **Step 5: Render, check, stitch**: python3 scripts/render.py part.json stills 1.0 5.0 9.0    # look at frames first
- **Files**: scripts/render.py: the renderer (all light modes, words, crossfades, glow, audio).

## What it needs

- Pictures you make in Muse or Gemini from prompts the skill writes (free)
- ffmpeg on the computer running the skill
- Python with librosa for beat detection
- Vocal separation (Demucs) for lyric timing

## Files

- `SKILL.md`
- `examples/dheema_beat_1_intro.json`
- `examples/dheema_beat_2_main.json`
- `examples/dheema_eq_1_intro.json`
- `examples/dheema_eq_2_main.json`
- `examples/makeba.json`
- `fonts/BodoniModa-500.ttf`
- `fonts/OFL.txt`
- `scripts/align.py`
- `scripts/analyze.py`
- `scripts/eq_features.py`
- `scripts/render.py`
- `scripts/towers.py`
- `scripts/vocal_notes.py`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
