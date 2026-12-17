---
name: doorham-kling-prompts
description: 编写、修订或审查可灵 Kling 图像与视频提示词，维护可灵官方模型指引。
metadata:
  version: "1.0.0"
---

# Kling prompts

Translate the user's creative brief into a complete prompt for the chosen Kling workflow. The user's current instructions take precedence over this skill's defaults. Distinguish creative choices from platform capabilities: creative freedom cannot override an actual input or control limit.

## Load by task

For prompt writing or review, use the shared principles and matching workflow in [prompt-patterns.md](references/prompt-patterns.md). For a capability question or maintenance task, start with the matching source below. Open the writing guide only if wording or behavior is in scope.

| Task | Additional reference |
| --- | --- |
| Choose a model or check controls, duration, resolution, uploads, or audio | Matching model/workflow section of [official-baseline.md](references/official-baseline.md) |
| Learn, verify, or update Kling guidance | [maintenance.md](references/maintenance.md) |

Use the baseline as dated evidence. Check opened official sources when current information is requested or a needed capability is missing or conflicting. Maintenance history is not needed for ordinary prompting.

## Preserve intent and keep moving

- Honor named models, supplied dialogue, reference roles, causal events, and continuity requirements. For an open creative request, develop unspecified content within that brief; for a revision, preserve approved content outside the requested change.
- Use reasonable defaults for minor omissions and deliver the requested work. Ask only when an unresolved choice would materially change the result or required workflow; complete useful independent parts while resolving it.
- Assign each supplied asset the role intended by the user and use its actual platform label when available. If a label is missing, identify the asset plainly instead of fabricating a bound token.
- Prompt writing produces text. Uploading assets, running media generation, or evaluating generated media applies when that work is requested or authorized and the necessary inputs exist.

For video prompts, check each shot's opening framing, pose, camera movement and destination using [the shot checks](references/prompt-patterns.md#prompt-contamination-and-opening-state-check). For still images, describe the intended frame. Keep exclusions specific to the brief or an observed problem.

## Deliver

For a prompt request, return one complete, copy-ready fenced prompt in Chinese by default, preserving dialogue in its intended language. Integrate revisions into the whole prompt. For an audit or explanation, answer the question first and provide a rewritten prompt when requested. Respect requested variants and output formats.

Keep UI and API settings, source shot IDs, production notes, approvals and upload instructions outside the copyable prompt. Inside, keep the actual bindings, dialogue, visible text, action, timing and continuity. Use local time ranges or shot numbers when needed. Let the brief determine prompt length.
