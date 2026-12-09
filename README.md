# MINDORA BEYOND — Toon Studio

A voiceover-first animation production workspace for the **MINDORA BEYOND** YouTube channel, focused on psychology, human behaviour, relationships, emotional intelligence and personal growth.

This repository is a customized fork of [toon-shorts](https://github.com/krishnagoswami52/toon-shorts). The inherited procedural renderer and its assets are retained as a starting point. The original renderer is **not yet compliant** with the visual direction below; the 2D rendering layer is a planned implementation stage, not a completed feature.

## Production workflow

1. **Provide both inputs:** upload the MP3 voiceover and paste/upload the matching final script. Timestamped scripts are preferred; untimestamped scripts can be aligned against the audio.
2. **Aspect ratio question:** after receiving both inputs, ask the user to choose:
   - **16:9** — standard YouTube landscape.
   - **9:16** — YouTube Shorts / vertical.
3. **Analyze voice and script:** inspect duration, speech, pauses, emotional beats, sentence boundaries and timing. Preserve the voiceover; do not rewrite or time-stretch it without permission. Flag script/audio mismatches.
4. **Character planning:** create concise character look cards and reference prompts. Keep a consistent design across the video. Use up to two principal characters in a scene where practical; allow additional background figures when the story needs them.
5. **Scene breakdown:** split narration into visually meaningful shots, normally around 3–10 seconds where pacing allows. For every shot provide its scene number, time range, narration segment, image prompt and animation/video prompt.
6. **Storyboard and quality review:** preview scene composition, character continuity, readable actions, transitions and timing; revise before rendering.
7. **Animation and audio:** synchronize character acting, expressions, gestures, camera movement, transitions and contextual sound effects to the voiceover. Add a suitable background music bed without obscuring speech.
8. **Captions:** one line at a time, exactly 3–4 words per caption chunk where possible, with important keywords highlighted. Never stack lines or use paragraph captions.
9. **Render and inspect:** export the selected aspect ratio, verify duration against the MP3, inspect the rendered frames and audio mix, and report any limitations honestly.

The target production duration is **up to 10–12 minutes**. Do not impose the original 1–3 minute limit. Actual render feasibility depends on the host environment, dependencies and performance; verify it rather than promising a render before running it.

## Mandatory visual style — Vibrant 2D Stickman Illustration

Use simple, classic 2D stick-figure characters:
- White circular heads.
- Thin, straight black stick arms and legs.
- Simple white torsos.
- Bold black outlines.
- Minimal facial features with expressive, readable emotions.
- Clear poses and gestures that communicate the narration.

Use colorful, hand-drawn **2D** cartoon backgrounds with vibrant flat colors, clean outlines and subtle cel shading. Keep character proportions, line weight, face style and distinguishing accessories consistent throughout each video.

### Strict exclusions

- No 3D, 2.5D or CGI.
- No realistic human anatomy or human-like mascot characters.
- No thick, rounded or bulky arms, legs or bodies.
- No detailed fingers.
- No soft 3D-like character rendering.
- No text, subtitles, captions, letters, numbers, logos or watermarks inside generated scene images.

The visual storytelling must communicate the narration through images alone. Captions, when enabled, are a separate video-compositing layer and must not be baked into scene artwork.

## Channel content direction

The engine is dedicated to MINDORA BEYOND:
- Psychology and human behaviour.
- Relationship dynamics, communication, trust and boundaries.
- Emotional intelligence and self-awareness.
- Mindset, habits, resilience and practical personal growth.

Use visual metaphors for abstract concepts (for example, mental overload, emotional distance, trust, fear or cognitive conflict) while keeping scenes understandable and grounded. Avoid sensationalizing mental-health topics or presenting unsupported psychological claims as facts.

## Output and production standards

- Aspect ratios: 16:9 and 9:16.
- Target duration: up to 10–12 minutes.
- Voiceover: user-supplied MP3 paired with the final matching script.
- Captions: single line, 3–4 words per chunk, highlighted keywords, synchronized to speech.
- Deliverable: finished MP4 plus storyboard/quality-control preview where the environment supports it.
- Do not add SEO title, description, tags or a publishing package to this engine; these are outside the agreed scope.

## Repository map

| Path | Purpose |
|---|---|
| `SKILL.md` | Assistant production workflow and operating rules |
| `references/mindora-visual-style.md` | Mandatory channel visual specification |
| `references/mindora-production-workflow.md` | Detailed voiceover-first workflow |
| `scripts/toonkit/` | Inherited procedural animation/rendering engine (requires 2D style adaptation) |
| `assets/` | Inherited fonts and sound-effect data |
| `examples/` | Inherited demonstrations; not yet validated against the MINDORA style |

## Implementation status

This commit updates the project identity, workflow specification and visual requirements. It does **not** yet replace the inherited cel-shaded world renderer with a true 2D stickman renderer, nor does it verify MP3 alignment or 10–12-minute rendering on a target machine. Those are subsequent engineering tasks.

## Attribution and licensing

This is a fork. Preserve the upstream notices and third-party asset licences in `LICENSE.txt`, `licenses/` and `references/credits.md`. Do not remove original attribution or imply that inherited code/assets were authored from scratch for MINDORA BEYOND.
