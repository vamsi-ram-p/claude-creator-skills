# Lyric Portal Video

Make a Lyric Portal song video: Lyric Parallax scenes that flow into each other through windows, mirrors, sky, leaves or mist, ending on an album-cover pull-back.

![Lyric Portal Video example](../../images/lyric-portal-video.jpg)

*Two scenes melting into each other, the way Lyric Portal hands one scene to the next.*

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/lyric-portal-video.skill`](../../dist/lyric-portal-video.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/lyric-portal-video` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/lyric-portal-video ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\lyric-portal-video $env:USERPROFILE\.claude\skills\`

## Related skills

[`lyric-parallax-video`](../lyric-parallax-video/README.md), [`one-word-lyric-video`](../one-word-lyric-video/README.md), [`lyric-building-lights-video`](../lyric-building-lights-video/README.md)

## How to use

Type `/lyric-portal-video` followed by what you want, for example:

```
/lyric-portal-video (attach the song, paste its lyrics, and say which part to use)
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Before starting**: Follow every step and rule of lyric-parallax-video for inputs, timing, the Muse prompts page, cut-outs, layers, lyrics, colours, rendering and re-encoding. Its user preferences app
- **Planning the chain (the part that differs)**: Plan the transitions together with the shot list. Each scene needs an exit into the next, so write the Muse prompts with that exit painted in.
- **Building portal.json**: 1. Build scenes.json exactly as in lyric-parallax-video, then copy it to portal.json.
- **Render and check**: 1. Test only the joins first: python tools/portal_lyric.py project/portal.json --preview --from 4 --to 7 (half size, about 20 s per 4 scenes).
- **Appendix: tools/portal_lyric.py**: Write this verbatim if it's missing. It imports tools/parallax_lyric.py from the same folder.

## What it needs

- Pictures you make in Muse or Gemini from prompts the skill writes (free)
- ffmpeg on the computer running the skill
- A depth model (Depth Anything; the skill downloads it)

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
