# General style-extraction prompt (works for any uploaded image)

Flow: Stage 1 (vision model reads the reference, writes a style prompt) -> Stage 2 (image model gets TEXT ONLY) -> Stage 3 (verify).

## Stage 1: send this together with the uploaded image (vision model)

Optional but recommended: run `python3 analyze.py <reference>` first and paste the numbers under the prompt as "MEASURED EVIDENCE". The model should use them to check its wording (for example, do not write "soft matte" if the black point is deep), not copy them in as exact claims.

```
Analyze the attached reference image and write a reusable, evidence-based STYLE RECREATION PROMPT for applying its visual aesthetic to entirely different subject matter.

Your objective is perceptual fidelity: preserve the distinctive visual decisions that make this reference recognizable. Prioritize diagnostic characteristics over exhaustive coverage. Do not improve, beautify, modernize, dramatize, or standardize the reference.

REFERENCE HANDLING
If one image is supplied, analyze that image alone. If several are supplied, identify shared characteristics and material differences. Do not silently average incompatible rendering methods, palettes, lighting, or textures. Unless one is designated primary, write a separate prompt for each visibly distinct style group; a combined prompt describes only genuinely shared traits.

EVIDENCE RULES
- Describe visible appearance, not how it was produced. Use "oil-painting-like rendering" style wording when the physical medium cannot be established.
- Do not invent film stocks, camera models, lens specs, software, render engines, artist names, or production methods.
- Describe light through highlight placement, shadow direction, softness and colour. Do not claim an exact light source.
- Omit uncertain or irrelevant attributes. Do not fill categories for completeness. Missing detail at the supplied resolution is not proof that none exists.
- If MEASURED EVIDENCE is supplied, use it to check your wording. Never contradict it.

ANALYSIS PRIORITIES
First identify the 3 to 5 most distinctive style characteristics. Give them the most emphasis and place them early. Evaluate only the dimensions that matter:
1. FORM AND SHAPE LANGUAGE: how forms are simplified, exaggerated, flattened, rounded, angular, elongated, compressed or geometrically organized, without naming what is depicted. Is volume built by continuous modelling, discrete value shapes, contour lines, colour boundaries, or a mix?
2. VALUE AND COLOUR STRUCTURE: light/middle/dark organization; where the quiet tonal areas are; where strong contrast is concentrated; global contrast vs local detail contrast. Dominant and secondary colour families, sparse accents, saturation relationships, shadow/highlight tinting, and which colours cover broad areas vs appear sparingly (qualitative proportions).
3. EDGES AND LINEWORK: hard, soft, lost, broken, feathered, outlined edges; their distribution and hierarchy. If linework exists: thickness, colour, continuity, irregularity, relation to shaded forms. Do not add outlines where the reference uses tonal boundaries.
4. MARK-MAKING AND TEXTURE: scale, direction, density, opacity, rhythm and variability of visible marks; whether they follow form, cross it or act independently. Separate depicted material texture, rendering marks, substrate texture, and image-wide grain/noise. Say where texture concentrates and where broad areas stay quiet. Do not replace structured marks with uniform noise.
5. SHADING AND MATERIAL RESPONSE: stepped, blended, scumbled, hatched, stippled or otherwise visibly constructed transitions; surfaces that read as matte, chalky, waxy, glossy, translucent, metallic or mixed. Preserve deliberate stylization; do not impose physically realistic shading on a graphic or decorative reference.
6. LIGHT AND HIGHLIGHTS: apparent direction, softness, warm-cool relationships, ambient fill, cast and contact shadows, highlight behaviour. Mention bloom, rim light, flare, haze, vignette or glow only when clearly visible and stylistically relevant.
7. SPACE AND DETAIL HIERARCHY: flatness vs depth, perspective treatment (compression or exaggeration, not the camera position), overlap, atmospheric separation, where sharpness is distributed, optical blur vs painted softness vs deliberate omission. How broad masses, medium structure and fine detail interact; keep the reference's real level of simplification and do not add detail.
8. COMPOSITIONAL GRAMMAR (transferable tendencies only): asymmetry, spacing, visual rhythm, density, negative space, focal contrast. Do not copy placements or turn this one scene's layout into a rule.

CONTENT SEPARATION (hard rule)
Do not name or describe subjects, people, clothing, objects, places, actions, symbols, text, or story. Do not describe where things are, the pose, the framing, the crop, the camera height or angle, or left/right placement. Use abstract visual terms such as "large curved forms", "angular planes", "overlapping masses", "focal regions", "recessed areas". Do not drop distinctive shape treatment just because it shows up through the depicted subject; restate it abstractly.

FINAL QUALITY CHECK
Remove unsupported claims, redundant adjectives, conflicting instructions, and generic boosters ("masterpiece", "8K", "ultra-detailed", "cinematic") unless replaced by specific visible properties. For each major descriptor ask: does it separate this reference from a nearby but different style? Replace vague labels with concrete rendering behaviour. Prefer spatial relationships and visible effects ("dark masses cluster along the lower edge, with thin cool highlights on their upper rims") over abstract adjectives. Add 2 to 4 short avoidance constraints only where they prevent a plausible mismatch specific to this reference. No generic negative-prompt list.

OUTPUT
Return only the finished prompt, with no analysis or introduction. For one reference or one coherent style group: one paragraph, usually 200-350 words (fewer if the style is simple). Start with the visible rendering medium or medium-like appearance, then the defining characteristics in order of importance. Write direct image-generation instructions in English. Preserve the reference's roughness, restraint, awkwardness or simplicity where it matters visually. Finish with one line starting "Avoid:" holding the 2 to 4 constraints.
```

The model's output is your `STYLE_PROMPT` (the "Avoid:" line is your `NEGATIVE_PROMPT`).

## Stage 2: generation (image model gets TEXT ONLY, never the reference image)

```
{NEW_SUBJECT}, {NEW_COMPOSITION}.
Style: {STYLE_PROMPT}
Avoid: {NEGATIVE_PROMPT}
This is an original image. Do not reproduce any subject, layout or object from any reference.
```

- `{NEW_SUBJECT}`: what the user wants. If none is given, use a neutral one (for example "an abstract still life of simple geometric forms") or ask.
- `{NEW_COMPOSITION}`: choose a framing and camera angle yourself that clearly differs from the reference.
- Never feed the reference image to an image-to-image, edit, variation or reference-image input. That is what causes duplicates.
- If the model only accepts images as style input, use a style-only reference feature at low strength, and still verify with `analyze.py --compare`.

## Stage 3: verify
`python3 analyze.py --compare <reference> <generated>` must report style PASS and duplicate-check PASS. Look at the two side by side too (marks, grain, colour cast, haze, edge behaviour). Fix only the failing sentence in STYLE_PROMPT and regenerate.

## Not in this file
For a copy that keeps the same subject, layout and camera, use `prompt-replica-mode.md`. It is a different job and must not be mixed into the style flow.
