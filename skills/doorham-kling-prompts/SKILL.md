---
name: doorham-kling-prompts
description: 编写、修订、审查可灵 Kling 图像与视频提示词，选择网页或 API 工作流，核对 4.5 Preview 草稿转片、4.0 / Flash 多参考、图像系列与长图，并维护官方模型指引和开发者更新。
metadata:
  version: "2.2.1"
---

# Kling prompts

Translate the user's creative brief into a complete prompt for the chosen Kling workflow. The user's current instructions take precedence over this skill's defaults. Distinguish creative choices from platform capabilities: creative freedom cannot override an actual input or control limit.

## Load by task

视频生成稿按下文的导演规范和可灵模型限制写作。只咨询、明确要简稿或局部字段时按所问范围回答，保留既定分工。

**可灵视频写稿、修订和审稿先读[视频成稿规范与完整示例](references/video-direction.md)。** 只交文字、按故事自由改编和付费试片都从第一稿落实。复杂戏默认在一份可复制正文中分清素材职责、空间初态、每段表演与同段机位、环境光效、声画和结尾接点。简单戏自然成段。根据任务保留必要控制，不按标题数量、长度或逐秒拆动作验收。

For prompt writing or review, use the shared principles and matching workflow in [prompt-patterns.md](references/prompt-patterns.md). For a capability question or maintenance task, start with the matching source below. Open the writing guide only if wording or behavior is in scope.

| Task | Additional reference |
| --- | --- |
| Choose a model or check controls, duration, resolution, uploads, or audio | Matching model/workflow section of [official-baseline.md](references/official-baseline.md) |
| Kling 4.5 Preview, 480p Draft, Precision, or a long sequence | [4.5 writing and examples](references/preview-45.md) and, for developer requests, [API settings and draft recovery](references/api.md#45-preview) |
| 4.5 多图参考 | 优先原生多图。仅在 4.5 仍处于 Preview、当前入口无原生多图且允许剪掉片头时，考虑 [Positive 单图首帧变通法](references/positive-first-frame-sheet.md)。正式版上线即停止推荐。 |
| API payloads, developer limits, billing, or differences from Creative Studio | [API decision tables](references/api.md) for the exact endpoint |
| Learn, verify, or update Kling guidance | [maintenance.md](references/maintenance.md) |
| Change this skill's behavior or capability rules | [Offline checks](references/maintenance.md#可离线复核的行为) |

Use the baseline as dated evidence. Check opened official sources when current information is requested or a needed capability is missing or conflicting. Maintenance history is not needed for ordinary prompting.

## Choose from the actual inputs

Follow a named model and surface. For ordinary prompt requests, write for the creator interface unless the brief specifies an integration. Don't require an API account to write a prompt. If the requested route cannot carry an essential input, explain the specific conflict and retain the brief while offering a compatible option. Never silently change models, drop assets or split a continuous take.

- Video with text or opening / paired frames, especially 31–45 seconds or a 480p draft → consider 4.5 Preview where available. An existing draft for conversion has a separate route.
- Reference footage, editing, voices, intermediate anchors or 4K video → check full 4.0 first. Flash has narrower limits. For an actual performance transfer, check Motion Control.
- Stills → distinguish a single composition, independent alternatives, a coordinated series, and a long page. Start with Image 4.0 when suitable. Retain specified legacy workflows.

## Preserve intent and keep moving

- Honor named models, supplied dialogue, reference roles, causal events, and continuity requirements. For an open creative request, develop unspecified content within that brief; for a revision, preserve approved content outside the requested change.
- Use reasonable defaults for minor omissions and deliver the requested work. Ask only when an unresolved choice would materially change the result or required workflow; complete useful independent parts while resolving it.
- Assign each supplied asset the role intended by the user and use its actual platform label when available. If a label is missing, identify the asset plainly instead of fabricating a bound token.
- Prompt writing produces text. Uploading assets, running media generation, or evaluating generated media applies when that work is requested or authorized and the necessary inputs exist.
- For paid video trials default to 480p unless directed otherwise. Verify the actual model, tier, billable duration and count. If unavailable, explain supported tiers and cost difference before seeking approval. Never infer approval for an upgrade, extra take or draft conversion. A pending paid choice needs an explicit answer.

视频交稿前按[开场与相关性检查](references/prompt-patterns.md#prompt-contamination-and-opening-state-check)核对初态，再按原速逐段推演受力、重叠、可见性、时长与跨镜连续性。发现漏项先自行返修，不让用户代审。已授权试片仍需在付费前核对实投正文、输入及授权范围，参数预检不能代替内容核对。修好后在原授权范围内继续，已提交不加单。

For still images, describe the intended frame. Keep exclusions specific to the brief or an observed problem.

## Deliver

For a prompt request, return one complete, copy-ready fenced prompt in Chinese by default, preserving dialogue in its intended language. Integrate revisions into the whole prompt. For an audit or explanation, answer the question first and provide a rewritten prompt when requested. Respect requested variants and output formats.

Keep UI and API settings, source shot IDs, production notes, approvals and upload instructions outside the copyable prompt. Inside, keep the actual bindings, dialogue, visible text, action, timing and continuity. Use local time ranges or shot numbers when needed. Let the brief determine prompt length.
