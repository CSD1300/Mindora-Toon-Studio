# MINDORA BEYOND — Toon Studio

**A voiceover-first, frame-by-frame 2D stickman animation engine for MINDORA BEYOND.** It is built for psychology, human behaviour, relationships, emotional intelligence and practical personal growth videos.

The MINDORA production path now includes a native 2D renderer. It draws and animates characters and scenes on every frame; it is not a Ken Burns/slideshow workflow. The inherited Toon Shorts procedural 3D stage remains in the repository as legacy code, but MINDORA videos should be rendered through `scripts/mindora2d.py` and `scripts/render_mindora.py`.

## What is genuinely animated

- Stickman walk/run cycles with moving arms and legs.
- Gesture and acting poses: talking, thinking, pointing, celebrating, comforting, withdrawing, and more.
- Facial expressions, blinking and simple talking mouth poses.
- Moving thought bubbles, visual metaphors and props.
- Ambient animated backgrounds, camera push/pan, and scene fades.
- One-line captions in 3–4 word chunks, with highlighted words.
- MP3 voiceover and optional background music mixed into the final MP4.

The renderer uses deterministic 2D vector drawings. It does not rely on still-image generation, and camera movement is not used as a substitute for character animation.

## Windows quick start

1. Install Python 3.10+ from [python.org](https://www.python.org/downloads/windows/) and enable **Add Python to PATH**.
2. Extract this repository to a writable Windows folder.
3. Run `setup_windows.bat` once. It creates a virtual environment and installs dependencies.
4. Copy your MP3 voiceover into the repository, for example `media/voiceover.mp3`.
5. Copy `examples/mindora-demo.json` to `mindora-project.json`. Edit the scenes and set the `voiceover` field to your MP3 path. Set `aspect_ratio` to `16:9` or `9:16`.
6. Run:

```bat
render_mindora.bat mindora-project.json
```

The renderer exports an MP4 and a scene preview contact sheet. For a preview without MP4 rendering:

```bat
render_mindora.bat mindora-project.json --preview-only
```

The Python package `imageio-ffmpeg` supplies the FFmpeg binary; a separate FFmpeg installation is normally not required.

## Gemini Skill workflow

Upload `SKILL.md` with its `references/` files as a Gemini Skill. When you provide an MP3 and its matching final script, Gemini asks only for the aspect ratio if it is not already specified. It then prepares a complete `mindora-project.json` with timed scenes, consistent character descriptions, actions, expressions, props, camera cues and caption text.

**Important:** a Gemini Skill provides instructions and structured project data; it does not execute Python on your Windows PC. Save Gemini's project JSON in the repository, place the MP3 at the configured path, and run `render_mindora.bat` to create the actual animated video.

## Project structure

| Path | Purpose |
|---|---|
| `SKILL.md` | Gemini workflow and renderer handoff instructions |
| `references/mindora-visual-style.md` | Mandatory MINDORA visual identity |
| `references/mindora-production-workflow.md` | Voiceover-first production stages |
| `references/mindora-renderer-windows.md` | Windows setup, JSON schema and renderer reference |
| `scripts/mindora2d.py` | New frame-by-frame 2D stickman renderer |
| `scripts/render_mindora.py` | Renderer command-line entry point |
| `setup_windows.bat` | One-time Python environment setup |
| `render_mindora.bat` | Windows video render command |
| `examples/mindora-demo.json` | Short sample project, without audio assets |
| `tests/test_mindora2d.py` | Basic renderer and caption tests |
| `scripts/toonkit/` (other modules) | Retained upstream ToonKit implementation (legacy path) |
| `assets/`, `licenses/` | Retained upstream resources and licence notices |

## Project format

A project JSON contains `aspect_ratio`, `width`, `height`, `fps`, `voiceover`, optional `music`, `music_volume`, `captions`, `output`, and a `scenes` array. Every scene defines its duration, background, narration/caption, characters, props, optional camera movement and optional highlight words. See `references/mindora-renderer-windows.md` for the complete example and supported values.

The renderer reads the MP3 duration and fits the scene timeline to cover the narration. It keeps the original voiceover as the main audio stream. It does not currently perform automatic speech recognition or phoneme-level lip-sync; the Skill must supply appropriate scene timing, and talking animation uses simple mouth poses.

## Production standards

- Aspect ratios: 16:9 landscape and 9:16 vertical.
- Target duration: up to 10–12 minutes, subject to resolution and PC performance testing.
- Mandatory visual style: white circular heads, simple white torsos, thin straight black limbs, bold outlines, minimal expressive faces and colorful flat 2D backgrounds.
- Captions: separate compositing layer, one line at a time, 3–4 words per chunk, with highlighted keywords.
- Preserve the complete user-supplied narration. Do not rewrite or time-stretch it without permission.
- No SEO metadata, thumbnails or publishing packages unless separately requested.

## Validation status

A 9-second sample was rendered and inspected at 1280×720, 24 fps as an H.264 MP4. The two included unit tests pass. Full 10–12-minute 1080p rendering performance has **not** yet been measured on the user's Windows PC. Begin with a lower-resolution preview and validate timing, quality and speed before a full-length export.

## Attribution and licensing

This project is based on the TechCM Creative Toon Shorts repository. Existing upstream notices, original code, bundled assets and third-party licences remain in `LICENSE.txt`, `licenses/` and `references/credits.md`. Do not remove or misrepresent those attributions.