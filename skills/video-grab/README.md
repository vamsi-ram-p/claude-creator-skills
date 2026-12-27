# Video Grab

Let Claude watch a video from a link (YouTube, Instagram, TikTok, X, direct URL): download it, extract frames, transcribe the audio, understand it, then delete the downloaded media to free space. Use for /video-grab followed by a link, or when the user asks Claude to watch or analyse a video link.

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/video-grab.skill`](../../dist/video-grab.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/video-grab` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/video-grab ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\video-grab $env:USERPROFILE\.claude\skills\`

## Related skills

[`one-liner`](../one-liner/README.md), [`ceo-mode`](../ceo-mode/README.md)

## How to use

Type `/video-grab` followed by what you want, for example:

```
/video-grab https://www.youtube.com/watch?v=...
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Step 1: Popup for inputs (before any work)**: If no link came with the command, ask for it in text. Then ONE AskUserQuestion popup:
- **Step 2: Pick where to run (in this order)**: The cloud workspace usually CANNOT reach YouTube/Instagram/TikTok or the Whisper model hosts.
- **Step 3: Download**: yt-dlp -f "bv[height<=720]+ba/b[height<=720]" --merge-output-format mp4 \
- **Step 4: Frames + contact sheets**: In the output folder, with the video at video.mp4:
- **Step 5: Transcribe**: ffmpeg -i video.mp4 -vn -ac 1 -ar 16000 audio.wav
- **Step 6: Understand the video**: Combine the frames (with timestamps) and the transcript into summary.md:
- **Step 7: Clean up (always, once Step 6 is done)**: Delete the heavy downloaded and intermediate media, and KEEP the small files that hold the understanding:
- **Final report (short)**: What the video is, in 2-3 lines, plus your answer to the user's question
- **Rules**: Only for videos the user owns, or for personal reference/research. Don't help get around paywalls, DRM or private accounts, and remind them once not to re-upload others' content.

## What it needs

- vidIQ connector, to look up what is trending
- ffmpeg on the computer running the skill
- Speech recognition (faster-whisper) for timing or transcripts
- yt-dlp for downloading the video
- Headless Chrome for rendering text in Telugu, Hindi and other scripts

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
