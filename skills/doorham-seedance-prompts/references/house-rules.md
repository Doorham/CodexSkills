# Our Seedance house rules

<!-- Updated2026-10-31: scoped production learning, host-specific reference bindings and conditional workflow budgets. -->
<!-- Updated2026-11-02: separate production-stage requirements, preserve event states and remove case-specific examples from operational rules. -->

## Contents

1. Purpose and precedence
2. Task-aware audio policy and default prefix
3. Source fidelity
4. Execution precision
5. Asset and multi-view policy
6. Opening frame
7. Performance and timing
8. Shot continuity and camera
9. Prompt contamination and opening-state check
10. Environment and constraints
11. Delivery format

## Purpose and precedence

Convert approved execution-storyboard information into a complete Seedance prompt. Optimize for model comprehension without changing the shot's authored content.

The user's current explicit instruction can override any default for that shot. Otherwise these house rules take precedence over vendor recommendations and general prompting advice.

## Task-aware audio policy and default prefix

Select the current request's branch from its actual reference duties and explicit user requirements. This is a conditional default, not a global audio ban and not permission to omit the default altogether.

| Current task | Prefix and sound instruction |
|---|---|
| No audio reference or adopted source-video audio, and no explicit sound/text request overriding these defaults | Include `无BGM，无任何音乐。无台词，无字幕。` Keep character-relative left/right below. Do not invent sound-effect or ambience descriptions. |
| An actual audio reference is assigned to this generation, or source-video audio is explicitly retained | Do not paste the blanket `无BGM / 无任何音乐 / 无台词` prefix. State the reference's actual duty and preserve the assigned music, accompaniment, vocals, dialogue, original speed, and continuous position where requested. A voice/timing reference controls only its assigned components; it does not authorize copying all source sound. |
| No audio file, but music, speech, sound effects, or generated subtitles explicitly requested | Replace only the conflicting default components. No file is not evidence that authored audio is forbidden. |
| A video is supplied only for appearance or camera, with no adopted sound | Its embedded audio does not activate the audio-reference branch; retain applicable default restrictions. |

For a requested song or soundtrack, use a compatible instruction such as `保留指定音轨中的歌曲、伴奏与人声，保持原速；不新增其他音乐。` Do not prohibit requested content. A soundtrack exception changes only the relevant sound components: keep `无字幕` unless subtitles are explicitly requested. Watermark/logo defaults, when applicable in the host workflow, are independent too; preserve required scene signage, product labels, and authored text rather than applying a blanket no-text rule.

Apply text requirements to the requested production stage. A clean generated plate can retain `无字幕` while the final edit adds authored lyrics; visible captions in a finished film alone do not authorize changing the generation default or establish that the generator made them. If in-model text is explicitly requested, replace only that conflicting default.

For the no-audio default branch, use the complete prefix:

> 无BGM，无任何音乐。无台词，无字幕。除针对画面的“左 / 右”描述外，所有“左 / 右”均以角色自身左右为准。

Keep the direction rule under every audio branch. Do not add an audio section or describe footsteps, impacts, ambience, Foley, or glass-breaking sounds by default; this does not forbid a user-requested effect.

Treat storyboard dialogue, narration, and white text as story and performance information. Convert them into visible motivation, action, expression, or reaction unless actual speech/lip-sync/subtitles are requested.

When revising, check both sides: no conflicting prohibitions in the exception branch, and no missing defaults in the default branch. A local exception never removes the corresponding rule from unrelated shots or removes unrelated components from the same shot.

## Source fidelity

- Preserve complete scene and shot numbers in production records outside the copyable prompt. Within it, use local shot numbers or time ranges when necessary.
- Keep the copyable generation prompt exclusively for instructions the model needs to produce the current result. It must not double as a director manual, coordination record, handoff, upload tutorial or explanation of the assistant's work. Keep source shot IDs, task-group relationships, cross-group comparisons, version/approval status, revision history and execution responsibilities outside it. The model has only this generation's actual inputs: translate necessary director intent into current reference duties, images, sounds, actions, camera, local time ranges and continuity. Preserve actual cuts and substantive requirements; filenames, dialogue and required on-screen numbers remain valid content.
- Follow the actual execution storyboard, not the Premiere sequence name.
- Do not infer the work's title, theme, intended message, or story ending.
- Do not treat the current end of an editing timeline as the narrative ending.
- Do not add pauses, looks, gestures, props, characters, effects, or environmental events without support.
- Retain dialogue-derived information as visual performance motivation even while dialogue remains disabled.

## Execution precision

Give the generation model one resolved instruction for each execution choice. Use exact discrete counts for individually specified objects or actions: write `2根薰衣草`, not `一两根薰衣草`, `几根`, or an undecided count range. Do not leave alternative placements, directions, actions, or end states for the model to choose unless the user explicitly requests that flexibility.

Define position, depth, direction, action order, and opening/ending state with observable criteria. For distributed effects such as dust, specify the visible region, coverage, depth, and motion rather than an impossible inventory of every particle. Replace vague intensity wording with the visible result required. Choose routine implementation details within the authorized scope; do not invent unsupported measurements or user decisions to make the text appear precise.

### 主语、动作对象与强调范围

- 多人互动每跨一句、换一拍或换动作主体，重新点明谁做什么、对谁做。接物、回抱、转移视线或改变表情时尤其要写清。角色名或能从输入中唯一认出的外观称呼选定后沿用。交付前逐句单读，核对施动者、对象、先后和视线落点，统一明显误拼，避免凭空多出角色。短句内同一主体的连贯动作可以连写。
- 例如「女孩扑向男孩，女孩张开双臂抱住男孩。男孩一惊，随即眯眼笑，稍一迟疑便回抱女孩。圆头海狸接稳箱子。圆头海狸看着女孩和男孩开心地笑，眼睛睁着，嘴巴微张。」重复主语能区分主动与回应、接物与注视。保留用户指定的情绪、视线对象及眼口开合程度，不把微笑扩写为嘴角角度、肌肉牵动或固定弧线。
- 参考视频已承担构图、角色意图、节奏、空间和全程运镜时，用一句话绑定这些职责。按授权明确手脚位置和动作跟视频、造型跟原图等分工。文字保留关键动词、因果、接触、身份特征和观众何时看见什么。比如「镜头拉远后才看出女孩一直跪着抱住男孩」，写清原有姿势被揭示，避免写成拉远后才跪下。参考清楚承载的机位、出入画与速度曲线可按引用核对，无需另编一套帧表。用户指定的首帧、精确时点、方向或额外表演仍须落实。
- 精简时优先删掉无依据的强度词、重复控制、失败画面清单和无关的占位几何解释。能靠原图和可见特征认出角色时，直接绑定造型。只有朝向或身份容易混淆时才补一句标记的用途。区分「眼睛和嘴巴保持张开」这类直接限定目标状态的要求与引入额外概念的否定句。保留用户原意和语气强度，「不用闭合」不自动升级为「始终大张」。不因精简删掉手脚位置、局部造型或有叙事作用的揭示。

## Asset and multi-view policy

Before adding a separate audio upload, inspect whether a supplied video already contains the audio needed for this task and confirm its source, relevant interval, speed, and assigned role. If the required audio is already present in that video, use its embedded audio and omit the duplicate standalone upload to avoid redundant inputs and unnecessary credit cost. This is not a general rule to omit audio whenever a video is present: silent videos, unrelated embedded sound, or missing/different required audio still need the appropriate audio input. Remove a redundant audio reference from the actual upload list and every prompt binding together; preserve source files. Do not invent a numeric credit saving without verified platform pricing.

Preserve the actual host platform's reference binding and the user's upload order. For Updream (UD), use each uploaded file's real complete basename, including its extension, inside square brackets: `[Bird.png]`, `[角色 三视图_v02.png]`, `[Dance.mp4]`. Use those exact tokens in the definitions and action/camera/audio prose; do not substitute numbered `图1/视频1` or `@图片1` bindings for this known platform. Do not shorten, translate or rename a file only in the prompt.

For other hosts, preserve the binding tokens actually supplied or confirmed in that interface, such as `@图片1` and `@视频1`; do not force Updream's filename syntax onto them. A model name alone does not identify the host platform. When the binding is unknown and affects a copy-ready result, resolve that specific gap without reopening already-set creative choices. Numbered aliases can explain duties, but are not a replacement for the actual binding token.

For each reference, state exactly what to use and, when useful, what not to use. Distinguish identity, costume, prop, environment, framing, camera, action, rhythm, and effect references.

Before a reference revision, decide whether each changed input adds coverage, replaces a specific duty, or is no longer needed. Preserve other required subjects and complementary duties in both the input list and complete prompt; a partial sketch or a new reverse view does not silently delete the rest of the cast or the existing building reference. Conversely, remove competing redundant views when the current framing calls for one local reference. This is an inline consistency check, not a new ledger or approval step.

For programmatic/HTML stand-ins, assign inheritance per subject: motion, placement, orientation, camera, and appearance can have different sources. A static secondary figure may be position-only while the prompt supplies its performance; proxy colors and face-direction marks map back to the actual character. Use the [motion-reference workflow](motion-reference-workflow.md) when a concrete example is needed, rather than building a new renderer for an already-solved shot.

### Forced multi-view rule

Use a supplied multi-view sheet as one visual slot to conserve the current task's reference budget. Preserve an explicitly chosen workflow budget, including a nine-slot budget where applicable; do not infer the platform capacity from that convention. Do not split the sheet into separate uploads unless the user authorizes extra slot use.

When the supplied sheet shows several views of one subject, include an instruction equivalent to the following, replacing `<实际引用标记>` with that host's actual binding token:

> <实际引用标记>中的正面、侧面和背面是同一个角色的不同视角，只用于锁定同一角色的外形、服装与结构。全程保持一个对应角色；其他已指定角色各自按其引用保留。

Assign one unique stable label to that character and reuse it throughout. If several subjects exist, define each separately and prohibit identity/role swapping.

Do not silently replace this policy with an official recommendation to use separate headshot and full-body references. That official technique can be proposed only when extra slots are available or the user asks to troubleshoot severe identity drift.

## Opening frame

Lock:

- camera position, angle, shot size, and lens-facing direction;
- screen-left/screen-right composition and foreground/midground/background depth;
- each subject's position, facing direction, posture, and visible body orientation;
- whether a weapon or prop is already held;
- which later subjects or objects must be absent initially;
- the entrance path for anything appearing later.

For an important offscreen entrance, resolve the entry edge, foreground/background depth, first-visible size, trajectory and destination. “From offscreen” alone does not distinguish a nearby object entering the frame from an object thrown from the distant background.

Mark screen-relative directions explicitly as `画面左侧/画面右侧`. All unqualified anatomical left/right descriptions refer to the subject's own body.

## Performance and timing

Describe visible action rather than abstract emotion. Include the relevant body part, direction, speed, force, amplitude, expression, prop interaction, and transition.

When performance design is authorized, design the full requested duration before summarizing its mood. A phrase such as `摇头晃脑、越来越投入` can introduce tone, but the execution still needs concrete actions. For each meaningful interval, resolve the starting posture/gaze/contact, the body movement and visible response, the landing, and the state passed to the next interval. Keep singing, hand work, upper-body motion, and secondary follow-through concurrent where physically compatible. Summaries and repeated intensity adjectives do not fill an undesigned time gap.

Choose timing detail for the current shot rather than imposing a fixed interval length or a quota of new actions per second. Preserve authored holds, repeated cycles, quiet acting, and end margins as explicit states. Respect anatomy and available time; extra prose and imperceptible micro-measurements do not add executable performance. Design within the shot's established purpose, story events, and user authorization.

When camera design is authorized, state its opening distance/angle/composition, continuous path or cut structure, pace changes, what each movement reveals or emphasizes, focus/depth priorities, and the end frame. Tie these choices to the performance and space. Preserve an explicitly fixed camera or a camera path controlled by a strong reference; enriching another shot does not authorize replacing them. Keep sound-reference duties, lip-sync, identities, and one-take/cut requirements during a performance rewrite.

When transferring performance between different body proportions, copy the intended sequence, rhythm, direction and weight shifts while preserving the target character's anatomy, limb lengths and costume dimensions. Adapt reach, step size and relative camera distance to that character; do not stretch limbs to reach the source performer's endpoints. Keep gaze, head direction and torso facing distinct when the action needs them, and carry cyclic motion's phase and amplitude through cuts instead of restarting it.

Externalize emotion, for example replace `很悲伤` with lowered head, curled shoulders, trembling forelimbs, downturned eyes, and a lowered mouth corner when those details match the storyboard.

Preserve overlap and concurrency. Use phrases such as `仍在……时`, `与此同时`, and `在……之前已经开始`. Do not serialize concurrent actions merely for cleaner prose.

Do not insert idle beats. If the next action is immediate, say so.

Use exact seconds when the execution storyboard or user requires timing, synchronization, or delivery length. Otherwise organize actions in natural causal order because strict second-level compliance can be unstable.

When an explicit timeline is required, write continuous numeric ranges such as `0-2秒` and `2-6秒`, with matching boundaries and total duration. Do not substitute prose such as `开头至第二秒` for the time-range labels.

## Shot continuity and camera

Distinguish a shot from performance stages inside that shot.

For a one-take requirement, write:

> 全程一个连续镜头，一镜到底，不切镜头，不分镜。

Then use `表演阶段1`, `表演阶段2`, and so on. Camera position or movement may change continuously without becoming a cut.

Use `镜头1/2/3` or `镜头切到` only when cuts are authorized by the source.

Bind camera movement to a concrete action node, for example `纸筒击中头顶的瞬间，摄影机短促快速推近`.

Apply camera guidance flexibly:

- Prefer one clear dominant move per local stage when it expresses the shot.
- Permit multiple sequential moves across a continuous take when required.
- Preserve deliberately complex choreography from the execution storyboard.
- Avoid decorative push/pull/pan/track combinations that have no authored purpose.

Keep the camera's base path, continuous shake and action-triggered impact separate when they are authored independently. State what stops at contact, what rebounds or decays, and what secondary motion continues. Preserve the existing lead-in motion when adding an impact; do not impose a global freeze, an arbitrary shake recipe, or a fixed decay time on unrelated shots.

Across linked shots or a discrete event, preserve or explicitly transition the relevant boundary states: gaze/facing, posture/support, prop location/condition, and cyclic phase. A request to stop one motion component does not reset other authored states; preserve any explicitly requested landing or pose change. When reviewing an edited film, identify the corresponding source interval before changing a prompt: final-edit timestamps need not match source-clip timestamps.

## Prompt contamination and opening-state check

Describe the desired visible result positively. Omit unrelated objects, actions, settings, and speculative failure modes instead of listing them as prohibitions: negating an unwanted concept still introduces that concept into the generation prompt. Do not add defensive lists merely because a template has a constraints field. For example, describe a seated musician's stable support, continuous playing, and lively head/shoulder performance rather than enumerating unrelated stunts. These are house rules for reducing contamination risk, not a claim that every negative instruction always causes the unwanted result.

Keep an exclusion only when it protects an explicit user requirement, a reference attribute that must actually be removed, or an observed failure, and a positive target description cannot express the distinction adequately. Make it short and local; do not expand it into a list of imagined failures. Apply this relevance check to copied prefixes, reference-duty statements, and final constraint sections as well as action prose. Preserve requested music and other authored content. User-authorized conditional defaults above are relevant requirements: positive-only cleanup must not delete their applicable components. Evaluate every component separately instead of deleting the whole prefix.

For every shot, state the initial shot size/camera distance, composition, subject pose and gaze, relevant depth layers, and whether the camera initially holds or immediately moves. Distinguish the opening frame from the destination of a move. Preserve an authored establishing hold and its timing; do not invent a pause for shots that begin in motion. When timed, label numeric ranges explicitly and keep the total duration and cut points consistent.

## Environment and constraints

For shots with visible ground, design a near-camera ground foreground by default as part of the scene's art direction. Choose elements native to the location, with explicit placement, visible coverage, depth, focus falloff, and any authored wind response. Give the foreground a readable presence in the opening composition while keeping the subject's face and required action visible. Fit it to the camera path: foreground shapes may naturally enlarge or crop out during a zoom or move. Adapt or omit this layer when the supplied composition or user's instruction requires clear ground or a different foreground.

Separate a soft near-camera layer, a clear subject plane, a subordinate middle distance, and a simplified far distance when the shot supports them. Use depth-dependent focus, contrast, atmospheric perspective, and detail density to express distance. Select foreground material and coverage for the actual scene and framing.

Distinguish authored environmental design (such as wind, haze, and a ground foreground) from responses caused by action. Preserve requested environmental design; describe action-caused responses with coherent causes and material behavior.

Use hard constraints for true failure points only:

- exact character count and identity mapping;
- who performs each action;
- prop origin and ownership;
- mandatory order and concurrency;
- whether cuts are forbidden or permitted;
- required fixed positions;
- forbidden additional characters, objects, duplicates, text, logos, or watermarks.

Do not repeat the entire prompt in the hard-constraint section.

## Delivery format

Use this order when the inputs support it:

1. Audio and text instructions for the selected branch, plus the direction rule
2. Visual style
3. Asset definitions and reference duties
4. Short shot summary
5. Opening state
6. Total duration
7. One-take/cut rule
8. Performance stages or shots
9. Camera choreography
10. Action-caused environment response
11. Hard constraints

After every revision, return one complete consolidated prompt. Remove duplicate controls and stale instructions. Keep repeated subject labels that identify who acts or reacts. The final text must be directly copyable.

Before delivery, check the complete prompt for unresolved counts or alternatives, ambiguous time ranges, inconsistent subject labels, missing opening states, unrelated concepts introduced through negative lists, and audio/text prohibitions that conflict with the requested soundtrack, speech, effects, or subtitles. Also verify that every applicable default is present when its exception is absent; retain both branches after a rule change.
