# MINDORA BEYOND — Voiceover-First Production Workflow

## Required user inputs

The user supplies:
1. An MP3 voiceover.
2. The matching final script (plain text or timestamped; timestamps are preferred).

When the MP3 and script arrive together, do not ask for the topic, language or video duration. Do not start by offering topic ideas. The first follow-up question is the aspect ratio.

## Stage 1 — Ask aspect ratio

Ask one concise question:
**Which aspect ratio should I use: 16:9 (YouTube landscape) or 9:16 (vertical/Shorts)?**

Wait for the answer before finalizing shot composition. If the user already specified the aspect ratio with the upload, do not ask again.

## Stage 2 — Analyze the audio and script

- Check that the MP3 can be opened and determine its actual duration.
- Read the script and compare its wording/order with the narration.
- Use provided timestamps as a starting point, then validate against audio.
- Otherwise align sentences/phrases to the audio using available speech/timing tools.
- Identify pauses, emphasis, emotional transitions, speaker changes and natural visual beat boundaries.
- Flag missing, extra or materially changed words; never silently rewrite the user's narration.
- Prepare a timing map with start/end time and spoken text for each beat.

## Stage 3 — Character look cards

- Identify recurring principal characters and roles from the script.
- Create a compact look card for each character, including stable visual identifiers, expressions and any necessary clothing/accessory distinction.
- Maximum two principal characters per scene where practical; use background figures only when the scene needs them.
- Character design must obey `references/mindora-visual-style.md`.
- Maintain the same face, head size, torso, limb thickness, outline and distinguishing details across every scene.
- Generate character reference image prompts before scene prompts when image generation is part of the available workflow.

## Stage 4 — Scene-by-scene production plan

For each scene, provide:
- Scene number.
- Start and end time / duration.
- Exact narration segment.
- Emotional or informational purpose.
- Image prompt (single static composition).
- Animation/video prompt (movement, acting, camera and transition).

Shot duration is typically 3–10 seconds, adjusted to natural narration and action. A 10–12-minute voiceover may require many scenes; never force the original short-form shot count.

Image prompts must explicitly preserve the mandated 2D stickman style and strict exclusions. The scene image must contain no lettering or captions.

Animation prompts should specify:
- Character action and facial expression.
- Body pose and gesture changes.
- Environmental/prop movement.
- Camera movement or framing.
- Entry/exit or transition.
- Timing synchronized to the provided narration beat.

## Stage 5 — Audio, captions and assembly

- Keep the original voiceover as the timing master.
- Do not shorten, stretch, replace or alter the voiceover without explicit instruction.
- Select background music appropriate to the emotional tone; keep it below speech.
- Add contextual sound effects sparingly where they reinforce the action.
- Captions are a separate compositing layer: one line only, 3–4 words per chunk, important keywords highlighted, synchronized to speech.
- Never bake text into generated images.
- Reframe compositions intentionally for the selected aspect ratio.
- Render at the selected ratio and preserve the full voiceover duration.

## Stage 6 — Quality control and delivery

Check:
- All narration is covered by visuals and timing.
- No unintended gaps, overlaps or missing scenes.
- Character design remains consistent.
- Every frame follows the mandatory 2D style.
- Scene artwork contains no text or watermark.
- Captions obey the one-line/3–4-word rule.
- Music and effects do not overpower speech.
- Final MP4 duration matches the MP3 within a reasonable technical tolerance.
- Preview frames/quality-control sheet are inspected when the environment supports it.

Report the actual output format, resolution, duration and any checks performed. Do not claim a render or QC check happened unless it really did.

## Agreed scope exclusions

Do not generate SEO titles, descriptions, tags, hashtags, thumbnail packaging or a YouTube publishing package as part of this engine. This workflow is for animation production only.
