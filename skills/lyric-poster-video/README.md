# Lyric Poster Video

Make a lyric-poster music short like the yellow ink-comic reel: one illustrated scene per lyric line, solid poster background, big brush lyrics flying in, face close-up and creator card.

![Lyric Poster Video example](../../images/lyric-poster-video.jpg)

*The look: a bold ink-comic scene on a flat poster colour with one big word.*

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/lyric-poster-video.skill`](../../dist/lyric-poster-video.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/lyric-poster-video` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/lyric-poster-video ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\lyric-poster-video $env:USERPROFILE\.claude\skills\`

## Related skills

[`lyric-parallax-video`](../lyric-parallax-video/README.md), [`lyric-portal-video`](../lyric-portal-video/README.md), [`one-word-lyric-video`](../one-word-lyric-video/README.md), [`lyric-building-lights-video`](../lyric-building-lights-video/README.md)

## How to use

Type `/lyric-poster-video` followed by what you want, for example:

```
/lyric-poster-video (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Reference breakdown (what makes the format work)**: Length and pacing: 15-25 s, one hard cut per sung line, roughly every 0.8-1.5 s. No transitions; the cut itself is the beat.
- **Step 0: Load**: 1. Read song-video-kit (avatar card, avatar reference element/media_ids, Higgsfield folder_id) if it exists. Without it, the avatar option is unavailable; offer /song-style-setup.
- **Step 1: Options (two AskUserQuestion popups, before any work)**: Popup 1:
- **Step 2: Timing**: With the lyric-paint package (PC): write lyrics.json from the pasted lines, then run python tools/vocals.py projects/<slug> and python tools/timing.py projects/<slug> exactly as in
- **Step 3: Shot list**: Write a table and show it to the user before generating:
- **Step 4: Prompts**: Write a style block once and reuse it in every prompt:
- **Step 5: Generate (Higgsfield)**: 1. Generate shot 1 alone first (generate_image, 9:16) and show it. Fix the style or character before batching.
- **Step 6: Assemble**: Write projects/<slug>/poster.json and render. Run --preview first (half size, fast) and check the stills; then do the full render.
- **Output**: The final MP4. Also write a caption with a comment-bait question in the reference's style ("Which <artist> song should I turn into art next?"), 3-5 hashtags, and a title.
- **Rules**: Lyrics come only from the user's paste. Never write, complete or fetch song lyrics.
- **Appendix: tools/poster_video.py**: Write this file verbatim if it's missing. It needs Python 3 with Pillow, plus ffmpeg on PATH.

## What it needs

- Higgsfield connector (paid credits) for AI images, video, voice or music
- ffmpeg on the computer running the skill
- The lyric-paint package from `tools/lyric-paint` in this repo

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
