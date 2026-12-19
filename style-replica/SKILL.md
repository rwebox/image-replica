---
name: style-replica
description: Reproduce only the visual STYLE of an uploaded image (colour grade, tone, light quality, grain, haze, medium, rendering) on a brand-new image. Never duplicates the original, its objects, or its composition. Use when the user uploads an image and says "same style / same look / same vibe / match this style".
---

# Style Replica

Goal: from any uploaded image, produce a NEW image with the same look but different content.

## Rules
1. Never duplicate the original: the reference image is never passed to the image generator (no image-to-image, edit, variation or reference-image inputs). Only the extracted style text is.
2. Copy only the style: medium, colour palette and grade, tone and contrast, light quality, grain, diffusion, haze, vignette, surface rendering, depth and lens feel, mood.
3. Do not copy objects: no subjects, people, clothing, props, background content, text or logos from the reference.
4. Do not copy composition: choose a different framing, camera angle and arrangement.
5. Measure, do not guess: if the reference has no grain, add none. If it has strong grain, match it. Never add or remove effects.

## Workflow
1. Measure: `python3 analyze.py <reference>` gives the style fingerprint (luma, contrast, black/white point, saturation, warm/cool, grain, sharpness, vignette, palette).
2. Extract: send the reference to a vision model with Stage 1 of `prompt.md` (paste the measured numbers as evidence). The output is one style paragraph (STYLE_PROMPT) plus an "Avoid:" line (NEGATIVE_PROMPT), with no subject nouns, no layout and no unsupported claims. Check the text against the measured numbers and fix mismatches, such as a text that says "soft matte" for a deep-black, high-contrast image.
3. Choose the new content: use the user's subject, or a neutral one if none is given. Pick a composition that clearly differs from the reference.
4. Generate: use the Stage 2 template with text only.
5. Verify: `python3 analyze.py --compare <reference> <generated>` must show style PASS (within tolerance) and duplicate check PASS. Then compare visually (grain, colour cast, haze). Fix only the failing field in STYLE_PROMPT and regenerate. Do not deliver a failing image.

## Deliverables
- STYLE_PROMPT + NEGATIVE_PROMPT (reusable for any subject)
- The generated image
- The compare output

## Files
- `prompt.md` general prompt (Stage 1 extraction, Stage 2 generation, Stage 3 verify)
- `prompt-replica-mode.md` separate prompt for same-subject, same-layout copies (not part of the style flow)
- `template.md` the 8-group style breakdown
- `analyze.py` style fingerprint, style-match and duplicate check (Pillow + numpy)
