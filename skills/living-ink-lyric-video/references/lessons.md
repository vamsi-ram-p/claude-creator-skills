# Lessons

**Model**
- Wan 2.2 image-to-video 14B with first and last frame and the 4-step LoRAs gives the transformations people liked. Settings: 720 x 1280, shift 5, euler/simple, cfg 1, steps 0 to 2 high noise, 2 to 4 low noise.
- LTX 2.5 with pinned pictures is much faster and moves more, but the look was rejected.
- Code-only transitions (warps, flip-books) were rejected too.
- Gemini and Flow redraw the pictures and tame the poses.

**Movement in place**
- Asking for a clip that starts and ends on the same picture gives an almost frozen image. Let the picture move freely (start frame only), then start the change **from the last frame of that movement**.
- After redoing a movement clip, always redo the change that follows it.

**Prompts**
- Say "flat plain <paper> background" in every clip, or the paper turns black or hatched.
- "Burning" gives photo-like fire. Write "ink-drawn flame shapes".
- Repeat hair, glasses and clothes in mass songs, or two people swap jackets.
- Pull every paper back to exactly one colour before and after the clips. Small drifts are very visible when clips meet.

**Timing**
- Land the picture on the syllable. Put the change before it.
- Fast parts: 17 frames squeezed into 0.35 to 0.6 s. Mass songs: hold the first frames of the next change, so the person keeps moving.
- A video link and an mp3 of the same song are often several seconds apart. Find the phrases in the mp3.
- Whisper large-v3 on the separated voice gives good Telugu word times. The spelling is wrong, the times are right.

**Colab**
- About 38 GB of models per session. An A100 or L4 with High-RAM works, a T4 does not.
- ComfyUI treats `output/clip` as a model folder. Never use and clear a folder with that name.
- Finished clips stay in Drive, so a stopped run continues.

**Users**
- Picture tools need everything in one file, and pictures are matched by the number in the file name.
- Let the user test three pictures before drawing all.
