# Maintain the Kling standard

Use this workflow for official-source checks and skill maintenance, not ordinary prompt writing.

## Official evidence

Match the evidence to the surface. For Studio use its product guide and actual controls. For API details use the current endpoint field notes, dated API updates and capability map. For wrappers check their own exposed options. Use the following entry points:

1. Quick Start/current model guides: `https://kling.ai/quickstart`.
2. Developer [API Updates](https://kling.ai/document-api/updates/api.md) and [Markdown index](https://kling.ai/document-api/llms.txt). Follow the index to capability maps, manuals, prompt guides, create/query operations, error codes and pricing.
3. [Release history](https://kling.ai/release-note/release-history). If the generic release page is empty, read this dated list and the current feature FAQ for each workflow. Compare launch access with current availability, keeping Studio, API and wrappers separate.
4. Official Blog: `https://kling.ai/blog/`.
5. Kuaishou announcements: `https://ir.kuaishou.com/`.

Search locates sources; open the actual official page before confirming a change. A snippet, third-party tutorial/reseller, marketing claim, or JavaScript shell cannot establish an operating rule. When a page is blocked or content conflicts, stop repeated attempts, preserve confirmed rules, and record the specific gap.

When a rendered page is empty, use the official Markdown index and read the linked .md body via a normal public HTTPS GET if necessary. Verify the title, version, operation and actual field notes. A successful status alone may still contain an empty app. No API key or generation request is needed for public documentation. Distinguish dated additions, currently accepted parameters, prompt recommendations and account-specific availability. Preserve the dated evidence on each side when sources disagree. Do not infer retirement from an old guide disappearing or an API launch.

## Weekly source check

Read SKILL.md and this file fully when the scheduled task requests it. Compare the current baseline and applicable prompt patterns with opened official guides, release/blog updates since Last verified, and Kuaishou announcements.

Check model availability; duration/resolution/aspect ratio; prompt/reference syntax and quotas; Elements, Motion Control, Omni, editing, extension, multi-shot, audio/voice, and image workflows. Open the relevant model/API page for suspected changes. Keep version-specific controls distinct; a full-model announcement does not establish Flash parity.

### 4.5 正式版与临时方案退役

4.5 正式版的原生多图能力须以正式指南和实际入口为准。每周核对正式发布状态和网页、API、实际接入方的独立参考图能力。以[Preview FAQ](https://kling.ai/feature/kling-4-5-preview)和[开发者能力表](https://kling.ai/document-api/guides/capability-map/video.md)为现状起点，跟进正式版指南。首尾帧、多个关键帧和多镜头均不能证明支持独立多图参考。

- 若预览期已有入口支持原生多图，该入口直接按官方用法分图引用，撤去拼图、片头、硬切及额外时长。
- 一经证实 4.5 正式版上线，退役单图首帧变通法。同步清理 SKILL.md、preview-45.md、prompt-patterns.md 中的主动推荐及相应用例，将 [Positive 案例](positive-first-frame-sheet.md) 标为历史归档，保留原实践证据。按已核实的能力补齐原生多图入口、用法和用例。接入方滞后或能力不明时说明差异，不自动回退到拼图。
- 验证普通多图需求不再触发拼图或占用正片时长，用户明确查阅历史案例时仍能找到原记录。

### After a successful source check

- Update [product facts](official-baseline.md) and [API rules](api.md) for their respective surfaces. If behavior changes, follow through into routing, [prompt patterns](prompt-patterns.md), [4.5 examples](preview-45.md) and affected verification cases. Keep original examples separate from documented guarantees.
- Set Last verified using the user's local date and append one concise dated entry to a local verification log, retaining at most 12 entries.
- Add official URLs only after opening them. Label unresolved availability or contradictory specifications without manufacturing a rule.

## Instruction-only maintenance

An instruction audit or refactor can improve routing, remove repetition, and soften unnecessary process rules without repeating a live Kling source check. Preserve technical limits, official URLs, unresolved gaps, Last verified, and existing check records unless new official evidence warrants a factual update.

Keep current facts in the baseline, adaptable writing aids in prompt patterns, and history in the local verification log. Load each only when the task needs it. Preserve the user's complete-prompt delivery preference and creative decisions; a general heuristic must not become a limit on actions, shots, or permitted creativity.

## Validate and report

Use apply_patch or an equivalent focused edit and preserve concurrent changes. After a material edit locate skill-creator in the active skill catalog and run its scripts/quick_validate.py with UTF-8 Python on the canonical folder. If unavailable, check frontmatter and references directly and report that scope. Then check agents/openai.yaml against the name/purpose, and run the relevant checks below. Scope verification to the change; static validation does not demonstrate improved model output.

For a source check, report checked pages, current models, changes or none, gaps, modified files, and validation. For an instruction refactor, report the diagnosed interference, the changes, representative checks, and any limits of the comparison.

## 可离线复核的行为

- 两张身份参考图不能充当一对首尾帧。4.5 Preview 的单首帧方案须满足片头可剪等前提。正片 4.2 秒另加 1 秒片头需 6 秒，固定 5 秒时先指出冲突。原生多图可用或 4.5 正式发布后不再推荐拼图。
- 对照[推车示例](video-direction.md)，把切点提前到看不到撞停的时刻，或让同伴撤手后箱子自行回正，均应在交稿前返修。即使付费试片已获授权，提交内容仍是旧稿也要先更正。已受理的任务按原单收回，不为改稿自动重投。
- 区分 480p 草稿的订阅门槛和积分消耗。核对网页与 API 的输入、声音和转换条件。只写词时不发起生成。
