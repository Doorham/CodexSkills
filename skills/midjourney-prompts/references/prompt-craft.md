# Midjourney prompt craft

## Make visible decisions

Choose details that determine this image: medium, subject and count, action, environment, composition, lighting, palette, and material behavior. This is a menu, not a required field order or minimum detail count. The prompt should read as a coherent image, not an internal requirements checklist.

Use concrete visual properties instead of generic praise or quality incantations. Camera and lens terms are useful when they explain viewpoint, depth, motion, or distortion. Preserve deliberately requested aesthetic language; do not strip it merely because it is common in community prompts. Word order is not a universal numeric weighting system.

## Adapt to the brief

| Need | Useful decisions |
|---|---|
| Photography | Shot size, viewpoint, light direction, depth, color response, appropriate texture |
| Product/commercial | Exact geometry, materials, hero angle, reflections, shadows, branding, negative space |
| Illustration/graphic design | Medium, line and shape language, palette, texture, visual hierarchy; raster output is not an editable vector |
| Architecture/interiors | Spatial relationships, materials, scale, viewpoint, plausible light |
| Text in images | Exact quoted wording, placement, lettering treatment; Raw or lower Stylize can help adherence |
| Identity/object consistency | Correct reference route plus defining visible traits; seeds alone do not preserve identity |

For repeated work, distinguish invariant visual decisions from changing fields. Keep only invariants the project actually shares; composition can vary with each image's information or scene. Resolve template slots before final delivery. Rebuild community templates' wording and parameter stacks for the selected model.

When delivering prompts for multiple models, write each from the same confirmed visual brief. Passing one platform's finished prompt through the next can carry over unsupported controls and lose details such as viewpoint, foreground overlap, or the direction of light.

For a still image used as a video keyframe, describe one instant from the approved shot. Show the pose, framing, light, and visible traces of motion at that instant. Keep timing and later actions in the video prompt.

## References and edits

Choose references by role: Inspiration images (formerly Image Prompts) for content/composition inspiration, Style Reference for appearance, Moodboard/Personalization for taste, and Edit Model references for identity or multi-source composition. V9 edits use the V8.2 model; Niji 8 has a separate editing model. V7 Omni Reference remains a legacy route. Consult current compatibility when choosing the route.

An Edit Model reference job can create a new image from original references; that does not authorize reusing the last generated result as an editing base. Every asset revision or retry creates the complete asset in a new generation job; never continue an old editing job or locally inpaint it. Outside asset production, when further editing is explicitly requested on the user's edited image, local masks should cover the intended change, and the prompt can state both the change and final result. Do not redirect a requested complete regeneration into a local typography repair or automatic Thinking rerun.

## Tune when the task calls for it

- For a rejected parameter or ignored reference, first check the submitted syntax, version and reference role. For a visual mismatch, compare the requested and visible relationships. A style reference cannot establish subject identity. Treat unobserved causes as hypotheses and suggest changing one meaningful variable at a time.
- Raw, Stylize, Chaos, references, and resolution are optional controls. Use them for the brief's tradeoffs, not as a preset stack. Low Chaos and restrained Stylize often help product repeatability; more variation can help exploration.
- If comparing V8/V9 generations is requested, a fixed seed helps controlled comparisons. It is not a permanent identity or style identifier. Generating tests still requires generation authorization.
- For a comparison that should hold style constant, record the chosen image’s exact style, profile and moodboard codes and mix weights. Reuse the relevant codes from that job when authorized. Random style selection can vary within a batch, and a profile or moodboard ID follows later revisions. See [reference semantics](current-model.md#reference-semantics).
- Prefer community examples with prompt, model/version, parameters, and visible result together. Extract vocabulary and testable hypotheses; one attractive example does not establish a general rule.

For diagnosis alone, report what the evidence explains and what remains uncertain. When writing or revising, check retained requirements, composition, reference roles, compatible syntax and the exact final character count before delivering the complete prompt under SKILL.md.
