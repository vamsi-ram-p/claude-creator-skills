---
name: avatara-ink-video
description: Make an Avatara Ink devotional video - painted sumi-ink and gold figures (e.g. Vishnu's avatars) that change through black/gold ensō brush strokes in sync with a chanted sloka, with Amita lyrics. Use for /avatara-ink-video.
---

# Avatara Ink video

A 9:16 devotional video for the Express Through Songs Instagram page (16:9 YouTube later, only once the Reel is approved). A series of painted figures on cream paper (black sumi ink, gold leaf, one indigo touch) appears one after another. Each change is a **black ensō brush ring plus a gold stroke** painted around the figure, while the old figure bleeds away like ink into the next. The changes land exactly on the moments each name is chanted. Sanskrit lyrics are written in **Amita** at the top, with the **avatar's name in English** in gold italic underneath.

First made with the Mahabharata (Narayaniya) sloka "हंसः कूर्मश्च मत्स्यश्च…" for the ten avatars of Vishnu, opening and closing on Maha Vishnu. `assets/example-dashavatara.json` holds that video's exact config and timings.

## What the user decided (don't re-ask)
- **The pictures are made by the user** in Gemini or Muse (free) from prompts we provide. The **transitions are coded** (free); no AI video morphing unless the user asks. If they do ask: Higgsfield Minimax Hailuo 2.3 Fast takes a first and last frame and costs about 4 credits per 6 s clip (cheapest found); vidIQ MiniMax H3 costs 30 credits per clip. Always quote the price and check the balance first.
- **Voice for all devotional content**: the "male melodic chant" (deep temple-priest voice, slow melodic South Indian Carnatic style, tanpura, temple bells, bamboo flute, soft mridangam, ending on Om). Made with Runway music (`lyria-3-pro`); see Step 2 for the prompt. The user picked it over plain recitation and over faster regenerated takes ("voice clarity and the bgm").
- **Speed**: normal 1x. The user rejected the sped-up versions for the final. Don't speed up unless asked.
- **Lyrics font**: Amita (Devanagari), with Cormorant Garamond italic in gold for the English line.
- **The English line names the avatar**, e.g. "Matsya Avatar", "Kurma Avatar", "Parasurama Avatar", "Sri Rama Avatar" (Sātvata = "Krishna Avatar"). The bookends read "Sri Maha Vishnu" with no Sanskrit line.
- **Follow the same format every time** for prompt deliverables: one prompts page plus a Gemini file (Step 1).
- **Never guess lyric timing.** Timings come from the user's taps (Step 3).

## Step 1: Inputs, then the prompts page and Gemini file
Ask once, in one AskUserQuestion popup: the sloka or song (text, source), the list and order of figures, opening and closing figure (e.g. Maha Vishnu), and whether a chant already exists.

Then publish a hand-built page titled "<Series> · Muse prompts", based on `assets/prompt-page-template.html`: replace the `S` array (one entry per picture: name, lyric, picture prompt, motion prompt), the sloka header and the Timing table. Keep the layout:
- A header with the sloka, three how-to cards, and buttons: **Copy all pictures for Muse**, **Copy for Gemini (one by one)**, **Copy all morph clips for Muse**.
- **Pictures**: one card per picture, IDs `AV00`, `AV01`, … each with a Copy button that copies STYLE + CAST + that prompt.
- **Timing** table (filled in after Step 3), then **Morph clips** (optional, for Muse animation).
- Keep the STYLE block word for word from the template ("Avatara Ink, clean minimal version…": cream paper #EFE7D6, few confident black strokes, gold leaf #B8862B, one indigo touch #1F3A6B, one centred full-body figure in the middle 70%, empty paper above, 9:16, no text). Keep the CAST block for consistency (same face, line weight and gold treatment in every picture).

Also deliver a **Gemini file** (`<Series> - Gemini prompts.txt`, sent with SendUserFile). It's the same text as the Gemini button: paint only AV00 first, then one image per "next", match AV00's style, size and position, support "redo" and "redo: note", and say "All N done" at the end. Tell the user to attach it, send "Start", type "next", and save the images as AV00.png, AV01.png and so on.

## Step 2: The chant
If no chant exists, generate it with Runway `generate_music`, model `lyria-3-pro`:
"Indian devotional Sanskrit sloka chant, sung by a deep, resonant male temple priest voice in a slow, melodic South Indian Carnatic style. Accompaniment: soft tanpura drone, gentle temple bells, light bamboo flute, very soft mridangam. Calm, sacred, spacious. Chant these exact Sanskrit words clearly with correct pronunciation, once, then repeat once: <Devanagari> (<IAST transliteration>). End on a long resonant Om with the tanpura fading."
The Dashavatara original is a Runway reference video (149 s); the section used was 1:23 to 2:08.
- Runway's CDN is blocked from this workspace (curl gets a 403), so ask the user to download the track from the player and attach it.
- Cut the section the user picks with ffmpeg: `-ss A -to B`, a 0.3 s fade-in, a 1.5 s fade-out, 192k MP3. Name it "<Series> chant <len>s.mp3" and send it.

## Step 3: Tap timings
Publish `assets/tap-sync.html` as "<Series> · Tap sync". Edit its `N` array to the names in order, and its default start and end to the section. The user loads the MP3, presses Play and taps as each name is sung, then pastes the copied times. Those times are seconds from the section start. If a long segment holds a second lyric phrase (e.g. "प्रादुर्भावा द्विजोत्तम" inside Matsya), use its tapped time if given; otherwise put it about halfway and say so.

## Step 4: Render
1. `pip install --break-system-packages cairocffi` if missing (Playwright and Chromium are used for the lyric text).
2. Write a config like `assets/example-dashavatara.json`. Images are paths to the pictures (any 9:16 size; they're resized to 1152×2048). Each `at` is the tapped time when that name is sung; the first is 0 and the last is the return of the opening figure (about 2 s before the end). Use `dev`, `name` and optionally `dev2` with `at2`.
3. Check stills first: `python3 scripts/render.py config.json --stills 1.0,<mid-transition times>,<end>`. Look at them for paper seams, rings and lyric placement.
4. Render: `python3 scripts/render.py config.json`. It takes about 1 minute for 45 s on 2 cores, and outputs 1080×1920, 30 fps, H.264 plus AAC.

What the script does (tune here if asked):
- **Plates**: picture scaled 0.9 and placed low in the frame, with feathered edges into flat paper of the picture's own edge colour plus grain. This leaves a lyric band at y≈244, clear of Instagram's top bar.
- **Calm motion**: a slow 3.5% push-in per segment.
- **Transition** into segment k: length `min(0.75 s, 0.75 × gap)`, finishing at its tap time. A black ring (R 440, 190 bristles, dry-brush gaps, droplets) is painted around it, a gold ring (R 372) trails by about 0.1 s, and the ink-bleed dissolve (noise plus radial key) runs from 30% to 100%. The rings fade over up to 0.4 s afterwards. Start angles vary and the direction alternates.
- **Lyrics**: wipe on left to right over 0.38 s, starting 0.12 s before the name, and stay until 0.32 s before the next.

## Step 5: Deliver
Name the file "<Series> Reel vN.mp4" and send it with display render. Add 3 to 5 short lines on what's in it, and be honest that you checked stills, not the playback with sound. Point out very short segments (names sung back to back, e.g. Hamsa and Kurma) and any estimated lyric timing. For a change, render the next version (v2, v3 and so on) and keep everything else the same.

## Lessons from the first video
- A blurred-image paper fill made a dark halo around the picture. Use the picture's edge median colour instead (already in the script).
- Perfect circles looked like UI. The rings need a radius drift and a heavy, landing start (already in the script).
- Keep lyrics on screen through transitions; an empty top during every swirl looked broken.
- Speeding up the chant to hit 24 s (1.65× or 1.875×) works technically with atempo, but the user prefers 1x. Regenerating a faster chant gave a different voice, which the user rejected.
