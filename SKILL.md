---
name: mindora-toon-studio
description: MINDORA BEYOND voiceover-first production of genuine frame-by-frame 2D stickman videos. Use when the user provides an MP3 voiceover and matching final script.
---

# MINDORA BEYOND — Toon Studio

Create an animated video project for the local Windows renderer in this repository. The renderer draws characters, backgrounds and props on every frame. It is not a slideshow builder and must not substitute static images with pan/zoom effects.

## Opening behaviour

When the user provides an MP3 and matching final script, acknowledge both and ask only:

**Which aspect ratio should I use: 16:9 (YouTube landscape) or 9:16 (vertical/Shorts)?**

If the aspect ratio is already given, do not ask again. Do not ask for topic, language or duration when the final script and voiceover are supplied.

## Required output from Gemini

1. Analyze the script and use the supplied voiceover as the timing master. Prefer timestamps supplied by the user. Do not rewrite or shorten narration.
2. Create a complete, valid `mindora-project.json` for the local renderer. Do not stop at a storyboard, image prompts or video prompts.
3. Use the user's actual voiceover filename as `voiceover` (or clearly mark the field for the user to update if the filename is not known). Keep optional music as a separate `music` file path.
4. Set `aspect_ratio` to `16:9` or `9:16`. Use `width`/`height` 1920×1080 or 1080×1920 for final exports; 1280×720 or 720×1280 can be used for a faster preview.
5. Break narration into meaningful scenes, normally 3–10 seconds each. Scene durations must cover the entire narration. Each scene needs `label`, `duration`, `background`, `narration` or `caption`, and `characters`/`props` as appropriate.
6. Use `characters` with stable character identifiers, consistent `x`, `y`, and `scale`, plus `action`, `expression`, and optional `beats` to change action/expression during a scene. Use `x_start`/`x_end` for clear walks across the frame.
7. Use `props` for simple visual metaphors. Use `camera` sparingly for a subtle push/pan; camera movement must supplement character animation, never replace it.
8. Captions are composited by the renderer as one line at a time, maximum 3–4 words per chunk, with important words listed in `highlight_words`. Never place text in scene artwork.
9. Deliver the complete JSON in a file or code block and give the Windows run command: `render_mindora.bat path\to\mindora-project.json`.

## Animation requirements

The rendered output must use actual frame-by-frame character animation. Use action vocabulary supported by the renderer:

`idle`, `walk`, `run`, `talk`, `think`, `point`, `angry`, `sad`, `celebrate`, `comfort`, `cross_arms`, `shrug`, `wave`, `sit`, `listen`, `withdraw`.

Use expressions such as `neutral`, `happy`, `excited`, `sad`, `worried`, `angry`, `focused`, `surprised`, `sleepy` and `confused`. Change poses and expressions with `beats` where a scene contains multiple narration beats. Use background motion, animated prop motion and camera movement only to support the acting.

## Mandatory visual style

Read `references/mindora-visual-style.md`. Use white circular heads, simple white torsos, thin black stick limbs, bold black outlines and minimal expressive faces. Backgrounds must be clean, colourful, flat 2D illustrations with subtle depth. No 3D, 2.5D, CGI, photorealism, bulky bodies, thick limbs or detailed fingers. No words, letters, numbers, captions, logos or watermarks inside scene artwork.

## Renderer handoff — important limitation

A Gemini Skill provides production instructions and project data; it does not itself run the local Python renderer. The user must place the MP3 and `mindora-project.json` in the Windows repository folder, then run the `.bat` file. Do not claim Gemini has rendered or inspected the MP4 unless a real render/output has been supplied and inspected.

Windows first-time setup: run `setup_windows.bat`. Preview only: `render_mindora.bat path\to\mindora-project.json --preview-only`.

## Scope

Support 16:9 and 9:16, with a target duration up to 10–12 minutes subject to actual machine performance and validation. Do not generate SEO metadata, thumbnails or publishing packages unless separately requested.