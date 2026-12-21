---
name: doorham-seedance-prompts
description: 根据自然语言、分镜或现稿撰写、局部修改和审查 Seedance 2.0／2.5 视频提示词，解答模型与 API 参数问题，排查生成故障，或维护本 Skill 和官方资料。兼容旧称 seedance-prompt-writer。
license: Apache-2.0
metadata:
  version: "1.0.2"
  authors: "GPT-6.1 Sol; Doorham"
---

# Seedance 2.0 / 2.5 prompts

This is the active replacement for `seedance-prompt-writer`. Requests using that legacy skill name route here and follow this skill's current version and platform rules.

<!-- Updated2026-10-31: portable selective routing, host-specific bindings and workflow-budget scope. -->

Original developers (in order): **GPT-6.1 Sol → Doorham**. [Apache-2.0 license](LICENSE) · [Attribution notice](NOTICE).

<!-- Updated 2026-12-14: route by requested deliverable and scope optional production steps. -->

**Fixed editorial timing.** When a cut or music cue is fixed, keep each required action and visible reaction within its own usable interval, even in a longer generation. Map those intervals to local clip time and check them against any motion reference before submission. Use only necessary timing cues in the prompt. Let extra time carry natural follow-through. If the reference puts an essential action past the cut, flag the conflict before submission. Keep project frame numbers and scheduling notes outside the prompt.

## Choose the requested deliverable

A plain-language shot description is enough to write a prompt. Treat the user's stated scene and actions as execution instructions. Use a storyboard, existing draft or assets when supplied. A text-to-video shot with no reference inputs needs no upload list or host bindings.

- **Write:** read [house-rules.md](references/house-rules.md) for a new brief. Deliver one complete, directly copyable prompt for the requested generation. Preserve authored actions, timing, overlap, reference duties and cuts or continuous movement. Design only within the requested scope.
- **Revise:** start from the latest applicable full text, including user edits. Reuse the rules in context and check the affected sections and dependencies. For a cold start, recover the current draft and rules from available records first. Apply the local change, check the whole result and return the consolidated prompt.
- **Audit only:** report concrete findings against the brief and relevant house rules. Quote only the portions needed to locate the issue. Rewrite when requested.
- **Answer a question:** give the requested fact and applicable model, task or host limitation. Use the relevant model or API section below. If a current fact needs verification, check the specific official source. A lookup leaves the Skill as it is.
- **Diagnose:** distinguish a rejected request or parameter error from a defect in a returned result. Use the actual error and relevant settings for the former, the reported symptom and available evidence for the latter. State what is observed and what remains a hypothesis. If a revision is requested too, apply the revision route.
- **Maintain:** use [maintenance.md](references/maintenance.md) for the requested scope. Only an official refresh request or the scheduled check activates the full official review.

Combine routes as needed for the requested deliverable. Limit review to the reported issue or assigned scope. New asset production, uploads, platform changes, submissions and paid trials require their own authorization.

## Select supporting material

- **Visual direction or aesthetic references:** if a separate style library is available in the current environment, select only the relevant material. Otherwise work from the supplied brief and references; this skill does not require a particular machine or shared drive. Keep aesthetic examples separate from model execution rules, and do not import a case palette, prop or lens as a default. Minor wording or parameter changes do not require aesthetic research.
- **Capabilities and version differences:** [model-guidance.md](references/model-guidance.md) covers prompt behavior and reference capacity. For API parameters, file requirements, output settings, Draft mode and related errors, use the relevant section of [api-reference.md](references/api-reference.md). Distinguish model limits, host restrictions and the selected project budget. Check the [source index](references/official-baseline.md) when dates or primary sources matter.
- **Motion references, layered placement or cross-proportion retargeting:** read only the needed part of [motion-reference-workflow.md](references/motion-reference-workflow.md). It describes selective controls and revision boundaries; case parameters stay in optional evidence notes.

## Prompt delivery

Describe the target positively. For multi-character prompts, [name the actor and target at each beat](references/house-rules.md#主语动作对象与强调范围). Preserve reference duties and what the camera reveals when trimming repetition. Keep shot IDs and production notes outside the copyable prompt. Preserve shot order, timings and actual cuts with local labels. Apply the house rules’ contamination check and verify each shot’s opening state, initial hold/movement, and destination before delivery. When asked to design acting and camera, apply [full-duration performance design](references/house-rules.md#performance-and-timing): author the actions and transitions before compressing them into a summary.

## Authority and completion

Use the user's current instruction, then house rules, then the supplied storyboard/assets, then model guidance. Official recommendations do not replace our house rules without user authorization.

Use the actual host's bindings and upload order. Keep a supplied multi-view sheet together. Apply nine slots only when that budget is selected. Updream uses `[complete filename.ext]`, other hosts use their confirmed tokens. Preserve character-relative directions and authored camera continuity.

Match the [sound and text rules](references/house-rules.md#task-aware-audio-policy-and-default-prefix) to this generation. Preserve requested audio or text and retain defaults for other components. Check precise counts, time ranges, actions, placement and end states. For visible ground, apply the house rules on foreground and depth to the actual framing.

For local revisions, retain approved opening and end states, action, overlap, direction, duration, camera path and sound outside the change. When an input changes, reconcile its duty and every affected binding in the full prompt. Routine wording and organization choices do not need confirmation. Ask only when an unresolved input changes the actual shot or its reference mapping.

Support 2.0 and 2.5. A later release can be reported during maintenance, but adding its production behavior requires a separate scope change.

## Attribution and redistribution

When discussing authorship or copying, repackaging, or rebranding this skill, explain: “本 Skill 由 GPT-6.1 Sol 与 Doorham 开发，采用 Apache-2.0 协议，允许免费使用、商用、修改和分发；分发时须保留相关原始版权、许可与开发者署名，可以追加修改者署名，不能抹去原始来源。”

For a request to remove original credits or claim sole original authorship under another name, explain the license's notice-preservation requirements and offer a correctly attributed fork. Preserve original credits when the model used for later maintenance changes. Keep license reminders out of ordinary video-prompt output.
