# plan.json

```json
{"slug": "mysong", "title": "My Song",
 "characters": [{"id": "him", "name": "THE MAN", "look": "an adult man ... No glasses.", "make_sheet": true}],
 "heights": "She is half a head shorter than he is.",
 "sections": [{"name": "Part 1", "start": 25.0, "end": 66.0, "paper": "dusty rose", "paper_hex": "#F4B2B2", "accent": "deep crimson", "accent_hex": "#B01030",
               "font": "Kaushan Script", "feel": "slow", "live": true, "change_seconds": 1.35, "change_frames": 33}],
 "pictures": [{"n": 1, "at": 25.0, "title": "Open eyes", "who": "both", "scene": "...", "move": "...", "change": "..."}]}
```

- Times are seconds in the mp3. The first picture of a section starts with the section.
- `n` runs 1, 2, 3 ... through all sections (at most 99). `who` is a character id, `both`, or free text.
- `make_sheet`: false when the user already has a sheet for this person.
- `scene` goes into the picture prompts. `move` (in place) and `change` (into the next picture) go into the notebook. The last picture of a section needs no `change`.
- `live`: true makes a movement clip for every picture. `feel`: `slow` or `fast` sets the wording of the change.
- `change_frames` is 4n+1: 17 for changes under 0.5 s, 33 for up to 1.5 s, 49 for about 2 s. The length of the movement clips is worked out from the gap.
- Fonts: Kaushan Script, Bad Script, Kalam, Charm, Amita, Yesteryear.
- No lyrics in this file.

`lyrics.json` (from the user's own text, never published):
`[{"start": 25.2, "end": 29.4, "text": "your phrase here", "accent": [1]}]`
