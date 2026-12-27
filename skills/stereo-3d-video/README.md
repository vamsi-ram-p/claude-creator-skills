# Stereo 3D Video

Make a "3D without glasses" vertical video - two side-by-side views of a scene, one per eye, that pop into real depth when viewed the parallel way, with an animated how-to-see-it tutorial, optional song or sloka audio and synced Telugu/English lyrics. Use for /stereo-3d-video, or when the user wants a 3D illusion, stereogram or no-glasses 3D reel.

![Stereo 3D Video example](../../images/stereo-3d-video.jpg)

*Our render: two side-by-side views that pop into 3D when you look through the screen.*

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/stereo-3d-video.skill`](../../dist/stereo-3d-video.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/stereo-3d-video` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/stereo-3d-video ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\stereo-3d-video $env:USERPROFILE\.claude\skills\`

## Related skills

[`lyric-parallax-video`](../lyric-parallax-video/README.md), [`lyric-portal-video`](../lyric-portal-video/README.md), [`one-word-lyric-video`](../one-word-lyric-video/README.md), [`lyric-building-lights-video`](../lyric-building-lights-video/README.md)

## How to use

Type `/stereo-3d-video` followed by what you want, for example:

```
/stereo-3d-video (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **1. Ask for the inputs first (one popup)**: Before any work, ask with AskUserQuestion (or in plain text if it is unavailable):
- **2. Get the picture and its depth**: The engine has two modes; pick by what the user has.
- **3. Write scene.json**: Put the pictures, audio and fonts in a project folder, e.g. claude/stereo/<name>/.
- **Big-panel, one-line, looping layout (recommended for reels)**: "duration": 10, "loop": true, "loops": 3,
- **4. Render and check**: python scripts/stereo.py <project>/scene.json --still 6      # PNG of one frame
- **Multi-scene stories (`scripts/sequence.py`)**: For a story told across several pictures (e.g. Krishna teaching → Maha Vishnu → Arjuna in awe), write sequence.json and run python scripts/sequence.py <project>/sequence.json [--st
- **Comfort rules (break these and the 3D fails or hurts)**: Keep max_disparity at or below about 5% of the panel width (about 25 px). More looks deeper but splits into double images.
- **Deliver**: Send the MP4, and say in one line which parts came from code and which used credits. Offer one next step, such as a Telugu tutorial version or a series of 3D scenes for the channel

## What it needs

- Higgsfield connector (paid credits) for AI images, video, voice or music
- ffmpeg on the computer running the skill
- The lyric-paint package from `tools/lyric-paint` in this repo
- A depth model (Depth Anything; the skill downloads it)
- Vocal separation (Demucs) for lyric timing
- Speech recognition (faster-whisper) for timing or transcripts
- Headless Chrome for rendering text in Telugu, Hindi and other scripts

## Files

- `SKILL.md`
- `scripts/depth.py`
- `scripts/depth_onnx.py`
- `scripts/hidden.py`
- `scripts/sequence.py`
- `scripts/stereo.py`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
