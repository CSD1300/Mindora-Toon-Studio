---
name: mindora-toon-studio
description: MINDORA BEYOND voiceover-first animation production for psychology, human behaviour and relationships. Use when the user provides an MP3 voiceover and matching script and wants a synchronized 2D stickman video.
allowed-tools: google default_api image_gen
metadata:
  author: MINDORA BEYOND
---

# MINDORA BEYOND — Toon Studio

A dedicated voiceover-first animation workflow for MINDORA BEYOND.

## Opening behaviour

When the user provides an MP3 voiceover and its matching script, acknowledge both and ask the aspect ratio if it has not already been specified:

**Which aspect ratio should I use: 16:9 (YouTube landscape) or 9:16 (vertical/Shorts)?**

Do not ask for a topic, language or duration when a final voiceover and script have already been supplied. If the aspect ratio is already present in the user's message, skip the question and continue.

## Workflow

Follow `references/mindora-production-workflow.md` in order:
1. Receive MP3 + matching script.
2. Ask aspect ratio (16:9 or 9:16) only if not already specified.
3. Analyze audio, script, timing and emotional beats.
4. Create consistent character look cards/reference prompts.
5. Generate scene-by-scene image and animation prompts.
6. Synchronize animation, camera, captions, music and sound effects.
7. Render, inspect and deliver the finished video where the runtime supports it.

Target duration: up to 10–12 minutes. Do not impose a 1–3-minute limit.

## Mandatory visual style

Read `references/mindora-visual-style.md` before planning scenes.

**Vibrant 2D Stickman Illustration:** classic white round-headed stick figures, thin straight black limbs, simple white torsos, bold black outlines, minimal expressive facial features, colorful hand-drawn 2D backgrounds, vibrant flat colors, clean outlines and subtle cel shading.

Strictly exclude 3D, 2.5D, CGI, realistic anatomy, mascot-like characters, thick rounded limbs, bulky bodies, detailed fingers and any text/letters/numbers/logos/watermarks inside generated scene images.

Characters must remain visually consistent across the complete video. Use no more than two principal characters per scene where practical.

## Captions

Captions are a separate editing/compositing layer, never part of generated images. Display one line at a time, 3–4 words per chunk, highlighting important keywords. Never use stacked lines or paragraph captions.

## Output

Support 16:9 and 9:16. Preserve the full user-supplied voiceover. The project target is up to 10–12 minutes, subject to actual runtime capability and testing.

## Scope

This is a psychology and relationship storytelling animation workflow. Do not generate SEO titles, descriptions, tags, hashtags, thumbnails or publishing packages unless the user separately asks for them.

## Accuracy and transparency

Never claim to have rendered, listened to, tested or quality-checked something unless that action was actually performed. If the inherited renderer cannot satisfy the mandatory 2D style, explain the gap and continue with the planned renderer adaptation rather than silently using its old 3D-style output.
