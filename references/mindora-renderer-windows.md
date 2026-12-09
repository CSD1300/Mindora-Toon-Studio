# MINDORA Toon Studio — Windows 2D Renderer

## What this renderer does

scripts/mindora2d.py is a native, frame-by-frame 2D renderer. It draws each frame using vector primitives and Pillow. Stickman limbs and bodies are recalculated over time; walk/run cycles, talking mouth shapes, blinking, pose changes, thought bubbles, props, ambient background motion, simple camera moves and fades are animated. The result is encoded as an MP4 with FFmpeg.

This is not the inherited ToonKit 3D stage, and it does not turn a still-image slideshow into a video. The inherited 3D renderer remains in the repository as legacy code; the MINDORA production path uses render_mindora.py and mindora2d.py.

## Windows setup

1. Install Python 3.10 or newer. During installation, enable Add python.exe to PATH.
2. Extract the repository to a writable folder.
3. Double-click setup_windows.bat once. It creates .venv and installs Pillow plus the bundled FFmpeg executable provided by imageio-ffmpeg.
4. Copy the MP3 into the repository, for example media/voiceover.mp3.
5. Copy examples/mindora-demo.json to a new file such as mindora-project.json, then update the voiceover path, scene plan, aspect ratio and output path.
6. Run render_mindora.bat mindora-project.json.

The render creates an MP4 and a *-preview.jpg scene contact sheet. Use --preview-only to inspect the contact sheet before exporting the MP4.

## Project JSON shape

~~~json
{
  "version": 1,
  "title": "MINDORA video",
  "aspect_ratio": "16:9",
  "width": 1920,
  "height": 1080,
  "fps": 24,
  "voiceover": "media/voiceover.mp3",
  "music": "media/music.mp3",
  "music_volume": 0.14,
  "captions": true,
  "output": "render/final-video.mp4",
  "scenes": [
    {
      "label": "The first emotional beat",
      "duration": 6.0,
      "background": "home",
      "narration": "The exact words spoken in this scene.",
      "characters": [
        {
          "name": "Main character",
          "x": 0.5,
          "y": 0.79,
          "scale": 1.0,
          "action": "think",
          "expression": "worried",
          "beats": [
            {"at": 0.0, "action": "think", "expression": "worried"},
            {"at": 3.0, "action": "talk", "expression": "focused"}
          ]
        }
      ],
      "props": [{"type": "thought_bubble", "x": 0.72, "y": 0.28}],
      "camera": {"zoom_start": 1.0, "zoom_end": 1.04},
      "highlight_words": ["exact", "words"]
    }
  ]
}
~~~

All x and y character/prop positions are normalized from 0 to 1. Character y is the baseline near the feet. beats[].at is seconds from the beginning of that scene. x_start and x_end can be used to move a walking/running character between precise horizontal positions. Scene durations are used to build the timeline; when an MP3 is provided, the renderer probes its duration and scales an untimestamped scene plan or extends/trims the last scenes so the full narration is covered.

### Backgrounds

home, office, park, night, abstract, classroom, street.

### Actions

idle, walk, run, talk, think, point, angry, sad, celebrate, comfort, cross_arms, shrug, wave, sit, listen, withdraw.

### Expressions

neutral, happy, excited, sad, worried, angry, focused, surprised, sleepy, confused, comforted.

### Props

thought_bubble, speech_bubble, stress_cloud, heart, lightbulb, phone, book, star, clock.

## Caption behaviour

Captions are generated from caption (or narration if no separate caption is provided). The renderer divides them into 3–4 word chunks, presents only one line at a time and highlights the specified highlight_words. Captions are separate from the scene artwork.

## Audio and timing

- The MP3 is the timing master. The renderer probes duration and uses it to fit the scene timeline.
- Original voiceover is not modified or time-stretched. FFmpeg muxes the original narration as the main audio stream.
- Optional background music loops to the end and is mixed at music_volume (default 0.16).
- The first release is a deterministic procedural 2D renderer. It does not perform automatic speech recognition or phoneme-level lip sync. Scene timing comes from the supplied project JSON; talking uses simple animated mouth poses.

## Current scope and validation

The renderer supports 2D stickman acting, simple props/backgrounds, captions and MP4 output. A short 9-second 1280×720 sample has been rendered and inspected at 24 fps. This confirms the short-form pipeline works in the development environment; it does not establish the render speed or memory requirements for a full 10–12-minute 1080p production on every Windows PC. Start with a low-resolution preview, then render the final project.
