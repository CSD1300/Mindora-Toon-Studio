# MINDORA BEYOND — Voiceover-First Production Workflow

## Required user inputs

The user supplies:
1. An MP3 voiceover.
2. The matching final script (plain text or timestamped; timestamps are preferred).

When the MP3 and script arrive together, do not ask for topic, language or video duration. The first follow-up question is the aspect ratio only when it has not already been stated.

## Stage 1 — Ask aspect ratio

Ask one concise question:

**Which aspect ratio should I use: 16:9 (YouTube landscape) or 9:16 (vertical/Shorts)?**

Do not ask again when the user has already specified it.

## Stage 2 — Analyze narration

- Determine the MP3's actual duration where audio inspection is available.
- Read the final script and compare wording/order against the narration where audio transcription/alignment is available.
- Use supplied timestamps as the starting point. Otherwise create approximate phrase/beat timings and clearly identify them as estimated.
- Identify pauses, emphasis, emotional transitions, speaker changes and natural visual beat boundaries.
- Flag missing, extra or materially changed words; never silently rewrite the narration.
- Keep the user-supplied voiceover as the timing master. Do not shorten, stretch, replace or alter it.

## Stage 3 — Character continuity

- Identify recurring principal characters and roles.
- Define a compact and consistent character description for each: stable head/body/limb proportions, face construction and any simple distinguishing accessory.
- Use no more than two principal characters per scene where practical.
- Reuse character identifiers and consistent placement/scale throughout the project.

## Stage 4 — Create a native animation project

Prepare a complete mindora-project.json for the repository's frame-by-frame renderer. Do not stop at still-image prompts or a storyboard.

For each scene include:
- label and duration.
- A supported 2D background.
- The exact narration segment in narration (used as the default caption source).
- characters with stable names, normalized positions, scale, action and expression.
- Optional beats to change character action/expression during the scene.
- props for simple visual metaphors.
- Optional camera movement to support the action.
- highlight_words for caption emphasis.

Use 3–10-second scenes where narration pacing allows. The total scene plan must cover the complete voiceover. Do not output image prompts instead of scene data: the renderer draws the stickmen and environment itself.

Supported backgrounds: home, office, park, night, abstract, classroom, street.

Supported actions: idle, walk, run, talk, think, point, angry, sad, celebrate, comfort, cross_arms, shrug, wave, sit, listen, withdraw.

Supported expressions: neutral, happy, excited, sad, worried, angry, focused, surprised, sleepy, confused, comforted.

Supported props: thought_bubble, speech_bubble, stress_cloud, heart, lightbulb, phone, book, star, clock.

## Stage 5 — Captions and sound

- Captions are a separate compositing layer. Show exactly one line at a time, 3–4 words per chunk, and highlight important words.
- Never bake text into scene artwork.
- The original MP3 remains the main audio stream.
- Optional background music should suit the emotional tone and remain below narration. Use a low music volume (default 0.14–0.16).
- Avoid unnecessary sound effects; add them only when the renderer or a later editing step can place them accurately.

## Stage 6 — Windows render handoff

The Gemini Skill does not run the user's local Python renderer. Once the JSON is ready:
1. Save it as mindora-project.json in the repository folder.
2. Place the MP3 at the path configured in the JSON.
3. Run setup_windows.bat once if dependencies are not installed.
4. Run render_mindora.bat mindora-project.json.
5. Review the generated MP4 and preview contact sheet. Start with a lower preview resolution for a long production, then use the intended final resolution.

The renderer measures the MP3 duration and fits the scene timeline to it. Timing within individual scenes is based on the JSON plan. It currently uses simple mouth motion for talking and does not perform phoneme-level lip sync or automatic speech recognition.

## Stage 7 — Quality control and delivery

Check:
- The full narration is covered and final duration follows the MP3.
- Scene transitions have no unintended gaps.
- Main characters remain visually consistent.
- Character limbs, gestures and props visibly animate; reject a slideshow-only result.
- Artwork contains no text or watermark.
- Captions obey the one-line / 3–4-word rule.
- Music does not overpower speech.
- Actual export resolution, frame rate, duration and render checks are reported truthfully.

Never claim a render or quality-control check happened unless the MP4 or frames were actually rendered and inspected.

## Agreed scope exclusions

Do not generate SEO titles, descriptions, tags, hashtags, thumbnails or a YouTube publishing package as part of this engine.
