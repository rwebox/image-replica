# General style-extraction prompt (works for any uploaded image)

## Stage 1 — send this together with the uploaded image (vision model)

```
You are a visual style analyst. Look at the attached image and describe ONLY its visual style, so another artist could reproduce the same look on a completely different subject.

HARD RULES
- Do NOT name or imply any object, person, animal, place, plant, product, text, logo, or story. No nouns that describe what is depicted.
- Do NOT describe layout or composition (what is where, framing, pose, camera angle, crop, left/right placement).
- If a detail only makes sense because of what is shown, restate it abstractly ("warm light from upper left", not "sun through the window") or leave it out.
- Measure, do not guess: give hex codes, percentages, and none/weak/medium/strong levels. If a trait is absent, write "none". Never add traits the image does not have.

Fill in every field:
1. MEDIUM & TECHNIQUE: photo / film / digital paint / oil / watercolor / vector / 3D render / pencil / etc.; line or brush quality; edge treatment.
2. COLOR PALETTE: 5-7 dominant hex codes with rough % share; saturation level; warm/cool bias; shadow tint vs highlight tint (split-toning).
3. TONE: overall brightness; contrast (low/medium/high); black point (matte/lifted vs deep); white point; dynamic range.
4. LIGHT QUALITY: hard/soft/diffuse; light-to-shadow ratio; shadow softness and colour; highlight behaviour (bloom, glow, clipped). Describe the quality only, not where the light sits in the frame.
5. TEXTURE & FINISH: grain (none/fine/medium/coarse, colour or mono, density, where it is strongest); softness/diffusion; sharpness; haze/fog; vignette; halation, light leaks, chromatic aberration, noise, paper/canvas texture, halftone.
6. SURFACE RENDERING: how materials generally render (matte vs glossy, specular sharpness, skin/fabric/metal feel) described as a rendering style, not as specific objects.
7. DEPTH & LENS FEEL: depth of field (shallow/deep), background blur character, bokeh shape, lens character (wide/tele feel, distortion).
8. MOOD & ERA: 3-5 mood words; era or movement references only if clearly applicable.

OUTPUT
STYLE_JSON: { "medium": "", "palette": [{"hex":"","share":""}], "saturation": "", "temperature": "", "shadow_tint": "", "highlight_tint": "", "contrast": "", "black_point": "", "white_point": "", "light_quality": "", "grain": "", "diffusion": "", "sharpness": "", "haze": "", "vignette": "", "effects": [], "surface_rendering": "", "depth_of_field": "", "lens_feel": "", "mood": [] }
STYLE_PROMPT: one dense paragraph (60-120 words) of comma-separated style descriptors containing no subject nouns.
NEGATIVE_PROMPT: short list of things that would break this style (e.g. "clean digital sharpness, plastic skin, oversaturation, watermark, text").
```

## Stage 2 — generation (image model gets TEXT ONLY, never the reference image)

```
{NEW_SUBJECT}, {NEW_COMPOSITION}.
Style: {STYLE_PROMPT}
Avoid: {NEGATIVE_PROMPT}
This is an original image. Do not reproduce any subject, layout or object from any reference.
```

- `{NEW_SUBJECT}`: what the user wants. If they give none, use a neutral one (for example "an abstract still life of simple geometric forms") or ask.
- `{NEW_COMPOSITION}`: pick a framing and camera angle yourself that differs from the reference.
- Never feed the reference image to an image-to-image, edit, variation or reference-image input. That is what causes duplicates.
- If the model only accepts images as style input, use a style-only reference feature at low strength, and still verify with `analyze.py --compare`.

## Stage 3 — verify
`python3 analyze.py --compare <reference> <generated>` must report style PASS and duplicate-check PASS. Look at the two side by side too (grain, colour cast, haze). Fix only the failing field in STYLE_PROMPT and regenerate.
