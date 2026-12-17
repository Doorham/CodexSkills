# Official Kling baseline

Last verified: 2026-11-30 (Asia/Shanghai)

## Source scope

Treat these as normative sources, in descending order:

1. Kling official Quick Start and model user guides under `https://kling.ai/quickstart`.
2. Kling official API documentation under `https://kling.ai/document-api/`.
3. Kling official release notes and blog under `https://kling.ai/release-note` and `https://kling.ai/blog/`.
4. Kuaishou official investor-relations announcements under `https://ir.kuaishou.com/`.

Use search only to locate a page. Open the page before treating a claim as confirmed.

## Current operational baseline

### Kling 4.0 (verified 2026-11-30)

- Kuaishou's 2026-10-17 announcement confirms full Kling 4.0 launched on 2026-10-15; Quick Start now links a dedicated 4.0 user guide, currently dated 2026-11-04. Use 4.0 as the current full-quality video choice when its workflow fits; preserve named older-model requests and check account-specific controls when needed.
- Full 4.0 generates 3-30 seconds in 1-second increments (default 10 seconds), with 720p/1080p/4K output and prompts up to 8,000 tokens. Omni Reference offers 21:9, 16:9, 1:1, 9:16, and Auto (default Auto).
- Omni Reference and Keyframes are separate entry points that cannot be combined in one task. Choose Omni for multimodal assets, editing, or text-led creation; choose dedicated Keyframes for exact visual milestones. Do not infer a combined upload workflow from earlier launch blogs.
- Within Omni Reference, uploaded images can also be assigned visual moments through prompt instructions. The guide describes Keyframe-to-Video through Omni, and the official 2026-10-29/30 blogs explicitly discuss prompt-defined image keyframes there. This is not proof that the dedicated Keyframes timeline controls can be combined with Omni uploads or provide identical timing precision. Do not reject an Omni-compatible reference brief merely because the user calls its images keyframes.
- Omni accepts at most 15 total assets across images, videos, Elements, and voice profiles. Sub-limits: 10 images (up to 30 MB each); 5 videos (each 3-30 seconds, up to 300 MB; 30 seconds total); 7 Elements including at most 3 video Elements; 3 voice profiles (created from 5-30-second audio, up to 50 MB). Image/video aspect ratios are 2:5-5:2. Video Element source clips are 3-8 seconds. Reference videos, edit inputs, and video Elements share the same five-clip/30-second video quota.
- Official November blogs document storyboard sheets or individual panels for shot order/framing, and white-model or depth-map videos for motion/camera guidance in full 4.0 Omni. These use existing image/video quotas, not a separate control mode; they do not establish dedicated timeline precision or a geometric-lock guarantee.
- Use the platform's actual upload-order labels (for example @Image1 and @Video1) and assign each asset a clear identity, scene, motion, camera, style, or voice role. An asset ID alone leaves its role to model inference.
- The dedicated Keyframes entry accepts only up to 10 images, each up to 30 MB and aspect ratio 2:5-5:2; it does not accept additional reference assets. It supports first, last, paired start/end, and intermediate timeline frames. Output aspect ratio follows the first keyframe after image upload. Text describes the action and camera path between visual anchors; each anchor need not introduce a cut.
- For video editing, explicitly instruct the model to edit the labeled primary video (the guide uses “Edit @Video1”), specify the targeted change, and state what to keep unchanged. Merely referencing the video can trigger reference-based generation. Up to five video inputs include one primary video and share the video quota above. For removal, identify the target's position/movement and reconstruct the hidden surface; inspect entrances/exits, shadows, reflections, flicker, and protected subjects. Removing a visible source does not guarantee removal of its sound.
- For generation-based video upscaling, edit the uploaded primary clip and select 1080p/4K output; references can guide appearance. Existing video quotas still apply. Review identity, textures, and motion: higher resolution does not guarantee recovery of missing detail or pixel-identical restoration.
- Audio is two-channel stereo. The guide lists Chinese, English, Japanese, Korean, Spanish, Portuguese, German, French, and Hindi plus supported accents/dialects. Write each speaker's exact dialogue in the intended language inside quotation marks; apply voice descriptions only when they do not conflict with a bound voice. Audio uploads are voice profiles only, not background music or sound-effect tracks; describe generated music/SFX in text when requested.
- A reusable Character Element can have a voice bound during creation. A standalone Voice reference does not automatically bind that voice to a character or create a reusable voice-bound Element. When using standalone voice input, explicitly identify its intended speaker in the prompt; use a voice-bound Character Element when recurring vocal identity must be stored and reused.
- In full 4.0, audio-visual synchronization and Smart Storyboard are on by default with no separate toggles. Multi-shot is enabled by default; preserve one-take intent explicitly in text rather than inventing a 3.0-style switch. Prefer concrete positive descriptions and explicitly exclude subtitles/background music when unwanted; retain essential user continuity constraints.
- 4.0 Flash is the faster/lower-cost option. The 2026-11-04 guide's dedicated Flash table confirms text-to-video, image-to-video, and Omni Reference, with 3–20 seconds of output at 720p, 8-bit SDR. The FAQ excludes paired start/end frames and Multiple Keyframes. Do not transfer full-model upload quotas, editing/audio controls, or storyboard switches to Flash; the exact Flash controls and account eligibility remain unverified.
- The higher-priority 4.0 guide still marks 1080p/4K 10-bit HDR and repeated extension up to two minutes as coming soon, despite more assertive capability-table and announcement wording. Treat both as pending until the actual control is confirmed. API parameters and legacy-model retirement remain unverified because the opened API/release routes expose shells.

Official sources:

- `https://kling.ai/quickstart/kling-4-model-user-guide`
- `https://ir.kuaishou.com/zh-hans/news-releases/news-release-details/kelingaixinyidaimoxingklin1g-40zhengshishangxian`
- `https://kling.ai/blog/how-to-easily-remove-an-object-from-a-video`
- `https://kling.ai/blog/what-is-lip-sync`
- `https://kling.ai/blog/amiraigc-kling4-bring-subtle-emotions-life`
- `https://kling.ai/blog/shot-list`
- `https://kling.ai/blog/best-video-upscaler`
- `https://kling.ai/blog/how-to-make-storyboards`
- `https://kling.ai/blog/micro-drama`

### Video 3.0

- Supports text-to-video, image-to-video, start/end frames, native audio, multi-shot generation, start-frame plus Element reference, multi-character dialogue coreference, and flexible 3-15 second output.
- Multi-Shot can let the model plan scene transitions, framing, and angles. Custom Multi-Shot permits per-shot content and duration control.
- Elements can stabilize people, objects, and scenes across camera movement and scene development. A voice can be bound to a character Element.
- Native dialogue guidance explicitly supports Chinese, English, Japanese, Korean, and Spanish, including mixed-language performance. Official examples also identify Chinese dialects and English accents.
- For an existing character video that needs uploaded audio or text-to-speech, the official blog distinguishes the dedicated Lip Sync workflow from Native Audio; use Native Audio when generating a new scene with dialogue, lip movement, visuals, and sound together.
- For Video 3.0 Omni dialogue, leave time for pauses, responses, and facial reactions; short clips generally work better with a few brief lines than a long exchange. Minimize cuts while a character speaks and describe background-sound level when needed to keep dialogue intelligible. Enable Native Audio as a setting, then listen to the output for speaker order, pronunciation, pace, lip sync, and dialogue/background balance. Revise one or two details at a time. These recommendations do not remove the source-video Native Audio restriction documented below.
- Text present in an uploaded image can be preserved more reliably than in earlier models, but do not promise perfect lettering.

Official sources:

- `https://kling.ai/quickstart/klingai-video-3-model-user-guide`
- `https://kling.ai/blog/best-lip-sync-video-ai`
- `https://kling.ai/blog/best-text-to-speech`

### Video 3.0 Turbo

- Kling's official API overview lists Video 3.0 Turbo as a current model variant, and Kuaishou confirms that it launched in 2026 Q2.
- Use it when faster output and lower cost are priorities; the official announcement describes stable dynamic quality and precise audio-video synchronization.
- Treat workflow-specific parity with full Video 3.0 or Video 3.0 Omni as unverified. The public Quick Start currently has no dedicated Turbo guide, so confirm the required controls in the current UI or API before committing to it.

Official sources:

- `https://kling.ai/document-api/apiReference%2Fmodel%2FvideoModels`
- `https://ir.kuaishou.com/zh-hans/news-releases/news-release-details/kuaishoukejifabu2026niandierjidujizhongqiweijingshenhecaiwuyeji`

### Video 3.0 Omni

- Treats supplied text, images, videos, and Elements as prompt inputs in a unified reference workflow.
- Supports combining multiple people, objects, and scenes while maintaining their independently referenced features.
- Supports reusable character Elements with visual identity and bound voice.
- A video character Element can be created from a 3-8 second uploaded or recorded video that supplies appearance and native voice information.
- Supports flexible generation up to 15 seconds. The current VIDEO 3.0 Omni guide explicitly lists 720p and 1080p modes. A separate official blog mentions up to 4K in supported Kling 3.0 workflows without specifying an Omni 4K control; verify the selected workflow and plan before promising 4K Omni output.
- With a source video, VIDEO 3.0 Omni permits up to 4 additional images/Elements and does not yet support Native Audio in the guide's pricing table. Without a source video, it permits up to 7 images/Elements. The documented source-video input is one 3-10 second clip, up to 200 MB and 2K resolution.
- For face replacement in existing video, use a 3-10 second source clip with the target face clearly visible through most of the shot. Match reference angles to head turns, identify the target explicitly, and preserve the original action, expression, movement, camera motion, background, lighting, and clothing unless a change is requested.
- For an existing video's background, VIDEO 3.0 Omni supports prompt-based removal, replacement, or reworking. Identify the subject to keep and the background to change; a reference image can guide the new setting. Preserve subject motion and camera perspective, and review the full clip for edge and identity changes. Transparent video export with an alpha channel is not documented.
- Use Omni when reference composition or cross-modal consistency is central; do not choose it merely because it is newer.

Official sources:

- `https://kling.ai/quickstart/klingai-video-3-omni-model-user-guide`
- `https://kling.ai/blog/how-to-make-realistic-ai-videos`
- `https://kling.ai/blog/put-your-face-on-ai-character`
- `https://kling.ai/blog/best-background-remover`

### Motion Control

- Uses a motion video or motion-library item to drive one character from a reference image.
- Element binding primarily supplies facial identity. It does not automatically preserve clothing, hairstyle, makeup, or props.
- Reference views should match the desired head angles and expressions. Prefer video reference for complex expression transitions.
- If multiple people appear in the first frame, only one Element is supported; the system generally selects the largest visible person.
- Facial Element binding is supported only in Character Orientation Matches Video (the default). Character Orientation Matches Image follows the image's orientation and permits custom camera movement through text; do not promise facial Element binding in that mode.

Official guide: `https://kling.ai/quickstart/motion-control-user-guide`

### Native 4K video

- Kling officially launched native 4K generation for the Video 3.0 series on 2026-04-23.
- Treat 4K as a selectable product capability, not wording to stuff into the narrative prompt.

Official announcement: `https://kling.ai/blog/kling-ai-introduces-native-4k-video-model`

### Image 4.0 (verified 2026-11-30)

- Launched on 2026-11-18 in Creative Studio; the official blog also announces API availability, but endpoint parameters remain unverified. Prefer it for current Kling image work when suitable; honor named legacy workflows.
- Supports up to 10 reference images and 15,000 input tokens; native 2K/4K/8K output. Aspect ratios: Auto, 3:4, 4:3, 9:16, 16:9, 2:3, 3:2, 21:9, 1:1.
- Default mode handles ordinary images; Series Mode generates related image sets, up to 10 per generation. Keep the two modes distinct.
- Up to 2,000 rendered characters per image, distinct from input-token capacity. Documented text languages: Chinese (simplified/traditional), English, Japanese, Korean, Spanish, Portuguese. This is not a guarantee of flawless lettering.
- Offers 70+ preset fonts and font-image references. Layer Editor separates generated text, backgrounds, shapes, and elements for targeted modification or regeneration; this does not establish PSD export or an editable website.
- For reference-guided high-resolution recreation, use the original image for composition and close-up references for uncertain face/product/material details. Identify exactly what to refine and preserve; specify approved text rather than guessing unreadable lettering. Native 8K is generated detail, not guaranteed recovery of the source. Review against the original when a result exists.
- The guide does not establish reference-file size limits or Image 4.0 Element quotas; do not inherit video/legacy limits.

Official sources:

- `https://kling.ai/quickstart/kling-image-4-user-guide`
- `https://kling.ai/blog/kling-image-4-stunningly-realistic-sharp-precise`
- `https://kling.ai/blog/ai-upscaling`

### Image 3.0

- Supports natural-language image generation and precise image modification.
- Supports extracting features from up to 10 reference images for subject, brand, style, and series consistency.
- Supports adding, removing, replacing, resizing, restyling, relighting, reframing, and changing angle, height, shot size, expression, or color tone through direct instructions.
- For face replacement, use a clear, minimally obstructed reference with angle and expression close to the target. If needed, add multiple views of the same person; if a reference contains several people, identify the intended face explicitly.
- In the documented face-replacement workflow, Image 3.0 exports up to 2K; use Image 3.0 Omni when up to 4K output is required.
- Do not promise exact preservation when references conflict. Assign each reference a clear duty.

Official sources:

- `https://kling.ai/quickstart/klingai-image-3-model-user-guide`
- `https://kling.ai/blog/how-to-face-swap`

### Image 3.0 Omni

- Targets structured cinematic visual narration, including storyboards, concept art, pre-visualization, and scene design.
- Supports text-to-image series, single-image-to-series, and multi-image-to-series workflows with stronger narrative and style continuity.
- Series Mode can automatically recommend the image count or use a selected count; the minimum series contains 2 images.
- Offers direct 2K and 4K output. Treat resolution and Series Mode as product settings, not narrative prompt wording.
- For a reusable transparent cutout, explicitly request a transparent background and verify that the saved image has transparency. Check fine hair, glass, small gaps, product shape, color, labels, and texture rather than judging only the preview.
- For Image 3.0 Omni red-eye correction, identify the affected pupil/person by photo position or clothing and preserve iris color, eye shape, catchlights, expression, and nearby facial details. A clear portrait of the same person may guide uncertain eye color; state that narrow reference role. The result is a generated image rather than a fixed pupil adjustment: compare eyes close up and the whole portrait at normal size, and restart from the original if unrelated facial details drift.

Official sources:

- `https://kling.ai/quickstart/klingai-image-3-omni-user-guide`
- `https://kling.ai/blog/how-to-remove-red-eye-in-photos`
- `https://kling.ai/blog/best-background-remover`

### Element Library 3.0

- Video 3.0 supports binding up to 3 Elements in start-frame or start/end-frame generation.
- Video generation supports up to 7 reference characters; image generation supports up to 10.
- A multi-image Element requires 2-4 reference images: one main image and one to three supplementary images.
- Elements can represent characters, animals, props, costumes and accessories, scenes, or special effects. Assign each Element a clear duty rather than assuming every attribute should transfer.

Official guide: `https://kling.ai/quickstart/klingai-element-library-3-user-guide`

## Prompt source index

Construction guidance lives in [prompt-patterns.md](prompt-patterns.md). Read only the relevant model/workflow above when a capability matters; historical verification notes are in verification-log.md for maintenance, not current operating instructions.

Official guides:

- `https://kling.ai/quickstart/text-to-video-prompt-guide`
- `https://kling.ai/quickstart/image-to-video-guide`
- `https://kling.ai/quickstart/ai-image-prompt-formula`
- `https://kling.ai/quickstart/ai-camera-control-guide`
- `https://kling.ai/quickstart/ai-video-start-end-frames`
- `https://kling.ai/blog/kling-mcp-cinematic-performance-workflow`
- `https://kling.ai/blog/cartoon-styles-for-ai`
- `https://kling.ai/blog/how-to-make-realistic-ai-videos`
- `https://kling.ai/blog/how-to-make-a-video-slow-motion`
- `https://kling.ai/blog/best-way-to-write-image-prompts`

