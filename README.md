# Claude Creator Skills

Skills for [Claude](https://claude.ai) that make lyric videos, devotional reels, 3D-without-glasses videos and short-form content, plus a few helpers for working with Claude.

![Examples](images/hero.jpg)

## Install

### In the Claude app (claude.ai, desktop, phone)

1. Download the `.skill` file you want from the [`dist/`](dist) folder.
2. In Claude, open **Settings → Capabilities → Skills** (or the Plugins page) and upload it.
3. Type `/<skill-name>` in a chat.

### In Claude Code

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
# all skills for your user:
cp -r claude-creator-skills/skills/* ~/.claude/skills/
# or just one:
cp -r claude-creator-skills/skills/lyric-parallax-video ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\* $env:USERPROFILE\.claude\skills\`

The lo-fi song-video skills, `lyric-poster-video` and `stereo-3d-video` use the **lyric-paint** package. Keep the repo cloned and point Claude to `tools/lyric-paint`, or copy that folder next to your projects.

## The skills

### Lyric & song videos

| Skill | What it does |
|---|---|
| [`/living-ink-lyric-video`](skills/living-ink-lyric-video/README.md) | Make a Living Ink lyric video: hand-drawn ink posters on one flat paper colour per mood (mass, romance, melody, sad, folk), that move and turn into each other with the song. |
| [`/lyric-parallax-video`](skills/lyric-parallax-video/README.md) | Make a Lyric Parallax song video: painted scenes split into character and background layers, a gentle 2.5D camera push, handwritten lyrics timed to the vocals. |
| [`/lyric-portal-video`](skills/lyric-portal-video/README.md) | Make a Lyric Portal song video: Lyric Parallax scenes that flow into each other through windows, mirrors, sky, leaves or mist, ending on an album-cover pull-back. |
| [`/one-word-lyric-video`](skills/one-word-lyric-video/README.md) | Make a "One word at a time" lyric video - a moody painted city in one colour grade, one big tall serif word per beat in the empty sky, and window lights switching on and off to the beat. |
| [`/lyric-building-lights-video`](skills/lyric-building-lights-video/README.md) | Make a Lyric Building Lights video - painted city towers whose window lights move with the song (Beat lights or Equalizer), one big serif word at a time in the sky. |
| [`/lyric-poster-video`](skills/lyric-poster-video/README.md) | Make a lyric-poster music short like the yellow ink-comic reel: one illustrated scene per lyric line, solid poster background, big brush lyrics flying in, face close-up and creator card. |
| [`/lyric-layer-papercut-video`](skills/lyric-layer-papercut-video/README.md) | Make a paper-cut build-up song or verse video, where each scene assembles itself from full-width torn-paper bands (sky, far, middle, front, hero) with lyrics on paper strips. |
| [`/lyric-toon-city`](skills/lyric-toon-city/README.md) | Make a Lyric Toon City song video, with stylized 3D cartoon characters in photo-real places that fit the song, Muse images and Muse animation, and handwritten lyrics synced in code. |
| [`/red-ink-video`](skills/red-ink-video/README.md) | Make a Red Ink song video: red/black/off-white action-poster look, Muse-made clips cut to the song's beats with punches, ink flashes and grain, or one continuous dance over changing backgrounds. |

### Devotional & story reels

| Skill | What it does |
|---|---|
| [`/avatara-ink-video`](skills/avatara-ink-video/README.md) | Make an Avatara Ink devotional video - painted sumi-ink and gold figures (e.g. Vishnu's avatars) that change through black/gold ensō brush strokes in sync with a chanted sloka, with Amita lyrics. |
| [`/ink-saga-pen`](skills/ink-saga-pen/README.md) | Make a seamless pen-ink engraving story reel (detailed black-and-white linework, one fire-red accent) from a story, song or reference video. |
| [`/ink-saga-red`](skills/ink-saga-red/README.md) | Make a seamless red-ink silhouette story reel (cream paper, black silhouettes, blood-red sun) from a story, song or reference video. |
| [`/stereo-3d-video`](skills/stereo-3d-video/README.md) | Make a "3D without glasses" vertical video - two side-by-side views of a scene, one per eye, that pop into real depth when viewed the parallel way, with an animated how-to-see-it tutorial, optional song or sloka audio and synced Telugu/English lyrics. |

### Lo-fi song videos with your own avatar

| Skill | What it does |
|---|---|
| [`/song-style-setup`](skills/song-style-setup/README.md) | One-time setup for the song-video skills: studies the user's uploaded anime/lo-fi style videos and images, saves 5+ style cards and registers the user's animated avatar in Higgsfield. |
| [`/song-video-me`](skills/song-video-me/README.md) | Generate a lo-fi/anime video for a song starring the user's own animated avatar (saved in the song-video kit), in one of their styles: a looping visualizer or a beat-synced music video. |
| [`/song-video-random`](skills/song-video-random/README.md) | Generate a lo-fi/anime video for a song featuring random (non-user) characters in one of the saved styles: a looping visualizer or a beat-synced music video. |
| [`/song-video-duo`](skills/song-video-duo/README.md) | Make a song video of two characters listening together (the user's avatar plus someone, or two random characters), as a still picture with lyrics on top or as an animated/music-video version. |

### Shorts & Reels

| Skill | What it does |
|---|---|
| [`/shorts-studio`](skills/shorts-studio/README.md) | Find viral Shorts/Reels/TikToks in a niche, extract their formula (hook, pacing, cuts, transitions, lighting) and generate an original 9:16 short with Higgsfield. |
| [`/shorts-studio-devotional`](skills/shorts-studio-devotional/README.md) | Make devotional, Indian mythology, history or kids' education shorts: viral-pattern research, a script in Telugu/Hindi/English, a cinematic shot list, then Higgsfield scenes, voiceover and music. |
| [`/shorts-studio-edit`](skills/shorts-studio-edit/README.md) | Turn the user's own long video or clips into viral-style vertical shorts: find the best moments, then add cuts, transitions, reframing, relighting/upscale and captions with Higgsfield. |
| [`/shorts-studio-lite`](skills/shorts-studio-lite/README.md) | Cheapest path to a short: one topic plus an optional viral reference link becomes one generated 9:16 video in a single Higgsfield call. |

### Working with Claude

| Skill | What it does |
|---|---|
| [`/video-grab`](skills/video-grab/README.md) | Let Claude watch a video from a link (YouTube, Instagram, TikTok, X, direct URL): download it, extract frames, transcribe the audio, understand it, then delete the downloaded media to free space. |
| [`/one-liner`](skills/one-liner/README.md) | Turn a terse one-line request into 3-4 elaborated prompt options for the user to pick from before any work starts. |
| [`/ceo-mode`](skills/ceo-mode/README.md) | Plan a task with the top model, then delegate execution to the cheapest capable model (Haiku/Sonnet/Opus) via subagents and review the results. |

## Good to know

- **Costs:** skills that use Higgsfield or Runway spend credits on those services and always show the price and wait for your yes. Most lyric skills run free: you make the pictures in Muse or Gemini from prompts the skill writes, and the video is built in code.
- **Computer:** the video skills run Python and ffmpeg. They work in Claude with a code workspace, or in Claude Code on your own computer.
- **Lyrics and music:** you supply the song and its lyrics. Examples in this repo use placeholder words instead of real lyrics.
- `lyric-layer-papercut-video` is also known as `paper-cut-build-up`.

## Licence

Skills and code: MIT (see `LICENSE`). Fonts in `fonts/` folders: SIL Open Font License (see each `OFL.txt`). `tools/lyric-paint/lib/` bundles p5.js (LGPL-2.1) and p5.brush (MIT). Example pictures were made with AI image tools for these skills.
