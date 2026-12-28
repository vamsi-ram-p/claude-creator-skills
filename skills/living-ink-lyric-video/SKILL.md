---
name: living-ink-lyric-video
description: Make a Living Ink lyric video - hand-drawn ink posters on one flat paper colour per mood, that move and turn into each other with the song. Use for /living-ink-lyric-video, or for a yellow ink-comic (mass) or soft ink (romance, melody) song video.
---

# Living Ink lyric video

A 9:16 song video made of ink drawings on flat coloured paper. Every sung phrase is one drawing with a poetic, oversized object. The drawing **moves a little**, then its main object **physically becomes** the next drawing. The words are painted in the empty top quarter.

It works for any genre. The ink look never changes. Paper colour, pace, transition feel and lettering follow the song.

The user makes the pictures (Muse, Gemini, Flow) from prompts you write. The clips are made with Wan 2.2 in Google Colab. You time everything and add the words in code.

## The ten rules

1. **The music decides the number of pictures, not the genre.** Measure beat, melody and sung phrases first (`scripts/song_map.py`), then the scenes. A romantic song with a good beat can have many pictures, a mass song with a held note only one.
2. **One idea per picture**, taken from the meaning of the sung phrase. Show it literally but poetically.
3. **One thing is far too big.** A moon to sleep in, a boot over a city, an eye that holds a person. Change the scale from picture to picture: tiny in a huge scene, then a close face, then medium.
4. **One flat paper colour per part of the song.** It changes only between parts, never between pictures. Ink, cream, skin tones and one accent colour, nothing else.
5. **The top quarter stays empty** for the words. Never put words, letters or numbers in a picture.
6. **Change by transformation, never by fading.** The main object of one picture becomes the main object of the next: lashes become a moon, a curtain becomes a heart. Choose each scene so that this is possible.
7. **Everything lives.** In slower songs every picture also moves in place: breath, hair, cloth, water, light, a slow turn. No camera moves in that phase.
8. **The same people throughout.** One character sheet each, attached to every request, with one fixed description. Two people never swap clothes.
9. **The picture lands on the first syllable** of its phrase. The change happens before it, not after it.
10. **The lettering fits the voice.** Jagged for shouting, brush script for singing, thin handwriting for whispering.

## Genres at a glance

Colours, pace, movement and lettering for each mood are in `references/genres.md`. Read it before planning. The main ones:

| Mood | Paper | Accent | Change | Lettering |
|---|---|---|---|---|
| Mass, dance | signal yellow `#FDCD1C` | bright red `#CE1814` | explosive, 0.4 to 0.6 s | jagged (`brush_letters.py`) |
| Romance | dusty rose `#F4B2B2` | deep crimson `#B01030` | flowing, 1.2 to 1.6 s | Kaushan Script |
| Melody, rain | misty blue `#96BED4` | crimson or coral | flowing, 1.8 to 2.4 s | Bad Script |
| Sad, longing | grey lilac `#C9C4D4` | dark wine `#781C3C` | slow, 2 to 3 s | Bad Script |
| Folk, wedding | marigold `#F6922C` | crimson `#AA1428` | lively, 0.7 to 1 s | Kalam |

One song may use two moods: a lively pallavi on rose, a soothing charanam on blue.

## Steps

### 1. Ask once
Needs: the mp3, the part or parts (start and end), the lyrics **pasted by the user**, who appears (character sheets, or original people you describe), and the mood if it is not obvious. Never write or look up lyrics. If a time given for a video link does not match the mp3, trust the mp3 and say so.

### 2. Map the song
`python scripts/song_map.py song.mp3 START END --language te --out map.json`

- Correct START and END to whole sung phrases. Tell the user what you changed.
- Pick the picture count per part from the result: `rapid_two_beats`, `lively_half_bar`, `flowing_one_bar` or `soothing_two_bars`. Then adjust so that each picture belongs to one phrase of meaning.
- No picture shorter than 0.35 s (fast) or 1.8 s (with movement in place). Longest 6 s.
- For Reels, prefer 20 to 45 seconds.

### 3. Plan the scenes
Write `plan.json` (`references/plan-format.md`, example in `assets/example-romance-plan.json`). For each picture: start time, title, who, scene, movement, change. Read `references/pictures.md` for how to write scenes and chains of transformations. Show the user a short table (time, picture, what it becomes) with the prompts.

### 4. Build
`python scripts/build.py plan.json OUT` writes:
- `<Title>_picture_prompts.md`: the user gives this one file to the image tool.
- `<Title>_colab.ipynb`: **Run all** makes every clip, joins each part with the song, saves to Google Drive and switches the machine off.

Tell the user to test with pictures 01 to 03 first.

### 5. Check the pictures
Look at every picture before the clips are made: right number, right person, empty top quarter, flat paper, no letters, two arms and two legs. List what to redo, by number.

### 6. Words
Write `lyrics.json` from the user's own text and the word times in `map.json`: one entry per sung phrase, `accent` = the one word that carries the feeling. If the file is in the Drive folder, the notebook paints the words too. Otherwise run `scripts/living_ink.py`. For mass songs use `scripts/brush_letters.py`: one huge word at a time, letters fly in, black and red in turn.

### 7. Check and deliver
Pull four frames a second into contact sheets. Look for swapped clothes, photo-like faces, dark or hatched paper, hard cuts, words over faces and words that come late. Redo single clips with another seed. Say honestly that you checked still frames and cannot hear the song.

## What was learned the hard way
Read `references/lessons.md` before changing the model, the prompts or the timing.

## Limits
- Lyrics only from the user's paste. Do not put them in the plan, the prompts or the repository.
- Original people by default. If the user brings a sheet of a well-known actor, never name the actor in a prompt, and suggest an "AI-made" label.
- Mention once that a film song can get a copyright claim.
- Paid models only after the user has seen the price.
