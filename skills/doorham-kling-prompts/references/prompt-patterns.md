# Kling prompt patterns

Read Shared principles and the sections relevant to the task. These are adaptable aids; choose the detail and structure the brief requires. Version-specific limits and controls live in [official-baseline.md](official-baseline.md).

## Contents

- Shared principles
- [Prompt contamination and opening-state check](#prompt-contamination-and-opening-state-check)
- Text-to-video
- Image-to-video
- Continuous takes and multi-shot
- Keyframes
- Elements and Omni references
- Video editing
- Dialogue and audio
- Motion Control
- Image creation and editing
- Slow motion and batch variations

## Shared principles

Express visible states, causal actions, spatial relationships, and camera behavior concretely. Preserve concurrent movement and coherent choreography; a shot may contain several connected actions. Keep subject labels and screen direction clear when multiple subjects interact.

Use positive descriptions where they communicate the result better, while retaining essential exclusions such as no cuts. Add dialogue, narration, music, or subtitles according to the brief. In Kling 4.0, explicitly exclude unwanted subtitles/background music because they may appear by default. An open creative brief permits invention within its scope; a targeted revision preserves approved events and dialogue.

Match camera changes to the action. Distinguish framing and angle from camera travel. Resolve conflicts with the source pose, driving motion, bound voice or allowed cuts. Review generated footage only when commissioned, to investigate specific feedback, or to locate evidence required for production. A prompt request alone does not trigger a generation or screening.

## Prompt contamination and opening-state check

Describe the desired visible result positively. Omit unrelated objects, actions, settings, and speculative failure modes instead of listing them as prohibitions: negating an unwanted concept still introduces that concept into the generation prompt. Do not add defensive lists merely because a template has a constraints field. For example, describe a seated musician's stable support, continuous playing, and lively head/shoulder performance rather than enumerating unrelated stunts. These are house rules for reducing contamination risk, not a claim that every negative instruction always causes the unwanted result.

Keep an exclusion only when it protects an explicit user requirement, a reference attribute that must actually be removed, or an observed failure, and a positive target description cannot express the distinction adequately. Make it short and local; do not expand it into a list of imagined failures. Apply this relevance check to copied prefixes, reference-duty statements, and final constraint sections as well as action prose. Preserve requested music and other authored content.

For every shot, state the initial shot size/camera distance, composition, subject pose and gaze, relevant depth layers, and whether the camera initially holds or immediately moves. Distinguish the opening frame from the destination of a move. Preserve an authored establishing hold and its timing; do not invent a pause for shots that begin in motion. When timed, label numeric ranges explicitly and keep the total duration and cut points consistent.

## Text-to-video

The official starting point is subject, movement, and scene, with camera, lighting, and atmosphere added when useful. A simple scene can use one sentence; detailed choreography can use ordered beats. Do not fill every possible field or add an unrequested ending to make a template look complete.

## Image-to-video

The image establishes appearance and composition. Concentrate on what changes: subject movement, expression, environmental motion, and camera behavior. Preserve fixed attributes from the brief. If the desired pose or scene requires a substantial transformation, account for how it happens rather than assuming a seamless cut-free change.

For subtle performance, describe visible changes such as gaze, breath, posture, or a small gesture. Use emotion labels to support these, not replace them.

## Continuous takes and multi-shot

For a continuous take, establish the opening composition, then describe the linked performance and camera path to the requested end state. Explicitly preserve an unbroken shot when required. Use as many stages as the action needs; reframing within the take is not a new shot.

For permitted cuts, describe each shot's content and relevant duration, framing, camera, dialogue, and transition. Preserve identity, clothing, props, location, lighting direction, and screen direction across shots. Do not silently convert a single-take request into coverage or force a fixed shot count.

Check the selected version in the baseline: full Kling 4.0's Smart Storyboard is default behavior without a separate toggle; 3.0 has different Multi-Shot/Custom Multi-Shot controls. Check Flash's own controls rather than assuming either behavior.

## Keyframes

Assign each image a necessary visual state and intended timeline position. Describe the motion and camera path between anchors rather than treating them as a slideshow. Start-only frames define what follows; end-only frames define what leads into the final state. Start/end images should be visually related when a smooth transition is needed.

The dedicated Kling 4.0 Keyframes entry accepts keyframe images without additional Omni reference uploads. In Omni Reference, uploaded images may instead serve as prompt-defined visual anchors alongside the permitted references. Distinguish this text-led use from the dedicated timeline controls; do not promise identical precision or a combined UI. Choose from the actual requested control, not the word “keyframe” alone. If the user specifically requires the dedicated entry plus extra references, use any priority already given to choose a compatible setup; ask one focused question only if the essential priority is unresolved. Prepare useful prompt work while resolving that choice.

## Elements and Omni references

Map each asset to its intended contribution: identity, voice, costume, prop, setting, composition, style, action, or camera rhythm. These are choices, not restrictions based on media type: an image can define a scene, and a video can supply more than motion when the workflow supports it.

For full 4.0 Omni storyboard-to-video, assign the sheet/panels to approved shot order and framing, and request finished scenes rather than the visible board grid or annotations. A white-model/depth-map video can guide motion and camera separately from appearance references; apply the shared video quota and do not invent a depth-strength slider or exact geometry lock.

Use exact platform-inserted labels and specify what each asset contributes. If a reference contains unwanted attributes, delimit its scope explicitly. Do not assume facial binding transfers clothing or that a voice binding should be replaced by a new voice description.

Check the applicable upload quotas in the baseline. In 4.0, reference videos, edit inputs, and video Elements share one video quota. Dedicated Keyframes and Omni Reference are separate entries. Flash supports Omni Reference and image-to-video, so do not reject a reference-led Flash brief merely because dedicated Multiple Keyframes is unavailable. Apply Flash's own documented limits and verify any required control not covered by its table.

## Video editing

Distinguish editing original footage from borrowing its motion or style for a new generation. In 4.0, explicitly edit the labeled primary video, for example:

```text
Edit @Video1. Change [identified target] to [desired result]. Preserve [important unchanged content]. Keep everything else unchanged.
```

Use @Video1 only when that is the actual platform label. Identify the target by position, appearance, or movement; explain which source behavior and visual details must remain.

For removal, describe the surface revealed behind the target. When reviewing the result, check entrances/exits, occlusions, shadows, reflections, flicker, protected subjects, and associated sound. A removed visible source does not guarantee its sound disappears.

For a higher-resolution version of existing footage, edit the actual source clip, keep preservation requirements explicit, and select 1080p/4K outside the narrative prompt. Do not treat generation-based upscaling as guaranteed lossless restoration or invent sharpening/HDR controls.

For 3.0 Omni face replacement, match face-reference angles to the target's turns and preserve expression, clothing, action, camera, background, and lighting unless changed by the brief. For background editing, isolate the surroundings to replace and preserve the subject and camera perspective. Its workflow limits remain in the baseline; do not promise transparent video/alpha export without documentation.

## Dialogue and audio

Assign each exact line to a stable named speaker; add language, pace, tone, accent, or dialect when needed. Write dialogue in the intended spoken language and preserve bound vocal identity. Fit pacing, pauses, and facial reactions to the duration without silently cutting user-supplied lines.

For recurring 4.0 characters, distinguish a voice already bound to a Character Element from a standalone Voice reference. A standalone upload does not create that persistent binding; name which speaker it should guide, and keep any existing bound voice unless the brief changes it.

Select audio controls from the chosen model's baseline. Full 4.0 has default synchronized audio and voice-profile input; it has no separate Native Audio switch, and voice-profile uploads are not music/SFX uploads. Flash audio controls must be checked separately. Use the dedicated Lip Sync workflow when the task is adding uploaded/TTS speech to supported existing footage. Do not apply 3.0's source-video audio restriction to 4.0 by assumption.

When reviewing generated dialogue, check speaker order, exact lines, pronunciation, delivery, lip sync, and background-sound balance. Minimize cuts during a line where continuity matters. Change the relevant problem first instead of rewriting an otherwise approved prompt.

## Motion Control

Use the driving performance as the action source, with text for compatible scene, appearance, and camera details. Match target orientation to the chosen driving setup and provide face views covering important turns and expressions.

In the documented Motion Control workflow, facial Element binding requires Character Orientation Matches Video. Character Orientation Matches Image allows prompt-directed camera movement but does not provide that binding; choose the mode from the user's actual priority rather than promising both controls together.

Facial Elements supply face identity, not clothing, hair, makeup, or props. Preserve those from the intended character image or explicit references. Resolve which person is driven if the first frame is ambiguous. Check the Motion Control section of the baseline rather than assuming Omni or general video-generation rules.

## Image creation and editing

For production assets, write a self-contained brief for a new generation job on every draft, revision and retry. Submit only authorized original references for their assigned roles. Never continue a previous edit job, reuse an old result as an editing base or inpaint it. For further editing outside asset production, the user must identify their own edited image and explicitly request continued editing of that image. Video editing follows its separate workflow.

For Image 4.0 sets, combine shared style/references with ordered frame descriptions and continuity requirements; each still captures a moment, not a video action sequence. Keep requested outputs distinct from a grid inside one image. For typography, place each font instruction beside its exact text, followed by size, color, position, and alignment. For a long page, specify the product and required content sections. Resolution and Series Mode remain settings; use Layer Editor for targeted layer changes when that operation is requested.

Use subject/action, setting, composition, lighting, style, and reference duties as a completeness aid, not a mandatory form. State important spatial relationships and final positions directly; resolve contradictory angles, shot sizes, and lighting directions.

For higher-resolution Image 4.0 recreation, retain the source's composition and identify the local details to improve. Scope close-up references to the missing facial, product, material, or color information; use approved exact lettering. Keep the requested resolution in settings, and distinguish reconstruction from lossless enlargement. Do not redesign an approved image merely because recreation permits changes.

For editing, identify what changes and what remains. For face replacement, prefer a clear reference with compatible angle/expression; add views only when useful and identify the intended face in group images. Preserve other approved features when the task only changes the face.

For red-eye correction in Image 3.0 Omni, target the affected pupil by its location in the photo and preserve iris color, catchlights, eye shape, expression, and the surrounding face. Limit any extra portrait reference to the missing eye-color information. When a generated result is available, compare close-up eyes and the whole portrait; restart from the original if the face has drifted.

For style transfer, bind the style source while preserving identity-bearing traits such as face, silhouette, hairstyle, and clothing. A stylized image may need only subject, visual treatment, defining traits, and setting.

For storyboard series, route model and Series Mode using the image baseline and describe continuity between the requested images. For transparent cutouts, state the transparent background and retained details; check actual exported alpha and fine edges when a result exists.

## Slow motion and batch variations

Bind generated slow motion to the particular action and its start/end, synchronized camera pace, and environmental responses. Use ordinary video retiming if the task is simply slowing unchanged existing footage.

For variations, separate shared direction from per-item variables. Deliver the requested prompt set without requiring sample approval. If actual batch generation is authorized, a small pilot is useful when it can resolve a meaningful uncertainty; follow any test or approval requirement the user has already specified.
