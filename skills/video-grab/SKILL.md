---
name: "video-grab"
description: "Let Claude watch a video from a link (YouTube, Instagram, TikTok, X, direct URL): download it, extract frames, transcribe the audio, understand it, then delete the downloaded media to free space. Use for /video-grab followed by a link, or when the user asks Claude to watch or analyse a video link."
---

# Video Grab: watch a video from a link

The purpose is for YOU (Claude) to understand the video. You download it, look at its frames, read its transcript, write down what you understood, then delete the heavy downloaded files so they don't eat disk space.

## Step 1: Popup for inputs (before any work)
If no link came with the command, ask for it in text. Then ONE AskUserQuestion popup:
1. **Frames**: Scene changes (recommended) | Every 2 seconds | 12 evenly spaced
2. **Audio language**: Auto-detect | Telugu | Hindi | English
3. **What should I focus on?**: General understanding | Style & editing (cuts, transitions, lighting, text) | Script & hook (what's said) | Everything

## Step 2: Pick where to run (in this order)
The cloud workspace usually CANNOT reach YouTube/Instagram/TikTok or the Whisper model hosts.

**A. The user's computer (preferred).** If `mcp__remote-devices__device_bash` is available (load it via ToolSearch), run everything there inside a connected folder (ask for one with `device_request_folder_access` if none is connected, e.g. ~/Downloads). Work in `video-grab/<title>/`.
- Check for tools: `yt-dlp --version`, `ffmpeg -version`, `python3 -c "import faster_whisper"`. If any are missing, ask once before installing: `pip install -U yt-dlp faster-whisper` (ffmpeg: `brew install ffmpeg` on macOS, `winget install ffmpeg` on Windows).
- To view frames, stage the contact sheets and selected frames into the workspace with `device_stage_files`, then Read them.

**B. The cloud workspace.** If no device shell is available: try `yt-dlp` here once. If the site is refused, don't retry with other tools:
- For a YouTube link, get the transcript with `vidiq_video_transcript`.
- For frames, ask the user to attach the video file (or connect the desktop app), then continue from Step 4 with that file.
- If Whisper can't download its model here, say so and use the vidIQ transcript or route A.

## Step 3: Download
```
yt-dlp -f "bv*[height<=720]+ba/b[height<=720]" --merge-output-format mp4 \
  --write-info-json --no-playlist -o "video-grab/%(title).60s/video.%(ext)s" "LINK"
```
720p is enough for watching and keeps the download small. For login-only or private posts, tell the user; use `--cookies-from-browser chrome` only if they ask.

## Step 4: Frames + contact sheets
In the output folder, with the video at `video.mp4`:
- Scene changes: `ffmpeg -i video.mp4 -vf "select='gt(scene,0.3)',scale=640:-1" -vsync vfr -q:v 4 frames/s_%04d.jpg`. If fewer than 6 frames come out, retry at 0.2; if more than 60, retry at 0.45.
- Every N s: `ffmpeg -i video.mp4 -vf "fps=1/N,scale=640:-1" -q:v 4 frames/f_%04d.jpg`
- N evenly spaced: get the duration with ffprobe, then extract one frame with `-ss` at `duration*(i+0.5)/N` for each i.
- Contact sheets with timestamps burned in (better for understanding pacing): `ffmpeg -i video.mp4 -vf "fps=1/STEP,scale=320:-1,drawtext=text='%{pts\:hms}':x=6:y=6:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.5,tile=4x4" -q:v 4 sheet_%02d.jpg`, where STEP = duration/16 per sheet (use several sheets for long videos, max ~6).
- Read every contact sheet, plus 2-4 individual frames where detail matters (text on screen, faces, lighting).

## Step 5: Transcribe
```
ffmpeg -i video.mp4 -vn -ac 1 -ar 16000 audio.wav
```
Write and run `transcribe.py`:
```python
import sys, json
from faster_whisper import WhisperModel
lang = None if sys.argv[2] == "auto" else sys.argv[2]
m = WhisperModel(sys.argv[3] if len(sys.argv) > 3 else "small", compute_type="int8")
segs, info = m.transcribe(sys.argv[1], language=lang, vad_filter=True)
ts = lambda t: f"{int(t//3600):02}:{int(t%3600//60):02}:{int(t%60):02},{int(t%1*1000):03}"
txt, srt = [], []
for i, s in enumerate(segs, 1):
    txt.append(f"[{int(s.start//60)}:{int(s.start%60):02}] {s.text.strip()}")
    srt.append(f"{i}\n{ts(s.start)} --> {ts(s.end)}\n{s.text.strip()}\n")
open("transcript.txt", "w").write("\n".join(txt))
open("transcript.srt", "w").write("\n".join(srt))
print("language:", info.language, "lines:", len(txt))
```
Run it as `python3 transcribe.py audio.wav auto` (or te / hi / en). The model is `small` by default; use `medium` for Telugu/Hindi or songs if the machine can handle it. The first run downloads the model (about 0.5-1.5 GB), so tell the user. Read `transcript.txt`. If it's mostly music or garbled, say so.

## Step 6: Understand the video
Combine the frames (with timestamps) and the transcript into `summary.md`:
- **Basics**: title, source link, creator, duration, language (from video.info.json / ffprobe)
- **What happens**: a timeline of 5-10 beats, each with a timestamp, the visual and what's said
- **Focus section** (what the user chose in the popup), e.g. style and editing: cut rhythm, transitions, camera moves, lighting, colour, on-screen text and fonts, music; or script and hook: the first 3 seconds, structure, call to action
- **Key takeaways**: 3-5 bullets
Then give the user a short version of this in chat and answer whatever they asked about the video.

## Step 7: Clean up (always, once Step 6 is done)
Delete the heavy downloaded and intermediate media, and KEEP the small files that hold the understanding:
- **Delete**: `video.mp4` (or whatever yt-dlp downloaded), `audio.wav`, the `frames/` folder, and any `*.part` / `*.ytdl` leftovers.
- **Keep**: `sheet_*.jpg` (contact sheets, a few hundred KB), `transcript.txt`, `transcript.srt`, `summary.md`, `video.info.json`.
- If the user explicitly says they want to keep the video, skip deleting it.

How to delete:
- Cloud workspace: `rm -rf video.* audio.wav frames/` directly.
- User's computer: run `rm` via device_bash. If it fails with "Operation not permitted", call `device_request_delete_permission` once for that connected folder (reason: "Delete the downloaded video and audio after analysing them, to free disk space"), then retry. If permission is declined, move those files into `_to_delete/` inside the same folder and tell the user they can delete that folder.
- Afterwards, show the folder size before and after (`du -sh`) in one line, so the user can see the space was freed.

## Final report (short)
- What the video is, in 2-3 lines, plus your answer to the user's question
- Where `summary.md`, the transcript and the contact sheets are
- "Freed X MB" (the result of the cleanup)

## Rules
- Only for videos the user owns, or for personal reference/research. Don't help get around paywalls, DRM or private accounts, and remind them once not to re-upload others' content.
- Never skip the cleanup step unless the user asked to keep the video.