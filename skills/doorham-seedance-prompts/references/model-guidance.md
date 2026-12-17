# Seedance prompt guidance

<!-- Updated2026-10-31: separated user-selected reference budgets from model capacity; vendor facts unchanged. -->
<!-- Updated2026-11-02: align host binding and conditional audio wording with house rules; vendor facts unchanged. -->

Use only the section needed for the target model or symptom. Verification dates and authoritative URLs are in [official-baseline.md](official-baseline.md); API/file settings are in [api-reference.md](api-reference.md).

## Version scope

| Standard model | Single generation | Model reference capacity | Timeline guidance |
|---|---|---|---|
| Seedance 2.0 | Up to 15 seconds | Up to 9 images, 3 videos, 3 audio clips | Ordered shots/events; exact time ranges can be unstable |
| Seedance 2.5 | Up to 30 seconds | Up to 30 images, 10 videos, 10 audio clips, 50 assets total | Integer-second timestamps supported for sequencing and time-scoped editing |

Preserve supplied combined multi-view sheets and any user-selected workflow budget. A nine-slot budget, when selected, is separate from the model capacity and does not apply automatically to every platform or project. Do not transfer 2.5-specific behavior to a 2.0 prompt.

## Shared prompt behavior

Both models accept text, images, audio, and video. Tasks include reference generation, editing, extension, and supported combinations.

- Define stable subjects and bind each asset to its identity, costume, prop, scene, composition, action, camera, effect, rhythm, or audio duty using the actual host's tokens. Upload order determines numbering where that interface uses numbered bindings; labels drawn inside images are insufficient.
- Use concrete visible action, including relevant body parts, amplitude, speed, force, transitions, and expression. State visual style, material, lighting, and quality constraints where they matter.
- Organize cuts as ordered shots and continuous performance as stages. Exact timing is required only when the user or source needs it. In 2.5, use continuous integer-second ranges for timing; timestamps do not specify motion frequency.
- Standard camera terms are understood. Keep local direction legible and preserve storyboard-authored complex continuous choreography.
- Negative controls can address subtitles, text, logos, watermarks, or BGM where applicable. Apply the house rules' component-specific defaults and exceptions; preserve requested audio and scene text. Native audio capability alone does not select the requested sound or authorize added sound descriptions.
- Editing: name the source video and exact change, preserving unmentioned identity, action, camera, setting, and style. Extension: name the source, continuation direction, and authored event while preserving continuity.

## Seedance 2.5 reference behavior

- Single-view and multi-view references are supported for 1-5 subjects. Above five subjects, official guidance favors single views and separate view images over a combined sheet. Preserve our multi-view rule with explicit same-subject and anti-duplicate binding.
- Multi-panel storyboards guide broad story structure and may not align exactly. Separate ordered keyframes align more strictly; introduce them as an ordered keyframe sequence.
- Pure-audio reference generation is supported without an image or video input. Eleven listed languages are supported: Chinese, English, Spanish, Indonesian, Malay, Thai, Arabic, Portuguese, Vietnamese, Japanese, and Korean.
- Clay-render references can control space, pose, movement path, camera angle, and lighting direction, temperature, intensity, and shadows. Green-screen editing is also supported.
- The model page states up to two extensions. Complex-motion physical plausibility and multi-subject interaction stability remain acknowledged limitations.

## Official FAQ: choose by symptom

These are official mitigations, not guarantees or instructions to add constraints to every prompt. Preserve the requested performance, audio policy, reference order, and delivery scope; propose a changed production method when that is needed.

- **Style mismatch between versions:** use a 2.0 output as a 2.5 extension input with MOV output to carry over its look.
- **Character/reference mismatch:** the guide recommends first-appearance order for character assets. If the user's upload order is fixed, keep its numbering and strengthen explicit bindings; do not silently renumber supplied assets.
- **Text errors:** split an English word into ordered letters or supply the exact text as a reference image when text is requested.
- **Unwanted subtitles:** avoid repeating dialogue text followed by free-form emotion/action notes; for authorized dialogue, use `角色台词（情绪）：内容`. Subtitle-bearing reference videos can undermine the no-subtitle instruction.
- **Edit shorter by about 0.33 seconds:** preprocess the edit input to `8n+1` frames. Reference generation with explicit duration is an alternative with weaker edit fidelity; do not silently switch task types.
- **Complex reference/edit task unstable:** split it into simpler generation/edit passes and assemble in post when a workflow change is authorized.
- **Aspect-ratio change loses content/timing:** use reference generation with a concrete shot-by-shot timeline preserving rapid shots, transitions, trajectories, and timing; this is not strict edit preservation.
- **Dense-texture fingerprint artifacts:** resize oversized AI reference images so they do not exceed the output resolution; the guide reports a lower incidence at 1080p than 720p.
- **No-BGM instruction fails:** explicitly enumerate forbidden music classes and repeat the audio policy at the beginning and end. The guide's voice-only example does not authorize adding voices or ambience to our default. Vocal separation in post also removes sound effects.
- **Strong emotion produces glowing eyes:** specify normal non-glowing eyes and environmental light on facial contours. Do not weaken an authored emotion automatically.
- **Translation leaves source-language speech:** only for an authorized translation task, enumerate each character's complete translated dialogue and timing, synchronize lips, prohibit residual source speech/subtitles, and preserve unrelated content.
- **Watery audio artifacts:** the guide suggests removing water/wave/echo wording. Do not remove an authored visual event to apply this workaround; discuss that tradeoff if relevant.
