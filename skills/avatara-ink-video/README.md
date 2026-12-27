# Avatara Ink Video

Make an Avatara Ink devotional video - painted sumi-ink and gold figures (e.g. Vishnu's avatars) that change through black/gold ensō brush strokes in sync with a chanted sloka, with Amita lyrics.

![Avatara Ink Video example](../../images/avatara-ink-video.jpg)

*An example sumi-ink and gold picture of the kind the skill animates.*

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/avatara-ink-video.skill`](../../dist/avatara-ink-video.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/avatara-ink-video` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/avatara-ink-video ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\avatara-ink-video $env:USERPROFILE\.claude\skills\`

## Related skills

[`ink-saga-pen`](../ink-saga-pen/README.md), [`ink-saga-red`](../ink-saga-red/README.md), [`red-ink-video`](../red-ink-video/README.md)

## How to use

Type `/avatara-ink-video` followed by what you want, for example:

```
/avatara-ink-video (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **What the user decided (don't re-ask)**: The pictures are made by the user in Gemini or Muse (free) from prompts we provide. The transitions are coded (free); no AI video morphing unless the user asks. If they do ask: Hig
- **Step 1: Inputs, then the prompts page and Gemini file**: Ask once, in one AskUserQuestion popup: the sloka or song (text, source), the list and order of figures, opening and closing figure (e.g. Maha Vishnu), and whether a chant already 
- **Step 2: The chant**: If no chant exists, generate it with Runway generate_music, model lyria-3-pro:
- **Step 3: Tap timings**: Publish assets/tap-sync.html as "<Series> · Tap sync". Edit its N array to the names in order, and its default start and end to the section. The user loads the MP3, presses Play an
- **Step 4: Render**: 1. pip install --break-system-packages cairocffi if missing (Playwright and Chromium are used for the lyric text).
- **Step 5: Deliver**: Name the file "<Series> Reel vN.mp4" and send it with display render. Add 3 to 5 short lines on what's in it, and be honest that you checked stills, not the playback with sound. Po
- **Lessons from the first video**: A blurred-image paper fill made a dark halo around the picture. Use the picture's edge median colour instead (already in the script).

## What it needs

- Higgsfield connector (paid credits) for AI images, video, voice or music
- Runway connector (optional, paid credits)
- vidIQ connector, to look up what is trending
- Pictures you make in Muse or Gemini from prompts the skill writes (free)
- ffmpeg on the computer running the skill

## Files

- `SKILL.md`
- `assets/example-dashavatara.json`
- `assets/fonts/Amita-Bold.ttf`
- `assets/fonts/Cormorant-Italic.ttf`
- `assets/fonts/OFL.txt`
- `assets/prompt-page-template.html`
- `assets/tap-sync.html`
- `scripts/render.py`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
