# lyric-paint
Hand-painted (p5.brush) lyric videos with timed lyrics in any script.

    python tools/make.py projects/<name>            # full render
    python tools/make.py projects/<name> --preview  # first ~16 s only

A project folder needs: project.json {"scene": "<folder in scenes/>"}, song.<mp3|wav|m4a>, lyrics.json
[{"a": "line in script 1", "b": "line in script 2"}, ...], optional render.json {"hold": 4, "paint": 6}
and style.json (fonts/colours). Timing comes from Demucs vocals; fix it with --map or by editing lyrics.json
and setting "lock_timing": true in project.json.

A scene = scenes/<name>/scene.html (p5.brush, draws layers 1..N for ?stage=N) + scene.json (lights, smoke,
particles, camera push, lyric band). See scenes/dark-room for the reference.
Needs: Python 3.10+, ffmpeg, Chrome or Edge, pip install numpy opencv-python pillow demucs soundfile + torch (CPU).
