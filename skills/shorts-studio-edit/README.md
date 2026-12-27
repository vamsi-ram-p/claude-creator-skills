# Shorts Studio Edit

Turn the user's own long video or clips into viral-style vertical shorts: find the best moments, then add cuts, transitions, reframing, relighting/upscale and captions with Higgsfield.

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/shorts-studio-edit.skill`](../../dist/shorts-studio-edit.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/shorts-studio-edit` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/shorts-studio-edit ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\shorts-studio-edit $env:USERPROFILE\.claude\skills\`

## Related skills

[`shorts-studio-devotional`](../shorts-studio-devotional/README.md), [`shorts-studio-lite`](../shorts-studio-lite/README.md)

## How to use

Type `/shorts-studio-edit` followed by what you want, for example:

```
/shorts-studio-edit (attach your long video)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Inputs**: The source: an uploaded file, a file on the user's computer, or a YouTube link to the user's OWN video. If none is given, ask for it.
- **Step 1: Get the media into Higgsfield**: Uploaded/local file: media_upload → curl PUT → media_confirm. If the file isn't readable from here, call media_upload_widget as the only tool in that turn.
- **Step 2: Pick the moments**: YouTube link: vidiq_video_transcript. Otherwise use a transcript the user provides, or describe the footage after inspecting it.
- **Step 3: Edit plan per short**: Cut list: remove dead air and filler, add jump cuts every 2-4s, punch-in zooms on key lines.
- **Step 4: Execute with Higgsfield**: 1. get_preferences once; reuse any folder_id.
- **Output**: Each finished short, with a title, a caption and 3 hashtags
- **Rules**: Only edit footage the user owns or has rights to. If it looks like someone else's content, ask before proceeding.

## What it needs

- Higgsfield connector (paid credits) for AI images, video, voice or music
- vidIQ connector, to look up what is trending

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
