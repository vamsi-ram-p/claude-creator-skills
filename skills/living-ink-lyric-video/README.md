# Living Ink Lyric Video

Make a Living Ink lyric video: hand-drawn ink posters on one flat paper colour per mood, that move and turn into each other with the song.

![Living Ink Lyric Video example](../../images/living-ink-lyric-video.jpg)

*One drawing style, five moods: the paper, the accent colour and the lettering change with the song.*

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/living-ink-lyric-video.skill`](../../dist/living-ink-lyric-video.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/living-ink-lyric-video` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/living-ink-lyric-video ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\living-ink-lyric-video $env:USERPROFILE\.claude\skills\`

## Related skills

[`lyric-poster-video`](../lyric-poster-video/README.md), [`red-ink-video`](../red-ink-video/README.md), [`ink-saga-pen`](../ink-saga-pen/README.md)

## How to use

```
/living-ink-lyric-video (attach the song, paste its lyrics, and say which part to use)
```

## How it works

1. **Listen:** tempo, sung phrases and word times decide how many pictures there are.
2. **Plan:** one poetic scene per phrase, each built so that its main object can become the next one.
3. **Draw:** you get one prompt file for Muse, Gemini or Flow.
4. **Move:** a Google Colab notebook makes every picture move and turns it into the next one (Wan 2.2). One click, results in your Google Drive.
5. **Letter:** the words are painted in a style that fits the mood.

## The moods

| Mood | Paper | Lettering |
|---|---|---|
| Mass, dance | signal yellow | jagged brush capitals |
| Romance | dusty rose | Kaushan Script |
| Melody, rain | misty blue | Bad Script |
| Sad, longing | grey lilac | Bad Script |
| Folk, wedding | marigold | Kalam |

A song can use two moods, for example a lively chorus on rose and a soothing verse on blue.

## What it needs

- An image tool for the pictures (Muse, Gemini or Google Flow)
- Google Colab with an A100 or L4 GPU (paid Colab units, or the units included in a Google AI plan)
- Python and ffmpeg where Claude runs; demucs and faster-whisper make the timing exact

## Files

- `SKILL.md`: the ten rules and the steps
- `references/`: moods, picture writing, plan format, lessons
- `scripts/song_map.py`: measures a song section
- `scripts/build.py`: plan to picture prompts and Colab notebook
- `scripts/living_ink.py`: joins the clips to the song and paints the words
- `scripts/brush_letters.py`: the jagged brush alphabet
- `assets/`: example plan and fonts

## Notes

- Write or paste your own lyrics. The skill never types out song lyrics for you.
- Only use songs, pictures and people you have the rights to post.
- Fonts: SIL Open Font License, see `assets/fonts/`.
