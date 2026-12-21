# Kling prompt patterns

For video, apply [视频成稿规范与完整示例](video-direction.md) from the first draft. Use the patterns below to express the resolved direction. The format can vary. The performance, camera and timing still need to work together.

Read Shared principles and the sections relevant to the task. These are adaptable aids; choose the detail and structure the brief requires. Version-specific limits and controls live in [official-baseline.md](official-baseline.md). When 4.5 Preview, precision, draft conversion or a longer performance is involved, read [4.5 writing examples](preview-45.md). For developer requests use [API](api.md) before selecting inputs.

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

For a fixed edit or score, keep cut points at their original precision. Fit each key action and reaction to the visible interval and check the last usable frame. Sum the complete generation unit and round up once to whole seconds. Keep generation headroom separate. Do not turn every beat into a cut or a separate paid job. If the result falls below a model minimum, first consider an adjacent complete shot when compatible with the brief. Do not invent freezes, loops or silence.

## Text-to-video

Start with the subject, movement and scene. A brief shot can be concise when its action, viewpoint and result are clear. For complex choreography, place each change in performance beside the camera and sound that make it legible. Keep intentional quiet and open endings.

## Image-to-video

For multiple stills prefer native reference slots. Only during the 4.5 Preview period, if that workflow lacks native multi-image references, check the [Positive 单图首帧变通法](positive-first-frame-sheet.md) for fit. Budget the removable lead-in separately from usable action. The actual scene opening needs its own framing and starting pose. Retire this workaround at full release.

The image establishes appearance and composition. Concentrate on what changes: subject movement, expression, environmental motion, and camera behavior. Preserve fixed attributes from the brief. If the desired pose or scene requires a substantial transformation, account for how it happens rather than assuming a seamless cut-free change.

For subtle performance, describe visible changes such as gaze, breath, posture, or a small gesture. Use emotion labels to support these, not replace them.

## Continuous takes and multi-shot

For a continuous take, establish the opening composition, then describe the linked performance and camera path to the requested end state. Explicitly preserve an unbroken shot when required. Use as many stages as the action needs; reframing within the take is not a new shot.

Prefer continuous staging when the action can be followed in one take. For a discretionary cut, identify the story or spatial information it resolves. For required or purposeful cuts, describe each shot's content and relevant duration, framing, camera, dialogue, and transition. Preserve identity, clothing, props, location, lighting direction, and screen direction across shots. Do not silently convert a single-take request into coverage or force a fixed shot count.

Check the selected version in the baseline: full Kling 4.0's Smart Storyboard is default behavior without a separate toggle; 3.0 has different Multi-Shot/Custom Multi-Shot controls. Check Flash's own controls rather than assuming either behavior. In 4.5 Preview, specify continuity or permitted cuts in the text. A focus change can occur during a fixed shot. Name the initial and final subjects, depth, visible cue and speed. Reserve tracking for actual camera displacement.

## Keyframes

Assign each image a necessary visual state and intended timeline position. Describe the motion and camera path between anchors rather than treating them as a slideshow. Start-only frames define what follows; end-only frames define what leads into the final state. Start/end images should be visually related when a smooth transition is needed.

The dedicated Kling 4.0 Creative Studio Keyframes entry accepts keyframe images without additional Omni reference uploads. In Omni Reference, uploaded images may instead serve as prompt-defined visual anchors alongside the permitted references. Distinguish this text-led use from the dedicated timeline controls; do not promise identical precision or a combined UI. Choose from the actual requested control, not the word “keyframe” alone. If the user specifically requires the dedicated entry plus extra references, use any priority already given to choose a compatible setup; ask one focused question only if the essential priority is unresolved. Prepare useful prompt work while resolving that choice.

On the developer API, 4.0 Omni can take typed keyframes and other materials together. 4.5 image-to-video takes a first frame and optional last frame. A reference intended only for costume or identity must not be promoted to an opening pose. See [endpoint combinations](api.md#40-and-flash).

## Elements and Omni references

Map each asset to its intended contribution: identity, voice, costume, prop, setting, composition, style, action, or camera rhythm. These are choices, not restrictions based on media type: an image can define a scene, and a video can supply more than motion when the workflow supports it.

For full 4.0 Omni storyboard-to-video, assign the sheet/panels to approved shot order and framing, and request finished scenes rather than the visible board grid or annotations. A white-model/depth-map video can guide motion and camera separately from appearance references; apply the shared video quota and do not invent a depth-strength slider or exact geometry lock.

Use exact platform-inserted labels and specify what each asset contributes. If a reference contains unwanted attributes, delimit its scope explicitly. Do not assume facial binding transfers clothing or that a voice binding should be replaced by a new voice description. Without UI tokens use 图1、图2、视频1 in actual upload order. For an API request bind the same duties to real task-local IDs. Exclude comparison-only files from the input. For a generation handoff include the prompt, actual asset links, upload order and purpose together outside the model text.

Check the applicable upload quotas in the baseline. In 4.0, reference videos, edit inputs, and video Elements share one video quota. The Studio Keyframes and Omni Reference controls are separate. Flash supports Omni Reference and image-to-video, so do not reject a reference-led Flash brief merely because dedicated Multiple Keyframes is unavailable. Check the Flash limits for the selected surface. With a camera reference, specify which path and timing to transfer and which scene and performer should be visible instead.

### Worked Omni example

In this example only, the interface has bound two images and two video references. The new scene borrows one performance and a different camera move. The action clip defines contact timing, the camera clip defines travel. Neither is an edit source. With two 5 s clips and 10 s output the video total is within both developer Omni limits. Keep the native sound direction separate from either reference soundtrack.

```text
@Image1 提供修表师的脸、身形和深蓝围裙，@Image2 提供修表铺的空间、柜台陈设和左侧窗光。按 @Video1 中双手夹取、放下、松开的动作节奏表演。镜头沿 @Video2 的路径向右横移，保留它由慢到快再缓缓停下的速度变化。全程一镜到底。

0–3秒，从柜台对面平视中近景开始，镜头静止。修表师低头看着工作垫，左手扶住敞开的怀表，右手用镊子夹住一枚小齿轮。前景左侧的放大镜边缘虚化，表盘清晰可见。
3–7秒，齿轮离开垫面的瞬间镜头向右跟移，越过放大镜边缘，逐渐露出表盘里的空轴。左手保持怀表稳定，右手将齿轮对准轴心，轻轻落下，镊尖松开。金属碰触声很轻。
7–10秒，镜头停在怀表与双手的近景。右手撤开镊子，左手仍扶着表壳。第一声滴答响起，秒针向前走了一格，接着按均匀的节奏走动。远处街声低而连续，无配乐、无字幕。
```

## Video editing

Distinguish editing original footage from borrowing its motion or style for a new generation. In 4.0, explicitly edit the labeled primary video, for example:

```text
Edit @Video1. Change [identified target] to [desired result]. Preserve [important unchanged content]. Keep everything else unchanged.
```

Use @Video1 only when that is the actual platform label. Identify the target by position, appearance, or movement; explain which source behavior and visual details must remain. In 4.0 API editing both the base_video type and edit wording matter. For example, with the IDs source and vase bound to the edit clip and reference image respectively:

```text
编辑 @source。只将画面右侧窗台上的白瓷瓶换成 @vase 的青釉双耳瓶，瓶底仍落在原处，沿用窗外射入的侧光与台面投影。人物经过时自然遮住花瓶，走过后露出同一只青釉瓶。保留原片的表演、镜头运动、窗外景物和其余陈设。
```

For removal, describe the surface revealed behind the target. When reviewing the result, check entrances/exits, occlusions, shadows, reflections, flicker, protected subjects, and associated sound. A removed visible source does not guarantee its sound disappears.

For a higher-resolution version of existing footage, edit the actual source clip, keep preservation requirements explicit, and select 1080p/4K outside the narrative prompt. Describe the visible result in the prompt, such as readable detail in a backlit face. Select 10-bit HDR or Dolby Vision only when requested and supported by the [workflow and account](official-baseline.md#kling-40-creative-studio). Do not promise lossless restoration.

For 3.0 Omni face replacement, match face-reference angles to the target's turns and preserve expression, clothing, action, camera, background, and lighting unless changed by the brief. For background editing, isolate the surroundings to replace and preserve the subject and camera perspective. Its workflow limits remain in the baseline; do not promise transparent video/alpha export without documentation.

## Dialogue and audio

Assign each exact line to a stable named speaker; add language, pace, tone, accent, or dialect when needed. Write dialogue in the intended spoken language and preserve bound vocal identity. Fit pacing, pauses, and facial reactions to the duration without silently cutting user-supplied lines.

For recurring 4.0 characters, distinguish a voice already bound to a Character Element from a standalone Voice reference. A standalone upload does not create that persistent binding; name which speaker it should guide, and keep any existing bound voice unless the brief changes it.

Select audio controls from the chosen model's baseline. Full 4.0 Studio has default synchronized audio and voice-profile input; it has no separate Native Audio switch, and voice-profile uploads are not music/SFX uploads. Full 4.0 and Flash Omni API requests distinguish generated audio from retained source audio. See [source selection](api.md#omni-materials-and-sound). Use the dedicated Lip Sync workflow when the task is adding uploaded/TTS speech to supported existing footage. Do not apply 3.0's source-video audio restriction to 4.0 by assumption.

Keep speech distinct from printed signs and subtitles. For actual subtitles or changing graphics specify verbatim text, position, alignment, appearance and disappearance cues, and whether to sync to speech. For a sign, place the exact wording on its physical surface and specify when it becomes legible.

When reviewing generated dialogue, check speaker order, exact lines, pronunciation, delivery, lip sync, and background-sound balance. Minimize cuts during a line where continuity matters. Change the relevant problem first instead of rewriting an otherwise approved prompt.

## Motion Control

Use the driving performance as the action source, with text for compatible scene, appearance, and camera details. Match target orientation to the chosen driving setup and provide face views covering important turns and expressions.

In the documented Motion Control workflow, facial Element binding requires Character Orientation Matches Video. Character Orientation Matches Image allows prompt-directed camera movement but does not provide that binding; choose the mode from the user's actual priority rather than promising both controls together.

Facial Elements supply face identity, not clothing, hair, makeup, or props. Preserve those from the intended character image or explicit references. Resolve which person is driven if the first frame is ambiguous. Check the Motion Control section of the baseline rather than assuming Omni or general video-generation rules.

## Image creation and editing

For production assets, write a self-contained brief for a new generation job on every draft, revision and retry. Submit only authorized original references for their assigned roles. Never continue a previous edit job, reuse an old result as an editing base or inpaint it. For further editing outside asset production, the user must identify their own edited image and explicitly request continued editing of that image. Video editing follows its separate workflow.

For Image 4.0 sets, combine shared style/references with ordered frame descriptions and continuity requirements; each still captures a moment, not a video action sequence. Keep requested outputs distinct from a grid inside one image. For typography, place each font instruction beside its exact text, followed by size, color, position, and alignment. For a long page, specify the product and required content sections. Resolution and Series Mode remain settings; reserve Layer Editor for explicitly requested, eligible non-asset edits.

For color matching, name the surface and color separately from the light that falls on it. For example, “图1只提供包装配色。纸盒正面用松绿色 #184C3B，侧面沿用同一底色，受窗光影响略暗。” Choose any requested Tone Library preset in the interface. Keep the brief self-contained if no palette image is supplied.

Check the [image API](api.md#image-generation) material count before writing a long prompt. A single sheet of views needs a layout within one image. A coordinated set needs one still moment per output. Independent alternatives do not promise continuity. For a product page, name the product, brand details, exact approved copy, language, selling points, module order and how the images lead the eye down the page. For a webpage design, distinguish the layout reference from the featured subject and describe the page purpose, hierarchy and content. Neither route implies HTML or working interactions.

Example for a single product detail long image, with the actual product in 图1 and approved copy:

```text
图1提供茶壶的外形、青灰釉色、竹提梁和底部比例。生成一张从上到下连续阅读的中文商品详情长图，暖白宣纸底，墨绿色宋体，沿左侧同一条竖线对齐。页首用茶壶前侧四十五度视角的自然光大图，左上留白处写“听雨壶”。中段以釉面的细密开片特写衔接壶身全貌，旁边写“青灰釉”。下段展示竹提梁与壶耳的连接，配字“竹提梁”。页尾回到整壶与茶杯的桌面场景，窗边柔光始终从左侧照入。全图只出现上述三处文字。
```

Use subject/action, setting, composition, lighting, style, and reference duties as a completeness aid, not a mandatory form. State important spatial relationships and final positions directly; resolve contradictory angles, shot sizes, and lighting directions.

For higher-resolution Image 4.0 recreation, retain the source's composition and identify the local details to improve. Scope close-up references to the missing facial, product, material, or color information; use approved exact lettering. Keep the requested resolution in settings, and distinguish reconstruction from lossless enlargement. Do not redesign an approved image merely because recreation permits changes.

For editing, identify what changes and what remains. For face replacement, prefer a clear reference with compatible angle/expression; add views only when useful and identify the intended face in group images. Preserve other approved features when the task only changes the face.

For red-eye correction in Image 3.0 Omni, target the affected pupil by its location in the photo and preserve iris color, catchlights, eye shape, expression, and the surrounding face. Limit any extra portrait reference to the missing eye-color information. When a generated result is available, compare close-up eyes and the whole portrait; restart from the original if the face has drifted.

For style transfer, bind the style source while preserving identity-bearing traits such as face, silhouette, hairstyle, and clothing. A stylized image may need only subject, visual treatment, defining traits, and setting.

For storyboard series, route model and Series Mode using the image baseline and describe continuity between the requested images. For transparent cutouts, state the transparent background and retained details; check actual exported alpha and fine edges when a result exists.

## Slow motion and batch variations

Bind generated slow motion to the particular action and its start/end, synchronized camera pace, and environmental responses. Use ordinary video retiming if the task is simply slowing unchanged existing footage.

For variations, separate shared direction from per-item variables. Deliver the requested prompt set without requiring sample approval. For actual generation in a new or changed series style, make the first image and wait for approval before the rest unless the user explicitly requests direct batch generation. Preserve the agreed model and output count.
